import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
# Renders the Stats tab: sub-tab nav + Positions (existing POS_SECTION placeholder) + 10 modules.
import html,sys
P=__DTP__+''
import sys as _s0;_s0.path.insert(0,P);import lg
sys.path.insert(0,P)
import sx_data as D
from nfl_colors import badge_c as badge
e=html.escape
def _psa(pid,name):return f' data-ps="{e(pid)}" role="button" tabindex="0" aria-label="Open {e(name)}"' if pid and pid not in('0','') else ''   # PS-4: the name opens the player sheet
def _gla(y,w,a,b,focus=None):   # RC-1: clickable game row / KPI tile -> opens Game Box-Score Sheet
    if not y or not w or not a or not b:return ''
    t1,t2=(a,b) if a<=b else (b,a)
    f=f' data-glf="{e(focus)}"' if focus else ''
    return f' data-gl="{e(f"{y}|{w}|{t1}|{t2}")}"{f} role="button" tabindex="0" aria-label="View lineups: {e(a)} vs {e(b)}, {y} Week {w}"'
T,TEAMS,G,NOW,SHORT,CODE=D.T,D.TEAMS,D.G,D.NOW,D.SHORT,D.CODE
def rec(t):return f'{T[t][0]}-{T[t][1]}'
import json as _js
try:_OWN=_js.load(open(P+'owners.json',encoding='utf-8'))
except Exception:_OWN={}
try:
    import lg as _lgc;_NK=dict(getattr(_lgc,'NICK',{}) or {})
except Exception:_NK={}
def coach(t):return _OWN.get(t) or _NK.get(t) or SHORT[t]  # the manager's name (BBP owners.json, YILM league nicknames)
# matrix row label: face/logo + team name (desktop) or + manager name (phones, where team names would be cut)
def mxn(t):return f'<span class="mxn"><i class="pav" data-avt="{e(t)}" aria-hidden="true"></i><span class="psn">{e(SHORT[t])}</span><span class="pfn">{e(t)}</span><span class="pcn{" l" if len(coach(t))>=7 else ""}">{e(coach(t))}</span></span>'
# matrix column head: face/logo + manager name (name hidden on phones, where columns are ~20px)
def mxh(t):return f'<span class="mxh" title="{e(t)}"><i class="pav" data-avt="{e(t)}" aria-hidden="true"></i><b>{e(coach(t))}</b></span>'
def nm(t):return f'<span class="sxn">{e(t)}</span>'
def sgn(x,d=1):t=0.5*10**-d;return ('+' if x>=t else '−' if x<=-t else '')+f'{abs(x):.{d}f}'
def pct(x):
    v='0' if x==0 else '<0.1' if x<0.05 else '>99.9' if 99.95<=x<100 else f'{x:.1f}' if (x<10 or x>=99.5) and x<100 else f'{x:.0f}'
    return v+'<small>%</small>'
def pz(pos):return f'<i class="pz p-{pos.lower()}">{pos}</i>'
def dvb(v,mx):
    w=min(abs(v)/mx,1)*50 if mx else 0
    return f'<span class="dvb"><i class="{"up" if v>=0 else "dn"}" style="width:{w:.2f}%"></i></span>'
def hbar(v,mx,cls=''):return f'<span class="hbr"><i class="{cls}" style="width:{(min(v/mx,1)*100 if mx else 0):.2f}%"></i></span>'
def nmb(t,bar):return f'<span class="sxnb"><span class="sxnl"><i class="pav" data-avt="{e(t)}" aria-hidden="true"></i>{nm(t)}</span>{bar}</span>'  # logo/face + name, bar under
# a week range in a subtitle never breaks (2026-11-17, subtitle wrap): 'Weeks 1–10' / 'Wk 1–10' kept on one line
# (no-break space after the word, word joiner after the dash), so text-wrap:pretty cannot leave '1–10' or '10' alone
import re as _gre
_glue=lambda s:_gre.sub(r'\b(Weeks?|Wk) (\d+)–(\d+)',lambda m:f'{m[1]}\u00a0{m[2]}–\u2060{m[3]}',s)
def head(title,sub):return f'<div class="sxh"><b>{title}</b><span>{_glue(sub)}</span></div>'
def table(cols,rows,cls='',rattrs=None):
    # cols: list of (label, width) ; first col is the team name (flex)
    tpl=' '.join(['minmax(0,1fr)']+[w for _,w in cols[1:]])
    hd=''.join(f'<span>{c}</span>' for c,_ in cols)
    ra=rattrs if rattrs is not None else ['']*len(rows)
    return f'<div class="sxt {cls}" style="--cols:{tpl}"><div class="sxr sxhd">{hd}</div>'+''.join(f'<div class="sxr"{a}>{"".join(r)}</div>' for r,a in zip(rows,ra))+'</div>'
# ---------- 1 Odds
O,meta=D.odds()
import psim as _PS
PS=_PS.run()
def _otab(rows_src,title_col,old=False):
    rows=[];nc=5 if title_col else 4
    for t in sorted(TEAMS,key=lambda t:(-rows_src[t]['po'],-rows_src[t]['w'])):
        o=rows_src[t];a,b,c=o['top'],o['bye']-o['top'],o['po']-o['bye']
        bar='<span class="obar">'+''.join(f'<i class="{k}" style="width:{v:.2f}%"></i>' for k,v in (('o1',a),('o2',b),('o3',c)) if v>=1)+'</span>'
        tc=f'<span class="sxv c4">{pct(o["title"])}</span>' if title_col else ''
        rows.append(f'<div class="odr"><div class="odt">{nm(t)}<span class="sxv odn">{rec(t)}</span></div>{bar}'
                    f'<div class="odv" style="grid-template-columns:repeat({nc},minmax(0,1fr))"><span class="sxv">{o["w"]:.1f}</span><span class="sxv c1">{pct(o["top"])}</span><span class="sxv c2">{pct(o["bye"])}</span><span class="sxv b c3">{pct(o["po"])}</span>{tc}</div></div>')
    hd=(f'<div class="odv sxhd" style="grid-template-columns:repeat({nc},minmax(0,1fr))"><span>Proj W</span><span class="c1">#1 seed</span><span class="c2">Bye</span><span class="c3">Playoffs</span>'
        +('<span class="c4">Title</span>' if title_col else '')+'</div>')
    return '<div class="odx">'+hd+''.join(rows)+'</div>'
def m_odds():
    tit='title' in next(iter(PS['teams'].values()))
    lg='<div class="olg"><span class="o1">#1 seed</span><span class="o2">Bye</span><span class="o3">Playoffs</span></div>'
    wk=PS['weeks']
    sub=(f'{PS["n"]:,} simulated seasons, Weeks {wk[0]}–{wk[-1]}'+(' + playoffs' if tit else '') if wk else 'regular season complete · final seeds')
    sw=('<input type="radio" name="odm" id="odm-p" class="lr" checked><input type="radio" name="odm" id="odm-t" class="lr">'
        '<div class="odsw"><label for="odm-p">Player sim</label><label for="odm-t">Team average</label></div>')
    note=('<p class="odnote odn-p">Each starter drawn from his Sleeper projection with a position-fitted spread, teammates correlated, '
          'best projected lineup each week, live scores for the week in progress.</p>'
          '<p class="odnote odn-t">The earlier model: each team\'s score drawn from its season average (65%, with 35% league average) and spread. '
          'No rosters, injuries or byes.</p>')
    css=('<style>.odsw{display:inline-flex;gap:2px;padding:3px;border-radius:9px;background:var(--deck-2);box-shadow:inset 0 0 0 1px var(--line);margin:2px 0 8px}'
         '.odsw label{padding:6px 12px;border-radius:7px;font-weight:600;font-size:13px;color:var(--steel);cursor:pointer}'
         '#odm-p:checked~.odsw label[for=odm-p],#odm-t:checked~.odsw label[for=odm-t]{background:var(--chalk);color:var(--ink)}'
         '.odm-t,.odn-t{display:none}#odm-t:checked~.odm-p,#odm-t:checked~.odn-p{display:none}#odm-t:checked~.odm-t,#odm-t:checked~.odn-t{display:block}'
         '.odnote{margin:0 0 10px;font-size:12px;line-height:1.45;color:var(--steel)}.sxv.c4,.sxhd .c4{color:var(--chalk)}</style>')
    return (head('Playoff odds',sub)+css+sw+note+lg+f'<div class="odm-p">{_otab(PS["teams"],tit)}</div><div class="odm-t">{_otab(O,False)}</div>')
def m_draft():
    tm=PS['teams'];rows=[]
    for t in sorted(TEAMS,key=lambda t:tm[t]['avgpick']):
        d=tm[t]['pick'];rows.append([f'<span>{nm(t)}</span>',f'<span class="sxv">{tm[t]["avgpick"]:.1f}</span>',f'<span class="sxv c1">{pct(d[0])}</span>',f'<span class="sxv">{pct(sum(d[:3]))}</span>'])
    return (head('Draft order odds','Next rookie draft, from the same simulated seasons')+
            '<p class="odnote">Assumes non-playoff teams pick by reverse standings (worst record first) and playoff teams by finish (champion last).</p>'+
            table([('Team',''),('Avg pick','64px'),('1.01','56px'),('Top 3','56px')],rows))
