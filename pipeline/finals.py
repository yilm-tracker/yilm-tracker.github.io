# Final standings of a finished season (SIM-1b, 2026-12-02): {team: [place, round]} or {} when the season is not final.
# place: 1-6 from the placement games (1st, 3rd, 5th) of the winners bracket, 7+ by regular-season seed (the rule
# Playoffs > Final placings prints); round: the deepest main-bracket game the team played (placement games other than the
# championship do not count): Champion / Runner-up / Semi-final / Wild card / Missed. Read by rebuild.py (const FINP) and th_build.py.
import json
# MU-15b (2026-12-09): the ONE set of playoff game labels, read by po_build.py (bracket games, opened cards) and mu_build.py (Matchups'
# playoff weeks: round strips and card headers). A game of the winners bracket's main rounds by week; a placement game by its place.
RLAB={15:'Wild Card',16:'Semi Final',17:'Championship'}
def plab(p):return f'{p}{"st" if p==1 else "nd" if p==2 else "rd" if p==3 else "th"} Place'
RND=('Runner-up','Semi-final','Wild card')  # rounds counted back from the championship game
def seeds(P,H,byes=True):
    """SIM-2 (2026-12-03): the regular season is complete but the playoffs are not: what the standings alone settle.
    {team: [seed, entry]}. byes=True (BBP): 'Bye' (top po_byes seeds), 'Wild card' (the other playoff seeds), 'Missed'.
    byes=False (YILM: no byes on its Standings surfaces, Nicklaus 2026-11-03): 'In' (every playoff seed), 'Missed'.
    The site's choice is SEED_BYES on the SIM_SETTLED line of rebuild.py and th_build.py (same value in both).
    Playoff size from league.json (lg.py's source) when present, else 6 teams / 2 byes (BBP, lg.py's own fallback)."""
    try:L=json.load(open(P+'league.json',encoding='utf-8'));po,by=int(L['po_teams']),int(L.get('po_byes',2))
    except Exception:po,by=6,2
    R=reached(P)  # PD-2: alive = the round a playoff team is in; out = 'Out · <round it went out in>' ({} before any playoff result)
    if not byes:S={t:[i+1,'In' if i<po else 'Missed'] for i,t in enumerate(H)}
    else:S={t:[i+1,'Bye' if i<by else 'Wild card' if i<po else 'Missed'] for i,t in enumerate(H)}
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
        main=[m for m in (A.get('bracket') or []) if m.get('p') in (None,1)]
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
    br=A.get('bracket') or [];pl={}
    for m in br:
        if m.get('p') in (1,3,5) and m.get('w'):pl[m['p']]=RN[m['w']];pl[m['p']+1]=RN[m['l']]
    if len(pl)<6:return {}
    for i,t in enumerate(H[6:]):pl[7+i]=t
    main=[m for m in br if m.get('p') in (None,1)];top=max(m['r'] for m in main);deep={}
    for m in main:
        for k in ('t1','t2'):
            if m.get(k):t=RN[m[k]];deep[t]=max(deep.get(t,0),m['r'])
    return {t:[p,'Champion' if p==1 else (RND[top-deep[t]] if t in deep and top-deep[t]<len(RND) else 'Missed')] for p,t in pl.items()}
