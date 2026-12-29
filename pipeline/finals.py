# Final standings of a finished season (SIM-1b, 2026-12-02): {team: [place, round]} or {} when the season is not final.
# place: 1-6 from the placement games (1st, 3rd, 5th) of the winners bracket, 7+ by regular-season seed (the rule
# Playoffs > Final placings prints); round: the deepest main-bracket game the team played (placement games other than the
# championship do not count): Champion / Runner-up / Semi-final / Wild card / Missed. Read by rebuild.py (const FINP) and th_build.py.
import json
# MU-15b (2026-12-09): the ONE set of playoff game labels, read by po_build.py (bracket games, opened cards) and mu_build.py (Matchups'
# playoff weeks: round strips and card headers). A game of the winners bracket's main rounds by week; a placement game by its place.
RLAB={15:'Wild Card',16:'Semi Final',17:'Championship'}
def plab(p):return f'{p}{"st" if p==1 else "nd" if p==2 else "rd" if p==3 else "th"} Place'
# MU-16 (2026-12-15): the ONE source of the winners bracket's pairs, read by po_build.py (the bracket, GAMES) and mu_build.py
# (Matchups' live playoff week). Sleeper's /matchups/<week> ids for a playoff week can be placeholders until its games are set
# (2026 Week 15 on both leagues: seed 1 v seed 5 and so on), so Matchups takes its pairs from here, not from those ids.
def _wbslots(P,H):
    if not P:return None
    try:
        W,_=brackets(P);RN={int(k):v for k,v in json.load(open(P+'cmp_extra.json',encoding='utf-8'))['rn'].items()}
        main=[m for m in W if m.get('p') in (None,1)]
        r1=[m for m in main if m.get('r')==1];r2=[m for m in main if m.get('r')==2];r3=[m for m in main if m.get('r')==3]
        if len(r1)!=2 or len(r2)!=2:return None
        bym={m['m']:m for m in main if 'm' in m};fm=r3[0] if len(r3)==1 else None
        f1,f2=((fm.get('t1_from') or {}).get('w') if fm else None),((fm.get('t2_from') or {}).get('w') if fm else None)
        if f1 in bym and f2 in bym and f1!=f2 and bym[f1].get('r')==2 and bym[f2].get('r')==2:sf1,sf2=bym[f1],bym[f2]
        else:sf1,sf2=sorted(r2,key=lambda m:m.get('m',0))
        def _semi(sm):
            for sk,fk,ok in (('t1','t1_from','t2_from'),('t2','t2_from','t1_from')):
                if sm.get(fk):continue
                rid=sm.get(sk);qw=(sm.get(ok) or {}).get('w')
                if rid in RN and RN[rid] in H and qw in bym and bym[qw].get('r')==1:return RN[rid],bym[qw]
            return None,None
        b1,q2m=_semi(sf1);b2,q1m=_semi(sf2)
        if not(b1 and b2 and q1m and q2m and q1m is not q2m):return None
        def _pair(qm):
            a,b=qm.get('t1'),qm.get('t2')
            if a not in RN or b not in RN or RN[a] not in H or RN[b] not in H:return None
            ta,tb=RN[a],RN[b]
            return (ta,tb) if H.index(ta)<H.index(tb) else (tb,ta)
        q1,q2=_pair(q1m),_pair(q2m)
        if not(q1 and q2):return None
        tms=[b1,b2,q1[0],q2[0],q2[1],q1[1]]
        if len(set(tms))!=6:return None
        return {'byes':(b1,b2),'q1':q1,'q2':q2,'sf1':sf1,'sf2':sf2,'fin':fm,'rn':RN,'teams':tms}
    except Exception:return None
def teams(P,H):return wb['teams'] if (wb:=_wbslots(P,H)) else H[:6]
def byes(P,H):return list(wb['byes']) if (wb:=_wbslots(P,H)) else []
def custom(P,H):return bool(wb and (wb['byes']!=(H[0],H[1]) or wb['q1']!=(H[2],H[5]) or wb['q2']!=(H[3],H[4]))) if len(H)>=6 and (wb:=_wbslots(P,H)) else False
def bracket(H,win,upto=17,P=None):
    """MU-16 / MU-17: the winners bracket's main games by week as the Playoffs tab draws them (from Sleeper's winners_bracket
    when P is given and valid, else 6 teams, seeds 1-2 bye, fixed bracket):
    {15: [qf1, qf2], 16: [sf1, sf2], 17: [fin]}, weeks 15..upto. win(a, b, w) = the team that advances from game (a, b) of week w."""
    if P and (wb:=_wbslots(P,H)):
        b1,b2=wb['byes'];q1,q2=wb['q1'],wb['q2'];RN=wb['rn'];B={15:[q1,q2]}
        def _p(m,fb):
            if m and m.get('t1') in RN and m.get('t2') in RN and m['t1']!=m['t2'] and RN[m['t1']] in H and RN[m['t2']] in H:
                return (RN[m['t1']],RN[m['t2']])
            return fb()
        if upto>15:
            s1=_p(wb['sf1'],lambda:None);s2=_p(wb['sf2'],lambda:None)
            w1=win(*q1,15) if not s2 else None;w2=win(*q2,15) if not s1 else None
            B[16]=[s1 or (b1,w2),s2 or (b2,w1)]
            if upto>16:B[17]=[_p(wb['fin'],lambda:(win(*B[16][0],16),win(*B[16][1],16)))]
        return B
    S=H[:6];q1=(S[2],S[5]);q2=(S[3],S[4]);B={15:[q1,q2]}
    if upto>15:
        w1=win(*q1,15);w2=win(*q2,15);B[16]=[(S[0],w2),(S[1],w1)]
        if upto>16:B[17]=[(win(*B[16][0],16),win(*B[16][1],16))]
    return B
