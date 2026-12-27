# Playoffs > Schedule: pick a team, see its players' NFL games for Weeks 15, 16 and 17.
# Rows are the players as on the Lineups (position tile with ranks, name, NFL team, injury, age); one column per week
# with home (vs) / road (@), the opponent and the kickoff time (ET). Starters as set in Sleeper first, then the bench.
import re,json
from zoneinfo import ZoneInfo
from datetime import datetime
import mu_build as MB
ET=ZoneInfo('America/New_York')
def _kick(w,tm):
    """kickoff (ET) in one style: '1 PM', '4:25 PM' on Sundays, 'Sat 8:20 PM' on other days, TNF / SNF / MNF at night"""
    k=MB._KJ.get(str(w),{}).get(tm)
    if not k:return 'TBD'
    d=datetime.fromisoformat(k[0]).astimezone(ET)
    if d.hour>=19 and d.weekday() in (0,3,6):return {0:'MNF',3:'TNF',6:'SNF'}[d.weekday()]
    t=f'{d.hour%12 or 12}'+(f':{d.minute:02d}' if d.minute else '')+(' PM' if d.hour>=12 else ' AM')
    return t if d.weekday()==6 else f'{d:%a} {t}'
import nflx as _NX
DVP,AVG,DVPG=_NX.dvp()
def _who(p):
    """the player half of a lineup row, with the game line swapped for the player's NFL team logo (no age)"""
    c=MB.lcell(p,'a');c=c[:c.index('<span class="cv ')]
    mk=re.search(r'<em class="nfl tm[^"]*">.*?</em>',c,flags=re.S)
    if mk:c=c.replace(mk.group(0),'',1)
    lg=mk.group(0).replace('nfl tm','nfl opp',1) if mk else ''   # .cnm small .nfl.opp is what carries a logo on this line
    return re.sub(r'<small>.*?</small>',f'<small class="psag">{lg}</small>',c,count=1,flags=re.S)
def _game(p,bye=False,opt=False):
    cl=(' psopt' if opt else '')+(' psy' if bye else '')
    if not p[6]:return f'<span class="psg psg-bye{cl}"><span class="psb">Bye</span></span>'
    d=DVP.get(p[1],{}).get(p[6])
    if d:
        v,r=d;n=len(DVP[p[1]]);tn='g' if r<=10 else 'b' if r>n-10 else ''
        df=v-AVG[p[1]];sg='pos' if df>=0.005 else 'neg' if df<=-0.005 else 'neu'
        sgn='+' if df>=0.005 else '−' if df<=-0.005 else ''
        dv=(f'<span class="psv"><i class="ch psk2 {tn}" title="Points allowed to {p[1]}: rank {r} of {n} (1 = most)"><span class="ct">{r}</span></i>'
            f'<b class="psa {sg}" title="{v:.2f} {p[1]} points a game allowed (all {p[1]}s combined), league average {AVG[p[1]]:.2f}">{sgn}{abs(df):.2f}</b></span>')
    else:dv='<span class="psv"></span>'
    # opponent-first 3-row week cell: (1) matchup, (2) DVP rank chip + toned delta, (3) kickoff
    tt=' title="In the best projected lineup this week"' if opt else ''
    return (f'<span class="psg cnm{cl}"{tt}><span class="psm"><small><span class="gp psl">{MB._gline(p[9],p[6])}</span></small></span>'
            f'{dv}<span class="pst">{_kick(p[10],p[3])}</span></span>')
_SLAB={'FLEX':'FLX','SUPER_FLEX':'SFLX','WRRB_FLEX':'W/R','REC_FLEX':'W/T'}
_FLX={'FLEX','FLX','SUPER_FLEX','SFLX','WRRB_FLEX','W/R','REC_FLEX','W/T'}
def _surname(name,pos):
    sp=name.split(' ');nm=sp[-1]
    if nm in('Jr.','Sr.','II','III','IV'):nm=sp[-2]
    if pos!='DEF' and len(sp)>2 and sp[-2]=='St.':nm='St. '+nm
    return nm
_FLEXES={'FLEX':('RB','WR','TE'),'FLX':('RB','WR','TE'),'SUPER_FLEX':('QB','RB','WR','TE'),'SFLX':('QB','RB','WR','TE'),'WRRB_FLEX':('RB','WR'),'W/R':('RB','WR'),'REC_FLEX':('WR','TE'),'W/T':('WR','TE')}
def _legal(pos,sl):
    return pos in _FLEXES[sl] if sl in _FLEXES else pos==sl
def _assign_rem(rem,open_idx,slots):
    order=sorted(open_idx,key=lambda idx:(1 if slots[idx] in _FLEXES else 0,len(_FLEXES.get(slots[idx],())),idx))
    taken=set();out={}
    def bt(j):
        if j==len(rem):return True
        q=rem[j]
        for si in order:
            if si not in taken and _legal(q['pos'],slots[si]):
                taken.add(si);out[si]=q
                if bt(j+1):return True
                taken.remove(si);out.pop(si,None)
        return False
    return out if bt(0) else None
def _stabilize(prev,cur,slots):
    cur_by_id={q['pid']:q for q in cur if q}
    def _try(lock_flex):
        res=[None]*len(slots);kept=set()
        for si,sl in enumerate(slots):
            if not lock_flex and sl in _FLEXES:continue
            pq=prev[si] if si<len(prev) else None
            if pq and pq['pid'] in cur_by_id:
                cq=cur_by_id[pq['pid']]
                if _legal(cq['pos'],sl):
                    res[si]=cq;kept.add(cq['pid'])
        rem=sorted([q for q in cur if q and q['pid'] not in kept],key=lambda q:-q['pj'])
        open_idx=[si for si in range(len(slots)) if res[si] is None]
        placed=_assign_rem(rem,open_idx,slots)
        if placed is None:return None
        for si,q in placed.items():res[si]=q
        return res
    res=_try(True)
    if res is None:res=_try(False)
    if res is None:res=list(cur)
    assert {q['pid'] for q in cur if q}=={q['pid'] for q in res if q}
    assert round(sum(q['pj'] for q in cur if q),2)==round(sum(q['pj'] for q in res if q),2)
    return res
