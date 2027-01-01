import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
# Playoffs tab: bracket "if the season ended today" (top 6, seeds 1-2 bye, fixed bracket: 1 v 4/5 winner, 2 v 3/6 winner),
# clickable games, and a build-your-own playoff matchup (team A, team B, week 15/16/17) in the same layout as Matchups.
# Projections: week-specific Sleeper projections from po_proj.json when present, otherwise season points per game.
import json,re,html,os,math,sys
from itertools import zip_longest as _zl
from datetime import date
P=__DTP__+''
import sys as _s0;_s0.path.insert(0,P);import lg
sys.path.insert(0,P)
from nfl_colors import badge_c as badge
e=html.escape
s=open(P+'data_block.js',encoding='utf-8').read()
g=lambda n:json.loads(re.search(r'const '+n+r'=(.*?);\n',s).group(1))
T,H,WK=g('T'),g('H'),g('WK');G=len(WK[H[0]])
def norm(n):
    n=n.replace('’',"'").replace(' 👑','').strip();return {'RIPMFL':'Team RIPMFL'}.get(n,n)
K=json.load(open(P+'ro_ranks.json'));K.pop('_bye',None);K.pop('_wk',None)
AGE=json.load(open(P+'cmp_extra.json',encoding='utf-8'))['age']
# week lineups, projections and the Matchups row format: fut_lu.py (shared with Matchups' future weeks, 2026-11-13)
from fut_lu import R,PROJ,ppg,proj,pool,mp,setlineup,held
import fut_lu as _FLW
SHORT=dict(lg.SHORT)
SHORT0=dict(SHORT);SHORT={k:k for k in SHORT}  # full team names everywhere; SHORT0 keeps the data-file short names
FULL=dict(lg.FULL)
import finals as _FNR
WEEKS=[15,16,17];RND=_FNR.RLAB   # MU-15c: the matchup builder's card header = the game label (finals.RLAB; was 'Semi Finals')
tone=lg.tone
chip=lambda r:f'<i class="ch {tone(r)}"><span class="ct">{r}</span></i>'
seed=lambda t:H.index(t)+1
def age(pid):
    b=AGE.get(pid)
    if not b:return None
    y,m,d=map(int,b.split('-'));return (date.today()-date(y,m,d)).days/365.25
SLOTS=[lg.SLAB.get(x,x) for x in lg.SLOTS]
def best(t,w):return lg.optimal(pool(t,w),pts=lambda q:q['pj'])
BEST={(t,w):best(t,w) for t in H for w in WEEKS}
PT={(t,w):round(sum(q['pj'] for q in BEST[(t,w)] if q),2) for t in H for w in WEEKS}
# finished playoff games (po_actual.json, written for a past season): real scores replace projections
ACT=json.load(open(P+'po_actual.json')) if os.path.exists(P+'po_actual.json') else None
_RN=dict(lg.RN)
AW={(_RN[int(r)],int(w)):v[1] for w,d in (ACT or {}).get('w',{}).items() for r,v in d.items()}
PT.update(AW)
FINAL=any(k[1]==17 for k in AW)  # championship played: the bracket is the result, no projections
def winp(a,b,w,sl=False):
    """sl (WP-3c, decision 4): a game of the live week PW (bracket chips, opened card) = psim.h2h on the lineups as set with the
    fill rule (fut_lu.setfill, the same figure as Matchups' tile and card); later rounds and the matchup builder: the best lineups"""
    if (a,w) in AW and (b,w) in AW:return 100 if AW[(a,w)]>AW[(b,w)] else 0
    if sl and PW and w==PW and not FINAL and _FLW.setok(w):return MB._PSM.h2h(_FLW.setfill(a,w),_FLW.setfill(b,w))[2]
    return MB._PSM.h2h(BEST[(a,w)],BEST[(b,w)])[2]   # WP-3: the one model (psim.h2h on the two best lineups), shared with Matchups' playoff weeks
INJ={'Questionable':'Q','Doubtful':'D','Out':'O','IR':'IR'}
def cell(q,side):
    if q is None:return f'<span class="cn {side}"></span><span class="cv {side}"></span>'
    r=K[q['pid']][0] if K.get(q['pid']) and K[q['pid']][2]>0 else None
    big=r and (r>=100 or (q['pos']=='DEF' and r>=10))
    sq=f'<i class="pq p-{q["pos"].lower()}{" l3" if big else ""}"><span class="pqi"><span>{q["pos"]}</span>{f"<b>{r}</b>" if r else ""}</span></i>'
    nm=q['name'].split(' ')[-1]
    if nm in('Jr.','Sr.','II','III','IV'):nm=q['name'].split(' ')[-2]
    if q['pos']!='DEF' and len(q['name'].split(' '))>2 and q['name'].split(' ')[-2]=='St.':nm='St. '+nm
    ij=f'<i class="inj i-{INJ[q["inj"]]}">{INJ[q["inj"]]}</i>' if q['inj'] in INJ else ''
    sub=(f'vs {q["opp"]}' if q['opp'] else f'{q["gp"]} GP')
    return (f'<span class="cn {side}">{sq}<span class="cnm"><b><span>{e(nm)}</span>{ij}</b>'
            f'<small>{badge(q["nfl"])}<span class="gp">{sub}</span></small></span></span><span class="cv {side}">{q["pj"]:.2f}</span>')
import mu_build as MB
MB._PS[0]='s'   # PS-4: Playoffs names carry data-ps only (first-load pane in Weeks 15-17; psheet.js adds role / tabindex / label)
RKROW=(MB.LCW,'Colors','Rank',MB.RKW)  # FR-5: Colors (Position | Team) in row 2 left, Rank in row 2 right
MB.HATILE=False  # home / road shown by the vs / @ tile in each game line
RIDN=dict(lg.RID)
def _rl(h,k):   # the lineup switches' labels point at this panel's radios ({k}lo-*, {k}lv-*, {k}rk-*, {k}cl-*)
    return h.replace('for="lo-a"',f'for="{k}lo-a"').replace('for="lo-o"',f'for="{k}lo-o"').replace('for="lv-p"',f'for="{k}lv-p"').replace('for="lv-s"',f'for="{k}lv-s"').replace('for="rk-t"',f'for="{k}rk-t"').replace('for="rk-g"',f'for="{k}rk-g"').replace('for="lc-p"',f'for="{k}cl-p"').replace('for="lc-t"',f'for="{k}cl-t"')