def _fill_bracket(br,wmap,REG=14):
    """MU-18: fill missing t1/t2 (from t1_from/t2_from) and missing w/l (from completed week scores in po_actual.json 'w')
    when Sleeper has not yet advanced winners_bracket/losers_bracket after a completed playoff week. Never overwrites non-None values."""
    if not br or not wmap:return list(br or [])
    out=[dict(m) for m in br];bym={m['m']:m for m in out if 'm' in m}
    for r in sorted({m.get('r') for m in out if m.get('r') is not None}):
        wk=wmap.get(str(REG+r)) or {}
        for m in out:
            if m.get('r')!=r:continue
            for tk,fk in (('t1','t1_from'),('t2','t2_from')):
                f=m.get(fk)
                if m.get(tk) is None and isinstance(f,dict):
                    key='w' if 'w' in f else 'l' if 'l' in f else None
                    src=bym.get(f.get(key)) if key else None
                    if src and src.get(key) is not None:m[tk]=src[key]
            if m.get('w') is None and m.get('t1') is not None and m.get('t2') is not None:
                pa,pb=wk.get(str(m['t1'])),wk.get(str(m['t2']))
                if pa and pb:
                    w_=m['t1'] if pa[1]>=pb[1] else m['t2']
                    m['w'],m['l']=w_,(m['t2'] if w_==m['t1'] else m['t1'])
    return out
def brackets(P):
    """MU-16: Sleeper's (winners, losers) brackets as lists of games ({r, m, t1, t2, w, l, p}): po_actual.json's 'bracket' /
    'losers', else pull_po.json's (MU-16b), else the season's capture (YILM: history/raw/<league.json season>/core.json.gz, read from the repo's pipeline/ when
    the build runs in a .season workspace); [] for a bracket neither has (BBP before its first playoff result). Never raises."""
    W=L=None;A={}
    try:
        A=json.load(open(P+'po_actual.json',encoding='utf-8'));W,L=A.get('bracket'),A.get('losers')
    except Exception:pass
    if W is None or L is None:   # MU-16b: pull_po.json 'bracket' / 'losers' (sleeper.mjs pullPlayoffs, every weekly / daily / push run)
        try:
            X=json.load(open(P+'pull_po.json',encoding='utf-8'))
            if W is None:W=X.get('bracket')
            if L is None:L=X.get('losers')
        except Exception:pass
    if W is None or L is None:
        try:
            import gzip,re
            y=json.load(open(P+'league.json',encoding='utf-8'))['season']
            R=P.split('/.season/')[0]+'/pipeline/' if '/.season/' in P else P
            C=json.load(gzip.open(R+f'history/raw/{y}/core.json.gz'))
            g=lambda s:next((v for k,v in C.items() if re.search(r'/league/\d+/'+s+'$',k)),None)
            W=g('winners_bracket') if W is None else W;L=g('losers_bracket') if L is None else L
        except Exception:pass
    wmap=A.get('w') or {}
    try:REG=int(json.load(open(P+'league.json',encoding='utf-8'))['po_start'])-1
    except Exception:REG=14
    return _fill_bracket(W,wmap,REG),_fill_bracket(L,wmap,REG)
