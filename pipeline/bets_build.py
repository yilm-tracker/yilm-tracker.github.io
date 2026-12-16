import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
# BETS tab (Game Day, after Playoffs; brief BT-1, 2026-12-15). Identical file in both trackers; it builds only when
# pipeline/bets.json exists (BBP), so YILM builds nothing and its output is unchanged (the Team Hub › Draft pattern).
# bets.json: the league's season-long side bets (schema in its own "_doc" lines). DT_BETS=<path> reads another file
# (local QA fixtures only). Tracking, no new pulls:
#   pvp 'pts'  = pull_pts.json (league scoring; every fantasy-position player with a game in weeks 1..D, rostered or not;
#                D = the last completed regular-season week the weekly pull read, capped at 14). Weeks 15-17 are not in
#                any committed file for an unrostered player, so a range past D shows "through Wk D".
#   pvp <stat> = nfl_wk.json.gz via nflx (same weeks 1..D), e.g. 'rec' (catches).
#   title/cond = finals.py (seeds, reached, finals) over po_actual.json and data_block.js H.
# A bet that cannot be computed is shown as a text bet (status Open) + one WARNING on stderr; never fatal.
# Writes bets_section.html (panel + fitter script) and bets_css.css (Classic; the retro look is retro/theme.css "Bets").
import json,html,re,os,sys
P=__DTP__
e=html.escape
sys.path.insert(0,P)
SRC=os.environ.get('DT_BETS') or P+'bets.json'
def W(m):print('WARNING bets: '+m,file=sys.stderr)
NFLN={'ARI':'Cardinals','ATL':'Falcons','BAL':'Ravens','BUF':'Bills','CAR':'Panthers','CHI':'Bears','CIN':'Bengals','CLE':'Browns',
 'DAL':'Cowboys','DEN':'Broncos','DET':'Lions','GB':'Packers','HOU':'Texans','IND':'Colts','JAX':'Jaguars','KC':'Chiefs','LV':'Raiders',
 'LAC':'Chargers','LAR':'Rams','MIA':'Dolphins','MIN':'Vikings','NE':'Patriots','NO':'Saints','NYG':'Giants','NYJ':'Jets','PHI':'Eagles',
 'PIT':'Steelers','SF':'49ers','SEA':'Seahawks','TB':'Buccaneers','TEN':'Titans','WAS':'Commanders'}
# NFL divisions (current alignment; division bets, BT-1f)
DIVS={'AFC East':('BUF','MIA','NE','NYJ'),'AFC North':('BAL','CIN','CLE','PIT'),'AFC South':('HOU','IND','JAX','TEN'),'AFC West':('DEN','KC','LV','LAC'),
 'NFC East':('DAL','NYG','PHI','WAS'),'NFC North':('CHI','DET','GB','MIN'),'NFC South':('ATL','CAR','NO','TB'),'NFC West':('ARI','LAR','SF','SEA')}
def ordn(n):return f'{n}{"th" if 10<=n%100<=20 else {1:"st",2:"nd",3:"rd"}.get(n%10,"th")}'
def divtable(nfl,cov,div):
    """{team: [w, l, t, place str]} for a division over weeks 1..cov (ESPN finals in bets_pts.json 'nfl'). Place = rank by win %
    (a tie = half a win); teams level on win % share it ("T-2nd"); no NFL tiebreakers."""
    R={t:[0,0,0] for t in DIVS[div]}
    for w in range(1,cov+1):
        for a,h,sa,sh in nfl.get(str(w)) or []:
            for t,me,them in ((a,sa,sh),(h,sh,sa)):
                if t in R:R[t][0 if me>them else 1 if me<them else 2]+=1
    pct={t:((r[0]+r[2]/2)/sum(r) if sum(r) else 0) for t,r in R.items()}
    out={}
    for t,r in R.items():
        pl=1+sum(pct[u]>pct[t]+1e-12 for u in R);sh=sum(abs(pct[u]-pct[t])<1e-12 for u in R)>1
        out[t]=r+[('T-' if sh else '')+ordn(pl),pl,('T-' if sh else '')+str(pl)]
    return out
def rec_s(r):return f'{r[0]}-{r[1]}'+(f'-{r[2]}' if r[2] else '')
MLAB={'pts':('Points','pts'),'rec':('Catches','rec'),'rec_yd':('Receiving yards','yds'),'rush_yd':('Rushing yards','yds'),
 'pass_yd':('Passing yards','yds'),'rec_td':('Receiving TDs','TD'),'rush_td':('Rushing TDs','TD'),'pass_td':('Passing TDs','TD'),
 'rec_tgt':('Targets','tgt')}
def J(f,d=None):
    try:return json.load(open(P+f,encoding='utf-8'))
    except Exception:return d