def lineup(a,b,w,k='p'):
    """MU-15b: a projection lineup (matchup builder, a bracket panel without live lineups) never carries live.js hooks: mu_build's live
    week W is set to 0 for the call (rows of the live week PW are drawn like any other week's projection rows)"""
    _w0=MB.W;MB.W=0
    try:return _lineup(a,b,w,k)
    finally:MB.W=_w0
def _lineup(a,b,w,k='p'):
    sa=[mp(q,w) for q in setlineup(a,w)];sb=[mp(q,w) for q in setlineup(b,w)]
    pa=[mp(q,w) for q in pool(a,w)];pb=[mp(q,w) for q in pool(b,w)]
    ta=sum(p[4] for p in sa if p);tb=sum(p[4] for p in sb if p)
    src='Sleeper projections' if PROJ else f'projection = points per game, Weeks 1–{G} until Sleeper projections are pulled'
    hdr=f'<div class="msh lsh">Lineups</div>{MB.CTL([(MB.VSW,'Order','Lineup',MB.LSW),RKROW])}<div class="lnote">set lineup = starters as set in Sleeper now · {src}</div>'
    o=[MB.ptsrow(sa,sb)]
    o+=['<div class="lpv">']+[MB.lgs(MB.lrow(x,y,'',(MB._SL(i),)*2),i) for i,(x,y) in enumerate(_zl(sa,sb))]+['</div>',MB.sview([x for x in sa if x],[y for y in sb if y],fut=True)]   # None = an empty starter slot: the empty-slot row (brief ES-1)
    sida={p[0] for p in sa if p};sidb={p[0] for p in sb if p}
    ba=sorted([p for p in pa if p[0] not in sida and p[4]>0],key=lambda p:-p[4]);bb=sorted([p for p in pb if p[0] not in sidb and p[4]>0],key=lambda p:-p[4])
    if ba or bb:
        o.append('<div class="msh lbh"><b>Bench</b><i></i><small>active players, projected</small></div>')
        o+=[MB.lrow(ba[k] if k<len(ba) else None,bb[k] if k<len(bb) else None,'') for k in range(max(len(ba),len(bb)))]
    xb=MB.xbands(lambda tag:tuple([mp(q,w) for q in held(x,w,tag)] for x in (a,b)))   # IR / Taxi bands (brief Q2)
    o.append(xb)
    h=MB._lus('<div class="lus">'+hdr+'<div class="lus-a">'+''.join(o)+'</div>'+MB.optblock([p for p in sa if p],[p for p in sb if p],pa,pb,ta,tb,True,'<div class="msh lbh"><b>Bench</b><i></i><small>active players, projected</small></div>',lambda p:p[4]>0,fut=True,xb=xb)+'</div>')
    return _rl(h,k)
def form(t,n=5):return ''.join(f'<i class="fm {"w" if x[2]>x[3] else "l"}"></i>' for x in WK[t][-n:])
def card(a,b,w,label,live=False,ab=False,sl=False):
    """live (PD-4b-b): the opened game is live (its panel is the current-week lineups) and either team has started: no Best lineup /
    Win chance rows (pre-game figures beside live points). ab (OC-1): the bracket's opened card writes each name with _fab (data-f /
    data-ab, as fcard), so FCFIT takes the approved short form when the full name would take two lines"""
    def side(x,cl):
        sd=seed(x);tag=f'<span class="pos sd">Seed {sd}</span>' if sd<=6 else f'<span class="pos sd out">#{sd} · out</span>'
        return f'<div class="mus {cl}">{chip(sd)}<b{_fab(x) if ab else ""}>{e(x)}</b><span class="mrec">{T[x][0]}-{T[x][1]}</span><span class="mform">{form(x)}</span></div>'
    pa=winp(a,b,w,sl);pb=100-pa
    rows=[('Best lineup',f'{PT[(a,w)]:.2f}',f'{PT[(b,w)]:.2f}',PT[(a,w)],PT[(b,w)]),
          ('Win chance',f'{pa}%',f'{pb}%',pa,pb),
          ('PF / wk',f'{T[a][5]:.2f}',f'{T[b][5]:.2f}',T[a][5],T[b][5]),
          ('PF rank',f'#{T[a][4]}',f'#{T[b][4]}',-T[a][4],-T[b][4]),
          ('All-play',f'{T[a][10]}-{T[a][11]}',f'{T[b][10]}-{T[b][11]}',T[a][10],T[b][10]),
          ('Every-week H2H',*(lambda w,l:(f'{w}-{l}',f'{l}-{w}',w,l))(sum(p[2]>q[2] for p,q in zip(WK[a],WK[b])),sum(p[2]<q[2] for p,q in zip(WK[a],WK[b])))),
          ('Luck',f'{T[a][12]:+.2f}',f'{T[b][12]:+.2f}',None,None),
          (MB.HRLAB,*[MB.hrval(MB.hr_count([mp(q,w) for q in setlineup(x,w)]),MB.hr_count(MB.optimal([mp(q,w) for q in pool(x,w)]))) for x in (a,b)],None,None)]
    if live:rows=rows[2:]
    cmp=''.join(f'<div class="mcr"><span class="{"up" if va is not None and va>vb else ""}">{x}</span><em>{l}</em><span class="{"up" if va is not None and vb>va else ""}">{y}</span></div>' for l,x,y,va,vb in rows)
    prev=[x for x in WK[a] if FULL[x[1]]==b]
    pv=''.join(f'<div class="mprev">Week {x[0]}: <b class="{"w" if x[2]>x[3] else "l"}"{MB._hab(a if x[2]>x[3] else b)}>{e(a) if x[2]>x[3] else e(b)}</b> won {max(x[2],x[3]):.2f}–\u2060{min(x[2],x[3]):.2f}</div>' for x in prev)
    return (f'<div class="mcard"><div class="mch"><span>{label}</span></div>'
            f'<div class="mvs">{side(a,"msl")}<span class="mv2">vs</span>{side(b,"msr")}</div><div class="mcmp">{cmp}</div>{MB._mft(pv)}</div>')
# ---------- bracket
def team_line(t,w,winner,proj_tag=False):
    return (f'<span class="bt{" bw" if t==winner else ""}">{chip(seed(t))}<span class="bn">{e(SHORT[t])}</span>'
            f'{"<i class=bpj>proj.</i>" if proj_tag else ""}<b>{PT[(t,w)]:.2f}</b></span>')