# ---------- 2 Schedule swap
M=D.schedswap()
def m_sched():
    order=D.PH
    hd='<span></span>'+''.join(mxh(b) for b in order)
    rows=[]
    for a in order:
        cells=''.join(f'<span class="mx{" dg" if a==b else " up" if M[a][b]>M[a][a] else " dn" if M[a][b]<M[a][a] else ""}" tabindex="0" role="button" '
                      f'data-a="{e(a)}" data-b="{e(b)}" data-w="{M[a][b]}" data-o="{M[a][a]}">{M[a][b]}</span>' for b in order)
        rows.append(f'<div class="sxr">{mxn(a)}{cells}</div>')
    # tap a cell: who, whose schedule, own-schedule wins -> swapped wins, and the gain or loss
    mat=('<div class="ssb" aria-live="polite"><span class="ssh">Tap a cell to swap schedules</span>'
         '<span class="ssn"><b class="ssa"></b><span class="sso"></span></span>'
         '<span class="ssw"><span class="ssv"><i class="ss0"></i><i class="ssr">\u2192</i><b class="ss1"></b></span><small>wins</small></span>'
         '<span class="ssd"></span></div>'
         f'<div class="sxm ssm"><div class="sxr sxhd">{hd}</div>{"".join(rows)}</div>'
         '<script>(function(){var m=document.currentScript.previousElementSibling,b=m.previousElementSibling,cur=null;'
         'function q(c){return b.querySelector(c)}'
         'function pos(n){return n+(/s$/i.test(n)?"\u2019":"\u2019s")}'
         'm.addEventListener("click",function(e){var c=e.target.closest(".mx[data-w]");if(!c)return;if(cur)cur.classList.remove("on");'
         'if(c===cur){cur=null;b.className="ssb";return}cur=c;c.classList.add("on");'
         'var w=+c.dataset.w,o=+c.dataset.o,d=w-o,own=c.dataset.a===c.dataset.b;'
         'q(".ssa").textContent=c.dataset.a;q(".sso").textContent=own?"own schedule":"with "+pos(c.dataset.b)+" schedule";'
         'q(".ss0").textContent=own?"":o;q(".ss1").textContent=w;'
         'var p=q(".ssd");p.textContent=own?"Actual":d>0?"+"+d:d<0?"\u2212"+(-d):"\u00b10";'
         'p.title=own?"":(d>0?"Gains ":d<0?"Loses ":"No change, ")+(d?Math.abs(d)+(Math.abs(d)===1?" win":" wins"):"same wins");'
         'b.className="ssb on"+(own?" own":d>0?" up":d<0?" dn":" eq")});'
         'm.addEventListener("keydown",function(e){if((e.key==="Enter"||e.key===" ")&&e.target.dataset.w){e.preventDefault();e.target.click()}})})()</script>')
    av={a:sum(M[a][b] for b in TEAMS)/len(TEAMS) for a in TEAMS}
    lmx=max([abs(T[x][0]-av[x]) for x in TEAMS]+[0.1])  # bar scale = the largest luck either way (a fixed 1.2 capped most bars at full length)
    lr=[[nmb(a,dvb(T[a][0]-av[a],lmx)),f'<span class="sxv">{T[a][0]}</span>',f'<span class="sxv">{av[a]:.1f}</span>',f'<span class="sxv b {"up" if T[a][0]-av[a]>=0.5 else "dn" if T[a][0]-av[a]<=-0.5 else ""}">{sgn(T[a][0]-av[a])}</span>'] for a in sorted(TEAMS,key=lambda a:-(T[a][0]-av[a]))]
    return ('<div class="sxb sxb-swp">'+head('Schedule swap',f'Wins through Week {G} with each team\'s schedule')+mat+'</div>'+
            '<div class="sxb sxb-slk">'+head('Schedule luck',f'Actual wins vs average across all {len(TEAMS)} schedules')+table([('Team',''),('Wins','42px'),('Avg','42px'),('Luck','46px')],lr)+'</div>'+highs_block()+medsplit_block()+sos_block())
EW=D.everyweek()
def _rec(r):return f'{r[0]}-{r[1]}'+(f'-{r[2]}' if r[2] else '')
def m_everyweek():
    order=D.PH
    hd='<span></span>'+''.join(mxh(b) for b in order)
    rows=[]
    for a in order:
        cells=''.join('<span class="mx dg"></span>' if a==b else f'<span class="mx{" up" if EW[a][b][0]>EW[a][b][1] else " dn" if EW[a][b][0]<EW[a][b][1] else ""}" title="{e(a)} {_rec(EW[a][b])} vs {e(b)}" tabindex="0" role="button" data-a="{e(a)}" data-b="{e(b)}" data-w="{EW[a][b][0]}" data-l="{EW[a][b][1]}" data-t="{EW[a][b][2]}">{EW[a][b][0]}</span>' for b in order)
        rows.append(f'<div class="sxr">{mxn(a)}{cells}</div>')
    mat=(f'<div class="ewb" aria-live="polite"><span class="ewa"></span><b class="ewr">Tap a cell for the full record</b><span class="ewo"></span></div>'
         f'<div class="sxm ewm"><div class="sxr sxhd">{hd}</div>{"".join(rows)}</div>'
         '<script>(function(){var m=document.currentScript.previousElementSibling,b=m.previousElementSibling,cur=null,H=b.querySelector(".ewr").textContent;'
         'function set(a,r,o){b.querySelector(".ewa").textContent=a;b.querySelector(".ewr").textContent=r;b.querySelector(".ewo").textContent=o;b.classList.toggle("on",!!a)}'
         'm.addEventListener("click",function(e){var c=e.target.closest(".mx[data-w]");if(!c)return;if(cur)cur.classList.remove("on");'
         'if(c===cur){cur=null;set("",H,"");return}cur=c;c.classList.add("on");'
         'set(c.dataset.a,c.dataset.w+"\u2013"+c.dataset.l+(+c.dataset.t?"\u2013"+c.dataset.t:""),c.dataset.b)});'
         'm.addEventListener("keydown",function(e){if((e.key==="Enter"||e.key===" ")&&e.target.dataset.w){e.preventDefault();e.target.click()}})})()</script>')
    # the closest calls: pairs whose every-week record is within one win, and the most lopsided
    pr=sorted({tuple(sorted((a,b))) for a in TEAMS for b in TEAMS if a!=b},key=lambda p:(abs(EW[p[0]][p[1]][0]-EW[p[0]][p[1]][1]),p))
    def line(a,b):
        r=EW[a][b]
        if r[1]>r[0]:a,b=b,a;r=EW[a][b]
        return [nm(a),f'<span class="sxv b">{_rec(r)}</span>',nm(b)]
    lop=sorted(pr,key=lambda p:-abs(EW[p[0]][p[1]][0]-EW[p[0]][p[1]][1]))[:6]
    return ('<div class="sxb sxb-ewm">'+head('Every-week head to head',f'Row team wins if the row team had played the column team every week, Weeks 1–{G}')+mat+'</div>'+
            '<div class="sxb sxb-ewl">'+head('Most lopsided','Same opponent every week, better team first')+table([('Team',''),('Record','52px'),('vs','minmax(0,1fr)')],[line(*p) for p in lop],'ewl')+'</div>')
# ---------- 3 Trades
# 2026-11-03 (Nicklaus): one panel, each trade a full-width row (zebra + 1px --row-divider) with three zones:
# header strip (date | "Week N on"), body (one column per side, swap badge + 1px line between), footer (totals).
SWP='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 5.5h9.5M10 3l2.5 2.5L10 8M13 10.5H3.5M6 8l-2.5 2.5L6 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def m_trades():
    out=['<div class="sxb sxb-trhd">'+head('Trade scorecard',f'Points scored since each trade · through Week {G}')+'</div><div class="trgrid">']
    for x in D.trades():
        SD=x['sides'];pend=x['eff']>G
        def won(s):return (not pend) and bool(s['pl']) and all(s['tot']>o['tot']+0.005 for o in SD if o is not s)
        def side(s):
            pl=''.join(f'<div class="txp"><span class="txn"{_psa(p.get("pid"),p["name"])}>{e(p["name"])}</span><b class="txv{" txq" if pend else ""}">{"–" if pend else f"{p["pts"]:.2f}"}</b><span class="txb tpb">{pz(p["pos"])}{badge(p["nfl"])}</span></div>' for p in s['pl'])
            def pkh(k):
                y,rd,rest=k.split(' ',2);return f'<div class="txp txk"><span class="txn"><i class="pkc r{rd[0]}">{rd}</i><span class="txkt">{y} <em>{e(rest.strip("()"))}</em></span></span></div>'
            pk=''.join(pkh(k) for k in s['pk'])
            fb=f'<div class="txp txf"><span class="txn"><b class="txft">${s["faab"]}</b><small>FAAB</small></span></div>' if s['faab'] else ''
            body=pl+pk+fb or '<div class="txp"><span class="txn txz">Nothing</span></div>'
            return (f'<div class="txs"><div class="txm"><i class="pav" data-avt="{e(s["team"])}" aria-hidden="true"></i><span>{e(s["team"])}</span></div>'
                    f'<div class="txr"><i></i><em>Received</em></div>{body}</div>')
        def foot(s):
            av=f'<i class="pav txa" data-avt="{e(s["team"])}" aria-hidden="true"></i>'
            if pend:return f'<div class="txt">{av}<span class="txl">No games yet</span></div>'
            if not s['pl']:return f'<div class="txt">{av}<span class="txl">No players</span></div>'
            w=won(s);return f'<div class="txt{" win" if w else ""}"><i class="pav txa" data-avt="{e(s["team"])}" aria-hidden="true"></i><b>{s["tot"]:.2f}</b><span class="txl">pts since</span>{"<i class=txw>Won</i>" if w else ""}</div>'
        n=len(SD);cols=' 46px '.join(['minmax(0,1fr)']*n)
        sep='<div class="txx"><i class="txsw">'+SWP+'</i></div>'
        right='No games yet' if pend else ('Before Week 1' if x['eff']==1 else f'Week {x["eff"]} on')
        out.append(f'<div class="trx"><div class="txh"><b>{e(x["date"])}</b><span>{right}</span></div>'
                   f'<div class="txg{" txn3" if n>2 else ""}" style="grid-template-columns:{cols}">{sep.join(side(s) for s in SD)}</div>'
                   f'<div class="txg txfo{" txn3" if n>2 else ""}" style="grid-template-columns:{cols}">{"<i></i>".join(foot(s) for s in SD)}</div></div>')
    out.append('</div>')
    return ''.join(out)
# ---------- 4 Lineup calls
RW,PER=D.decisions()
def m_lineups():
    top=RW[:8];li=[]
    for r in top:
        flip='<i class="dtag">Cost the win</i>' if r['flip'] and r['bench']['pts']-r['start']['pts']>=r['them']-r['me'] else ''
        mx=40
        def ln(q,lab,cls):return f'<div class="dln dln2"><span class="dlb">{lab}</span><span class="dnm">{pz(q["pos"])}<b>{e(q["name"])}</b></span><em class="{cls}">{q["pts"]:.2f}</em></div>'
        li.append(f'<div class="dcl dcl2"><div class="dch dch2"><i class="dwk">Wk {r["w"]}</i><span class="dtm">{e(r["team"])}</span><span class="dsw"><b>+{r["swing"]:.2f}</b><small>pts lost</small></span></div>'
                  +ln(r['bench'],'Bench','up')+ln(r['start'],'Started','dn')+(f'<div class="dft">{flip}</div>' if flip else '')+'</div>')
    return ((perfect_block() if G else '')+'<div class="sxb sxb-dcl">'+head('Costliest lineup calls','Biggest single bench-for-starter swaps')+''.join(li)+'</div>'+lineups_table())
# ---------- 5 Projections
TM,HI,LO=D.projections()
def m_proj():
    rows=[[nmb(t,dvb(TM[t]['avg'],20)),f'<span class="sxv b {"up" if TM[t]["avg"]>=0.005 else "dn" if TM[t]["avg"]<=-0.005 else ""}">{sgn(TM[t]["avg"],2)}</span>',f'<span class="sxv">{TM[t]["beat"]}/{G}</span>'] for t in sorted(TEAMS,key=lambda t:-TM[t]['avg'])]
    def pl(lst,cls):
        return ''.join(f'<div class="ppl"><span class="pnm">{pz(r["pos"])}<b>{e(r["name"])}</b>{badge(r["nfl"])}<span class="pmt">{e(SHORT[r["team"]])} · {r["n"]} starts</span></span><b class="sxv {cls}">{sgn(r["avg"],2)}</b></div>' for r in lst)
    return ('<div class="sxb sxb-vsp">'+head('Vs projection','Starters\' points minus Sleeper projection, per week')+table([('Team',''),('Per wk','54px'),('Beat','44px')],rows)+'</div>'+
            '<div class="sxb sxb-ov">'+head('Overachievers','Per start vs projection · min. 3 starts')+pl(HI,'up')+'</div>'+
            '<div class="sxb sxb-un">'+head('Underachievers','Per start vs projection · min. 3 starts')+pl(LO,'dn')+'</div>')