def build(H,SHORT,e,WEEKS,mp,setlineup,pool,dd,byes=2,opt=lambda t,w:set(),held=lambda t,w,tag:[],slots=None,best=None):
    """returns (radios, picker html, panels html, css); dd(k,lab) is the team drop-down used by Matchup"""
    n=len(H);w0=WEEKS[0];has_opt=bool(slots) and best is not None;bye_set=set(H[:byes]) if isinstance(byes,int) else set(byes)
    radios=''.join(f'<input type="radio" name="ps" id="ps-{i}" class="lr"{" checked" if i==0 else ""}>' for i in range(n))
    radios+='<input type="radio" name="slrank" id="srk-t" class="lr" checked><input type="radio" name="slrank" id="srk-g" class="lr">'  # Rank Pts / Gm (brief A6), scoped like the other Playoffs switches
    if has_opt:radios+='<input type="radio" name="psmode" id="psmd-r" class="lr" checked><input type="radio" name="psmode" id="psmd-o" class="lr">'
    # Rank Pts / Gm on the team drop-down's row, right (brief A6): Matchups' title + switch, its width set by an invisible copy of
    # Matchups' Actual / Optimal switch in the same grid cell, so it is as wide as Rank in Matchups (125.72px) at every width
    RK=('<div class="lctl lgrid psrk"><i class="lt ltr">Rank</i><div class="psrw">'+MB.RKW.replace('for="rk-t"','for="srk-t"').replace('for="rk-g"','for="srk-g"')
        +'<div class="pseg psrz" aria-hidden="true"><label>Actual</label><label>Optimal</label></div></div></div>')
    VW=('<div class="lctl lgrid psvw"><i class="lt">View</i><div class="pseg psmw" role="group" aria-label="Schedule view">'
        '<label for="psmd-r">Roster</label><label for="psmd-o">Optimal</label></div></div>') if has_opt else ''
    def _opt_cell(q,w,sl,bye=False,chg=False):
        if q is None:return f'<span class="psot psot-emp{" psy" if bye else ""}"><span class="psb">Empty</span></span>'
        p=MB._xg(mp(q,w))
        nm=_surname(q['name'],p[1]);full=e(q['name'])
        ps_attr=f' data-ps="{e(p[0])}"' if MB._PS[0] and p[0] else ''
        mk=MB._badge(p[3]).replace('<em class="nfl','<em class="nfl tm',1) if p[3] else ''
        ik=MB.INJ.get(p[7]);ij=f'<i class="inj i-{ik}">{ik}</i>' if ik else ''
        r1=f'<span class="pson"><b><span title="{full}" aria-label="{full}"{ps_attr}>{e(nm)}</span>{mk}{ij}</b></span>'
        fp=f'<i class="pspos p-{p[1].lower()}">{e(p[1])}</i>' if sl in _FLX else ''
        if not p[6]:
            r2=f'<span class="psom"><span class="psb">Bye</span>{fp}</span>'
        else:
            d=DVP.get(p[1],{}).get(p[6])
            if d:
                v,r=d;nd=len(DVP[p[1]]);tn='g' if r<=10 else 'b' if r>nd-10 else ''
                dv=f'<span class="psv"><i class="ch psk2 {tn}" title="Points allowed to {p[1]}: rank {r} of {nd} (1 = most)"><span class="ct">{r}</span></i></span>'
            else:dv='<span class="psv"></span>'
            r2=f'<span class="psom"><span class="psol"><span class="psm"><small><span class="gp psl">{MB._gline(p[9],p[6])}</span></small></span>{dv}</span>{fp}</span>'
        pj=q['pj'];kk=f'<span class="pst">{_kick(p[10],p[3])}</span>' if p[6] else ''
        op_h=f'<b class="psop psop0" title="{pj:.2f} projected" aria-label="{pj:.2f} projected">–</b>' if pj<=0 else f'<b class="psop">{pj:.2f}</b>'
        r3=f'<span class="psof">{op_h}{kk}</span>'
        cl='psot cnm'+(' psy' if bye else '')+(' pschg' if chg and not bye else '')
        tt=f' title="{full} · Wk {w} bye"' if bye else (' title="New starter vs prior week"' if chg else '')
        return f'<span class="{cl}"{tt}>{r1}{r2}{r3}</span>'
    pan=[]
    for i,t in enumerate(H):
        by=t in bye_set   # bye teams: no Week 15 game
        def wkhd(w):
            if by and w==w0:return f'<span class="psy">Wk {w}<i class="psby-tag">Bye</i></span>'
            return f'<span>Wk {w}</span>'
        hd='<div class="cr lu psr psh"><span class="pshp"><i class="pshrk">Rk</i><b>Player</b></span>'+''.join(wkhd(w) for w in WEEKS)+'</div>'
        st=[q for q in setlineup(t,w0) if q]
        ids={q['pid'] for q in st}
        order=['QB','RB','WR','TE','K','DEF']
        sk=lambda q:(order.index(q['pos']) if q['pos'] in order else 9,-q['pj'],q['name'])
        bn=sorted([q for q in pool(t,w0) if q['pid'] not in ids],key=sk)
        OP={w:opt(t,w) for w in WEEKS}
        def row(q,src=pool,allow_opt=True,xg=False):
            ps=[]
            for w in WEEKS:
                p=mp(next((x for x in src(t,w) if x['pid']==q['pid']),q),w)
                p=MB._xg(p)
                ps.append(p)
            return f'<div class="cr lu psr">{_who(ps[0])}'+''.join(_game(p,by and p[10]==w0,allow_opt and (not (by and p[10]==w0)) and p[0] in OP[p[10]]) for p in ps)+'</div>'
        def card(lab,xs,src=pool,allow_opt=True,xg=False,held_cls=False):
            n_m=f'{len(xs)} player{"s" if len(xs)!=1 else ""}'
            m=f'{n_m} · Not eligible' if held_cls else (f'{n_m} · Wk {w0} bye' if by else n_m)
            cl=' psheld' if held_cls else ''
            return f'<div class="psblk{cl}"><div class="psst"><b>{lab}</b><small>{m}</small></div>{hd}'+''.join(row(q,src,allow_opt,xg) for q in xs)+'</div>'
        body=card('Starters',st)
        res=[]
        if bn:res.append(card('Bench',bn))
        for tag,lab in (('IR','Injured reserve'),('TX','Taxi squad')):
            xs=sorted(held(t,w0,tag),key=sk)
            if xs:res.append(card(lab,xs,src=lambda tt,ww,_tag=tag:held(tt,ww,_tag),allow_opt=False,xg=True,held_cls=True))
        if res:body+='<div class="pscol">'+''.join(res)+'</div>'
        if has_opt:
            bs_raw={w:best(t,w) for w in WEEKS}
            bs={w0:list(bs_raw[w0])}
            for wi in range(1,len(WEEKS)):
                bs[WEEKS[wi]]=_stabilize(bs[WEEKS[wi-1]],bs_raw[WEEKS[wi]],slots)
            prev_pids={w:({q['pid'] for q in bs[WEEKS[wi-1]] if q} if wi>0 else set()) for wi,w in enumerate(WEEKS)}
            tots={w:round(sum(q['pj'] for q in bs[w] if q),2) for w in WEEKS}
            ometa=f'{len(slots)} slots · Wk {w0} bye' if by else f'{len(slots)} slots · Best projected'
            ohd='<div class="psor psh"><span class="psohs">Slot</span>'+''.join(wkhd(w) for w in WEEKS)+'</div>'
            otot='<div class="psor pstot"><span class="pstotl">Proj</span>'+''.join(
                f'<span class="pstotv{" psy" if by and w==w0 else ""}" title="Optimal projected total, Week {w}{" (bye)" if by and w==w0 else ""}">{tots[w]:.2f}</span>' for w in WEEKS)+'</div>'
            orows=[]
            for si,sl in enumerate(slots):
                sl_d=_SLAB.get(sl,sl);flx=sl in _FLX
                sl_c='p-sflx' if sl in ('SUPER_FLEX','SFLX') else ('p-flx' if flx else f'p-{sl_d.lower()}')
                grp=' psgrp' if si>0 and slots[si]!=slots[si-1] else ''
                ze='odd' if si%2==0 else 'evn'
                cells=''.join(_opt_cell(bs[w][si] if si<len(bs[w]) else None,w,sl,by and w==w0,wi>0 and not(by and w==w0) and si<len(bs[w]) and bs[w][si] is not None and bs[w][si]['pid'] not in prev_pids[w]) for wi,w in enumerate(WEEKS))
                orows.append(f'<div class="psor psod {ze}{grp}"><span class="pssl {sl_c}"><span>{e(sl_d)}</span></span>{cells}</div>')
            obody=f'<div class="psblk psoptv"><div class="psst"><b>Optimal lineup</b><small>{ometa}</small></div>{ohd}{otot}'+''.join(orows)+'</div>'
            pan.append(f'<div class="psp psp-{i}"><div class="psvr">{body}</div><div class="psvo">{obody}</div></div>')
        else:
            pan.append(f'<div class="psp psp-{i}">{body}</div>')
    _ctl=f'<div class="psctl">{VW}{RK}</div>' if has_opt else RK
    _okc='<span class="pskc"><i class="pssw-c" aria-hidden="true"></i>New vs prior wk</span>' if has_opt else ''
    _okw=f'<span class="pskw-o"><b>DVP rank</b> pts allowed · Wks 1–{DVPG}</span>' if has_opt else ''
    pick=(f'<div class="cpk psk">{dd("s","")}{_ctl}</div>'+(
          f'<div class="pskey">'
          f'<span class="pskg">'
          f'<span class="pskr"><span class="pski"><i class="ch g"><span class="ct">1</span></i>Easiest</span>'
          f'<span class="pski"><i class="ch b"><span class="ct">32</span></i>Toughest</span></span>'
          f'<span class="psko"><i class="pssw" aria-hidden="true"></i>Optimal starter</span>'
          f'{_okc}'
          f'</span>'
          f'<span class="pskw"><b>±pts/gm</b> vs pos avg · Wks 1–{DVPG}</span>{_okw}</div>' if DVP else ''))
    _psgrid=('@media(min-width:1100px){.psvr{display:grid;grid-template-columns:repeat(2,minmax(0,511px));gap:18px;align-items:start}}'
             if has_opt else '@media(min-width:1100px){'+','.join(f'#ps-{i}:checked~.psx .psp-{i}' for i in range(n))+'{display:grid;grid-template-columns:repeat(2,minmax(0,511px));gap:18px;align-items:start}}')
    _mdcss=('#psmd-r:checked~.psk .psmw label[for="psmd-r"],#psmd-o:checked~.psk .psmw label[for="psmd-o"]{background:var(--chalk);color:var(--ink)}'
            '#psmd-r:checked~.psx .psvo{display:none!important}#psmd-o:checked~.psx .psvr{display:none!important}'
            '#psmd-o:checked~.psk .psrk{display:none!important}'
            '#psmd-r:checked~.pskey .pskc,#psmd-r:checked~.pskey .pskw-o{display:none}'
            '#psmd-o:checked~.pskey .psko,#psmd-o:checked~.pskey .pskw{display:none}'
            '.psctl{display:flex;align-items:center;justify-content:space-between;gap:8px;min-width:0}'
            '.psk .psvw{grid-template-columns:max-content max-content!important;margin:0!important;flex:none;column-gap:7px!important}'
            '.psk .lctl .lt{font-size:11px!important}'
            '.psmw{display:grid;grid-template-columns:1fr 1fr}'
            '.psk .psrk{flex:none}') if has_opt else ''
    _psk_base='.psk{grid-template-columns:minmax(0,1fr)!important;row-gap:8px;align-items:center}' if has_opt else '.psk{grid-template-columns:minmax(0,1fr) max-content!important;align-items:center;column-gap:12px}'
    _opt_css=(
        '.psor{display:grid;grid-template-columns:minmax(38px,1fr) repeat(3,minmax(0,1fr));column-gap:0;row-gap:0;align-items:stretch;margin:0;padding:0 2px 0 0;position:relative}'
        '@supports (width:round(1.5px,1px)){.psor{grid-template-columns:minmax(0,1fr) repeat(3,round(down,calc((100% - 40px)/3),1px))}}'
        '.psor>*{grid-row:1;min-width:0}'
        '.psor>:nth-child(2){grid-column:2}.psor>:nth-child(3){grid-column:3}.psor>:nth-child(4){grid-column:4}'
        '.psor.psh{min-height:26px;height:26px;box-sizing:border-box;background:var(--row-divider);box-shadow:inset 0 -1px 0 0 var(--deck);font-family:var(--display);font-weight:700;font-size:11px;line-height:1;letter-spacing:.06em;text-transform:uppercase;color:var(--label)}'
        '.psor.psh>span{display:flex;align-items:center;gap:4px;white-space:nowrap;padding:0 3px 0 9px;height:100%;box-sizing:border-box}'
        '.psor.psh>span.psohs{justify-content:center;padding:0!important;box-shadow:inset -1px 0 0 0 var(--frame)}'
        '.psor.psh>span:nth-child(3),.psor.psh>span:nth-child(4){box-shadow:inset 1px 0 0 0 var(--deck)}'
        '.psor.pstot{min-height:32px;height:32px;box-sizing:border-box;background:var(--row-divider);box-shadow:inset 0 -2px 0 0 var(--frame);position:relative;z-index:2}'
        '.psor.pstot>span{display:flex;align-items:center;height:100%;box-sizing:border-box;white-space:nowrap}'
        '.pstotl{justify-content:center;font-family:var(--display);font-weight:700;font-size:11px;line-height:1;letter-spacing:.06em;text-transform:uppercase;color:var(--label);box-shadow:inset -1px 0 0 0 var(--frame),inset 0 -2px 0 0 var(--frame)}'
        '.pstotv{padding:0 3px 0 9px;font-family:var(--display);font-weight:700;font-size:15px;line-height:1;font-variant-numeric:tabular-nums;color:var(--chalk)}'
        '.pstotv.psy{color:var(--text-dim)}'
        '.psor.psod{min-height:70px;background:transparent}'
        '.pssl{position:relative;display:flex;align-items:center;justify-content:center;box-sizing:border-box;background:var(--pc);color:#0f1218;font:700 12px/1 var(--display);letter-spacing:0;text-shadow:none;box-shadow:inset -1px 0 0 0 var(--frame)}'
        '.pssl>span{display:block;line-height:1;text-box:trim-both cap alphabetic}'
        '.pssl.p-flx{background:var(--steel);color:var(--ink);font-size:11px}'
        '.pssl.p-sflx{background:var(--line-strong);color:var(--chalk);font-size:11px}'
        '.psod+.psod>.pssl::before{content:"";position:absolute;left:0;right:1px;top:0;height:1px;background:rgba(0,0,0,.35);pointer-events:none}'
        '.psod.psgrp>.pssl::before{background:var(--frame)}'
        '.psot{align-self:stretch;margin:2px;padding:6px;display:flex;flex-direction:column;justify-content:center;gap:4px;min-width:0;line-height:1;box-sizing:border-box;border-radius:4px;background:var(--deck);border:1px solid var(--frame);box-shadow:1px 1px 0 0 var(--frame)}'
        '.psod.odd>.psot:not(.psy){background:var(--row-lt)}'
        '.psot.pschg:not(.psy){box-shadow:inset 0 0 0 1px var(--steel),1px 1px 0 0 var(--frame)}'
        '.psor.pstot+.psor.psod>.psot{margin-top:3px}.psor.psod.psgrp>.psot{margin-top:4px}.psor.psod:last-child>.psot{margin-bottom:4px}'
        '.psot-emp{align-items:center}'
        '.psot.cnm .pson{display:flex;align-items:center;min-width:0;width:100%}'
        '.psot.cnm .pson>b{display:flex;align-items:center;gap:3px;min-width:0;max-width:100%;font-size:12.5px!important;font-weight:600;line-height:1;color:var(--chalk);position:static;top:0}'
        '.psot.cnm .pson>b>span{min-width:0;overflow:hidden;text-overflow:clip!important;white-space:nowrap}'
        '.psot.cnm .pson>b .nfl.tm{width:18px!important;height:15px!important;margin:0!important;top:0!important;transform:none!important;flex:none}'
        '.psot.cnm .pson>b .inj{display:inline-block;text-align:center;font:700 11px/1 var(--display)!important;letter-spacing:0!important;padding:2px 3px 0!important;height:15.5px;min-width:16px;margin:0!important;top:0!important;transform:none!important;border-radius:4px!important;box-sizing:border-box;text-box:trim-both cap alphabetic;flex:none;text-shadow:none!important}'
        '.psot.cnm .psom{display:flex;align-items:center;justify-content:space-between;gap:4px;width:100%;min-width:0}'
        '.psot.cnm .psol{display:inline-flex;align-items:center;gap:4px;min-width:0}'
        '.psot.cnm .psm{display:flex;align-items:center;gap:4px;min-width:0}'
        '.psot.cnm .psm>small{display:flex;align-items:center;margin:0!important;padding:0!important;height:auto;line-height:1;font-size:12px!important;min-width:0}'
        '.psot.cnm .gp.psl{display:inline-flex;align-items:center;gap:4px;white-space:nowrap;margin:0;padding:0;overflow:visible!important;text-overflow:clip!important}'
        '.psot.cnm .gp .gha.ht{margin:0!important;top:0!important;flex:none}'
        '.psot.cnm .gp .nfl.opp{width:23px!important;height:18px!important;margin:0!important;top:0!important;transform:none!important;flex:none}'
        '.pspos{display:inline-flex;align-items:center;justify-content:center;height:17px;min-width:22px;padding:0 3px;box-sizing:border-box;border-radius:4px;background:var(--frame);color:var(--pc,var(--chalk));box-shadow:inset 0 0 0 1px var(--pc,var(--line-strong));font:700 11px/1 var(--display);letter-spacing:0;text-shadow:none;flex:none}'
        '.pspos>span,.pspos{line-height:1}'
        '.psot.cnm .psof{display:flex;align-items:baseline;justify-content:space-between;gap:4px;width:100%;min-width:0}'
        '.psop{font-family:var(--display);font-weight:700;font-size:13px;line-height:1;font-variant-numeric:tabular-nums;color:var(--chalk);white-space:nowrap}'
        '.psop.psop0{color:var(--text-dim)}'
        '.psot.cnm .pst{font-size:11px!important;font-weight:500;line-height:1;color:var(--text-dim);white-space:nowrap;font-variant-numeric:tabular-nums;margin:0}'
        '.psot.psy{background:transparent!important;border:0!important;box-shadow:none!important;padding:7px!important}'
        '.psot.psy .pson>b>span,.psot.psy .pst,.psot.psy .psop,.psot.psy .psk2{color:var(--text-dim)!important}'
        '.psot.psy .nfl.opp,.psot.psy .nfl.tm{opacity:.55}'
        '.psot.psy .inj,.psot.psy .pspos{background:var(--frame)!important;color:var(--text-dim)!important;box-shadow:none!important}'
        'html:not(.retro) .pane-po .psot.cnm .psv .psk2{background:var(--frame)!important;box-shadow:none!important;border-radius:4px}'
        'html:not(.retro) .pane-po .psot.cnm:not(.psy) .psv .psk2.g{color:var(--win)!important}'
        'html:not(.retro) .pane-po .psot.cnm:not(.psy) .psv .psk2.b{color:var(--loss-txt,var(--loss))!important}'
        'html:not(.retro) .pane-po .psot.cnm:not(.psy) .psv .psk2:not(.g):not(.b){color:var(--label)!important}'
        'html:not(.retro) .pane-po .psot.cnm .gp .gha.ht{width:13px;height:auto;border:0;border-radius:0;background:none!important;box-shadow:none!important;padding:0;font:600 12px/1 var(--body);letter-spacing:0;display:block;text-align:left;translate:0 -.9px}'
        'html:not(.retro) .pane-po .psot.cnm .gp .gha.ht.h{color:#7fdcb6}'
        'html:not(.retro) .pane-po .psot.cnm .gp .gha.ht.r{color:#b9c1ff;font-size:0!important}'
        'html:not(.retro) .pane-po .psot.cnm .gp .gha.ht.r::after{content:"at";display:block;font:600 12px/1 var(--body);letter-spacing:0;white-space:nowrap}'
        '@supports (text-box:trim-both ex alphabetic){html:not(.retro) .pane-po .psot.cnm .gp .gha.ht,html:not(.retro) .pane-po .psot.cnm .gp .gha.ht.r::after{text-box:trim-both ex alphabetic;translate:none}}'
        'html:not(.retro) .pane-po .psot.cnm.psy .gp .gha.ht{background:none!important;color:var(--text-dim)!important;box-shadow:none!important}'
        'html:not(.retro) .pane-po .psot .psop{font-size:14px}'
    ) if has_opt else ''
    _opt_440=(
        '.psor{grid-template-columns:minmax(36px,1fr) repeat(3,minmax(0,1fr))}'
        '@supports (width:round(1.5px,1px)){.psor{grid-template-columns:minmax(0,1fr) repeat(3,round(down,calc((100% - 38px)/3),1px))}}'
        '.psor.psh>span:not(:first-child),.pstotv{padding:0 2px 0 7px}'
        '.pssl{font-size:11px}'
        '.psot:not(.psy){padding:5px 4px}.psot.psy{padding:6px 5px!important}'
        '.psot.cnm .pson>b{font-size:11.5px!important}'
        '.psot.cnm .pson>b .nfl.tm{width:16px!important;height:14px!important}'
        '.psot.cnm .gp .nfl.opp{width:21px!important;height:17px!important}'
        '.psop{font-size:12px}'
        'html:not(.retro) .pane-po .psot .psop{font-size:13px}'
        'html:not(.retro) .pane-po .psot.cnm .gp .gha.ht{width:12.5px;font-size:11.5px}'
        'html:not(.retro) .pane-po .psot.cnm .gp .gha.ht.r::after{font-size:11.5px}'
    ) if has_opt else ''
    _opt_mid=(
        '.psor{grid-template-columns:minmax(42px,1fr) repeat(3,minmax(0,1fr))}'
        '@supports (width:round(1.5px,1px)){.psor{grid-template-columns:minmax(0,1fr) repeat(3,round(down,calc((100% - 44px)/3),1px))}}'
    ) if has_opt else ''
    _opt_desk=(
        '#psmd-o:checked~.psk,#psmd-o:checked~.pskey,#psmd-o:checked~.psx{max-width:560px;margin-left:auto!important;margin-right:auto!important}'
        '#psmd-o:checked~.psk{grid-template-columns:minmax(0,1fr) max-content!important;column-gap:12px!important;width:100%!important;box-sizing:border-box}'
        '#psmd-o:checked~.pskey{flex-direction:column!important;align-items:stretch!important;gap:5px!important;width:100%!important;box-sizing:border-box}'
        '#psmd-o:checked~.pskey .pskg{width:100%!important;justify-content:space-between!important}'
        '.psctl{gap:20px}'
        '.psor{grid-template-columns:minmax(42px,1fr) repeat(3,minmax(0,1fr))}'
        '@supports (width:round(1.5px,1px)){.psor{grid-template-columns:minmax(0,1fr) repeat(3,round(down,calc((100% - 44px)/3),1px))}}'
        '.psor.psod{min-height:72px}'
        '.psor.psh>span:not(:first-child),.pstotv{padding:0 4px 0 10px}'
        '.psot:not(.psy){padding:6px 7px}.psot.psy{padding:7px 8px!important}'
        '.psot.cnm .pson>b{font-size:13px!important}'
        '.psot.cnm .pson>b .nfl.tm{width:19px!important;height:16px!important}'
        '.psot.cnm .gp .nfl.opp{width:24px!important;height:19px!important}'
        '.psop{font-size:13.5px}'
        'html:not(.retro) .pane-po .psot .psop{font-size:14.5px}'
        '.psot.cnm .pst{font-size:11.5px!important}'
    ) if has_opt else ''
    css=('#srk-t:checked~.psk .lrw label[for="srk-t"],#srk-g:checked~.psk .lrw label[for="srk-g"]{background:var(--chalk);color:var(--ink)}'
         '#srk-g:checked~.psx .pq .pqi>b.rkt{display:none}#srk-g:checked~.psx .pq .pqi>b.rkg{display:block}'+_mdcss+''.join(f'#ps-{i}:checked~.psk .dd-s .sv-{i}{{display:inline}}#ps-{i}:checked~.psk .dd-s label[for="ps-{i}"]{{background:var(--chalk);color:var(--ink)}}#ps-{i}:checked~.psk .dd-s label[for="ps-{i}"] i{{color:inherit}}#ps-{i}:checked~.psx .psp-{i}{{display:block}}' for i in range(n))+_psgrid+
         _psk_base+'.psp{display:none}'
         '.psk .dd-s summary .ddk:empty{display:none}.psk .dd-s summary{padding-left:12px}'
         '.psk .psrk{grid-template-columns:max-content max-content!important;margin:0!important}.psrw{display:grid}.psrw>*{grid-area:1/1}.psrz{visibility:hidden;height:0;overflow:hidden}'
         '.pskey{display:flex;flex-direction:column;gap:5px;margin:8px 0 10px;padding:2px;font-size:11px;line-height:1.25;color:var(--text-dim)}'
         '.pskey .pskg{width:100%;display:flex;align-items:center;justify-content:space-between;gap:8px}'
         '.pskey .pskr{display:inline-flex;align-items:center;gap:10px}'
         '.pskey .pski,.pskey .psko,.pskey .pskc{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}'
         '.pskey .ch{margin:0;width:20px;min-width:0;height:17px;padding:0;display:inline-flex;align-items:center;justify-content:center;font-size:11px;font-style:normal;font-weight:700}'
         '.pskey .ch .ct,.psv .psk2 .ct{display:block;font:inherit;color:inherit;line-height:1;text-box:trim-both cap alphabetic}'
         '.pskey,.psblk{--opt-bg:#0e4d4f;--opt-bd:#62dedc}.pskey .pssw{display:inline-block;width:18px;height:13px;box-sizing:border-box;background:var(--opt-bg);border:1px solid var(--frame);border-radius:3px;box-shadow:inset 0 0 0 1px var(--opt-bd),1px 1px 0 0 var(--frame);flex:none}'
         '.pskey .pssw-c{display:inline-block;width:18px;height:13px;box-sizing:border-box;background:var(--deck);border:1px solid var(--frame);border-radius:3px;box-shadow:inset 0 0 0 1px var(--steel),1px 1px 0 0 var(--frame);flex:none}'
         '.pskey .pskw,.pskey .pskw-o{white-space:nowrap}.pskey .pskw b,.pskey .pskw-o b{font-family:var(--display);font-weight:700;color:var(--chalk);margin-right:4px}'
         '.psblk{border:2px solid var(--frame);border-radius:var(--r-panel);box-shadow:var(--sh-hard);overflow:clip;background:var(--row-divider);position:relative}'
         '.psblk+.psblk,.psblk+.pscol{margin-top:16px}.pscol{display:flex;flex-direction:column;gap:16px;min-width:0}.pscol>.psblk+.psblk{margin-top:0!important}.pscol>.psblk:not(.psheld)+.psblk.psheld{margin-top:8px!important}'
         '.psst{display:flex;align-items:center;justify-content:space-between;gap:8px;height:34px;box-sizing:border-box;padding:0 12px 2px;background:var(--row-divider);box-shadow:inset 0 -2px 0 0 var(--frame)}'
         '.psst b{font-family:var(--display);font-weight:700;font-size:15px;line-height:1;letter-spacing:.04em;text-transform:uppercase;color:var(--chalk)}.psblk.psheld .psst b{color:var(--text-dim)}'
         '.psst small{font-family:var(--display);font-weight:600;font-size:11px;line-height:1;letter-spacing:.06em;text-transform:uppercase;color:var(--steel);white-space:nowrap}'
         '.psblk .cr.lu.psr{display:grid;grid-template-columns:minmax(98px,1.08fr) repeat(3,minmax(0,1fr))!important;grid-template-areas:none!important;column-gap:0!important;row-gap:0!important;align-items:stretch;'
         'margin:0!important;padding:0 2px 0 0!important;border:0!important;border-radius:0!important;box-shadow:none!important;background:transparent;min-height:70px;position:relative}'
         '@supports (width:round(1.5px,1px)){.psblk .cr.lu.psr{grid-template-columns:minmax(0,1fr) repeat(3,round(down,calc((100% - 34px)/4.05),1px))!important}}'
         '.psblk .cr.lu.psr::after{display:none!important}'
         '.psblk .cr.lu.psr>*{grid-row:1;min-width:0}'
         '.psblk .cr.lu.psr:not(.psh)>.cn{--lnf:14px;grid-column:1;grid-area:auto;position:relative;padding:8px 6px 8px 41px!important;align-items:center;box-sizing:border-box;background:var(--deck);box-shadow:inset -1px 0 0 0 var(--frame)}'
         '.psblk .cr.lu.psr:not(.psh):nth-child(odd)>.cn{background:var(--row-lt)}'
         '.psblk .cr.lu.psr:not(.psh)+.cr.lu.psr:not(.psh)>.cn::before{content:"";position:absolute;left:0;right:1px;top:0;height:1px;background:var(--row-divider);z-index:3;pointer-events:none}'
         '.psblk .cr.lu.psr>.cn.a>.pq{left:0!important;top:0!important;bottom:0!important}'
         '.psblk .cr.lu.psr>.cn>.pq .pqi{gap:4px}'
         '.psblk .cr.lu.psr>:nth-child(2){grid-column:2}.psblk .cr.lu.psr>:nth-child(3){grid-column:3}.psblk .cr.lu.psr>:nth-child(4){grid-column:4}'
         '.psblk .cr.lu.psr.psh{min-height:26px!important;height:26px;background:var(--row-divider)!important;box-shadow:inset 0 -1px 0 0 var(--frame)!important;'
         'font-family:var(--display);font-weight:700;font-size:11px;line-height:1;letter-spacing:.06em;text-transform:uppercase;color:var(--label)}'
         '.psblk .cr.lu.psr.psh>span{display:flex;align-items:center;gap:4px;white-space:nowrap;padding:0 3px 0 9px;height:100%;box-sizing:border-box}'
         '.psblk .cr.lu.psr.psh>span.pshp{padding:0!important;gap:0}.pshrk{width:34px;flex:none;height:100%;display:inline-flex;align-items:center;justify-content:center;font-style:normal;box-sizing:border-box;box-shadow:inset -1px 0 0 0 rgba(0,0,0,.25)}'
         '.pshp b{font-weight:700;padding-left:7px}.psblk .cr.lu.psr.psh>span:nth-child(2){box-shadow:inset 1px 0 0 0 var(--frame)}'
         '.psblk .cr.lu.psr.psh>span:nth-child(3),.psblk .cr.lu.psr.psh>span:nth-child(4){box-shadow:inset 1px 0 0 0 var(--deck)}'
         '.psby-tag{font-style:normal;font-size:11px;font-weight:700;line-height:1;letter-spacing:.04em;text-transform:uppercase;color:var(--ink);background:var(--label);border-radius:2px;padding:1px 4px;display:inline-flex;align-items:center}'
         '.psblk .cr.lu.psr>.cn .cnm{gap:4px;justify-content:center;min-width:0}.psblk .cr.lu.psr>.cn .cnm>b{top:0;gap:4px;max-width:100%;min-width:0}'
         '.psblk .cr.lu.psr>.cn .cnm>b>span{overflow:hidden;text-overflow:clip!important;white-space:nowrap;padding-right:1px}'
         '.psblk .cr.lu.psr>.cn .cnm small.psag{margin:0!important;height:18px;display:flex;align-items:center;gap:0!important}'
         '.psblk .cr.lu.psr>.cn .cnm small.psag:empty{display:none}'
         '.psblk .cr.lu.psr>.cn .cnm small.psag .nfl.opp{width:22px!important;height:18px!important;margin:0!important;top:0!important;transform:none!important}'
         '.psblk .cr.lu.psr:not(.psh)>.psg{align-self:stretch;margin:2px;padding:6px;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:3.5px;min-width:0;line-height:1;box-sizing:border-box;border-radius:4px;background:var(--deck);border:1px solid var(--frame);box-shadow:1px 1px 0 0 var(--frame)}'
         '.psblk .cr.lu.psr:nth-child(3)>.psg{margin-top:3px}.psblk .cr.lu.psr:last-child>.psg{margin-bottom:4px}'
         '.psblk .cr.lu.psr:not(.psh):nth-child(odd)>.psg:not(.psy){background:var(--row-lt)}'
         '.psblk .cr.lu.psr:not(.psh)>.psg.psopt:not(.psy){background:var(--opt-bg);box-shadow:inset 0 0 0 1px var(--opt-bd),1px 1px 0 0 var(--frame)}'
         '.psg.psg-bye{align-items:center}'
         '.psg .psm{display:flex;align-items:center;justify-content:flex-start;gap:4px;width:100%;min-width:0}'
         '.psg .psm>small{display:flex;align-items:center;margin:0!important;height:auto;line-height:1;min-width:0}'
         '.psg .gp.psl{display:inline-flex;align-items:center;gap:4px;white-space:nowrap;margin:0;padding:0}'
         '.psg .gp .gsep,.psg .gp .gwhen{display:none}'
         '.psg .gp .gha.ht{margin:0!important;top:0!important;flex:none}'
         '.psg .gp .nfl.opp{width:23px!important;height:18px!important;margin:0!important;top:0!important;transform:none!important;flex:none}'
         '.psv{display:flex;align-items:center;gap:4px;line-height:1;min-width:0}'
         '.psv .psk2{margin:0;width:22px;min-width:0;height:17px;padding:0;font-family:var(--display);font-size:11px;font-weight:700;font-style:normal;display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;flex:none;border-radius:4px}'
         '.psa{font-family:var(--display);font-weight:700;font-size:12.5px;line-height:1;font-variant-numeric:tabular-nums;white-space:nowrap;color:var(--chalk)}'
         '.psa.pos{color:var(--win)}.psa.neg{color:var(--loss-txt,var(--loss))}.psa.neu{color:var(--label)}'
         '.psblk .cr.lu.psr>.psg.cnm .pst{font-size:11px!important;font-weight:500;line-height:1;color:var(--text-dim);white-space:nowrap;font-variant-numeric:tabular-nums;margin:0}'
         '.psb{font-family:var(--display);font-weight:700;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--label)}'
         '.psblk .cr.lu.psr:not(.psh)>.psg.psy{background:transparent;border:0!important;box-shadow:none;padding:7px}'
         '.psblk .cr.lu.psr>.psg.psy .psa,.psblk .cr.lu.psr>.psg.psy .pst,.psblk .cr.lu.psr>.psg.psy .psk2{color:var(--label)!important}'
         '.psblk .cr.lu.psr>.psg.psy .nfl.opp{opacity:.42}'+_opt_css+
         'html:not(.retro) .pane-po .psblk{background:var(--pg)}'
         'html:not(.retro) .pane-po .psby-tag{background:var(--pg)!important;color:var(--text-dim)!important;box-shadow:inset 0 0 0 1px var(--line-strong)}'
         'html:not(.retro) .pane-po .pskey .pskw b,html:not(.retro) .pane-po .pskey .pskw-o b{font-family:var(--body)}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr .psg b.psa{font-size:14px!important}'
         'html:not(.retro) .pane-po .pskey .ch,html:not(.retro) .pane-po .psblk .cr.lu.psr .psg .psv .psk2{background:var(--frame)!important;box-shadow:none!important;border-radius:4px}'
         'html:not(.retro) .pane-po .pskey .ch.g,html:not(.retro) .pane-po .psblk .cr.lu.psr .psg:not(.psy) .psv .psk2.g{color:var(--win)!important}'
         'html:not(.retro) .pane-po .pskey .ch.b,html:not(.retro) .pane-po .psblk .cr.lu.psr .psg:not(.psy) .psv .psk2.b{color:var(--loss-txt,var(--loss))!important}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr .psg:not(.psy) .psv .psk2:not(.g):not(.b){color:var(--label)!important}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr .psg.cnm .gp .gha.ht{width:13px;height:auto;border:0;border-radius:0;background:none!important;box-shadow:none!important;padding:0;font:600 12px/1 var(--body);letter-spacing:0;display:block;text-align:left;translate:0 -.9px}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr .psg.cnm .gp .gha.ht.h{color:#7fdcb6}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr .psg.cnm .gp .gha.ht.r{color:#b9c1ff;font-size:0!important}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr .psg.cnm .gp .gha.ht.r::after{content:"at";display:block;font:600 12px/1 var(--body);letter-spacing:0;white-space:nowrap}'
         '@supports (text-box:trim-both ex alphabetic){html:not(.retro) .pane-po .psblk .cr.lu.psr .psg.cnm .gp .gha.ht,html:not(.retro) .pane-po .psblk .cr.lu.psr .psg.cnm .gp .gha.ht.r::after{text-box:trim-both ex alphabetic;translate:none}}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr>.psg.cnm.psy .gp .gha.ht,html:not(.retro) .pane-po .psblk .cr.lu.psr>.psg.psy .psa,html:not(.retro) .pane-po .psblk .cr.lu.psr>.psg.psy .pst,html:not(.retro) .pane-po .psblk .cr.lu.psr>.psg.psy .psv .psk2{color:var(--text-dim)!important}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr>.psg.cnm.psy .gp .gha.ht{background:none!important;box-shadow:none!important}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr>.psg.psy .nfl.opp{opacity:.55}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr:not(.psh)>.psg.psopt:not(.psy) .pst{color:var(--label)}'
         '@media(max-width:440px){'
         '.psblk .cr.lu.psr:not(.psh)>.cn{--lnf:13.5px;padding:8px 4px 8px 39px!important}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr:not(.psh)>.cn{padding-right:6px!important}'
         '.psblk .cr.lu.psr.psh .pshp b{padding-left:5px}'
         '.psblk .cr.lu.psr>.cn .cnm>b{gap:3px}'
         '.psblk .cr.lu.psr>.cn .cnm small.psag .nfl.opp{width:20px!important;height:17px!important}'
         '.psblk .cr.lu.psr.psh>span:not(:first-child){padding:0 2px 0 7px}'
         '.psblk .cr.lu.psr:not(.psh)>.psg:not(.psy){padding:5px 4px}'
         '.psblk .cr.lu.psr:not(.psh)>.psg.psy{padding:6px 5px}'
         '.psg .gp .nfl.opp{width:21px!important;height:17px!important}.psv .psk2{width:20px;height:17px}.psa{font-size:11.5px}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr .psg.cnm .gp .gha.ht{width:12.5px;font-size:11.5px}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr .psg.cnm .gp .gha.ht.r::after{font-size:11.5px}'
         'html:not(.retro) .pane-po .psblk .cr.lu.psr .psg b.psa{font-size:13px!important}'+_opt_440+'}'
         '@media(min-width:700px) and (max-width:1099.98px){'
         '.psk,.pskey,.psx{max-width:560px;margin-left:auto;margin-right:auto}'
         '.psblk .cr.lu.psr{grid-template-columns:150px repeat(3,minmax(0,1fr))!important}'
         '@supports (width:round(1.5px,1px)){.psblk .cr.lu.psr{grid-template-columns:minmax(0,1fr) repeat(3,round(down,calc((100% - 150px)/3),1px))!important}}'+_opt_mid+'}'
         '@media(min-width:1100px){'
         '.psk,.pskey,.psx{max-width:1040px;margin-left:auto;margin-right:auto}'
         '.psk{grid-template-columns:minmax(260px,320px) max-content!important;justify-content:flex-start;column-gap:20px}'
         '.pskey{flex-direction:row;flex-wrap:nowrap;align-items:center;justify-content:flex-start;gap:18px}.pskey .pskg{width:auto;flex:none;justify-content:flex-start;gap:18px}.pskey .pskr{gap:14px}'
         '.psblk+.psblk,.psblk+.pscol{margin-top:0!important}.pscol{gap:18px}'
         '.psblk .cr.lu.psr{grid-template-columns:152px repeat(3,minmax(0,1fr))!important;min-height:72px}'
         '@supports (width:round(1.5px,1px)){.psblk .cr.lu.psr{grid-template-columns:minmax(0,1fr) repeat(3,round(down,calc((100% - 152px)/3),1px))!important}}'
         '.psblk .cr.lu.psr.psh>span:not(:first-child){padding:0 4px 0 10px}'
         '.psblk .cr.lu.psr:not(.psh)>.psg:not(.psy){padding:6px 7px}.psblk .cr.lu.psr:not(.psh)>.psg.psy{padding:7px 8px}'
         '.psblk .cr.lu.psr>.cn .cnm small.psag .nfl.opp{width:23px!important;height:19px!important}'
         '.psg .gp .nfl.opp{width:24px!important;height:19px!important}.psblk .cr.lu.psr>.psg.cnm .pst{font-size:11.5px!important}'+_opt_desk+'}'
         '')
    # player names: largest size down to 11px floor that fits the player column, with LUA approved short-form fallback; refit on team switch / font load / resize
    fit=('<script>(function(){var R=document.createRange();'
         'function ov(el){if(el.scrollWidth>el.clientWidth+0.5)return true;R.selectNodeContents(el);return R.getBoundingClientRect().right>el.getBoundingClientRect().right+0.5}'
         'function shrink(el){el.style.fontSize="";var f=parseFloat(getComputedStyle(el).fontSize);while(ov(el)&&f>11){f-=0.5;el.style.fontSize=f+"px"}}'
         'function pass(els){els.forEach(function(el){if(!el.dataset.full)el.dataset.full=el.textContent.trim();if(el.textContent!==el.dataset.full)el.textContent=el.dataset.full;shrink(el);'
         'if(ov(el)&&typeof LUA!=="undefined"&&LUA[el.dataset.full]){el.textContent=LUA[el.dataset.full];shrink(el)}})}'
         'function fit(){var els=[].slice.call(document.querySelectorAll(".psr>.cn .cnm>b>span,.psot .pson>b>span")).filter(function(el){return el.offsetParent&&el.clientWidth});if(!els.length)return;'
         'var hasInj=!![].slice.call(document.querySelectorAll(".psr .cnm .inj")).filter(function(i){return i.offsetParent}).length;'
         'if(hasInj&&window.injFit)window.injFit();'
         'pass(els);'
         'if(hasInj&&window.injFit){window.injFit();els.forEach(function(el){if(el.parentElement.querySelector(".inj")&&ov(el)){var f=parseFloat(getComputedStyle(el).fontSize);while(ov(el)&&f>11){f-=0.5;el.style.fontSize=f+"px"}if(ov(el)&&typeof LUA!=="undefined"&&LUA[el.dataset.full]){el.textContent=LUA[el.dataset.full];shrink(el)}}})}}'
         'function go(){requestAnimationFrame(fit)}'
         'document.addEventListener("change",go);document.addEventListener("panebuilt",fit);window.addEventListener("resize",fit);'
         'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();'
         'if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit)})()</script>')
    return radios,pick,'<div class="psx">'+''.join(pan)+'</div>'+fit,css