import finals as _FNL
RLAB=_FNL.RLAB
def gtile(k,w,pair,lab):
    a,b=pair;wn=win(a,b,w)
    projected={'sf1':[False,True],'sf2':[False,True],'fin':[True,True]}.get(k,[False,False])
    rn=f'<span class="brn">{RLAB[w]} · Wk {w}</span>' if w>15 else ''
    return (f'<label for="bk-{k}" class="bg g-{k}"><span class="bgh">{rn}<span class="bmt">{lab}</span></span>'+team_line(a,w,wn,projected[0])+team_line(b,w,wn,projected[1])+
            f'<span class="bgw">{winp(wn,b if wn==a else a,w)}% · {e(SHORT[wn])}</span></label>')
def byetile(k,t):
    return (f'<div class="bg bye g-{k}"><span class="bgh"><span class="bmt">Bye</span></span>'
            f'<span class="bt bw">{chip(seed(t))}<span class="bn">{e(SHORT[t])}</span></span></div>')
import po_radial
# ---------- finished games: result card + the lineups as played (same rows as Matchups' past weeks)
def fcard(a,b,w,label):
    xa,xb=AW[(a,w)],AW[(b,w)];wa=xa>xb
    side=lambda x,v,cl,won:(f'<div class="mus {cl}"><span class="hres {"w" if won else "l"}">{"WON" if won else "LOST"}</span><b{_fab(x)}>{e(x)}</b>'
        f'<span class="hsc">{v:.2f}</span></div>')
    return (f'<div class="mcard"><div class="mch"><span>{label}</span></div>'
            f'<div class="mvs">{side(a,xa,"msl",wa)}<span class="mv2">vs</span>{side(b,xb,"msr",not wa)}</div>'
            f'{MB._rkrow("Seed",seed(a),seed(b))}{MB._hmar(abs(xa-xb))}</div>')
if FINAL:MB.W=0  # no current week: never mark a row for the live updater
if ACT:MB.META.update({k:v for k,v in ACT['m'].items() if k not in MB.META})
def flineup(a,b,w,k='b'):
    A_,B_=ACT['w'][str(w)][str(RIDN[a])],ACT['w'][str(w)][str(RIDN[b])];MB.HW[0]=w
    sa=MB._es([MB.hp(x) for x in A_[2].split(',')]);sb=MB._es([MB.hp(x) for x in B_[2].split(',')])   # empty slots labelled (brief ES-1)
    hdr=f'<div class="msh lsh">Lineups</div>{MB.CTL([(MB.VSW,'Order','Lineup',MB.LSW),RKROW])}<div class="lnote">green = beat projection · red = fell short</div>'
    o=[MB.ptsrow(sa,sb)]+['<div class="lpv">']+[MB.lgs(MB.lrow(x,y,'',(MB._SL(i),)*2),i) for i,(x,y) in enumerate(_zl(sa,sb))]+['</div>',MB.sview(sa,sb)]
    ba,bb,xb=MB.hbench(A_,B_,RIDN[a],RIDN[b])   # IR / taxi at kickoff leave Bench for their bands (2026-11-17)
    if ba or bb:o+=[MB.BH_HIST]+[MB.lrow(ba[k] if k<len(ba) else None,bb[k] if k<len(bb) else None,'') for k in range(max(len(ba),len(bb)))]
    h=MB._lus('<div class="lus">'+hdr+'<div class="lus-a">'+''.join(o)+xb+'</div>'+MB.optblock(sa,sb,[p for p in sa if not MB._emp(p)]+ba,[p for p in sb if not MB._emp(p)]+bb,A_[1],B_[1],False,MB.BH_HIST,xb=xb)+'</div>')
    return _rl(h,k)
import po_cols
# PD-3 (2026-12-04): the bracket's live week PW (finals.pweek: 15 + the finished playoff weeks in po_actual.json; None when FINAL or
# before the regular season is complete). PW == MB.W (Week 15): the Matchups data, as before. PW 16 / 17: wk<PW>.json, read here
# only (mu_build.W / LW, fut_lu and psim stay on week G+1), with that file's own done / live / left lists in place of MB.lval /
# MB._lx (which read Week 15's). Missing / unreadable file, or a stale one (most starters face another opponent than in Sleeper's
# week-PW projections, po_proj.json): one WARNING, projections. Never raises.
import finals as _FNW,fut_lu as _FLU
PW=_FNW.pweek(P,G) if G>=14 else None
_PWF=None
if PW and PW!=MB.W and not FINAL:
    try:
        _x=json.load(open(P+f'wk{PW}.json',encoding='utf-8'))
        _FLU.wkcheck(_x,PW)   # PD-4b: the one usability rule, shared with fut_lu._lsrc() (lineups for every roster, not stale)
        _PWF=_x
    except Exception as _ex:print(f'WARNING po_build: wk{PW}.json not used ({type(_ex).__name__}: {_ex}); bracket Week {PW} = projections',file=sys.stderr)
def _pwlive(t):
    """(points, live projection, started) of team t in week PW from wk<PW>.json: MB.lval / MB._lx with the file's own lists"""
    X=_PWF['out'][str(RIDN[t])];st=[p for p in X['st'] if p]
    DG,LG,LF=set(_PWF.get('done',[])),set(_PWF.get('live',[])),_PWF.get('left',{})
    dn=lambda p:p[8] if len(p)>8 else p[3] in DG
    lx=lambda p:p[5] if dn(p) else p[5]+p[4]*float(LF.get(p[3],0.5)) if p[3] in LG and (p[10] if len(p)>10 else PW)==PW else p[4]
    return sum(p[5] for p in st),sum(lx(p) for p in st),any(dn(p) or p[5]!=0 for p in st)