# ---------- 6 Margins
CL,CLG,BLG=D.close()
def m_close():
    rows=[[nmb(t,dvb(CL[t]['avgm'],45)),f'<span class="sxv">{CL[t]["close"][0]}-{CL[t]["close"][1]}</span>',f'<span class="sxv">{CL[t]["blow"][0]}-{CL[t]["blow"][1]}</span>',f'<span class="sxv b {"up" if CL[t]["avgm"]>=0.005 else "dn" if CL[t]["avgm"]<=-0.005 else ""}">{sgn(CL[t]["avgm"],2)}</span>'] for t in sorted(TEAMS,key=lambda t:-CL[t]['avgm'])]
    def gl(gs,cls):return ''.join(f'<div class="gml"{_gla(D.CYEAR,g["w"],g["win"],g["lose"],focus=g["win"])}><span class="gwk">Wk {g["w"]}</span><span class="gtm"><span><b class="gln"><i class="wl w">W</i>{e(g["win"])}</b><em>{g["ws"]:.2f}</em></span><span><span class="gln"><i class="wl l">L</i>{e(g["lose"])}</span><em>{g["ls"]:.2f}</em></span></span><b class="gmv {cls}">{g["m"]:.2f}</b></div>' for g in gs)
    return ('<div class="sxb sxb-mgt">'+head('Margins',f'Close = 10 pts or less · blowout = 30+ pts')+table([('Team',''),('Close','46px'),('Blowout','56px'),('Avg','48px')],rows)+'</div>'+
            close_list()+'<div class="sxb sxb-blo">'+head('Biggest blowouts','Winner on top · margin on the right · open a game for lineups')+gl(BLG,'bo')+'</div>')
