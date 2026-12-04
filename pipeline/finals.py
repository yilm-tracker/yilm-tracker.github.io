# Final standings of a finished season (SIM-1b, 2026-12-02): {team: [place, round]} or {} when the season is not final.
# place: 1-6 from the placement games (1st, 3rd, 5th) of the winners bracket, 7+ by regular-season seed (the rule
# Playoffs > Final placings prints); round: the deepest main-bracket game the team played (placement games other than the
# championship do not count): Champion / Runner-up / Semi-final / Wild card / Missed. Read by rebuild.py (const FINP) and th_build.py.
import json
RND=('Runner-up','Semi-final','Wild card')  # rounds counted back from the championship game
def seeds(P,H,byes=True):
    """SIM-2 (2026-12-03): the regular season is complete but the playoffs are not: what the standings alone settle.
    {team: [seed, entry]}. byes=True (BBP): 'Bye' (top po_byes seeds), 'Wild card' (the other playoff seeds), 'Missed'.
    byes=False (YILM: no byes on its Standings surfaces, Nicklaus 2026-11-03): 'In' (every playoff seed), 'Missed'.
    The site's choice is SEED_BYES on the SIM_SETTLED line of rebuild.py and th_build.py (same value in both).
    Playoff size from league.json (lg.py's source) when present, else 6 teams / 2 byes (BBP, lg.py's own fallback)."""
    try:L=json.load(open(P+'league.json',encoding='utf-8'));po,by=int(L['po_teams']),int(L.get('po_byes',2))
    except Exception:po,by=6,2
    if not byes:return {t:[i+1,'In' if i<po else 'Missed'] for i,t in enumerate(H)}
    return {t:[i+1,'Bye' if i<by else 'Wild card' if i<po else 'Missed'] for i,t in enumerate(H)}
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