def _plive(t,w):
    """bracket row: (points, projection, started) - the live week from the Matchups data (Week 15) or wk<PW>.json (Weeks 16-17),
    played weeks as scored"""
    if (t,w) in AW:return AW[(t,w)],PT[(t,w)],True   # a played week (po_actual.json) before the live file (PD-2: wk15.json held Week 15 in Weeks 16-17)
    if w==PW and w==MB.W and not FINAL and str(RIDN[t]) in MB.LW['out']:
        st=[p for p in MB.LW['out'][str(RIDN[t])]['st'] if p];on=any(MB.lval(p)[1] or p[5]!=0 for p in st)
        return sum(p[5] for p in st),MB._lp(t)[0],on
    if w==PW and _PWF and str(RIDN[t]) in _PWF['out']:
        try:return _pwlive(t)
        except Exception as _ex:print(f'WARNING po_build: Week {PW} live row of {t} not used ({type(_ex).__name__}: {_ex})',file=sys.stderr)
    return 0.0,PT[(t,w)],False
# the bracket's pairings (moved below _plive, WP-3c review: win() reads the live week's started state and set-lineup win %)
S=_FNL.teams(P,H)
def win(a,b,w):
    """the team that advances from game (a, b) of week w: a played game = its winner (PT holds the scores); a game of the live week PW
    that has not started (WP-3c review) = the higher set-lineup win % (winp(..., sl=True), the figure its card and chips show;
    exactly 50 = the better seed); otherwise the higher best-lineup total (ties: the first team, the better seed)"""
    if w==PW and not FINAL and not ((a,w) in AW and (b,w) in AW) and not (_plive(a,w)[2] or _plive(b,w)[2]) and _FLW.setok(w):
        p=winp(a,b,w,True);return a if p>50 or (p==50 and seed(a)<seed(b)) else b
    return a if PT[(a,w)]>=PT[(b,w)] else b
_BR=_FNL.bracket(H,win,P=P);(q1,q2),(s1,s2),(f,)=_BR[15],_BR[16],_BR[17]   # MU-16 / MU-17: the pairs from finals.bracket (S = _FNL.teams(P, H)), the one source Matchups' live playoff week reads; same win() calls, same order
GAMES=[('qf1',15,q1,_FNL.RLAB[15]),('qf2',15,q2,_FNL.RLAB[15]),('sf1',16,s1,_FNL.RLAB[16]),('sf2',16,s2,_FNL.RLAB[16]),('fin',17,f,_FNL.RLAB[17])]
# PD-4b (2026-12-05): the opened game panel of an unplayed game of the live week PW shows Matchups' current-week lineups
# (mu_build.lineups with the Playoffs control rows: live points per row, Points band with the live projection, real slate
# statuses and Needs over proj, Bench / IR / Taxi from the week file), from the same source as the card (_plive): Week 15 =
# MB.LW as it is; Weeks 16-17 = _PWF, with mu_build's current-week globals bound to it for that one call (_wscope, restored in
# finally; Matchups' own output is built before). No live.js hooks (mu_build._NH): rebuild-only. Source unusable or a team
# missing from it: None = today's projection panel. Check: the band's points and live projection = the card's, as printed.
_WSK=('W','LW','DONEG','LIVEG','_LEFT','HOME')
def _wscope(X,f):
    if X is None:return f()
    old={k:getattr(MB,k) for k in _WSK}
    try:
        MB.W,MB.LW,MB.DONEG,MB.LIVEG,MB._LEFT,MB.HOME=PW,X,set(X.get('done') or []),set(X.get('live') or []),X.get('left') or {},MB.homes(X,PW,'po_build')
        return f()
    finally:
        for k,v in old.items():setattr(MB,k,v)
_LVC=[0,0]
def _livelu(a,b,w,k='b',chk=True):
    try:
        if FINAL or not PW or w!=PW or _GD(a,b,w):return None
        if w==MB.W:X=None;have=MB.LW['out']
        elif _PWF:X=_PWF;have=_PWF['out']
        else:return None
        if not all(str(RIDN[t]) in have for t in (a,b)):return None
        h=_wscope(X,lambda:MB.lineups(a,b,ctl=[(MB.VSW,'Order','Lineup',MB.LSW),RKROW]))
    except Exception as ex:
        print(f'WARNING po_build: Week {w} live panel {a} v {b} not built ({type(ex).__name__}: {ex}); projections',file=sys.stderr);return None
    if chk:
        try:   # the card's figures (po_cols, _plive) = the band's, to the printed decimal
            m=re.search(r'<div class="mcr ltot lsb">(.*?)<em>Points</em>(.*?)</div>',h)
            for t,x in zip((a,b),m.groups()):
                pts,prj,_on=_plive(t,w);_LVC[0]+=1
                v=re.search(r'class="lt-v">([^<]*)<',x).group(1);l=re.search(r'class="llv[^"]*"[^>]*>([^<]*)<',x).group(1)
                if not ((v==f'{pts:.2f}' if v!='–' else abs(pts)<0.005) and (l==f'{MB._r2(prj):.2f}' if l!='Final' else f'{MB._r2(prj):.2f}'==f'{pts:.2f}')):
                    _LVC[1]+=1;print(f'WARNING po_build: Week {w} {t}: panel band {v} / {l}, bracket card {pts:.2f} / {prj:.2f}',file=sys.stderr)
        except Exception as ex:print(f'WARNING po_build: Week {w} live panel check failed ({type(ex).__name__}: {ex})',file=sys.stderr)
    return _rl(h,k)
def _bdone(a,b,w):
    """True when every non-empty starter of both teams a and b has finished in live week w (gated on at least one started)."""
    if w==MB.W and str(RIDN[a]) in MB.LW['out'] and str(RIDN[b]) in MB.LW['out']:
        st=[p for t in (a,b) for p in MB.LW['out'][str(RIDN[t])]['st'] if p and not MB._emp(p)]
        return bool(st) and (_plive(a,w)[2] or _plive(b,w)[2]) and all(MB.lval(p)[1] for p in st)
    if w==PW and _PWF and str(RIDN[a]) in _PWF['out'] and str(RIDN[b]) in _PWF['out']:
        DG=set(_PWF.get('done',[]))
        st=[p for t in (a,b) for p in _PWF['out'][str(RIDN[t])]['st'] if p and not MB._emp(p)]
        dn=lambda p:p[8] if len(p)>8 else p[3] in DG
        return bool(st) and (_plive(a,w)[2] or _plive(b,w)[2]) and all(dn(p) for p in st)
    return False