def build():
    if not os.path.exists(SRC):return None
    try:B=json.load(open(SRC,encoding='utf-8'))
    except Exception as x:W(f'{SRC} unreadable ({x}); no Bets tab');return None
    bets=[b for b in (B.get('bets') or []) if isinstance(b,dict)]
    OWN=J('owners.json',{}) or {}
    import ast
    try:PSN=ast.literal_eval(re.search(r'^PSN=(\{.*?\})',open(P+'pos/build_pos.py',encoding='utf-8').read(),re.M).group(1))
    except Exception:PSN={}
    BAB={'Calves of Destiny':'Calves','Electric Boogaloos':'Boogaloos','Chop Wood, Carry Water':'Chop Wood'}  # mu_build._BAB (approved bracket forms)
    PTS=J('pull_pts.json',{}) or {}
    META=(J('pull8.json',{}) or {}).get('META') or {}
    HM=(J('hist.json',{}) or {}).get('m') or {}
    try:H=json.loads(re.search(r'const H=(.*?);\n',open(P+'data_block.js',encoding='utf-8').read()).group(1))
    except Exception:H=[]
    D=max((len(v[2]) for v in PTS.values()),default=0)
    try:import finals as F;SE=F.seeds(P,H,True) if H else {};RE=F.reached(P);FI=F.finals(P,H) if H else {}
    except Exception as x:W(f'finals unavailable ({x})');SE,RE,FI={},{},{}
    try:A=json.load(open(P+'po_actual.json',encoding='utf-8'));RN={int(k):v for k,v in (J('cmp_extra.json',{}) or {})['rn'].items()}
    except Exception:A,RN={},{}
    SHORT={t:PSN.get(t) or BAB.get(t) for t in OWN}
    def player(pk):
        pid=str(pk.get('player'));m=META.get(pid) or []
        nm=pk.get('name') or (m[0] if m else None) or (HM.get(pid) or [None,None])[1]
        pos=pk.get('pos') or (m[1] if len(m)>1 else None) or (HM.get(pid) or [None])[0] or (PTS.get(pid) or [None])[0]
        nfl=pk.get('nfl') or (m[2] if len(m)>2 else None) or (PTS.get(pid) or [None,None])[1]
        return pid,nm,pos,nfl
    # weeks after the regular season: bets_pts.json (bets_pull.mjs, BT-1d): {done, w: {week: {pid: [pts, gp, {stat: v}]}}};
    # it continues weeks 1..D only when D is the full regular season (14), so a gap can never be counted as a week
    BP=J('bets_pts.json',{}) or {}
    BW={int(w):m for w,m in (BP.get('w') or {}).items()} if D>=14 else {}
    BD=int(BP.get('done') or 0) if (D>=14 and BW) else 0
    NFLS=BP.get('nfl') or {};NCOV=int(BP.get('nfl_done') or 0)   # ESPN final scores (division bets, BT-1f)
    def metric(pid,key,w0,w1):
        """(total, games, last week covered) or None. Weeks 1..D from pull_pts.json / nfl_wk.json.gz, 15..BD from bets_pts.json."""
        last=min(w1,max(D,BD))
        xw=[(w,BW[w].get(pid)) for w in sorted(BW) if w0<=w<=min(w1,BD)]   # [pts, gp, {stat: v}] or None (no stat line that week)
        if key=='pts':
            v=PTS.get(pid)
            xs=[x for x in v[2][w0-1:min(w1,len(v[2]))] if x is not None] if v else []   # pull_pts lists players with a game only
            xs+=[r[0] for _,r in xw if r and r[1]]
            return (round(sum(xs),2),len(xs),last)
        import nflx
        ws=[w for w in nflx.weeks() if w0<=w<=min(w1,D)]   # weeks 1..D only (nfl_wk.json.gz runs to 17 since PS-4d; 15+ come from bets_pts.json)
        if not ws and not xw:return None
        t=g=0
        for w in ws:
            l=nflx.line(w,pid)
            if l and (nflx.stat(l,'gp') or 0)>0:t+=nflx.stat(l,key);g+=1
        for _,r in xw:
            if r and r[1]:t+=(r[2] or {}).get(key,0);g+=1
        return (t,g,max([*ws,*(w for w,_ in xw),last]) if xw else max(ws))
    def state(b):
        """(status, winner side or None, figures or None, note, last week)"""
        k=b.get('kind','text');S=b['sides'];st=b.get('status')
        if st in ('settled','void','open'):
            wn=b.get('winner') if st=='settled' else None
            fig=last=None
            if k in ('pvp','div'):
                try:_,_,fig,_,last=state(dict(b,status=None))
                except Exception:pass
            return st,wn if wn in (0,1) else None,fig,b.get('note',''),last
        if k=='pvp':
            key=b.get('metric','pts');w0,w1=(b.get('weeks') or [1,17])[:2]
            fig=[]
            for s in S:
                pk=s.get('pick') or {}
                if 'player' not in pk:raise ValueError('pvp side without a player')
                r=metric(str(pk['player']),key,w0,w1)
                if r is None:raise ValueError(f'no data for {key}')
                fig.append(r)
            last=min(f[2] for f in fig);done=last>=w1
            a,c=fig[0][0],fig[1][0];lo=b.get('lower')
            lead=None if abs(a-c)<1e-9 else (0 if (a<c if lo else a>c) else 1)
            return ('settled' if done else 'open'),lead,fig,b.get('note',''),last
        if k=='title':
            t=b['team']
            if t not in SE and t not in FI:raise ValueError(f'unknown team {t}')
            sh=SHORT.get(t) or t
            if FI:
                if FI.get(t,[0])[0]==1:return 'settled',0,None,'Won the title',None
                return 'settled',1,None,(f'Finished {FI[t][0]}{"st" if FI[t][0]==1 else "nd" if FI[t][0]==2 else "rd" if FI[t][0]==3 else "th"} · {FI[t][1].lower()}' if t in FI else ''),None
            if t in RE and RE[t][1]:return 'settled',1,None,f'Out in the {RE[t][0].lower()}',None
            sd=SE.get(t)
            if sd and sd[1]=='Missed':return 'settled',1,None,'Missed the playoffs',None
            if sd:return 'open',None,None,f'Seed {sd[0]} · {sd[1].lower()} · alive',None
            return 'open',None,None,b.get('note',''),None
        if k=='cond':
            a,c=b['game'][:2]
            for t in (a,c):
                if t not in SE and t not in FI:raise ValueError(f'unknown team {t}')
            for t in (a,c):
                if (SE.get(t) or [0,''])[1]=='Missed':return 'void',None,None,f'Void: {SHORT.get(t) or t} missed the playoffs',None
            RI={v:k2 for k2,v in RN.items()}
            for m in (A.get('bracket') or []):
                if m.get('p') not in (None,1):continue
                if {m.get('t1'),m.get('t2')}=={RI.get(a),RI.get(c)} and m.get('w'):
                    wt=RN.get(m['w']);sd=next((i for i,s in enumerate(S) if wt in s.get('owners',[])),None)
                    return 'settled',sd,None,f'{SHORT.get(wt) or wt} won the meeting',None
            for t in (a,c):
                if (t in RE and RE[t][1]) or FI:return 'void',None,None,f'Void: {SHORT.get(t) or t} out before they met' if not FI else 'Void: they did not meet',None
            return 'open',None,None,'Decided if they meet in the bracket',None
        if k=='div':
            dv=b.get('div');A2,B2=[(x.get('pick') or {}).get('nfl') for x in S]
            if dv not in DIVS or A2 not in DIVS[dv] or B2 not in DIVS[dv]:raise ValueError(f'division bet needs two {dv} teams')
            if not NFLS:return 'open',None,None,b.get('note',''),None   # no ESPN scores yet (before the first CI pull): a text bet
            w1=(b.get('weeks') or [1,18])[1];cov=min(NCOV,w1)
            T=divtable(NFLS,cov,dv);fa,fb=T[A2],T[B2]
            fig=[{'place':fa[3],'rec':rec_s(fa),'div':dv,'tab':T,'picks':(A2,B2),'cov':cov},{'place':fb[3],'rec':rec_s(fb),'div':dv}]
            nm=lambda t:NFLN.get(t,t)
            if fa[4]!=fb[4]:
                ld=0 if fa[4]<fb[4] else 1;lt=(A2,B2)[ld]
                if cov>=w1:return 'settled',ld,fig,f'{nm(lt)} finished above: {T[lt][3]} v {(fb,fa)[ld][3]}',cov
                return 'open',None,fig,f'{nm(lt)} ahead: {T[lt][3]} v {(fb,fa)[ld][3]}',cov
            if cov>=w1:return 'open',None,fig,'Level on record: NFL tiebreakers decide',cov
            return 'open',None,fig,f'Level: both {fa[3]}',cov
        return 'open',None,None,b.get('note',''),None
    def state2(b):
        st=state(b);n=b.get('note','')
        return st if (not n or st[3]==n or n in (st[3] or '')) else (st[0],st[1],st[2],' · '.join(x for x in (n,st[3]) if x),st[4])
    def rider(r):
        """(status, text, reason) of a rider (BT-1c): a condition on its parent bet, shown inside the parent's block.
        kind 'cond': game [A, B]; triggered if A knocks B out in the winners bracket, not triggered if B beats A, void if they
        cannot meet. status override: 'open' | 'triggered' | 'not' | 'void' (with an optional 'reason')."""
        st=r.get('status');why=r.get('reason','')
        if st in ('open','triggered','not','void'):
            return st,why or {'open':'Decided if they meet in the bracket','triggered':'','not':'','void':''}[st]
        if r.get('kind','cond')!='cond':return 'open',why
        a,c=r['game'][:2]
        for t in (a,c):
            if t not in SE and t not in FI:raise ValueError(f'unknown team {t}')
        for t in (a,c):
            if (SE.get(t) or [0,''])[1]=='Missed':return 'void',f'{SHORT.get(t) or t} missed the playoffs'
        RI={v:k2 for k2,v in RN.items()}
        for m in (A.get('bracket') or []):
            if m.get('p') not in (None,1):continue
            if {m.get('t1'),m.get('t2')}=={RI.get(a),RI.get(c)} and m.get('w'):
                wt=RN.get(m['w']);return ('triggered',f'{SHORT.get(a) or a} won the meeting') if wt==a else ('not',f'{SHORT.get(c) or c} won the meeting')
        for t in (a,c):
            if t in RE and RE[t][1]:return 'void',f'{SHORT.get(t) or t} out before they met'
        if FI:return 'void','They did not meet'
        return 'open','Decided if they meet in the bracket'
    RLAB={'open':'Open','triggered':'Triggered','not':'Not triggered','void':'Void'}
    def riders(b):
        out=[]
        for j,r in enumerate(b.get('riders') or []):
            try:st,why=rider(r)
            except Exception as x:W(f'bet {b.get("id")} rider {j+1}: {x}; shown as open');st,why='open',''
            out.append((st,r.get('title',''),why))
        return out
    rows=[]
    for i,b in enumerate(bets):
        try:
            if len(b.get('sides') or [])!=2:raise ValueError('needs two sides')
            for s in b['sides']:
                for t in s.get('owners') or []:
                    if t not in OWN:raise ValueError(f'unknown team {t}')
            st=state2(b)
        except Exception as x:
            W(f'bet {b.get("id",i+1)}: {x}; shown as a text bet');st=('open',None,None,b.get('note',''),None);b=dict(b,kind='text')
        rows.append((b,st))
    ORD={'open':0,'settled':1,'void':2}
    rows.sort(key=lambda r:(ORD.get(r[1][0],0),r[0].get('id',0)))
    def head(t):
        ab=SHORT.get(t);ow=OWN.get(t,'')
        return (f'<div class="bhd"><i class="pav" data-avt="{e(t)}" aria-hidden="true"></i><span class="bhx">'
                f'<b class="bhn" data-f="{e(t)}"{f" data-ab=\"{e(ab)}\"" if ab else ""}>{e(t)}</b>'
                f'<small class="bow">{e(ow)}</small></span></div>')
    def pick(b,s,i,chip=''):
        pk=s.get('pick') or {}
        r=pick0(b,s,i)
        return r.replace('</div>',chip+'</div>',1) if (r and chip) else r
    def pick0(b,s,i):
        pk=s.get('pick') or {}
        if b.get('kind')=='pvp' and 'player' in pk:
            pid,nm,pos,nfl=player(pk);nm=nm or pid
            pa=nm.split(' ');sh=(pa[0][0]+'. '+' '.join(pa[1:])) if len(pa)>1 else nm
            return (f'<div class="bpk bpl"><i class="pz p-{e((pos or "").lower())}"><b>{e(pos or "")}<i class="btbl"></i></b></i><b class="bpn" data-f="{e(nm)}" data-s="{e(sh)}"{f' data-ps="{e(pid)}" role="button" tabindex="0" aria-label="Open {e(nm)}"' if pid and pid!=nm else ""}>{e(nm)}</b>'
                    +(f'<em class="nfl n-{e(nfl)}"><span class="ct">{e(nfl)}</span></em>' if nfl else '')+'</div>')
        if 'nfl' in pk:
            t=pk['nfl'];return f'<div class="bpk"><em class="nfl n-{e(t)}"><span class="ct">{e(t)}</span></em><b class="bpn" data-f="{e(NFLN.get(t,t))}">{e(NFLN.get(t,t))}</b></div>'
        if 'team' in pk:
            t=pk['team'];return f'<div class="bpk"><i class="pav" data-avt="{e(t)}" aria-hidden="true"></i><b class="bpn" data-f="{e(t)}">{e(t)}</b></div>'
        if 'text' in pk:return f'<div class="bpk"><b class="bpn" data-f="{e(pk["text"])}">{e(pk["text"])}</b></div>'
        return ''
    def kindlab(b):
        k=b.get('kind','text')
        if k=='pvp':
            lab=MLAB.get(b.get('metric','pts'),(b.get('metric','pts'),''))[0];w0,w1=(b.get('weeks') or [1,17])[:2]
            return f'{lab} · Wk {w0}–{w1}'
        if k=='div':
            w0,w1=(b.get('weeks') or [1,18])[:2];return f'{b.get("div","Division")} · Wk\u00a0{w0}\u2013{w1}'
        if k=='title':   # BT-2: the strip names what is tracked (the playoff weeks the title is decided in)
            w0,w1=(b.get('weeks') or [15,17])[:2];return f'Title · Playoffs Wk\u00a0{w0}\u2013{w1}'
        return b.get('label') or {'cond':'Playoff game','text':'Side bet'}.get(k,'Side bet')   # BT-2: optional 'label' = the bet's subject
    def sur(b,i):
        pk=b['sides'][i].get('pick') or {};nm=player(pk)[1] or ''
        return nm.split(' ')[-1] if nm else ('Side '+'AB'[i])
    def divblock(b,fig,wn):
        """Division bets (BT-1g / BT-1h): the whole division in place order under the picks; the Playoffs › Final placings
        list (head line, plain place figures) with zebra rows. Picked teams --chalk, the others --text-dim (logos dimmed)."""
        T=fig[0]['tab'];pk=fig[0]['picks'];dv=fig[0]['div']
        ordr=sorted(T,key=lambda t:(T[t][4],-(T[t][0]+T[t][2]/2),T[t][1],t))
        rw=[]
        for t in ordr:
            r=T[t];cl='bdk' if t in pk else 'bdo'   # settled: no mark in the table (the WON chip is the result, BT-1h)
            rw.append(f'<div class="bdr {cl}" role="listitem" aria-label="{e(r[3])}, {e(NFLN.get(t,t))}, {rec_s(r)}">'
                      f'<b class="bdp" aria-hidden="true">{r[5]}</b><em class="nfl n-{e(t)}" aria-hidden="true"><span class="ct">{e(t)}</span></em>'
                      f'<span class="bdn" aria-hidden="true">{e(NFLN.get(t,t))}</span><span class="bdw" aria-hidden="true">{rec_s(r)}</span></div>')
        return (f'<div class="bdv" role="list" aria-label="{e(dv)} standings, weeks 1 to {fig[0]["cov"]}">'
                f'<div class="bdh" aria-hidden="true"><span>Team</span><span>W-L</span></div>'
                f'<div class="bdgr" aria-hidden="true"><b class="bdp">T-2</b><span class="bdn">Commanders</span><span class="bdw">10-6-1</span></div>'
                +''.join(rw)+'</div>')
    out=[]
    for b,(st,wn,fig,note,last) in rows:
        S=b['sides'];k=b.get('kind','text');key=b.get('metric','pts')
        fmt=(lambda v:f'{v:.1f}') if key=='pts' else (lambda v:f'{v:g}')
        lab={'open':('Through Wk\u00a0%d'%last if (fig and last) else 'Open'),'settled':'Settled','void':'Void'}[st]
        chp={'open':'Open','settled':'Settled','void':'Void'}[st]   # BT-2: the strip's status chip
        cov=('Through Wk\u00a0%d'%last) if (st=='open' and fig and last) else ''   # coverage words left of the chip
        lead=bool(note) and note!=(b.get('note') or '')   # BT-2: the note line states the lead / result (computed), not a plain note
        if fig and k=='pvp' and st in ('open','settled') and not b.get('status'):   # the lead / result in words (BT-1b item 5)
            d=abs(fig[0][0]-fig[1][0])
            w=(f'{sur(b,wn)} leads by {fmt(d)}' if st=='open' else f'{sur(b,wn)} won by {fmt(d)}') if wn is not None else f'Level at {fmt(fig[0][0])}'
            note=' · '.join(x for x in (note,w) if x);lead=True
        cells=[]
        for i,s in enumerate(S):
            win=(wn==i) and st=='settled'
            chip='<i class="btw" data-k="won" role="img" aria-label="Won"><b>Won<i class="btbl"></i></b></i>' if win else ''
            ow=', '.join(s.get('owners') or [])
            cells.append(f'<div class="bcl bc{i} bb1" role="group" aria-label="Side {"AB"[i]}: {e(ow)}">'+''.join(head(t) for t in s.get('owners') or [])+'</div>')
            cells.append(f'<div class="bcl bc{i} bb2 brl" aria-hidden="true"><i></i><em>Pick</em></div>')
            cells.append(f'<div class="bcl bc{i} bb3">{pick(b,s,i,chip)}</div>')
            if fig and k=='div':pass   # division bets: the standings table under the picks (divblock), no figure row (BT-1g)
            elif fig:
                t,g,_=fig[i];u=MLAB.get(key,(key,key))[1];val=fmt(t)
                cells.append(f'<div class="bcl bc{i} bb4 bfg{" win" if win else ""}"><b data-l="{val[0]}" data-r="{val[-1]}">{val}</b><span class="bfu">{e(u)} · {g}\u00a0GP</span></div>')
        aria=f'Bet {b.get("id","")}: {b.get("title","")}. {lab}'+(f'. {note}' if note else '')
        RD=riders(b)
        def rchip(rs):   # BT-2b: the rider's state is the strip chip (Open / Void / Triggered); Not triggered stays a quiet word
            if rs=='not':return f'<span>{RLAB[rs]}</span>'
            return f'<i class="btw bsc bsc-{rs}" data-k="{rs}" role="img" aria-label="{RLAB[rs]}"><b>{RLAB[rs]}<i class="btbl"></i></b></i>'
        rdh=''.join(f'<div class="brxd brxd-{rs}" role="group" aria-label="Rider: {e(rt)}. {RLAB[rs]}{". "+e(rw) if rw else ""}"><div class="brxh"><em>Rider</em>{rchip(rs)}</div>'
                    f'<p class="brxt">{e(rt)}</p>{f"<p class=\"brxr\">{RLAB[rs]}: {e(rw)}</p>" if rw else ""}</div>' for rs,rt,rw in RD)
        dvh=divblock(b,fig,wn if st=='settled' else None) if (fig and k=='div') else ''
        # BT-2 stake row: every bet, after the picks / figures / table and before any rider. 'stake' (words, as written) > 'amt'
        # (number -> "$50") > "TBD" (--text-dim). 'paid': true adds a quiet "· Paid".
        amt=b.get('amt');sk=b.get('stake')
        if not sk and isinstance(amt,(int,float)) and not isinstance(amt,bool):sk=f'${amt:,.0f}' if float(amt).is_integer() else f'${amt:,.2f}'
        skh=(f'<div class="bsk{" bskt" if dvh else ""}" role="group" aria-label="Stake: {e(sk) if sk else "to be decided"}{", paid" if b.get("paid") else ""}">'
             f'<em aria-hidden="true">Stake</em><p aria-hidden="true">{f"<span>{e(sk)}</span>" if sk else "<span class=\"bsk0\">TBD</span>"}'
             f'{"<span class=\"bskp\"> · Paid</span>" if b.get("paid") else ""}</p></div>')
        last_txt=(RD[-1][2] or RD[-1][1]) if RD else ((sk or 'TBD')+(' · Paid' if b.get('paid') else ''))
        dd=(' btrd' if RD else ' btsk')+(' btd' if any(c in 'gjpqy,;$' for c in last_txt) else '')   # padding by the last line's lowest ink
        dd+=' btnd' if any(c in 'gjpqy,;' for c in (note or b.get('title',''))) else ''   # the note (else title) has descenders: note -> heads by ink
        out.append(f'<div class="btr bt-{st}{dd}" role="listitem" aria-label="{e(aria)}"><div class="bth"><b>{e(kindlab(b))}</b><span class="bsr">{f"<span class=\"bst\">{e(cov)}</span>" if cov else ""}<i class="btw bsc bsc-{st}" data-k="{st}" role="img" aria-label="{chp}"><b>{chp}<i class="btbl"></i></b></i></span></div>'
                   f'<div class="btt"><b>{e(b.get("title",""))}</b>{f"<small{' class=\"btld\"' if lead else ''}>{e(note)}</small>" if note else ""}</div>'
                   f'<div class="btg{" btf" if (fig and k!="div") else ""}">{"".join(cells)}<div class="btx2" aria-hidden="true"></div></div>{dvh}{skh}{rdh}</div>')
    body=''.join(out) or '<div class="btr bt-none"><div class="btt"><b>No bets yet</b></div></div>'
    season=B.get('season') or ''
    SEC=(f'<section class="btx" aria-labelledby="bth0"><div class="posh"><b id="bth0">Bets</b></div><div class="prsub">Season-long side bets{f" · {season}" if season else ""}</div>'
         f'<div class="btp" role="list">{body}</div></section>'+SCRIPT)
    try:  # Barlow Condensed 700 tabular side bearings (em), the Slate figures' table in mu_build.py (single source)
        BR=re.findall(r'\.lsv>\.slx>\.mcr\.slh>span \.slv\[data-([lr])="(.)"\]\{(--b[lr]:[-\d.]+)\}',open(P+'mu_build.py',encoding='utf-8').read())
    except Exception:BR=[]
    if not BR:W('no side-bearing table in mu_build.py; figures placed by their boxes')
    return SEC,CSS+''.join(f'.btx .bfg>b[data-{a}="{c}"]{{{v}}}' for a,c,v in BR)