# ---------- Consistency: how much each team's weekly score swings
import statistics as _st
def m_cons():
    N=len(TEAMS);rows=[]
    allp=[g[2] for t in TEAMS for g in D.WK[t]];lo=10*int(min(allp)//10);hi=10*int(-(-max(allp)//10))
    X=lambda v:6+(v-lo)/(hi-lo)*288
    S={}
    for t in TEAMS:
        a=[g[2] for g in D.WK[t]];m=sum(a)/len(a);sd=_st.pstdev(a)
        S[t]=dict(m=m,sd=sd,cv=sd/m*100,lo=min(a),hi=max(a),top=sum(1 for g in D.WK[t] if g[4]<=3),bot=sum(1 for g in D.WK[t] if g[4]>N-3),g=D.WK[t])
    order=sorted(TEAMS,key=lambda t:S[t]['cv'])
    X=lambda v:2+(v-lo)/(hi-lo)*96
    def rnk(k,t):v=S[t][k];return 1+sum(1 for u in TEAMS if S[u][k]>v+1e-9)
    tn=lambda r:'gold' if r==1 else 'g' if r<=3 else 'b last' if r==N else 'b' if r>N-3 else ''
    chip=lambda r:f'<i class="ch {tn(r)}"><span class="ct">{r}</span></i>'
    for i,t in enumerate(order):
        x=S[t]
        dots=''.join(f'<i class="cd {"w" if g[2]>g[3] else "l"}" style="left:{X(g[2]):.2f}%"></i>' for g in x['g'])
        l,r_=X(x['m']-x['sd']),X(x['m']+x['sd'])
        svg=(f'<div class="csv" aria-hidden="true"><i class="cax"></i><i class="cbd" style="left:{l:.2f}%;width:{r_-l:.2f}%"></i>'
             f'<i class="cmn" style="left:{X(x["m"]):.2f}%"></i>{dots}</div>')
        stat=lambda lab,val,c='':f'<span><b{c}>{val}</b><em>{lab}</em></span>'
        rows.append(f'<div class="cnsr"><div class="cst"><span class="csl"><em class="csi">{i+1}</em>{nm(t)}</span><span class="csn"><b>±{x["sd"]:.2f}</b><i class="{tn(i+1)}">{x["cv"]:.0f}%</i></span></div>{svg}'
                    f'<div class="csm">{stat("Avg",f"{x[chr(109)]:.2f}{chip(rnk(chr(109),t))}")}{stat("Low",f"{x[chr(108)+chr(111)]:.2f}{chip(rnk(chr(108)+chr(111),t))}")}'
                    f'{stat("High",f"{x[chr(104)+chr(105)]:.2f}{chip(rnk(chr(104)+chr(105),t))}")}{stat("Top-3",x["top"]," class=\"up\"" if x["top"] else "")}{stat("Bot-3",x["bot"]," class=\"dn\"" if x["bot"] else "")}</div></div>')
    css=('<style>.cnsr{padding:12px 0 12px;border-bottom:1px solid var(--line)}.sxc .cst{display:flex!important;flex-direction:row!important;justify-content:space-between!important;align-items:center;gap:10px}'
         '.csl{display:inline-flex;align-items:center;gap:8px;min-width:0}.csl .sxn{font-size:16px;color:var(--chalk);font-weight:600}.csi{font-style:normal;font-family:var(--display);font-weight:700;font-size:14px;color:var(--label);min-width:16px;text-align:right}'
         '.csn{display:inline-flex;align-items:baseline;gap:8px;font-family:var(--display);font-size:19px;font-weight:700;color:var(--chalk);white-space:nowrap}.csn i{font-style:normal;font-size:14px;font-weight:600;color:var(--label)}'
         '.csn i.g,.csn i.gold{color:var(--win)}.csn i.b{color:var(--loss)}'
         '.csv{position:relative;height:24px;margin:8px 0 8px}.csv i{position:absolute;display:block}'
         '.cax{left:0;right:0;top:11.5px;height:1px;background:var(--line)}'
         '.cbd{top:3px;height:18px;border-radius:5px;background:rgba(238,240,244,.08);box-shadow:inset 0 0 0 1px rgba(238,240,244,.22)}'
         '.cmn{top:0;width:2.5px;height:24px;margin-left:-1.25px;border-radius:1px;background:var(--chalk)}'
         '.cd{top:7px;width:10px;height:10px;margin-left:-5px;border-radius:50%;box-shadow:0 0 0 1.5px var(--deck)}.cd.w{background:var(--win)}.cd.l{background:var(--loss)}'
         '.sxc .csm{display:grid!important;grid-template-columns:1fr 1fr 1fr auto auto;column-gap:8px;text-align:left}'
         '.csm span{display:flex;flex-direction:column;gap:3px;white-space:nowrap;min-width:0}.csm span:nth-child(n+4){align-items:flex-end}'
         '.csm b{display:inline-flex;align-items:center;font-family:var(--display);font-weight:700;font-size:16px;color:var(--chalk);font-variant-numeric:tabular-nums;line-height:1}'
         '.csm b .ch{margin-left:5px;font-size:11px;font-style:normal}.csm .ch.gold{background:rgba(244,196,81,.16);color:#f4c451}.csn i.gold{color:#f4c451}.csm b.up{color:var(--win)}.csm b.dn{color:var(--loss)}'
         '.csm em{font-style:normal;font-size:11px;color:var(--steel);letter-spacing:.02em}'
         '@media (max-width:380px){.csm b{font-size:14.5px}.csm b .ch{margin-left:3px;font-size:10px;min-width:20px}.sxc .csm{column-gap:6px}}'
         '@media (min-width:1100px){.cnsr{display:grid;grid-template-columns:minmax(300px,1fr) 2fr minmax(400px,1fr);column-gap:32px;align-items:center;padding:14px 0}'
         '.csv{margin:0}.sxc .csm{column-gap:16px}}'
         '.cssc{display:flex;justify-content:space-between;font-size:11px;color:var(--steel);margin:2px 0 4px}.cssc>i,.cssc>.csx{display:none}.csx{font-weight:400}'
         '.cskey{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:11.5px;color:var(--steel);margin:2px 0 8px}.cskey b{font-family:var(--display);font-weight:600;color:var(--label);margin-right:4px}'
         '@media (min-width:1100px){.cssc{display:grid;grid-template-columns:minmax(300px,1fr) 2fr minmax(400px,1fr);column-gap:32px}.cssc>span{display:none}.cssc>i{display:block}.cssc .csx{display:flex;justify-content:space-between}}</style>')
    scale=f'<div class="cssc"><span>{lo}</span><span>weekly points</span><span>{hi}</span><i></i><b class="csx"><span>{lo}</span><span>weekly points</span><span>{hi}</span></b></div>'
    key=('<div class="cskey"><span><b>±</b>spread (1 SD)</span><span><b>%</b>swing = spread ÷ avg, steadiest first</span><span><b>#</b>league rank</span>'
         '<span><b>▭</b>avg ± spread</span><span><b>●</b>weeks, green W · red L</span></div>')
    return head('Consistency',f'Weekly score swings · Weeks 1–{D.G}')+css+key+scale+''.join(rows)
# ---------- 7 Stars
ST=D.stars()
def m_stars():
    o=['<div class="sxb sxb-std">',head('Star dependence','Share of season points from the top 1 and top 3 scorers (as starters)')]
    for t in sorted(TEAMS,key=lambda t:-ST[t]['s3']):
        s=ST[t];a,b=s['s1'],s['s3']-s['s1']
        segs=''.join(f'<i class="p-{v[1].lower()}{" s1" if i==0 else ""}" style="width:{v[2]/s["tot"]*100:.2f}%"></i>' for i,v in enumerate(s['top3']))
        names=''.join(f'<span>{pz(v[1])}{e(v[0])} <em>{v[2]/s["tot"]*100:.0f}%</em></span>' for v in s['top3'])
        o.append(f'<div class="stb"><div class="stt">{nm(t)}<span><b>{s["s1"]:.0f}%</b> top 1 · <b>{s["s3"]:.0f}%</b> top 3</span></div>'
                 f'<div class="bar sbar">{segs}</div><div class="stn">{names}</div></div>')
    o.append('</div>')
    return ''.join(o)
# ---------- 8 Youth
YO=D.youth()
def m_youth():
    has_def='DEF' in (lg.POS if 'lg' in globals() else ('QB','RB','WR','TE','K','DEF'))
    sub='Share of starters\' points by player age '+('at season end' if _dt_os.environ.get('DT_PAST')=='1' else 'today')+(' · grey bar = DEF, not in age %' if has_def else '')
    lgd='<div class="ylg"><span class="ay">25 and under</span><span class="ap">26–29</span><span class="ao">30+</span>'+('<span class="ad">DEF</span>' if has_def else '')+'</div>'
    o=[head('Production by age',sub),lgd]
    for t in sorted(TEAMS,key=lambda t:-YO[t]['pct'][0]):
        p=YO[t]['pct']
        o.append(f'<div class="stb"><div class="stt">{nm(t)}<span><b class="ay">{p[0]:.0f}%</b> · <b class="ap">{p[1]:.0f}%</b> · <b class="ao">{p[2]:.0f}%</b></span></div>'
                 f'<div class="bar ybar"><i class="y0" style="width:{p[0]:.2f}%"></i><i class="y1" style="width:{p[1]:.2f}%"></i><i class="y2" style="width:{p[2]:.2f}%"></i><i class="y3" style="width:{p[3]:.2f}%"></i></div></div>')
    return ''.join(o)
# ---------- 9 Ranks heatmap
HE=D.heat()
def _hmc(r,n):return ' hm-last' if r==n else ' hm-b2' if r==n-1 else ' hm-b3' if r==n-2 else ''
def m_heat():
    n=len(TEAMS)
    hd='<span></span>'+''.join(f'<span>W{w}</span>' for w in range(1,G+1))+'<span>Avg</span>'
    rows=[]
    for t in sorted(TEAMS,key=lambda t:sum(HE[t])):
        cells=''.join(f'<span class="hm r{r}{_hmc(r,n)}">{r}</span>' for r in HE[t])
        rows.append(f'<div class="sxr">{mxn(t)}{cells}<span class="hav">{sum(HE[t])/G:.1f}</span></div>')
    return head('Weekly score rank','1 = highest score that week')+f'<div class="sxm hmx" style="--n:{G}"><div class="sxr sxhd">{hd}</div>{"".join(rows)}</div>'
# ---------- 10 Byes
BY=D.byes()
def m_byes():
    wk=list(range(NOW,15))
    hd='<span></span>'+''.join(f'<span>W{w}</span>' for w in wk)
    rows=[];notes=[]
    for t in D.PH:
        cells=''.join(f'<span class="bx b{min(len(BY[t][w]),3)}">{len(BY[t][w]) or "–"}</span>' for w in wk)
        rows.append(f'<div class="sxr">{mxn(t)}{cells}</div>')
        for w in wk:
            if len(BY[t][w])>=2:notes.append((w,t,BY[t][w]))
    HH=D._g('H');tone=lg.tone
    def opp(t,w):
        f=[x for x in D.FUT[t] if x[0]==w]
        if not f:return ''
        o=D.FROM_SHORT.get(f[0][1],f[0][1]);r=HH.index(o)+1
        return f'<small class="bop">vs <em class="{tone(r)}">{r}</em> {e(D.SHORT0.get(o,o))}</small>'
    nl=''.join(f'<div class="bnl"><span>Wk {w}</span><b class="bnt">{e(D.SHORT0.get(t,t))}{opp(t,w)}</b><i>{"".join(f'<span>{pz(p[2])}{e(p[3]+" DEF" if p[2]=="DEF" else p[1])}</span>' for p in ps)}</i></div>' for w,t,ps in sorted(notes))
    return ('<div class="sxb sxb-bym">'+head('Bye exposure','Core starters on bye each remaining week')+f'<div class="sxm bym" style="--n:{len(wk)}"><div class="sxr sxhd">{hd}</div>{"".join(rows)}</div></div>'
            '<div class="sxb sxb-bnl">'+head('Two or more starters out','')+nl+'</div>')
# ---------- 11 Home / Road (starters' home or road games, Weeks 1..G, from hist.json)
import json as _json
def _hr_data():
    HS=_json.load(open(P+'hist.json',encoding='utf-8'));META=HS['m']
    RN={int(k):v for k,v in _json.load(open(P+'cmp_extra.json',encoding='utf-8'))['rn'].items()}
    tm={t:dict(h=0,r=0,lh=[0,0],lr=[0,0],ev=[0,0],ph=[],pr=[]) for t in TEAMS}
    pos={};starts=[]
    for w in sorted(HS['w'],key=int):
        if int(w)>G:continue
        byg={}
        for rid,v in HS['w'][w].items():byg.setdefault(v[0],[]).append((RN[int(rid)],v))
        for (ta,A),(tb,B) in byg.values():
            for t,X,O in ((ta,A,B),(tb,B,A)):
                h=r=0
                for sp in X[2].split(','):
                    pid,_,pj,act,o=sp.split('|')
                    if not o:continue  # starter on bye / no game
                    home=not o.startswith('@');pj=float(pj);act=float(act);ps=META[pid][0]
                    h+=home;r+=not home
                    (tm[t]['ph'] if home else tm[t]['pr']).append(act)
                    starts.append((home,ps,pj,act))
                tm[t]['h']+=h;tm[t]['r']+=r
                won=X[1]>O[1]
                k='lh' if h>r else 'lr' if r>h else 'ev'
                tm[t][k][0 if won else 1]+=1
    return tm,starts
HRT,HRS=_hr_data()
def _hrrec(a):return f'{a[0]}-{a[1]}'
def _pc(a):return f'{100*a[0]/(a[0]+a[1]):.0f}<small>%</small>' if a[0]+a[1] else '–'
def _avg(v):return sum(v)/len(v) if v else 0
def _hv(a,b,fmt='{:.2f}'):
    """home value / road value: the higher one bright and bold, the other muted"""
    d=0 if '.0f' in fmt else 1 if '.1f' in fmt else 2;t=0.5*10**-d
    f=lambda v:fmt.format(round(v,d)+0.0).replace('-','−') if abs(round(v,d))>=t else fmt.format(0.0).replace('+','')
    return (f'<span class="sxv hx-n{" hi" if a>b+1e-9 else ""}">{f(a)}</span>',f'<span class="sxv hx-n{" hi" if b>a+1e-9 else ""}">{f(b)}</span>')
def _dv(d,fmt='{:+.2f}'):
    c='hx-h' if d>=0.005 else 'hx-r' if d<=-0.005 else ''
    t=fmt.format(d).replace("-","−") if c else '0.00'
    return f'<span class="sxv b hx-d {c}">{t}</span>'
def _split(h,r):
    return f'<span class="hx-bar"><i class="hx-bh" style="width:{100*h/(h+r):.2f}%"></i><i class="hx-br" style="width:{100*r/(h+r):.2f}%"></i></span>'
HT='<span class="hx-t hx-th">Home</span>';RT='<span class="hx-t hx-tr">Road</span>'
HXCSS=('.hx-t{display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;height:17px;padding:0 calc(5px - .06em) 1px 5px;border-radius:3px;'
       'font-family:var(--display);font-weight:700;font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;line-height:1;vertical-align:middle}'
       '.hx-th{background:rgba(63,214,155,.14);color:#7fdcb6;box-shadow:inset 0 0 0 1px rgba(63,214,155,.5)}'
       '.hx-tr{background:rgba(150,160,255,.13);color:#b9c1ff;box-shadow:inset 0 0 0 1px rgba(150,160,255,.5)}'
       '.hx-lg{display:flex;align-items:center;flex-wrap:wrap;gap:6px 8px;margin:2px 0 6px;font-size:12px;color:var(--steel)}.hx-lg span+.hx-t{margin-left:8px}'
       '.hx-bar{display:flex;height:6px;border-radius:3px;overflow:hidden;margin-top:6px;max-width:160px;background:var(--line)}'
       '.hx-bar i{display:block;height:100%}.hx-bh{background:rgba(63,214,155,.75)}.hx-br{background:rgba(150,160,255,.7)}'
       '.hx-tb .sxhd span{display:flex;align-items:center;justify-content:flex-end}.hx-tb .sxhd span:first-child{justify-content:flex-start}'
       '.hx-tb .sxr>span:not(:first-child){text-align:right;justify-self:end}'
       '.hx-cn{color:var(--label)}.hx-tb .sxn{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block;min-width:0}'
       '.hx-n{color:var(--steel);font-weight:500}.hx-n.hi{color:var(--chalk);font-weight:700}'
       '.hx-d.hx-h{color:#7fdcb6}.hx-d.hx-r{color:#b9c1ff}'
       '.hx-sum{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:4px 0 10px}'
       '.hx-card{display:grid;grid-template-columns:minmax(0,1fr) auto;min-width:0;grid-template-rows:auto auto;align-items:center;gap:6px 10px;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--ink)}'
       '.hx-card>.hx-t{grid-row:1;grid-column:1;justify-self:start}.hx-card>b{grid-row:1;grid-column:2;justify-self:end;font-family:var(--display);font-size:20px;font-weight:700;color:var(--chalk)}'
       '.hx-card>span.sxv{grid-row:2;grid-column:2;justify-self:end;font-family:var(--display);font-size:15px;font-weight:600;color:var(--label)}'
       '.hx-card>em{grid-row:2;grid-column:1;font-style:normal;font-size:12px;color:var(--steel);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}'
       '@media(max-width:389px){.hx-card{padding:10px 10px;column-gap:6px}.hx-card>em{font-size:11px}.hx-card>b{font-size:18px!important}}'
       '.hx-pl{display:inline-flex;align-items:center;gap:8px;white-space:nowrap}.hx-pl small{font-size:11px;color:var(--steel);font-variant-numeric:tabular-nums}'
       '.hx-all{display:inline-flex;align-items:center;justify-content:center;min-width:30px;height:17px;border-radius:3px;background:rgba(238,240,244,.09);font-family:var(--display);font-weight:700;font-size:11px;letter-spacing:.05em;text-transform:uppercase;color:var(--chalk)}'
       '.hx-grp{display:grid;grid-template-columns:minmax(0,1fr) 102px 102px;column-gap:6px;margin:2px 0 2px;font-family:var(--display);font-weight:600;font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--label)}'
       '.hx-grp span:not(:first-child){text-align:center;padding-bottom:4px;border-bottom:1px solid var(--line-strong,rgba(255,255,255,.14))}')
def m_homeroad():
    o=['<div class="sxb sxb-hrhd">'+head('Home / Road',f'Starters playing at home or on the road · Wk 1–{G} · starters on bye left out')+
       f'<div class="hx-lg">{HT}<span>home game</span>{RT}<span>road game</span></div></div>']
    # 1 league ranking by home share
    rows=[[nmb(t,_split(HRT[t]['h'],HRT[t]['r'])),f'<span class="sxv hx-cn">{HRT[t]["h"]}</span>',f'<span class="sxv hx-cn">{HRT[t]["r"]}</span>',
           f'<span class="sxv b">{100*HRT[t]["h"]/(HRT[t]["h"]+HRT[t]["r"]):.0f}<small>%</small></span>']
          for t in sorted(TEAMS,key=lambda t:(-HRT[t]['h']/(HRT[t]['h']+HRT[t]['r']),-HRT[t]['h']))]
    o.append('<div class="sxb sxb-hr1">'+head('Most home starts','Ranked by share of starters playing at home')+
             table([('Team',''),(HT,'50px'),(RT,'50px'),('Home %','52px')],rows,'hx-tb')+'</div>')
    # 2 record by lineup lean
    LH=[sum(HRT[t]['lh'][i] for t in TEAMS) for i in (0,1)];LR=[sum(HRT[t]['lr'][i] for t in TEAMS) for i in (0,1)];EV=[sum(HRT[t]['ev'][i] for t in TEAMS) for i in (0,1)]
    rows=[[nm(t),f'<span class="sxv">{_hrrec(HRT[t]["lh"])}</span>',f'<span class="sxv">{_hrrec(HRT[t]["lr"])}</span>'] for t in sorted(TEAMS,key=lambda t:-(HRT[t]['lh'][0]+HRT[t]['lr'][0]))]
    o.append('<div class="sxb sxb-hr2">'+head('Record by lineup lean','Games where more starters were at home, or more on the road'+(f' · {sum(EV)} even split{"s" if sum(EV)!=1 else ""} left out' if sum(EV) else ''))+
             '<div class="hx-sum">'
             f'<div class="hx-card">{HT}<b class="sxv">{_hrrec(LH)}</b><span class="sxv">{_pc(LH)}</span><em>more at home</em></div>'
             f'<div class="hx-card">{RT}<b class="sxv">{_hrrec(LR)}</b><span class="sxv">{_pc(LR)}</span><em>more on road</em></div></div>'+
             table([('Team',''),(HT,'64px'),(RT,'64px')],rows,'hx-tb')+'</div>')
    # 3 scoring by position
    POS=list(lg.POS)
    def grp(f):
        hh=[x for x in HRS if x[0] and f(x)];rr=[x for x in HRS if not x[0] and f(x)];return hh,rr
    rows=[];rows2=[]
    for lab,f in [('All',lambda x:True)]+[(p_,lambda x,p_=p_:x[1]==p_) for p_ in POS]:
        hh,rr=grp(f)
        if not hh or not rr:continue
        tag=f'<span class="hx-pl">{"<b class=hx-all>All</b>" if lab=="All" else pz(lab)}<small>{len(hh)} · {len(rr)}</small></span>'
        ah,ar=_avg([x[3] for x in hh]),_avg([x[3] for x in rr])
        rows.append([tag,*_hv(ah,ar),_dv(ah-ar)])
        bh,br=100*sum(x[3]>x[2] for x in hh)/len(hh),100*sum(x[3]>x[2] for x in rr)/len(rr)
        vh,vr=_avg([x[3]-x[2] for x in hh]),_avg([x[3]-x[2] for x in rr])
        rows2.append([tag,*_hv(bh,br,'{:.0f}%'),*_hv(vh,vr,'{:+.2f}')])
    o.append('<div class="sxb sxb-hr3">'+head('Points per start','Average points by position · small figures = home · road starts')+
             table([('Pos',''),(HT,'56px'),(RT,'56px'),('Diff','52px')],rows,'hx-tb hx-pt')+'</div>')
    o.append('<div class="sxb sxb-hr4">'+head('Against projection','Share of starts that beat the Sleeper projection, and average points over or under it')+
             '<div class="hx-grp"><span></span><span>Beat proj</span><span>Pts vs proj</span></div>'+
             table([('Pos',''),(HT,'48px'),(RT,'48px'),(HT,'48px'),(RT,'48px')],rows2,'hx-tb hx-pt hx-pj')+'</div>')
    # 4 per team scoring
    rows=[]
    for t in sorted(TEAMS,key=lambda t:-(_avg(HRT[t]['ph'])-_avg(HRT[t]['pr']))):
        ah,ar=_avg(HRT[t]['ph']),_avg(HRT[t]['pr'])
        rows.append([nm(t),*_hv(ah,ar),_dv(ah-ar)])
    o.append('<div class="sxb sxb-hr5">'+head('Points per start by team','Each team\'s starters at home and on the road · sorted by the gap')+
             table([('Team',''),(HT,'56px'),(RT,'56px'),('Diff','52px')],rows,'hx-tb')+'</div>')
    return ''.join(o)
# ---------- 2026-11-10 Form, remaining schedule, prime-time sweat, perfect-lineup record (identical in both repos)
FM=D.form();SO=D.sos();SWL=D.sweats('live');SWA=D.sweats('any');PFX=D.perfect();CGM=D.closegames();CHX=D.couldhave()
def _tone(r):n=len(TEAMS);return 'gold' if r==1 else 'g' if r<=3 else 'b last' if r==n else 'b' if r>n-3 else ''   # the stat rank chip's colours
def rchip(r):return f'<i class="ch {_tone(r)}"><span class="ct">{r}</span></i>'
def soscell(o,w,i):
    """one opponent: picture + points-for rank chip, his points per week under them (weeks past the 5th are desktop-only)"""
    return (f'<span class="sox{" sxl" if i>=5 else ""}" title="Wk {w}: {e(o)} · {ordinal(T[o][4])} in points for · {SO["pfw"][o]:.2f} per wk"><i class="pav" data-avt="{e(o)}" aria-hidden="true"></i>'
            f'{rchip(T[o][4])}<b class="soa">{SO["pfw"][o]:.2f}</b></span>')
def ordinal(n):return f'{n}{"th" if 10<=n%100<=20 else {1:"st",2:"nd",3:"rd"}.get(n%10,"th")}'
PASTS=_dt_os.environ.get('DT_PAST')=='1'
FORMT='Late-season form' if PASTS else 'Current form'   # a past season's last weeks are not current
def sd_(n):return ('+' if n>0 else '−' if n<0 else '')+str(abs(n))   # signed whole number, neutral colour
def s1_(x):return ('+' if x>0 else '−' if x<0 else '')+f'{abs(x):.1f}'
def s2_(x):return ('+' if x>=0.005 else '−' if x<=-0.005 else '')+f'{abs(x):.2f}'
def _wr(a):return f'{a[0]}-{a[1]}'+(f'-{a[2]}' if len(a)>2 and a[2] else '')
def _wkr(w):return f'Wk {w[0]}–{w[-1]}' if len(w)>1 else f'Wk {w[0]}'
def m_form():
    wk=FM['weeks'];n=len(wk);mx=max(r['tot'] for r in FM['rows']) or 1
    rows=[[nmb(r['team'],hbar(r['tot'],mx,'am')),f'<span class="sxv b fm2"><b>{r["tot"]:.2f}</b><i class="fma"><b>{r["avg"]:.2f}</b> /wk</i></span>',
           f'<span class="sxv">{r["rank"]}</span>',f'<span class="sxv">{r["seed"]}</span>',f'<span class="sxv b{" z" if not r["diff"] else ""}">{sd_(r["diff"])}</span>'] for r in FM['rows']]
    return (head(FORMT,f'Points over the last {n} week{"s" if n>1 else ""} ({_wkr(wk)}), highest first, with the per-week average · Diff = seed minus form rank')
            +table([('Team',''),(f'Last {n}','54px'),('Form','32px'),('Seed','32px'),('Diff','30px')],rows,'nsf'))
def soshd(wk):return '<span></span>'+''.join(f'<span{" class=sxl" if i>=5 else ""}>W{w}</span>' for i,w in enumerate(wk))+'<span>Avg</span>'
def sos_block():
    wk=SO['weeks']
    if not wk:return ''
    hd=soshd(wk)
    rows=''.join(f'<div class="sxr">{mxn(r["team"])}'+''.join(soscell(o,w,i) for i,(w,o) in enumerate(zip(wk,r['opp'])))+f'<span class="hav">{r["v"]:.2f}</span></div>' for r in SO['rows'])
    more=f' · phones show the next 5 of {len(wk)} weeks' if len(wk)>5 else ''
    return ('<div class="sxb sxb-sos">'+head('Remaining schedule',f'Hardest first · each opponent with his points-for rank and points per week · Avg = the opponents\' points per week, {_wkr(wk)} · league average {SO["lg"]:.2f}{more}')
            +f'<div class="sxm hmx sosm{" sos1" if len(wk)<=8 else ""}" style="--n:{len(wk)};--n5:{min(len(wk),5)}"><div class="sxr sxhd">{hd}</div>{rows}</div></div>')
LCAP=25   # a league-wide game list shows every game up to this many rows; past it, the newest LCAP ("N of M shown"); Team Hub has each team's full lists
def _cap(gs):
    m=len(gs);return sorted(gs,key=lambda g:-g['w'])[:LCAP],(str(m) if m<=LCAP else f'{LCAP} of {m} shown')
def gmrow(w,win,ws,lose,ls,chip,best=None,cls='',wl=None,year=None,focus=None):   # the Margins "closest games" row: winner on top, loser under, the deciding figure at the right
    # best=(winner's, loser's best-lineup points): a second figure column beside the actual scores (Could-have games)
    y=D.CYEAR if year is None else year
    ga=_gla(y,w,win,lose,focus=focus)
    def nm(v,i):return f'<em>{v:.2f}</em>' if not best else f'<span class="gnm"><em>{v:.2f}</em><em class="gbx">{"" if best[i] is None else f"{best[i]:.2f}"}</em></span>'
    return (f'<div class="gml{" gm2" if best else ""}{cls}"{ga}><span class="gwk">{wl or f"Wk {w}"}</span><span class="gtm"><span><b class="gln"><i class="wl w">W</i>{e(win)}</b>{nm(ws,0)}</span>'
            f'<span><span class="gln"><i class="wl l">L</i>{e(lose)}</span>{nm(ls,1)}</span></span><b class="gmv cl">{chip}</b></div>')
def close_list():
    gs,cnt=_cap([dict(g,team=t) for t in TEAMS for g in CGM[t] if g['win']]);gs.sort(key=lambda g:(g['m'],-g['w']))
    return ('<div class="sxb sxb-clg">'+head(f'Close games · {cnt}','Every game decided by 10.00 or less · winner on top · margin on the right · closest first · open a game for lineups')
            +(''.join(gmrow(g['w'],g['team'],g['me'],g['opp'],g['them'],f'{g["m"]:.2f}',focus=g['team']) for g in gs) or '<div class="tqnone">None yet</div>')+'</div>')
def could_list():
    # one row per game: it is the loser's winnable loss and the winner's losable win (the same test, read from either side)
    gs,cnt=_cap([dict(g,team=t) for t in TEAMS for g in CHX[t]['won']]);gs.sort(key=lambda g:(g['best']-g['them'],-g['w']))
    hd='<div class="gml gm2 gmh"><span></span><span class="gtm"><span><span></span><span class="gnm"><em>Actual</em><em>Best</em></span></span></span><b>Flips by</b></div>'
    return ('<div class="sxb sxb-chg">'+head(f'Could-have games · {cnt}','Each game is the loser\'s winnable loss and the winner\'s losable win · Actual = the score · Best = each side\'s best lineup · Flips by = the loser\'s best lineup over the winner\'s actual score · smallest first · open a game for lineups')
            +(hd+''.join(gmrow(g['w'],g['opp'],g['them'],g['team'],g['me'],f'{D.q2(D._fx(g["best"])-D._fx(g["them"])):.2f}',(g['obest'],g['best']),focus=g['team']) for g in gs) if gs else '<div class="tqnone">None yet</div>')+'</div>')
def lineups_table():
    mxl=max(v['bench'] for v in PFX.values()) or 1
    def cn(v):return f'<span class="sxv b{"" if v else " z"}">{v}</span>'
    rows=[[nmb(t,hbar(PFX[t]['bench'],mxl,'am')),f'<span class="sxv b fm2"><b>{PFX[t]["bench"]:.2f}</b><i class="fma"><b>{D.q2(D._fx(PFX[t]["bench"])/G,2):.2f}</b> /wk</i></span>',cn(len(CHX[t]['won'])),cn(len(CHX[t]['lost']))]
          for t in sorted(TEAMS,key=lambda t:(-len(CHX[t]['won']),-len(CHX[t]['lost']),-PFX[t]['bench']))]
    return ('<div class="sxb sxb-wl">'+head('Winnable losses · Losable wins','Winnable = losses the best lineup on the roster would have won · Losable = wins the opponent\'s best lineup would have taken · Dropped = points left on the bench')
            +table([('Team',''),('Dropped','54px'),('Winnable','52px'),('Losable','46px')],rows,'nsl')+'</div>'+could_list())
def _swg():
    seen=set();g=[]
    for t in TEAMS:
        for x in SWL['per'][t]['games']:
            k=(x['w'],frozenset((t,x['opp'])))
            if k in seen or not (x['win'] or x['me']==x['them']):continue
            seen.add(k);g.append(dict(x,team=t))
    return sorted(g,key=lambda x:(-x['w'],abs(x['m'])))
def m_prime():
    per=SWL['per']
    order=sorted(TEAMS,key=lambda t:(-per[t]['n'],-(per[t]['w']-per[t]['l']),D.seed(t)))
    def nz(v,b=''):return f'<span class="sxv{b}{"" if v else " z"}">{v}</span>'
    rows=[[nmb(t,''),f'<span class="sxv b{"" if per[t]["n"] else " z"}">{per[t]["w"]}-{per[t]["l"]}</span>',nz(per[t]['cb']),nz(per[t]['co']),
           f'<span class="sxv">{s2_(per[t]["avg"])}</span>' if per[t]['n'] else '<span class="sxv z">–</span>'] for t in order]
    gs,cnt=_cap(_swg());gs.sort(key=lambda g:(-g['w'],abs(g['m'])))
    gl=''.join(gmrow(g['w'],g['team'],g['pre'],g['opp'],g['opre'],f'{abs(g["m"]):.2f}',focus=g['team']) for g in gs)
    return ('<div class="sxb sxb-ptt">'+head('Prime-time sweat',f'{SWL["n"]} of {SWL["of"]} matchups were still undecided going into the final prime-time game')
            +table([('Team',''),('W-L','36px'),('Back','32px'),('Blown','38px'),('Avg in','48px')],rows,'nsp')
            +'<p class="odnote nsn">W-L = record in those matchups · Back = trailed at kickoff and won · Blown = led at kickoff and lost · Avg in = average lead at kickoff.</p></div>'
            +'<div class="sxb sxb-ptg">'+(head(f'Live sweats · {cnt}','Score at the final prime-time kickoff · winner on top · gap on the right · newest first · open a game for lineups')+gl if gl else '<div class="tqnone">No prime-time sweats yet</div>')+'</div>')
def perfect_block():
    mxd=max([abs(v['dw']) for v in PFX.values()]+[1])
    rows=[[nmb(t,dvb(PFX[t]['dw'],mxd)),f'<span class="sxv">{_wr(PFX[t]["a"])}</span>',f'<span class="sxv b">{_wr(PFX[t]["o"])}</span>',
           f'<span class="sxv b {"up" if PFX[t]["dw"]>0 else "dn" if PFX[t]["dw"]<0 else "z"}">{sd_(PFX[t]["dw"])}</span>',f'<span class="sxv">{PFX[t]["eff"]:.1f}</span>']
          for t in sorted(TEAMS,key=lambda t:(-PFX[t]['o'][0],PFX[t]['o'][1],-PFX[t]['opt']))]
    return ('<div class="sxb sxb-pf">'+head('Perfect-lineup record','Record if every team had started its best lineup every week · Eff % = points scored as a share of the best lineup')
            +table([('Team',''),('Actual','40px'),('Perfect','44px'),('Diff','30px'),('Eff %','38px')],rows,'nsx')+'</div>')
# ---------- 2026-11-16 season highs faced (Stats › Schedules + Team Hub; identical in both repos)
HG=D.highs()
def highs_block():
    order=sorted(TEAMS,key=lambda t:(-len(HG[t]['faced']),HG[t]['w'],D.seed(t)))
    rows=[]
    for t in order:
        h=HG[t];n=len(h['faced'])
        rows.append([nmb(t,''),f'<span class="sxv b{"" if n else " z"}">{n}</span>',
                     f'<span class="sxv b">{_wr([h["w"],h["l"],h["t"]])}</span>' if n else '<span class="sxv z">–</span>',
                     f'<span class="sxv">{h["hi"]:.2f}</span>' if h['hi'] is not None else '<span class="sxv z">–</span>'])
    gs,cnt=_cap([dict(g,team=t) for t in TEAMS for g in HG[t]['faced']]);gs.sort(key=lambda g:(-g['w'],-g['them']))
    def row(g):
        a,b=(g['team'],g['opp']) if g['me']>=g['them'] else (g['opp'],g['team']);sa,sb=(g['me'],g['them']) if a==g['team'] else (g['them'],g['me'])
        return gmrow(g['w'],a,sa,b,sb,f'{g["them"]:.2f}',focus=g['opp'])
    return ('<div class="sxb sxb-shf">'+head('Season highs faced','Games against an opponent\'s highest score of the season so far · W-L = record in those games · High = the team\'s own season high')
            +table([('Team',''),('Faced','38px'),('W-L','36px'),('High','46px')],rows,'nsh')+'</div>'
            +'<div class="sxb sxb-shg">'+head(f'Season-high games · {cnt}','Opponent at its season high · winner on top · the high on the right · newest first · open a game for lineups')
            +(''.join(row(g) for g in gs) or '<div class="tqnone">None yet</div>')+'</div>')
# ---------- 2026-11-16 median splits (Stats › Schedules + Team Hub; identical in both repos)
MS=D.medsplit()
def _msg(t,g,k):   # one listed game, winner on top; the week's median beside the split team's score only
    if k=='wb':return gmrow(g['w'],t,g['me'],g['opp'],g['them'],f'{D.q2(D._fx(g["me"])-D._fx(g["them"])):.2f}',(g['med'],None),' gmd',focus=t)
    return gmrow(g['w'],g['opp'],g['them'],t,g['me'],f'{D.q2(D._fx(g["them"])-D._fx(g["me"])):.2f}',(None,g['med']),' gmd',focus=t)
def medsplit_block():
    order=sorted(TEAMS,key=lambda t:(-MS[t]['ab'],MS[t]['be'],D.seed(t)))
    def nz(v):return f'<span class="sxv b{"" if v else " z"}">{v}</span>'
    rows=[]
    for t in order:
        m=MS[t]
        rows.append([nmb(t,''),f'<span class="sxv b">{_wr([m["ab"],m["be"],m["eq"]])}</span>',nz(len(m['wb'])),nz(len(m['la'])),
                     f'<span class="sxv b fm2 msx"><b{"" if m["oa"] else " class=z"}>{m["oa"]}</b><small class="wlb">{_wr([m["oaw"],m["oal"],m["oat"]])}</small></span>' if m['oa']
                     else '<span class="sxv b z">0</span>'])
    gs=[(g,t,k) for t in TEAMS for k in ('wb','la') for g in MS[t][k]]
    m=len(gs);gs.sort(key=lambda x:(-x[0]['w'],D.seed(x[1])));gs=gs[:LCAP];cnt=str(m) if m<=LCAP else f'{LCAP} of {m} shown'
    hd='<div class="gml gm2 gmh gmd"><span></span><span class="gtm"><span><span></span><span class="gnm"><em>Score</em><em>Median</em></span></span></span><b>Margin</b></div>'
    hdr='<div class="gml gm2 gmh gmd gmh-r" aria-hidden="true"><span></span><span class="gtm"><span><span></span><span class="gnm"><em>Score</em><em>Median</em></span></span></span><b>Margin</b></div>'
    return ('<div class="sxb sxb-msp">'+head('Median splits','Weeks above / below the league median; wins scored below it, losses scored above it, and opponents who scored above it')
            +table([('Team',''),('<i class="msf">vs median</i><i class="mss">vs med</i>','40px'),('<i class="msf">Won below</i><i class="mss">Won &lt;</i>','36px'),('<i class="msf">Lost above</i><i class="mss">Lost &gt;</i>','36px'),('<i class="msf">Opp above</i><i class="mss">Opp &gt;</i>','36px')],rows,'nsh nsm')+'</div>'
            +'<div class="sxb sxb-msg">'+head(f'Median-split games · {cnt}','Wins scored below the week\'s median and losses scored above it · winner on top · the median beside the split team\'s score · newest first · open a game for lineups')
            +('<div class="msghd">'+hd+(hdr if len(gs)>=2 else '')+'</div><div class="msg-grid">'+''.join(_msg(t,g,k) for g,t,k in gs)+'</div>' if gs else '<div class="tqnone">None yet</div>')+'</div>')
# ---------- 2026-11-30 league records + TD reliance (briefs NS-1 / NS-1b; Stats › Records, Stats › Stars; identical in both repos)
RC=D.records() if not PASTS else {}
TD=D.tdrel() if not PASTS else {}
RCL={'pfhi':'Most points for','pflo':'Fewest points for','pahi':'Most points against','palo':'Fewest points against'}
RCMAX=3   # pace rows shown per table, best would-be rank first
def _f2(v):return f'{v:,.2f}'
def _rcn(r):return f'<em class="rcn">{r}</em>'   # list rank: plain figure (a rank chip means a rank among current teams)
def _rcface():
    """a past manager's own face from his last past season's capture (history/raw/<y>/avatars.json.gz, by roster id), for the
    teams in the season lists only; none = the slot stays empty (.pav.nl). -> ({team: i}, css) (NS-1c)"""
    m={};css='';RCFV.clear();ts=sorted({r['team'] for L in (RC.get('season') or {}).values() for r in L} & set(D._PAV))
    for t in ts:
        y,rid=D._PAV[t]
        try:
            import gzip as _gz;u=_js.load(_gz.open(D._ROOT+f'history/raw/{y}/avatars.json.gz')).get(str(rid))
        except Exception:u=None
        if u and u.startswith('data:image/'):i=len(m);m[t]=i;RCFV.append(f'--rcpf-{i}:url({u})');css+=f'.nsr .sxnl .pav.rcpf-{i}{{background-image:var(--rcpf-{i})}}'
    return m,css
RCFV=[]   # the faces as custom properties on the Records panel (.sxp-rec): their bytes stay in the Stats chunk (a pane's <style> moves to the first-load page)
RCF,RCFCSS=_rcface()
def rcnm(t,r):
    pv=f'<i class="pav rcpf rcpf-{RCF[t]}" aria-hidden="true"></i>' if t in RCF else f'<i class="pav" data-avt="{e(t)}" aria-hidden="true"></i>'
    return f'<span class="sxnb"><span class="sxnl">{_rcn(r)}{pv}{nm(t)}</span></span>'
RCOLS=lambda first:[(first,''),('Season','44px'),('Total','80px')]
def _rcrow(r):return [rcnm(r['team'],r['rank']),f'<span class="sxv rcy">{r["year"]}</span>',f'<span class="sxv fm2 rct"><b>{_f2(r["tot"])}</b><i class="fma"><b>{r["avg"]:.2f}</b> /gm</i></span>']
def _chase(k,c):
    if not c:return ''
    hi=k.endswith('hi');rows=[]
    for r in c[:RCMAX]:
        nd=(f'+{_f2(r["need"])} in {r["left"]}' if hi else f'≤ {_f2(r["need"])} in {r["left"]}') if 'need' in r else f'in {r["left"]}'
        rows.append([rcnm(r['team'],r['wr']),'<span class="sxv"></span>',f'<span class="sxv fm2 rct"><b>{_f2(r["pace"])}</b><i class="fma">{nd}</i></span>'])
    more=f'<div class="rcmore">+{len(c)-RCMAX} more on pace for the top {D.REC_N}</div>' if len(c)>RCMAX else ''
    return table([(f'{RC["cy"]} pace · after Wk {RC["cg"]}',''),('','44px'),('For #1','80px')],rows,'nsr rcch')+more
def _wlab(y,w):return f'<span class="rcw"><b>Wk {w}</b><small>{y}</small></span>'
def _rcyr():
    d=RC['done'];return f'{d[0]}–{d[-1]}' if len(d)>1 else str(d[0])
def m_records():
    R=RC;o=[]
    if any(R['season'].values()):
        sub=f'Complete seasons {_rcyr()} · top {D.REC_N} of each'+(f' · {R["cy"]} pace under each list: points over the remaining games that would set the #1 mark' if R['chase'] and any(R['chase'].values()) else '')+(' · '+', '.join(map(str,R['note21']))+' was scored in whole points' if R['note21'] else '')
        o.append('<div class="sxb sxb-rhd">'+head('Season records',sub)+'</div>')
        ks=[k for k in ('pfhi','pflo','pahi','palo') if R['season'][k]]
        def blk(k):return head(RCL[k],'')+table(RCOLS('Team'),[_rcrow(r) for r in R['season'][k]],'nsr')+_chase(k,R['chase'].get(k) or [])
        for i in range(0,len(ks),2):o.append('<div class="rc2">'+''.join(f'<div class="sxb sxb-rc">{blk(k)}</div>' for k in ks[i:i+2])+'</div>')
    o.append('<div class="sxb sxb-rhd">'+head('Single-week records','Highest and lowest team scores, regular season · winner on top · the record score on the right · open a game for lineups')+'</div>')
    def wk(k,lab):
        x=[head(lab,'')]
        for g in R['week'][k]:
            a,sa,b,sb=(g['team'],g['pts'],g['opp'],g['opts']) if g['pts']>=g['opts'] else (g['opp'],g['opts'],g['team'],g['pts'])
            x.append(gmrow(g['w'],a,sa,b,sb,f'{g["pts"]:.2f}',wl=_wlab(g['year'],g['w']),cls=' rcg',year=g['year'],focus=g['team']))
        return ''.join(x)
    o.append('<div class="rc2">'+f'<div class="sxb sxb-rc">{wk("hi","Highest scores")}</div><div class="sxb sxb-rc">{wk("lo","Lowest scores")}</div></div>')
    return ''.join(o)
def td_block():
    if not TD:return ''
    tm=TD['teams'];order=sorted(TEAMS,key=lambda t:(tm[t]['rank'],D.seed(t)));mx=max(tm[t]['pct'] for t in TEAMS) or 1
    rows=[[nmb(t,hbar(tm[t]['pct'],mx,'am')),f'<span class="sxv">{tm[t]["pct"]:.1f}<small>%</small></span>',
           f'<span class="sxv b fm2"><b>{tm[t]["td"]:.2f}</b><i class="fma"><b>{tm[t]["tdw"]:.2f}</b> /wk</i></span>',
           f'<span class="sxv b fm2"><b>{tm[t]["rest"]:.2f}</b><i class="fma"><b>{tm[t]["restw"]:.2f}</b> /wk</i></span>'] for t in order]
    return ('<div class="sxb sxb-tdr">'+head('TD reliance',f"Share of starters' points that came from touchdowns · league {TD['pct']:.1f}%")
            +table([('Team',''),('TD %','46px'),('TD pts','64px'),('Non-TD','66px')],rows,'nst')+'</div>')
RCCSS=('.rcn{flex:none;min-width:10px;font-style:normal;font-family:var(--display);font-weight:700;font-size:14px;line-height:1;color:var(--text-dim);text-align:right;font-variant-numeric:tabular-nums}'
       '.rcw{display:flex;flex-direction:column;gap:3px;line-height:1}.rcw b{font-weight:600;color:inherit;white-space:nowrap}.rcw small{font-size:11px;color:var(--text-dim);font-variant-numeric:tabular-nums}'
       '.sxt>.sxr>span.sxv.rcy{color:var(--text-dim)}'
       '.sxt.rcch{margin-top:6px}.sxt.rcch>.sxr.sxhd{background:var(--row-divider);padding-top:3px;padding-bottom:3px}.rcch .fm2 .fma{color:var(--chalk)}'
       '.rcmore{padding:6px 0 0;font-size:11px;color:var(--text-dim)}'
       '.nst .fm2 .fma b{color:var(--text-dim)}'   # TD reliance: per-week lines dim, the TD % headline in --label (NS-1c, Nicklaus 2026-11-30 21:49 ET)
       '.nsr .sxnl .pav.nl{visibility:hidden}'   # a past manager with no face keeps the slot empty (the Paper Trail rule, repeated here)
       '@media (min-width:1100px){.rc2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 16px;align-items:start}}')
NSCSS=('.sxm.sosm .sxr>span.sox{display:grid;grid-template-columns:auto auto;justify-content:center;align-items:center;column-gap:3px;row-gap:5px;height:auto;background:none;border-radius:0}'
       '.sosm .sox .pav{display:block;flex:none;width:22px;height:22px;border-radius:50%;background-color:var(--deck-2);background-position:center;background-size:cover;background-repeat:no-repeat}'
       '.sosm .sox .ch{margin:0;font-family:var(--display);font-weight:700;font-style:normal}'
       '.sosm .sox .soa{grid-column:1 / -1;justify-self:center;font-family:var(--display);font-weight:600;font-size:13px;line-height:1;font-variant-numeric:tabular-nums;color:var(--chalk);text-box:trim-both cap alphabetic}'
       '.sxm.sosm .sxr:not(.sxhd){padding:8px 0}.sxm.sosm .sxr:not(.sxhd)+.sxr{box-shadow:inset 0 1px 0 var(--row-divider)}'
       '@media (max-width:1099px){.sxm.hmx.sosm:not(.tqgrid) .sxr{grid-template-columns:78px repeat(var(--n5),minmax(0,1fr)) 44px}.sxm.hmx.sosm.tqgrid .sxr{grid-template-columns:58px repeat(var(--n5),minmax(0,1fr)) 44px}.sosm .sxl{display:none!important}}'
       '@media (max-width:430px){.sosm .sox .pav{width:20px;height:20px}}'
       '@media (min-width:1100px){.sxm.hmx.sosm.sos1:not(.tqgrid) .sxr{grid-template-columns:220px repeat(var(--n),minmax(0,112px)) 60px}.sxm.hmx.sosm.tqgrid .sxr{grid-template-columns:58px repeat(var(--n),minmax(0,1fr)) 44px}.sosm.sos1 .sxr>span.sox{grid-template-columns:auto auto auto;column-gap:5px}.sosm.sos1:not(.tqgrid) .sox .soa{grid-column:auto;margin-left:3px;font-size:15px}.sosm .sox .pav{width:24px;height:24px}}'
       '.sxv.fm2{display:flex;flex-direction:column;align-items:flex-end;gap:7px;line-height:1}.fm2>b{font:inherit;text-box:trim-both cap alphabetic}.fm2 .fma{font-style:normal;font-family:var(--display);font-weight:600;font-size:11px;letter-spacing:.02em;color:var(--text-dim);white-space:nowrap;text-box:trim-both cap alphabetic}.fm2 .fma b{font-weight:600;font-size:13px;letter-spacing:0;color:var(--chalk)}'
       '.odnote.nsn{margin:10px 0 0;color:var(--text-dim)}.gnm{display:flex;flex:none;gap:8px;align-items:baseline}.gnm em{width:40px;text-align:right}@media (max-width:430px){.gml.gm2{grid-template-columns:30px minmax(0,1fr) 54px;gap:6px;font-size:13px}.gm2 .gnm{gap:6px}.gm2 .gnm em{width:38px}.gml.gm2.gmh{font-size:11px}}.gtm>span .gnm em.gbx{color:var(--text-dim)!important}.gtm>span+span .gnm em.gbx{color:var(--chalk)!important;font-weight:700}.gml.gmh{padding:0 0 6px;font-family:var(--display);font-weight:600;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--text-dim)}.gml.gmh .gtm>span .gnm em{font:inherit;color:inherit!important}.gml.gmh .gnm em{width:auto;min-width:40px}.gml.gmh>b{justify-self:end;font-weight:600;white-space:nowrap}'
       '.tqgn{display:flex;align-items:center;min-width:0;font-size:14px;font-weight:500;color:var(--chalk);line-height:1.25}.tqgn small{flex:none;width:34px;font-family:var(--display);font-weight:600;font-size:13px;color:var(--text-dim)}.tqgn .wl{flex:none}'
       '.fm2 small.wlb{font:600 11px/1 var(--display);letter-spacing:.04em;margin-right:-.04em;font-variant-numeric:tabular-nums;color:var(--steel);text-box:trim-both cap alphabetic}.fm2>b.z{color:var(--text-dim)}'
       '.nsm .sxhd i{font-style:normal}.nsm .sxhd .msf{display:none}@media (min-width:760px){.sxt.nsm{--cols:minmax(0,1fr) 62px 62px 62px 62px!important}.nsm .sxhd .msf{display:inline}.nsm .sxhd .mss{display:none}}'
       '.gml.gmd .gtm>span .gnm em.gbx{color:var(--text-dim)!important;font-weight:600}'
       '.tqcg{margin-top:8px}.tqcg+.tqnone{color:var(--text-dim)}.tqcg.tqce{margin-bottom:0}')
MODS=[('pos','Positions',None),('odds','Odds',m_odds),*([('drf','Draft',m_draft)] if 'pick' in next(iter(PS['teams'].values())) else []),*([('frm','Form',m_form)] if FM['rows'] else []),('sch','Schedules',m_sched),('ew','Every week',m_everyweek),('trd','Trades',m_trades),('lu','Lineups',m_lineups),('prj','Projections',m_proj),
      ('mg','Margins',m_close),*([('pt','Prime time',m_prime)] if SWL['of'] else []),('cs','Consistency',m_cons),('st','Stars',lambda:m_stars()+td_block()),('yo','Age',m_youth),('rk','Ranks',m_heat),('by','Byes',m_byes),('hr','Home / Road',m_homeroad),*([('rec','Records',m_records)] if RC else [])]
if NOW>14:MODS=[m for m in MODS if m[0]!='by']  # regular season over: no byes ahead
# SIM-1b (2026-12-02): a settled season has no odds to show: no Odds (or Draft order odds) section; same test as rebuild.py / th_build.py SIM_SETTLED
# SIM-2 (2026-12-03): settled = a past season OR the regular season complete (completed weeks >= 14; G = sx_data.G = len(WK) = data_block.js const G)
SIM_SETTLED=_dt_os.environ.get('DT_PAST')=='1' or G>=14 or _dt_os.environ.get('DT_SETTLED')=='1'  # DT_SETTLED=1: QA preview of the settled state (never set in CI)
if SIM_SETTLED:MODS=[m for m in MODS if m[0] not in ('odds','drf')]
SX_GROUPS=(
    ('Roster',('pos','st','yo','hr','by')),
    ('Team',('odds','drf','frm','rk','cs','prj')),
    ('Results',('sch','ew','mg','pt','rec')),
    ('Moves',('lu','trd')),
)
def build():
    mod_map={k:lab for k,lab,_ in MODS}
    all_gk=[k for _,ks in SX_GROUPS for k in ks]
    assert len(all_gk)==len(set(all_gk)),'SX_GROUPS duplicate key'
    grp_of={};grps=[]
    for gname,ks in SX_GROUPS:
        items=[(k,mod_map[k]) for k in ks if k in mod_map]
        if not items:continue
        gslug=gname.lower()
        for k,_ in items:grp_of[k]=(gname,gslug)
        grps.append((gname,gslug,items))
    assert set(grp_of)==set(mod_map),f'SX_GROUPS mismatch: {set(mod_map)-set(grp_of)}'
    radios=''.join(f'<input type="radio" name="sxs" id="sx-{k}" class="lr"{" checked" if i==0 else ""}>' for i,(k,_,_) in enumerate(MODS))
    cur=''.join(f'<span class="sxsv sxsv-{k}"><b class="sxpk-n">{lab}</b><em class="sxpk-t">{grp_of[k][0]}</em></span>' for k,lab,_ in MODS)
    ghtml=''.join(f'<div class="sxg sxg-{gslug}"><div class="sxg-h" aria-hidden="true"><span>{gname}</span></div><div class="sxg-k" data-n="{len(items)}">'+''.join(f'<label for="sx-{k}">{lab}</label>' for k,lab in items)+'</div></div>' for gname,gslug,items in grps)
    pk=f'<details class="sxpk"><summary class="sxpk-b"><span class="sxpk-btn"><span class="sxpk-cur">{cur}</span><svg class="sxpk-cv" viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span></summary><div class="sxpk-g" role="group" aria-label="Stats sections">{ghtml}</div></details>'
    nav='<div class="lbc sxnav" role="tablist" aria-label="Stats">'+''.join(f'<label for="sx-{k}">{lab}</label>' for k,lab,_ in MODS)+'</div>'
    pans=''.join(f'<div class="sxp sxp-{k}"'+(f' style="{";".join(RCFV)}"' if k=='rec' and RCFV else '')+'>'+('POS_SECTION' if f is None else f'<section class="sxc">{f()}</section>')+'</div>' for k,_,f in MODS)
    scr=('<script>(function(){if(window.__nv2)return;window.__nv2=1;'
         'document.addEventListener("click",function(e){'
         'var l=e.target&&e.target.closest&&e.target.closest(".pane-sx .sxpk .sxg-k label");'
         'if(l){var d=l.closest("details.sxpk");if(d)setTimeout(function(){d.open=false},0);return}'
         'var o=document.querySelector(".pane-sx details.sxpk[open]");'
         'if(o&&!o.contains(e.target))o.open=false});'
         'document.addEventListener("keydown",function(e){'
         'if(e.key!=="Escape")return;'
         'var o=document.querySelector(".pane-sx details.sxpk[open]");'
         'if(!o)return;o.open=false;var s=o.querySelector("summary");if(s)s.focus()});'
         'document.addEventListener("toggle",function(e){'
         'if(e.target&&e.target.matches&&e.target.matches(".pane-sx details.sxpk")&&e.target.open&&window.keySnap)requestAnimationFrame(window.keySnap)},true)'
         '})()</script>')
    css='.sxc>.sxb:first-child>.sxh:first-child{margin-top:4px}.sxc>.sxb:first-child>.sxh:first-child b{font-size:22px;letter-spacing:.05em}.gmh-r{display:none}@media(max-width:1099.98px){.sxb,.sxhdr,.trgrid,.msghd,.msg-grid{display:contents}}'
    css+=''.join(f'#sx-{k}:checked~.sxnav label[for="sx-{k}"],#sx-{k}:checked~.sxpk .sxg-k label[for="sx-{k}"]{{background:var(--chalk);color:var(--ink);border-color:var(--chalk)}}#sx-{k}:checked~.sxpk .sxsv-{k}{{display:flex}}#sx-{k}:checked~.sxpk .sxg-{grp_of[k][1]} .sxg-h{{color:var(--sxg-on)}}#sx-{k}:checked~.sxpk .sxg-{grp_of[k][1]} .sxg-h::after{{background:var(--sxg-on-line)}}#sx-{k}:checked~.sxp-{k}{{display:block}}' for k,_,_ in MODS)
    css+=NSCSS+(RCCSS+RCFCSS if RC or TD else '')+HXCSS+'.ssm{position:relative}.ssm .mx[data-w]{cursor:pointer;-webkit-tap-highlight-color:transparent}.ssm .mx.on{box-shadow:inset 0 0 0 1.5px var(--chalk)}.ssb{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:center;column-gap:14px;height:58px;margin:0 0 10px;padding:0 12px 0 14px;box-sizing:border-box;border-radius:8px;background:var(--ink);box-shadow:inset 0 0 0 1px var(--line)}.ssb.on{box-shadow:inset 0 0 0 1px var(--line-strong)}.ssb .ssh{grid-column:1/-1;text-align:center;font-size:12.5px;font-weight:500;color:var(--text-dim)}.ssb .ssn,.ssb .ssw,.ssb .ssd{display:none}.ssb.on .ssh{display:none}.ssb.on .ssn,.ssb.on .ssw{display:flex}.ssb.on .ssd{display:inline-flex}.ssn{flex-direction:column;gap:4px;min-width:0}.ssn>*{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.ssa{font-size:14.5px;font-weight:600;line-height:1.15;color:var(--chalk)}.ssn .sso{font-size:12px;font-weight:500;line-height:1.2;color:var(--steel);white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}.ssw{flex-direction:column;align-items:center;gap:4px}.ssw small{font-size:11px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;line-height:1;color:var(--text-dim)}.ssv{display:flex;align-items:baseline;gap:6px;font-family:var(--display);font-weight:700;font-variant-numeric:tabular-nums;line-height:1}.ssv i{font-style:normal}.ss0{font-size:16px;color:var(--steel)}.ssr{font-size:13px;color:var(--text-dim)}.ss1{font-size:20px;color:var(--chalk)}.ssb.own .ssr{display:none}.ssd{align-items:center;justify-content:center;min-width:46px;height:28px;padding:0 8px;box-sizing:border-box;border-radius:7px;font-family:var(--display);font-weight:700;font-size:15px;font-variant-numeric:tabular-nums;line-height:1;background:var(--frame);color:var(--steel)}.ssb.up .ssd{background:var(--frame);color:var(--win)}.ssb.dn .ssd{background:var(--frame);color:var(--loss)}.ssb.own .ssd{background:var(--frame);color:var(--label);font-family:var(--body);font-weight:600;font-size:11px;letter-spacing:.06em;text-transform:uppercase}.ewm{position:relative}.ewm .mx[data-w]{cursor:pointer;-webkit-tap-highlight-color:transparent}.ewm .mx.on{box-shadow:inset 0 0 0 1.5px var(--chalk)}.ewb{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;column-gap:12px;height:42px;margin:0 0 10px;padding:0 12px;box-sizing:border-box;border-radius:8px;background:var(--ink);box-shadow:inset 0 0 0 1px var(--line);font-size:13.5px;font-weight:600;line-height:1.2;color:var(--label)}.ewb .ewa,.ewb .ewo{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.ewb .ewa{text-align:right}.ewb .ewo{text-align:left}.ewb .ewr{font-weight:500;font-size:12.5px;color:var(--text-dim);white-space:nowrap}.ewb.on{box-shadow:inset 0 0 0 1px var(--line-strong);color:var(--chalk)}.ewb.on .ewr{font-family:var(--display);font-weight:700;font-size:19px;letter-spacing:.02em;font-variant-numeric:tabular-nums;color:var(--chalk)}.sxm .sxr>span.ewd{background:var(--line-strong);opacity:.55}.ewl .sxr>span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}.ewl .sxr>span:nth-child(2){text-align:center}'+('.bnl .bnt{display:flex;flex-direction:column;gap:3px;white-space:nowrap;overflow:visible}'
      '.bnl .bop{font-size:11.5px;font-weight:500;color:var(--steel)}.bnl .bop em{font-style:normal;font-family:var(--display);font-weight:700;color:var(--label);margin:0 1px}'
      '.bnl .bop em{display:inline-flex;align-items:center;justify-content:center;width:20px;height:16px;padding-bottom:1px;box-sizing:border-box;margin:0 4px 0 3px;border-radius:3px;background:rgba(238,240,244,.08);font-size:11px;vertical-align:1px}'
      '.bnl .bop em.gold{color:#e8c15a;background:rgba(232,193,90,.14)}.bnl .bop em.g{color:var(--win);background:rgba(63,214,155,.12)}.bnl .bop em.b{color:#ff8a9a;background:rgba(255,93,115,.12)}'
      '.hm.r1{box-shadow:inset 0 0 0 1.5px #e8c15a}.hm.hm-last{box-shadow:inset 0 0 0 1.5px rgba(255,93,115,.85)}')
    return radios+pk+nav+pans+scr,css
if __name__=='__main__':
    h,c=build();open(P+'sx_section.html','w',encoding='utf-8').write(h);open(P+'sx_css.css','w',encoding='utf-8').write(c);print(len(h))