# bracket names (2026-12-03, BL-1b): the league's data-file short names where it has them (BBP); otherwise the full name,
# and the card's fitter takes the approved short form (data-ab) only when the full name does not fit, then shrinks to 11px.
# Short forms: PSN in pos/build_pos.py (single source), plus _BAB = bracket-only forms approved for the bracket
# ("Calves" 01:34 ET, "Boogaloos" 08:57 ET, Nicklaus 2026-12-03). Never a cut word (the old rule cut to two words /
# initial + last word). A name that still does not fit at 11px with no short form ends in the CSS ellipsis (last resort,
# DESIGN.md §8): fit depends on the browser's font metrics, so the build cannot know it.
# _BAB also: "Chop Wood" 17:08 ET, Nicklaus 2026-12-05 (the Paper Trail head form of 2026-11-24).
_PSN,_BAB=MB._PSN,MB._BAB   # MU-15: one copy, in mu_build.py (Matchups cards read the same forms)
def _bn(t):
    if SHORT0.get(t,t)!=t:return SHORT0[t]
    return t
_BN={t:_bn(t) for t in H}
_BA={t:(_BAB.get(t) or _PSN.get(t)) for t in H if _BN[t]==t and (_BAB.get(t) or _PSN.get(t,t))!=t}
BKLINE='#466F95'   # --bk-line (BK-1): --line-strong lightened in HSL to >= 3.2:1 on --pg, per site
# PD-2: the Final card's team name takes its approved short form (_BAB, then PSN) only when the full name would wrap (FCFIT below)
_fab=MB._fab
FCFIT=MB.fcfit('.pox','__fcfP')   # MU-15 B: bracket cards and the matchup builder's card (was .bkp only)
_GD=lambda a,b,w:(a,w) in AW and (b,w) in AW   # a played game (PD-2): its Final card + lineups as played, before the championship too
# PD-2: a team whose place in game k still depends on an unplayed game is not known yet (only once a playoff result exists: before
# that the whole bracket is the "if the season ended today" projection, unchanged). Its card row is drawn as a non-winner row and the
# opened game's header ends "Projected".
_FEED={'sf1':('qf2',),'sf2':('qf1',),'fin':('sf1','sf2')};_GK={k:(w,p) for k,w,p,lab in GAMES}
def _known(k,t):
    if not AW or FINAL:return True
    for f in _FEED.get(k,()):
        w,(a,b)=_GK[f]
        if t in (a,b):return _GD(a,b,w)
    return True
# OC-1 (2026-12-09): one live decision per unplayed game of the live week PW, made once here for the bracket card (po_cols: no win %
# chips) and the opened panel (_upan: no Best lineup / Win chance rows): the panel _livelu builds (None = projection panel, chips stay)
# and either team started (_plive). Built before the bracket so _livelu runs once per game.
_LL={k:_livelu(a,b,w) for k,w,(a,b),lab in GAMES if not (FINAL or _GD(a,b,w))}
_ON={k:bool(_LL[k]) and (_plive(a,w)[2] or _plive(b,w)[2]) for k,w,(a,b),lab in GAMES if k in _LL}
br,BRCSS,_RH=po_cols.build(S,GAMES,win,lambda a,b,w:winp(a,b,w,True),PT,_BN,seed,e,tone,(lambda a,b,w:f'+{abs(PT[(a,w)]-PT[(b,w)]):.2f}') if FINAL else None,
                           av=lambda t:f'av-{MB._AVR[t]}' if t in MB._AVR else '',live=_plive,done=lambda a,b,w:(a,w) in AW and (b,w) in AW,AB=_BA,line=BKLINE,known=_known,chipfit=True,nowp=lambda k:_ON.get(k,False))
def _upan(k,w,a,b,lab):
    """an unplayed game's opened panel: the card + the live-week lineups (_livelu, PD-4b) or the projection panel. One decision for
    both: only a panel _livelu builds drops the card's pre-game rows, and only once either team has started (PD-4b-b)"""
    L,on=_LL[k],_ON[k]   # OC-1: the decision made once before the bracket (the card's chips follow it)
    return f'<div class="bkp bkp-{k}">{card(a,b,w,f"Week {w} · {lab}"+("" if _known(k,a) and _known(k,b) else " · Projected"),on,ab=True,sl=True)}{L or lineup(a,b,w,"b")}</div>'
# OC-1: FCFIT also whenever an unplayed opened card holds a name with an approved short form (was: only once a result exists)
_FCX=bool(AW) or any(_fab(t) for k,w,(a,b),lab in GAMES if not (FINAL or _GD(a,b,w)) for t in (a,b)) or (not FINAL and any(_fab(t) for t in H))   # MU-15 B: the builder's card too
bpan=''.join(f'<div class="bkp bkp-{k}">{fcard(a,b,w,f"Week {w} · {lab} · Final")}{flineup(a,b,w)}</div>' if FINAL or _GD(a,b,w) else _upan(k,w,a,b,lab) for k,w,(a,b),lab in GAMES)
# ---------- build-a-matchup (team A, team B, week)
def dd(k,lab):
    return (f'<details class="dd dd-{k}"><summary><span class="ddk">{lab}</span>'+''.join(f'<span class="sv sv-{i}">{e(SHORT[t])}</span>' for i,t in enumerate(H))+
            '<svg viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></summary>'
            f'<div class="ddm">'+''.join(f'<label for="p{k}-{i}"><i>{i+1}</i>{e(t)}</label>' for i,t in enumerate(H))+'</div></details>')
WSP=len({json.dumps([[q and q['pid'] for q in BEST[(t,w)]] for t in H]) for w in WEEKS})>1 or bool(PROJ)
_GM={(w,frozenset(p)) for k,w,p,_ in GAMES}
def _bpan(a,b,w):
    rn=RND[w] if (w,frozenset((a,b))) in _GM else 'Custom'
    if FINAL or _GD(a,b,w):return f'{fcard(a,b,w,f"Week {w} · {rn} · Final")}{flineup(a,b,w,"p")}'
    if PW and w==PW:
        L=_livelu(a,b,w,'p',chk=False)
        if L:
            on=_plive(a,w)[2] or _plive(b,w)[2]
            hdr=f'Week {w} · {rn}'+(' · Live' if on and not _bdone(a,b,w) else '')
            return f'{card(a,b,w,hdr,live=on,ab=True,sl=True)}{L}'
    return f'{card(a,b,w,f"Week {w} · {RND[w]}",ab=True)}{lineup(a,b,w)}'