# ---------- CSS (Classic). Tokens only; the declarations of Stats › Trades (.trx / .txh / .txm / .txr / .txt / .txw) are
# repeated under .btx, never read from the Stats pane.
CSS=('#tab-bt:checked~.pane-bt{display:block}'
 '.btx{--btc:24px}'
 '.btp{background:var(--deck);border:2px solid var(--frame);border-radius:var(--r-panel);box-shadow:var(--sh-hard);overflow:hidden}'
 '.btr{--btpt:16.5px;--btpb:13.27px;--btpd:13.77px;--btpr:18.3px;--btprd:15.52px;--brxp:13.1px;--brrg:-.34px;--bful:-1px;--bfur:-2px;--bzy:-.67px;--btwp:0 6px .9px;'
 '--btgt:12.67px;--btgtd:15px;--brlt:10.33px;--brlb:2px;--brlbp:4px;--brlbn:4.5px;--bfgt:14px;--bfgp:8.66px;--bskt:14.33px;--bsktf:15.33px;--bskp:13.66px;--brxt:15.67px;--bthy:-.83px;'
 'background:var(--deck);padding-bottom:var(--btpb,16px)}'  # body padding by ink, measured from pixels (402P): 16px of ink top and bottom

 '.btr.btd{padding-bottom:var(--btpd,16px)}.btr.btrd{padding-bottom:var(--btpr,16px)}.btr.btrd.btd{padding-bottom:var(--btprd,16px)}'
 '.btr:nth-child(odd of .btr){background:var(--row-lt)}'
 '.btr+.btr{box-shadow:inset 0 1px 0 0 var(--row-divider)}'
 # strip: Stats › Trades .txh, both ends; the right label's trailing .14em is taken back so its last glyph ends on the 16px inset
 '.bth{display:flex;align-items:center;justify-content:space-between;gap:12px;height:32px;padding:0 16px;background:var(--row-divider)}'
 '.bth>b{position:relative;top:var(--bthy,0px);font:700 16px/1 var(--display);letter-spacing:.06em;text-transform:uppercase;color:var(--chalk);white-space:nowrap}'
 '.bsr{display:flex;align-items:center;gap:8px;flex:none}'
 '.bth .bst{font:600 11px/1 var(--display);letter-spacing:.14em;margin-right:calc(-.14em - .33px);text-transform:uppercase;color:var(--text-dim);white-space:nowrap}'
 # BT-2 status chip: the WON chip component (.btw) at the strip's right end; Open --label, Settled --win, Void --loss; ink --ink
 '.bth .bsc{margin:-1px 0 0}.btx .bsc-open{background:var(--label)}.btx .bsc-void{background:var(--loss)}.btx .bsc-settled{background:var(--win)}.btx .bsc-triggered{background:var(--faab);color:var(--faab-ink)}'
 # title + note: cap-trimmed lines, 16px from the strip to the title's cap top (--btpt), 8px cap-to-cap gaps
 '.btt{padding:var(--btpt,16px) 16px 0;display:flex;flex-direction:column;gap:8px}'
 '.btt b{font:600 16px/1.3 var(--body);color:var(--chalk);text-wrap:pretty}'
 '.btt small{font:400 12.5px/1.3 var(--body);color:var(--text-dim)}.btt small.btld{font-size:13px;color:var(--chalk)}'
 '@supports (text-box:trim-both cap alphabetic){.btt>*{text-box:trim-both cap alphabetic}}'
 '.btg{display:grid;grid-template-columns:minmax(0,1fr) var(--btc) minmax(0,1fr);grid-template-rows:auto auto auto auto;padding:var(--btgt,16px) 16px 0}'
 '.btnd .btg{padding-top:var(--btgtd,16px)}'
 # PICK rule -> the pick's highest ink (pill top / cap top / NFL logo top), per pick kind
 '.btg:has(.bpl){--brlb:var(--brlbp,10px)}.btg:has(.bpk>.nfl:first-child){--brlb:var(--brlbn,10px)}'
 '.btx2{grid-column:2;grid-row:1 / 5;position:relative}.btx2::after{content:"";position:absolute;left:50%;top:0;bottom:0;width:1px;margin-left:-.5px;background:var(--row-divider)}'
 '.bcl{min-width:0;display:flex;flex-direction:column}'
 '.bc0{grid-column:1}.bc1{grid-column:3;align-items:flex-end;text-align:right}'
 '.bb1{grid-row:1;align-self:start}.bb2{grid-row:2}.bb3{grid-row:3}.bb4{grid-row:4}'
 '.bhd{display:flex;align-items:center;gap:8px;min-width:0;max-width:100%}'
 '.bhd+.bhd{margin-top:8px}'
 '.bc1 .bhd{flex-direction:row-reverse}'
 '.bhd .pav{display:block;flex:none;width:24px;height:24px;border-radius:50%;background-size:cover;background-position:center;background-repeat:no-repeat}'
 '.bhx{display:flex;flex-direction:column;min-width:0;gap:2px}'
 '.bhn{display:block;white-space:nowrap;font:700 14px/18px var(--display);letter-spacing:.02em;color:var(--chalk)}'
 '.bow{font:400 11.5px/1.2 var(--body);color:var(--text-dim)}'
 '.brl{flex-direction:row;align-items:center;gap:8px;margin:var(--brlt,12px) 0 var(--brlb,10px)}'
 '.bc1.brl{flex-direction:row-reverse}'
 '.brl i{flex:1;height:1px;background:var(--row-divider)}'
 '.brl em{font:600 11px/1 var(--display);letter-spacing:.14em;text-transform:uppercase;font-style:normal;color:var(--text-dim)}'
 '.bc0.brl em{margin-right:calc(var(--btin,2px) - .14em)}.bc1.brl em{margin-left:var(--btin,2px);margin-right:-.14em}'
 # pick line: the Stats › Vs projection player line (.ppl .pnm: .pz pill + 14px name + NFL logo), mirrored on side B;
 # the WON chip follows the pick, toward the centre on both sides
 '.bpk{display:flex;align-items:center;gap:6px;min-width:0;max-width:100%;min-height:22px}'
 '.bc1 .bpk{flex-direction:row-reverse}'
 '.bpk .pz{flex:none;margin:0;position:relative}.btx .btbl{display:inline-block;width:0;height:0;vertical-align:baseline}.btx :is(.btw,.pz)>b{font:inherit;color:inherit;letter-spacing:inherit!important}.btx .pz>b{position:relative;top:var(--bzy,0px)}.bpk .nfl{flex:none}'
 '.bpk .pav{display:block;flex:none;width:20px;height:20px;border-radius:50%;background-size:cover;background-position:center}'
 '.bpn{white-space:nowrap;font:600 16px/22px var(--body);color:var(--chalk)}'
 # BT-2: the pick's pill and NFL logo scale with the 16px name (pill 17 -> 19.5px, label 11 -> 12.5px; logo 22x20 -> 24x22)
 '.bpk .nfl{width:24px!important;height:22px!important}'
 '.btw{flex:none;display:inline-grid;place-items:center;box-sizing:border-box;height:17px;padding:var(--btwp,0 6px);margin-left:2px;border-radius:4px;'
 'font:700 11px/1 var(--display);letter-spacing:.1em;text-transform:uppercase;font-style:normal;white-space:nowrap;background:var(--win);color:var(--ink);text-indent:var(--btwi,.1em);position:relative;top:var(--btwy,0px)}'
 '.bc1 .btw{margin-left:0;margin-right:2px}'
 '@supports (text-box:trim-both cap alphabetic){.btw{text-box:trim-both cap alphabetic}}'
 # BT-2b chip label ink centring (measured, 402P 3x): the label's line snaps to whole CSS px, so the box sits at a fixed phase past a whole px
 # (--bwph) and the label moves the last third of a px by transform (not snapped); per-label x nudges
 '.btx .btw{--bwph:.667}.btx .btw>b{position:relative;left:var(--bwx,0px);transform:translateY(var(--bwy,.333px))}'
 '.btx .btw[data-k=open],.btx .btw[data-k=triggered]{--bwx:.167px}.btx .btw[data-k=settled]{--bwx:.333px}'
 # figures: the 35.1px total of Stats › Trades, ink 12px from the centre line (side bearings: data-l / data-r tables below)
 # BT-2b: figure 20px and its unit on one baseline, the unit toward the outside (6px), so the figures still meet at the centre
 '.bfg{flex-direction:row-reverse;justify-content:flex-start;align-items:baseline;gap:6px;margin-top:var(--bfgt,12px);padding-top:var(--bfgp,12px);box-shadow:inset 0 1px 0 0 var(--row-divider);text-align:right}'
 '.bc1.bfg{flex-direction:row;align-items:baseline;text-align:left}'
 '.bfg>b{position:relative;font:700 20px/1 var(--display);font-variant-numeric:tabular-nums;color:var(--chalk);margin-right:calc(12px - var(--btc) / 2);left:calc(var(--br,0) * 1em - .5px - var(--bsx,0px) + var(--bfx,0px))}'
 '.bc1.bfg>b{margin-right:0;margin-left:calc(12px - var(--btc) / 2);left:calc(.5px - var(--bl,0) * 1em - var(--bfx,0px))}'
 '.bfg.win>b{color:var(--win)}'
 '.bfu{font:400 11.5px/1.2 var(--body);color:var(--text-dim);white-space:nowrap}.bc0 .bfu{margin-right:var(--bful,0px)}.bc1 .bfu{margin-left:var(--bfur,0px)}'
 # BT-2b: a void bet dims its whole body (title, note, heads, owners, picks, figures, stake, table); pictures at --bdlo. Strip stays full.
 '.bt-void :is(.btt b,.btt small,.bhn,.bow,.bpn,.bfg>b,.bfu,.bsk p,.bdk){color:var(--text-dim)!important}.bt-void :is(.btg,.bdv) :is(.pav,.nfl){opacity:var(--bdlo,.5)}'
 # BT-2c: a void bet's position pill takes --text-dim as its fill (ink unchanged): at opacity .5 its label would fall to 2.7-4.2:1
 '.btx .bt-void .pz{--pc:var(--text-dim)}'
 # division bets (BT-1g): the Playoffs › Final placings list at the bet's own shade; one subgrid so place / logo / name / record
 # 16px of ink from the picks' lowest ink to the head's cap (--bdvt; Classic 14px); record ink on the 16px inset (Plex digits' side bearing .5px).
 # BT-1h: one place column on every table (the hidden sizer row .bdgr holds "T-2", the widest nickname "Commanders" and a 6-character record, so logos, names and,
 # from 1100px, W-L sit on one x on every division table); rows 30px, zebra lighter / darker with 1px dividers (the Stats tables'
 # rule: shading edge to edge of the block, drawn by ::before; the last row closed by the divider); the bet's own WON chip is the
 # only result mark; teams outside the bet dim, their logos at --bdlo opacity.
 '.bdv{margin:var(--bdvt,12.67px) 16px 0;display:grid;grid-template-columns:auto 10px 22px 8px minmax(0,1fr) 12px auto}'
 '.bdh,.bdr,.bdgr{grid-column:1/-1;display:grid;grid-template-columns:auto 10px 22px 8px minmax(0,1fr) 12px auto;align-items:center}'
 '@supports (grid-template-columns:subgrid){.bdh,.bdr,.bdgr{grid-template-columns:subgrid}}'
 '.bdh{padding-bottom:var(--bdhb,6px)}'
 '.bdh>span{font:600 11px/1 var(--display);letter-spacing:.14em;text-transform:uppercase;color:var(--text-dim);white-space:nowrap}'
 '.bdh>span:first-child{grid-column:3/6}.bdh>span:last-child{grid-column:7;justify-self:end;margin-right:-.14em}'
 '.bdgr{height:0;overflow:hidden;visibility:hidden}.bdgr>.bdn{grid-column:5}'
 '.bdr{position:relative;isolation:isolate;padding:5px 0}'
 '.bdr::before{content:"";position:absolute;z-index:-1;inset:0 -16px;background-color:var(--deck);box-shadow:inset 0 1px 0 0 var(--row-divider)}'
 '.bdr:nth-child(odd of .bdr)::before{background-color:var(--row-lt)}'
 '.bdr:last-child::before{box-shadow:inset 0 1px 0 0 var(--row-divider),inset 0 -1px 0 0 var(--row-divider)}'
 '.bdp{grid-column:1;justify-self:end;font:700 14px/20px var(--display);font-variant-numeric:tabular-nums;white-space:nowrap}'
 '.bdr>.nfl{grid-column:3}.bdo>.nfl{opacity:var(--bdlo,.5)}'
 '.bdn{grid-column:5;min-width:0;white-space:nowrap;font:600 14px/20px var(--body)}'
 '.bdw{grid-column:7;justify-self:end;margin-right:-.5px;font:600 14px/20px var(--body);font-variant-numeric:tabular-nums;white-space:nowrap}'
 '.bdk{color:var(--chalk)}.bdo{color:var(--text-dim)}'
 '@media(min-width:1100px){.bdv,.bdh,.bdr,.bdgr{grid-template-columns:auto 10px 22px 8px max-content 24px auto minmax(0,1fr)}'
 '@supports (grid-template-columns:subgrid){.bdh,.bdr,.bdgr{grid-template-columns:subgrid}}}'
   # 16px from the closing divider to the block's edge (the other bets' 16px of ink)
 '.brxd{margin:var(--brxt,16px) 16px 0;padding-top:var(--brxp,12px);box-shadow:inset 0 1px 0 0 var(--row-divider);display:flex;flex-direction:column;gap:8px}'
 '.brxh{display:flex;align-items:center;justify-content:space-between;gap:12px}'
 '.brxh em{font:600 11px/1 var(--display);letter-spacing:.14em;text-transform:uppercase;font-style:normal;color:var(--text-dim)}'
 '.brxh span{font:600 11px/1 var(--display);letter-spacing:.14em;margin-right:-.14em;text-transform:uppercase;color:var(--text-dim);white-space:nowrap}'
 '.brxt,.brxr{margin:0;font:400 12.5px/1.3 var(--body);text-wrap:pretty}.brxt{font-size:13px}.brxt+.brxr{margin-top:var(--brrg,-4px)}'
 '.brxh .bsc{margin:0}'
 '.brxt{color:var(--chalk)}.brxr{color:var(--text-dim)}'
 '.brxd-void .brxt{color:var(--text-dim)}'
 '@supports (text-box:trim-both cap alphabetic){.brxh>*,.brxt,.brxr{text-box:trim-both cap alphabetic}}'
 '.btx .nfl{width:22px;height:20px}'
 # BT-2 stake row (the rider row's build): 1px rule, 16px insets; "STAKE" in the Pick label type, the stake line 13px --chalk on its baseline;
 # "TBD" and "· Paid" --text-dim. After a division table the table's closing divider is the stake row's rule (.bskt, BT-2c), same ink gaps.
 '.bsk{margin:var(--bskt,16px) 16px 0;padding-top:var(--bskp,12px);box-shadow:inset 0 1px 0 0 var(--row-divider);display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:12px;align-items:baseline}'
 '.btf+.bsk{margin-top:var(--bsktf,16px)}'
 '.bsk.bskt{margin-top:0;padding-top:var(--bsktp,12.66px);box-shadow:none}'
 '.bsk em{font:600 11px/1 var(--display);letter-spacing:.14em;text-transform:uppercase;font-style:normal;color:var(--text-dim);white-space:nowrap}'
 '.bsk p{margin:0;font:400 13px/1.3 var(--body);color:var(--chalk);text-wrap:pretty}.bsk .bsk0,.bsk .bskp{color:var(--text-dim)}'
 '@supports (text-box:trim-both cap alphabetic){.bsk em,.bsk p{text-box:trim-both cap alphabetic}}'
 '@media(min-width:760px){.btx{--btc:46px}}'
 # desktop: one framed card per bet in two independent columns, 16px of page between them (Paper Trail's round panels)
 '@media(min-width:1100px){.btp{display:block;columns:2;column-gap:16px;background:none;border:0!important;border-radius:0;box-shadow:none;overflow:visible}'
 ' .btr,.btr:nth-child(odd of .btr){break-inside:avoid;display:flow-root;margin:0 0 16px;background:var(--deck);border:2px solid var(--frame);border-radius:var(--r-panel);box-shadow:var(--sh-hard);overflow:hidden}'
 ' .btr+.btr{box-shadow:var(--sh-hard)}}')