RND=('Runner-up','Semi-final','Wild card')  # rounds counted back from the championship game
def seeds(P,H,byes=True):
    """SIM-2 (2026-12-03): the regular season is complete but the playoffs are not: what the standings alone settle.
    {team: [seed, entry]}. byes=True (BBP): 'Bye' (top po_byes seeds), 'Wild card' (the other playoff seeds), 'Missed'.
    byes=False (YILM: no byes on its Standings surfaces, Nicklaus 2026-11-03): 'In' (every playoff seed), 'Missed'.
    The site's choice is SEED_BYES on the SIM_SETTLED line of rebuild.py and th_build.py (same value in both).
    Playoff size from league.json (lg.py's source) when present, else 6 teams / 2 byes (BBP, lg.py's own fallback)."""
    try:L=json.load(open(P+'league.json',encoding='utf-8'));po,by=int(L['po_teams']),int(L.get('po_byes',2))
    except Exception:po,by=6,2
    wb=_wbslots(P,H)
    po_s=set(wb['teams']) if wb else set(H[:po])
    by_s=set(wb['byes']) if wb else set(H[:by])
    R=reached(P)  # PD-2: alive = the round a playoff team is in; out = 'Out · <round it went out in>' ({} before any playoff result)
    if not byes:S={t:[i+1,'In' if t in po_s else 'Missed'] for i,t in enumerate(H)}
    else:S={t:[i+1,'Bye' if t in by_s else 'Wild card' if t in po_s else 'Missed'] for i,t in enumerate(H)}
    for t,(rd,out) in R.items():
        if t not in S:continue
        if out:S[t]=[S[t][0],'Out · '+rd,'Lost in the '+rd.lower()]   # PD-2: [seed, value, title]; the page dims it (.z)
        else:S[t][1]=rd
    return S
def pweek(P,G,REG=14,done=None):
    """PD-3 (2026-12-04): the bracket's current week PW. Regular season (G < REG): G+1. Regular season complete (G == REG):
    REG+1 + the number of consecutive finished playoff weeks from REG+1, at most REG+3. done = the finished playoff weeks
    (YILM: from its capture's schedule); default = the weeks in po_actual.json 'w' (BBP's record of finished playoff weeks;
    no file / a bad file = none). None once week REG+3 (the championship) is finished: FINAL, no live week. Never raises.
    Readers: run.py (BBP weekly and live modes), season_replay.py (YILM live step), po_build.py (_plive)."""
    try:
        if G<REG:return G+1
        if done is None:
            try:done={int(k) for k in (json.load(open(P+'po_actual.json',encoding='utf-8')).get('w') or {})}
            except Exception:done=set()
        done={int(w) for w in done}
        if REG+3 in done:return None
        n=0
        while n<2 and REG+1+n in done:n+=1
        return REG+1+n
    except Exception:return G+1
RCH=('Final','Semi-final','Wild card')  # a round, counted back from the championship game
def reached(P):
    """PD-2 (2026-12-04): {team: (round, out)} from po_actual.json's winners bracket while the playoffs are unfinished;
    {} without the file. out=True: the team lost a main-bracket game; round = the round of that game. Otherwise round = the round the
    team is in: round 1 once its own game is played, round r >= 2 once every main game of round r-1 is decided (it has advanced, by
    a win or a bye). Teams with no counted round keep the seeded entry (Bye / Wild card, YILM In); 'Missed' is never touched."""
    try:
        A=json.load(open(P+'po_actual.json',encoding='utf-8'));RN={int(k):v for k,v in json.load(open(P+'cmp_extra.json',encoding='utf-8'))['rn'].items()}
        br=brackets(P)[0];main=[m for m in br if m.get('p') in (None,1)]
        if not main:return {}
        top=max(m['r'] for m in main);deep={};lost={}
        done=lambda r:all(m.get('w') for m in main if m['r']==r)
        for m in main:
            if m.get('w') and m.get('l') in RN:lost[RN[m['l']]]=m['r']
            if not (m.get('w') if m['r']==1 else done(m['r']-1)):continue
            for k in ('t1','t2'):
                if m.get(k) in RN:t=RN[m[k]];deep[t]=max(deep.get(t,0),m['r'])
        out={t:(RCH[top-r],True) for t,r in lost.items() if 0<=top-r<len(RCH)}
        return {**{t:(RCH[top-r],False) for t,r in deep.items() if 0<=top-r<len(RCH)},**out}
    except Exception:return {}
def finals(P,H):
    try:
        A=json.load(open(P+'po_actual.json',encoding='utf-8'));RN={int(k):v for k,v in json.load(open(P+'cmp_extra.json',encoding='utf-8'))['rn'].items()}
    except Exception:return {}
    br=brackets(P)[0];pl={}
    for m in br:
        if m.get('p') in (1,3,5) and m.get('w'):pl[m['p']]=RN[m['w']];pl[m['p']+1]=RN[m['l']]
    if len(pl)<6:return {}
    placed=set(pl.values())
    for i,t in enumerate(t for t in H if t not in placed):pl[7+i]=t
    main=[m for m in br if m.get('p') in (None,1)];top=max(m['r'] for m in main);deep={}
    for m in main:
        for k in ('t1','t2'):
            if m.get(k):t=RN[m[k]];deep[t]=max(deep.get(t,0),m['r'])
    return {t:[p,'Champion' if p==1 else (RND[top-deep[t]] if t in deep and top-deep[t]<len(RND) else 'Missed')] for p,t in pl.items()}