def bpanel(i,j):
    a,b=H[i],H[j]
    if WSP:
        return ''.join(f'<div class="ppn pp-{i}-{j}-{w}">{_bpan(a,b,w)}</div>' for w in WEEKS)
    lab=''.join(f'<span class="pwl pwl-{w}">Week {w} · {RND[w]}</span>' for w in WEEKS)
    return f'<div class="ppn pp-{i}-{j}">{card(a,b,15,lab,ab=True)}{lineup(a,b,15)}</div>'
import po_sched
_SR,_SPICK,_SPAN,_SCSS=po_sched.build(H,SHORT,e,WEEKS,mp,setlineup,pool,dd,opt=lambda t,w:{q['pid'] for q in BEST[(t,w)] if q},byes=S[:lg.BYE_N],held=held,slots=SLOTS,best=lambda t,w:BEST[(t,w)])
_PW0=PW if PW in WEEKS else 17
radios=('<input type="radio" name="pview" id="pv-b" class="lr" checked>'+('' if FINAL else '<input type="radio" name="pview" id="pv-c" class="lr"><input type="radio" name="pview" id="pv-s" class="lr">'+_SR)+''.join(f'<input type="radio" name="bk" id="bk-{k}" class="lr"{" checked" if n==0 else ""}>' for n,(k,*_) in enumerate(GAMES))+
        ('' if FINAL else ''.join(f'<input type="radio" name="pa" id="pa-{i}" class="lr"{" checked" if i==0 else ""}>' for i in range(lg.N))+
        ''.join(f'<input type="radio" name="pb" id="pb-{i}" class="lr"{" checked" if i==1 else ""}>' for i in range(lg.N))+
        ''.join(f'<input type="radio" name="pw" id="pw-{w}" class="lr"{" checked" if w==_PW0 else ""}>' for w in WEEKS))+
        ''.join(f'<input type="radio" name="{k}col" id="{k}cl-p" class="lr" checked><input type="radio" name="{k}col" id="{k}cl-t" class="lr"><input type="radio" name="{k}lopt" id="{k}lo-a" class="lr" checked><input type="radio" name="{k}lopt" id="{k}lo-o" class="lr"><input type="radio" name="{k}lview" id="{k}lv-p" class="lr" checked><input type="radio" name="{k}lview" id="{k}lv-s" class="lr"><input type="radio" name="{k}lrank" id="{k}rk-t" class="lr" checked><input type="radio" name="{k}lrank" id="{k}rk-g" class="lr">' for k in ('b' if FINAL else 'bp')))
import gzip,base64
if FINAL:PPX=''
elif WSP:
    # PS-4d: the matchup builder's names carry no data-ps: in its gzip blocks the ids cost 131 KB of first-load HTML (BBP; target < 15 KB)
    MB._PS[0]=''
    _M={f'{i}-{j}-{w}':f'<div class="ppn">{_bpan(H[i],H[j],w)}</div>' for i in range(lg.N) for j in range(lg.N) if i!=j for w in WEEKS}
    MB._PS[0]='s'
    open(P+'po_static.html','w',encoding='utf-8').write(''.join(f'<div class="ppn pp-{k}">{v[17:]}' for k,v in _M.items()))
    open(P+'po_static.css','w').write(','.join(f'#pa-{i}:checked~#pb-{j}:checked~#pw-{w}:checked~.pp-{i}-{j}-{w}' for i in range(lg.N) for j in range(lg.N) if i!=j for w in WEEKS)+'{display:block}')
    # one gzip block per first team, unpacked only when that team is picked; the page keeps one block at a time
    # (2026-11-05: unpacking the whole set kept every pairing x week panel in memory, 36 MB BBP / 54 MB YILM of strings)
    _G={}
    for k,v in _M.items():_G.setdefault(k.split('-')[0],{})[k]=v
    _Z={a:base64.b64encode(gzip.compress(json.dumps(g,separators=(",",":")).encode(),9,mtime=0)).decode() for a,g in _G.items()}
    PPX=('<div class="ppx" aria-live="polite"></div>'+''.join(f'<script type="text/plain" id="ppz-{a}">{z}</script>' for a,z in _Z.items())+
         '<script>(function(){var G=null,M=null,P=null,x=document.querySelector(".ppx");'
         'function v(n){var r=document.querySelector("input[name="+n+"]:checked");return r?r.id.split("-")[1]:null}'
         'function load(a){if(G===a&&P)return P;G=a;M=null;var e=document.getElementById("ppz-"+a);if(!e)return P=Promise.resolve();'
         'var b=atob(e.textContent),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);'
         'P=new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).text().then(function(t){if(G===a)M=JSON.parse(t)});return P}'
         'function draw(){var a=v("pa"),b=v("pb"),w=v("pw");if(a===b){x.innerHTML="";return}'
         'load(a).then(function(){if(v("pa")!==a||v("pb")!==b||v("pw")!==w)return;x.innerHTML=M&&M[a+"-"+b+"-"+w]||"";window.__fcfP&&window.__fcfP();window.luFit&&window.luFit();window.stFit&&window.stFit()}).catch(function(){x.innerHTML=\'<div class="psame" style="display:block">This browser cannot open the matchup builder.</div>\'})}'
         'document.addEventListener("change",function(e){var n=e.target&&e.target.name;if(n==="pa"||n==="pb"||n==="pw")draw()});'
         'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",draw);else draw()})()</script>')
else:
    PPX=''.join(bpanel(i,j) for i in range(lg.N) for j in range(lg.N) if i!=j)