# ---------- fitter: team heads full -> approved short form (PSN / _BAB) -> 16..11px; picks full -> "F. Surname" -> LUA
# surname -> 14..11px. Heads: one size per panel. Picks: one form and size per bet (BT-2b, card()).
SCRIPT=('<script>(function(){'
 'function ov(b){var r=document.createRange();r.selectNodeContents(b);var x=r.getBoundingClientRect(),c=b.closest(".bcl").getBoundingClientRect(),q=[].slice.call(b.parentElement.children).map(function(k){return k===b?x:k.getBoundingClientRect()});'
 'return x.width>b.getBoundingClientRect().width+.05||q.some(function(k){return k.left<c.left-.05||k.right>c.right+.05})}'
 'function lua(s){if(typeof LUA==="undefined")return s;var p=s.split(" ");var l=p[p.length-1];if(LUA[l]){p[p.length-1]=LUA[l];return p.join(" ")}return s}'
 'function grp(L,full,steps,max){L.forEach(function(b){b.textContent=b.dataset.f;b.style.fontSize=""});'
 'for(var k=0;k<steps.length;k++){var o=L.filter(ov);if(!o.length)return;o.forEach(function(b){var v=steps[k](b);if(v)b.textContent=v})}'
 'var s=max;while(s>11&&L.some(ov)){s-=.5;L.forEach(function(b){b.style.fontSize=s+"px"})}}'
 # BT-2b: both picks of a bet take one form and one size: full 16 -> full 15 -> "F. Surname" 16 .. 11 (.5 steps) -> LUA 16 .. 11
 'function card(L){if(!L.length)return;var F=[["f",16],["f",15]],s;for(s=16;s>=11;s-=.5)F.push(["s",s]);for(s=16;s>=11;s-=.5)F.push(["l",s]);'
 'for(var i=0;i<F.length;i++){var m=F[i][0],z=F[i][1];L.forEach(function(b){var v=m=="f"?b.dataset.f:(b.dataset.s||b.dataset.f);if(m=="l")v=lua(v);b.textContent=v;b.style.fontSize=z==16?"":z+"px"});if(!L.some(ov))return}}'
 'function f(){var X=document.querySelector(".btx");if(!X||!X.offsetParent)return;'
 'grp([].slice.call(X.querySelectorAll(".bhn")),0,[function(b){return b.dataset.ab}],14);'
 '[].forEach.call(X.querySelectorAll(".btr"),function(r){card([].slice.call(r.querySelectorAll(".bpn")))});'
 'var k0=(window.visualViewport&&visualViewport.scale)||1,q0=(window.devicePixelRatio||1)*k0,P=X.querySelector(".btp"),RR=[].slice.call(X.querySelectorAll(".btp>.btr"));'
 # BT-2b: every bet starts on the device-pixel grid (the panel's top and each row's bottom rounded up), so equal structures render alike
 # BT-2b: row by row, top to bottom: the stake row's top on a whole CSS px (after a division table: the table moves, so its closing divider lands there) (its text snaps to whole px, so rule and text keep one
 # phase in every bet), then the row's bottom on the device-pixel grid (phones), so equal structures render alike
 'if(P){P.style.marginTop="";RR.forEach(function(r){r.style.paddingBottom=""});[].forEach.call(X.querySelectorAll(".bsk,.bdv"),function(b){b.style.marginTop=""});'
 'var ph=RR.length&&innerWidth<1100;if(ph){var t0=RR[0].getBoundingClientRect().top+scrollY,d0=Math.ceil(t0*q0-.01)/q0-t0;if(d0>.001)P.style.marginTop=(parseFloat(getComputedStyle(P).marginTop)+d0)+"px"}'
 'RR.forEach(function(r){var b=r.querySelector(".bsk");if(b){var m=b.classList.contains("bskt")?r.querySelector(".bdv"):b,t=b.getBoundingClientRect().top+scrollY,d=Math.ceil(t-.001)-t;if(d>.001)m.style.marginTop=(parseFloat(getComputedStyle(m).marginTop)+d)+"px"}'
 'if(ph){var y=r.getBoundingClientRect().bottom+scrollY,e=Math.ceil(y*q0-.01)/q0-y;if(e>.001)r.style.paddingBottom=(parseFloat(getComputedStyle(r).paddingBottom)+e)+"px"}})}'
 'var W=[].slice.call(X.querySelectorAll(".btw,.bpk .pz"));W.forEach(function(w){w.style.top=""});var k=(window.visualViewport&&visualViewport.scale)||1,Y=W.map(function(w){var m=w.classList.contains("btw")?null:w.querySelector(".btbl");return m?m.getBoundingClientRect().top:w.getBoundingClientRect().top});'
 'W.forEach(function(w,i){var y=Y[i]+scrollY,t;if(w.classList.contains("btw")){var ph=parseFloat(getComputedStyle(w).getPropertyValue("--bwph"))||0;t=Math.round(y-ph)+ph}else t=Math.round(y*k)/k;w.style.top=(t-y).toFixed(4)+"px"});'
 'window.__btFit={heads:[].map.call(X.querySelectorAll(".bhn"),function(b){return [b.dataset.f,b.textContent,getComputedStyle(b).fontSize]}),'
 'picks:[].map.call(X.querySelectorAll(".bpn"),function(b){return [b.dataset.f,b.textContent,getComputedStyle(b).fontSize]})}}'
 'if(!(document.fonts&&document.fonts.status==="loading"))f();document.fonts&&document.fonts.ready.then(f);'
 'addEventListener("resize",function(){requestAnimationFrame(f)});document.addEventListener("change",function(){requestAnimationFrame(f)});'
 'document.addEventListener("panebuilt",function(){requestAnimationFrame(f)})})();</script>')
if __name__=='__main__':
    r=build()
    if r:
        open(P+'bets_section.html','w',encoding='utf-8').write(r[0]);open(P+'bets_css.css','w',encoding='utf-8').write(r[1])
        print('bets: section written')
    else:
        for f in ('bets_section.html','bets_css.css'):
            try:os.remove(P+f)
            except FileNotFoundError:pass