wk='<div class="pseg pwk" role="group" aria-label="Week">'+''.join(f'<label for="pw-{w}">Wk {w}</label>' for w in WEEKS)+'</div>'
def placings():
    # places 1-6 from the placement games (1st, 3rd, 5th) in the winners bracket; 7-10 by regular-season seed
    if not ACT:return ''
    from finals import finals as _finals  # the one placing rule (SIM-1, 2026-12-03): Team Hub's tiles and the page's FINP read it too
    pl={p_:t for t,(p_,_r) in _finals(P,H).items()}
    if len(pl)<6:return ''
    # 2026-12-02 (brief FR-3a): its own panel in the Leaderboards recipe (section.lbx, .posh head, .lbd subtitle, .lbr rows,
    # .lbn name, .lbv figure); place = an ordinal figure (FR-3ab: Team Hub's ordn(), no chip: the chip read as the bracket's seed chip),
    # team picture = the Stats-table .pav (22px; Leaderboards rows carry none), SEED a plain figure, W-L the record.
    # Two columns from 1100px (first half left, column-major), each with its SEED / W-L head; one list below.
    try:  # approved short team names (DESIGN.md §2.16), single source: PSN in pos/build_pos.py (read as paper_build.py does)
        import ast;PSN=ast.literal_eval(re.search(r'^PSN=(\{.*?\})',open(P+'pos/build_pos.py',encoding='utf-8').read(),re.M).group(1))
    except Exception:PSN={}
    from assess import ordn  # Team Hub's ordinal helper (th_build_v1 takes it from here; th_build.ordn is the same function)
    ps=sorted(pl);n=len(ps);half=(n+1)//2
    def row(p_):
        t=pl[p_];ab=f' data-ab="{e(PSN[t])}"' if PSN.get(t) and PSN[t]!=t else ''
        W,L=T[t][0],T[t][1]
        return (f'<div class="lbr pfpr" role="listitem" aria-label="{ordn(p_)}, {e(t)}, seed {seed(t)}, {W}-{L}">'
                f'<b class="pfpo" aria-hidden="true">{ordn(p_)}</b>'
                f'<i class="pav" data-avt="{e(t)}" aria-hidden="true"></i><span class="lbn" data-f="{e(t)}"{ab} aria-hidden="true">{e(t)}</span>'
                f'<span class="lbv pfps" aria-hidden="true">{seed(t)}</span><span class="lbv pfpw2" aria-hidden="true">{W}-{L}</span></div>')
    # an invisible zero-height row holding the widest ordinal ("10th"; YILM "12th") in the place column, so both halves
    # (one list below 1100px, two columns from 1100px) share one place-column width; a row of its own (not in the head line)
    # so it inherits the rows' letter-spacing / case, not the head's
    wo=max((ordn(p_) for p_ in ps),key=len)
    hd=('<div class="pfhd" aria-hidden="true"><span class="pfhp">Place</span><span class="pfhs">Seed</span><span class="pfhw">W-L</span></div>'
        f'<div class="pfgr" aria-hidden="true"><b class="pfpo">{wo}</b></div>')
    col=lambda c,ps_:f'<div class="pfpc{c}" role="list">'+hd+''.join(row(p_) for p_ in ps_)+'</div>'
    fit=('<script>(function(){var R=document.createRange();'
         'function ov(n){R.selectNodeContents(n);return R.getBoundingClientRect().right>n.getBoundingClientRect().right+.05}'
         'function fit(){var a=[].slice.call(document.querySelectorAll(".pfpr .lbn"));a.forEach(function(n){if(n.textContent!==n.dataset.f)n.textContent=n.dataset.f;n.style.fontSize=""});'
         'a=a.filter(function(n){return n.clientWidth});var o=a.filter(ov),r={rows:a.length,ab:0,px:null};'
         'o.forEach(function(n){if(n.dataset.ab){n.textContent=n.dataset.ab;r.ab++}});o=o.filter(ov);'
         'for(var z=13.5;o.length&&z>=11;z-=.5){o.forEach(function(n){n.style.fontSize=z+"px"});r.px=z;o=o.filter(ov)}r.still=o.length;window.__pfFit=r}'
         'addEventListener("resize",fit);document.addEventListener("change",fit);document.addEventListener("panebuilt",fit);'
         'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",fit);else fit();'
         'if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit)})()</script>')
    return ('<section class="lbx pfpp" aria-labelledby="pfph"><div class="posh"><b id="pfph">Final placings</b></div>'
            '<div class="lbd">Playoff results, then regular-season seed</div>'
            '<div class="pfpx">'+col('',ps[:half])+'<i class="pfpd" aria-hidden="true"></i>'+col(' pfpc2',ps[half:])+'</div></section>'+fit)
_PSUB='bracket from Sleeper' if _FNL.custom(P,H) else 'seeds by record, then points for'
if FINAL:
    sec=('<section class="pox" aria-labelledby="poh">'+radios+
         f'<div class="posh"><b id="poh">Playoffs</b></div><div class="prsub">Final · {_PSUB}</div>'+br+
         '<div class="bkx">'+bpan+'</div>'+FCFIT+placings()+'</section>')
else:
    sec=('<section class="pox" aria-labelledby="poh">'+radios+
     f'<div class="posh"><b id="poh">Playoffs</b></div><div class="prsub">{f"Week {PW}" if PW else "If the season ended today"} · {_PSUB}</div>'
     '<div class="pseg pvw" role="group" aria-label="Playoff view"><label for="pv-b">Bracket</label><label for="pv-c">Matchup</label><label for="pv-s">Schedule</label></div>'+br+
     '<div class="bkx">'+bpan+'</div>'+FCFIT+
     '<div class="cpk ppk">'+dd('a','A')+dd('b','B')+'</div>'+wk+
     '<div class="psame">Pick two different teams.</div>'+PPX+_SPICK+_SPAN+'</section>')
def _lc(k,sc):
    q=lambda r,t:','.join(f'#{k}{r}:checked~{c} {t}' for c in sc)
    return (q('lo-a',f'.lsw label[for="{k}lo-a"]')+','+q('lo-o',f'.lsw label[for="{k}lo-o"]')+','+q('lv-p',f'.lvw label[for="{k}lv-p"]')+','+q('lv-s',f'.lvw label[for="{k}lv-s"]')+','+q('rk-t',f'.lrw label[for="{k}rk-t"]')+','+q('rk-g',f'.lrw label[for="{k}rk-g"]')+','+q('cl-p',f'.lcw label[for="{k}cl-p"]')+','+q('cl-t',f'.lcw label[for="{k}cl-t"]')+'{background:var(--chalk);color:var(--ink)}'
            +q('lo-o','.hrv-a')+'{display:none}'+q('lo-o','.hrv-o')+'{display:inline}'+q('lo-o','.lus-a')+'{display:none}'+q('lo-o','.lus-o')+'{display:block}'+q('lv-s','.lsv')+'{display:block}'+q('lv-s','.lpv')+'{display:none}'+q('rk-g','.pq .pqi>b.rkt')+'{display:none}'+q('rk-g','.pq .pqi>b.rkg')+'{display:block}'
            +''.join(MB.team_tiles(f'#{k}cl-t:checked~{c}') for c in sc))
css=_lc('b',['.bkx'])+('' if FINAL else _lc('p',['.ppx','.ppn']))
css+=(':root:not(.retro) .pox .ppk{--ca:#7fa6ff;--cb:#f59a52}.pvw{display:inline-flex;margin:0 0 14px}#pv-b:checked~.pvw label[for="pv-b"],#pv-c:checked~.pvw label[for="pv-c"],#pv-s:checked~.pvw label[for="pv-s"]{background:var(--chalk);color:var(--ink)}'
      '#pv-s:checked~.prd,#pv-s:checked~.rkey,#pv-s:checked~.bkx,#pv-s:checked~.ppk,#pv-s:checked~.pwk,#pv-s:checked~.psame,#pv-s:checked~.ppx,#pv-s:checked~.ppn,'
      '#pv-b:checked~.psk,#pv-b:checked~.psx,#pv-b:checked~.pskey,#pv-c:checked~.psk,#pv-c:checked~.psx,#pv-c:checked~.pskey,'
      '#pv-c:checked~.prd,#pv-c:checked~.rkey,#pv-c:checked~.bkx,'
      '#pv-b:checked~.ppk,#pv-b:checked~.pwk,#pv-b:checked~.psame,#pv-b:checked~.ppx,#pv-b:checked~.ppn{display:none!important}')
# selected bracket card (BK-1): its --chalk border made effective over readability.css's --frame cleanup (ID + !important);
# the retro theme marks it with its own white inner ring and keeps its frame border, hence :not(.retro)
css+=_SCSS+BRCSS+''.join(f'#bk-{k}:checked~.pbr label[for="bk-{k}"]{{border-color:var(--chalk);box-shadow:inset 0 0 0 1px var(--chalk)}}#bk-{k}:checked~.prd label[for="bk-{k}"]{{border-color:var(--chalk);background:var(--deck-2)}}:root:not(.retro) #bk-{k}:checked~.prd label[for="bk-{k}"]{{border-color:var(--chalk)!important}}#bk-{k}:checked~.bkx .bkp-{k}{{display:block}}' for k,*_ in GAMES)
css+=''.join(f'#pa-{i}:checked~.ppk .dd-a .sv-{i},#pb-{i}:checked~.ppk .dd-b .sv-{i}{{display:inline}}#pa-{i}:checked~.ppk .dd-a label[for="pa-{i}"],#pb-{i}:checked~.ppk .dd-b label[for="pb-{i}"]{{background:var(--chalk);color:var(--ink)}}#pa-{i}:checked~.ppk .dd-a label[for="pa-{i}"] i,#pb-{i}:checked~.ppk .dd-b label[for="pb-{i}"] i{{color:inherit}}#pa-{i}:checked~#pb-{i}:checked~.psame{{display:block}}' for i in range(lg.N))
css+=''.join(f'#pw-{w}:checked~.pwk label[for="pw-{w}"]{{background:var(--chalk);color:var(--ink)}}' for w in WEEKS)
if WSP:
    css+='.ppx .ppn{display:block}'
else:
    css+=','.join(f'#pa-{i}:checked~#pb-{j}:checked~.pp-{i}-{j}' for i in range(lg.N) for j in range(lg.N) if i!=j)+'{display:block}'
    css+=''.join(f'#pw-{w}:checked~.ppn .pwl-{w}{{display:inline}}' for w in WEEKS)
css+=('.pfpx{display:grid;grid-template-columns:minmax(0,1fr)}.pfpd{display:none}'
      '.pfpc{display:grid;grid-template-columns:auto 10px 22px 8px minmax(0,1fr) 12px auto 12px auto}'
      '.pfpr,.pfhd,.pfgr{grid-column:1/-1;grid-template-columns:auto 10px 22px 8px minmax(0,1fr) 12px auto 12px auto;column-gap:0}'
      '@supports (grid-template-columns:subgrid){.pfpr,.pfhd,.pfgr{grid-template-columns:subgrid}}'
      '.pfgr{grid-column:1/-1;display:grid;grid-template-columns:subgrid;height:0;overflow:hidden;visibility:hidden}.pfpo{grid-column:1;justify-self:start;font-family:var(--display);font-weight:700;font-size:16px;color:var(--chalk);font-variant-numeric:tabular-nums;white-space:nowrap}.pfpr>.pav{grid-column:3}.pfpr>.lbn{grid-column:5}.pfpr>.pfps{grid-column:7}.pfpr>.pfpw2{grid-column:9}'
      '.pfpr .pav{display:block;flex:none;width:22px;height:22px;border-radius:50%;background-color:var(--deck-2);background-position:center;background-size:cover;background-repeat:no-repeat}'
      '.pfpr .pav.nl{visibility:hidden}'
      '.pfpr .lbn{overflow:visible;text-overflow:clip;color:var(--chalk)}.pfpr .lbv{color:var(--text-dim)}'
      '.pfhd{display:grid;padding:0 0 6px;font-family:var(--display);font-weight:600;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--text-dim)}'
      '.pfhd>span{justify-self:end;width:0;display:flex;justify-content:flex-end;white-space:nowrap;translate:var(--pfhx,0px) 0}.pfhd>.pfhp{grid-column:1;justify-self:start;justify-content:flex-start;translate:var(--pfhpx,0px) 0}.pfhd>.pfhs{grid-column:7}.pfhd>.pfhw{grid-column:9}'
      '.pfpc2>.pfhd{display:none}'
      '@media (min-width:1100px){.pfpx{grid-template-columns:minmax(0,1fr) 2px minmax(0,1fr);column-gap:12px}.pfpd{display:block;background:var(--frame)}.pfpc2>.pfhd{display:grid}}') if FINAL else ''
if _LVC[0]:print(f'live-panel check: {_LVC[0]} teams, {_LVC[1]} off',file=sys.stderr)
MB.needchk(sec+''.join(_M.values()) if '_M' in globals() else sec,'Playoffs')
open(P+'po_section.html','w',encoding='utf-8').write(sec);open(P+'po_css.css','w',encoding='utf-8').write(css)
if __name__=='__main__':
    print('seeds',[SHORT[t] for t in S],'WSP',WSP,'size',len(sec))
    for k,w,(a,b),lab in GAMES:print(k,w,SHORT[a],PT[(a,w)],SHORT[b],PT[(b,w)],winp(a,b,w))
