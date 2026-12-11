import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
# Lineups for a week not yet played, shared by the Playoffs builder (po_build.py, Weeks 15-17) and Matchups' future weeks
# (mu_build.py, the remaining regular-season weeks; 2026-11-13, brief A5). Moved out of po_build.py unchanged, except:
#   proj()  a week the Playoffs pull (po_proj.json) does not cover yet reads fut_proj.json (the season sim's Sleeper
#           projections, points only) before falling back to points per game
#   mp()    a team with no game in a week whose NFL games are known (kick.json) is on bye: no opponent (BYE), not "TBD"
#   setlineup()  set lineups = wk<PW>.json in playoff Weeks 16-17 (finals.pweek, G >= 14), else wk<G+1>.json (PD-4a, 2026-12-05)
#   wkcheck()    the one usability rule for wk<PW>.json, shared with po_build.py (PD-4b, 2026-12-05)
# Identical in both repos.
import json,re,os
P=__DTP__+''
_s=open(P+'data_block.js',encoding='utf-8').read()
_g=lambda n:json.loads(re.search(r'const '+n+r'=(.*?);\n',_s).group(1))
H,WK=_g('H'),_g('WK');G=len(WK[H[0]])
def norm(n):
    n=n.replace('’',"'").replace(' 👑','').strip();return {'RIPMFL':'Team RIPMFL'}.get(n,n)
R={norm(k):v for k,v in json.load(open(P+'rosters.json',encoding='utf-8')).items()}
A=json.load(open(P+'pull_pts.json'))
INJM={}
if os.path.exists(P+'pull8.json'):
    for pid,m in json.load(open(P+'pull8.json'))['META'].items():
        if m and m[3]:INJM[pid]=m[3]
PROJ=json.load(open(P+'po_proj.json')) if os.path.exists(P+'po_proj.json') else None
FPJ=json.load(open(P+'fut_proj.json')) if os.path.exists(P+'fut_proj.json') else {}
HOMEW=json.load(open(P+'po_home.json')) if os.path.exists(P+'po_home.json') else {}
KICK=json.load(open(P+'kick.json')) if os.path.exists(P+'kick.json') else {}
RID={v:int(k) for k,v in json.load(open(P+'cmp_extra.json',encoding='utf-8'))['rn'].items()}
_W8=json.load(open(P+f'wk{G+1}.json'))
_SRC=[]
def wkcheck(y,pw):
    """PD-4b (2026-12-05): the ONE usability rule for the bracket's live-week file wk<pw>.json (Weeks 16-17), read by _lsrc() here
    and by po_build.py: lineups ('out') with an 'st' list for every roster in RID, and not stale (more than half the starters with
    a known opponent face another opponent than in Sleeper's week-pw projections, po_proj.json: e.g. a file still holding the
    previous week's lineups). Raises ValueError(reason); each caller prints its own WARNING. Never reads anything else."""
    o=y.get('out') if isinstance(y,dict) else None
    if not isinstance(o,dict):raise ValueError('no lineups')
    m=[str(r) for r in sorted(RID.values()) if not isinstance(o.get(str(r)),dict) or not isinstance(o[str(r)].get('st'),list)]
    if m:raise ValueError('no starters for roster '+', '.join(m))
    pj=(PROJ or {}).get(str(pw)) or {}
    x=[(p[6],pj[p[0]][1]) for X in o.values() if isinstance(X,dict) for p in X.get('st') or [] if p and p[0] in pj and p[6] and pj[p[0]][1]]
    n=sum(a!=b for a,b in x)
    if x and 2*n>len(x):raise ValueError(f'stale: {n} of {len(x)} starters face another opponent than in week {pw}')
def _lsrc():
    """PD-4a (2026-12-05): the file setlineup() reads, resolved once on first use (so only a build that draws such a lineup
    reads it or warns). Regular season complete (G >= 14) and the bracket's live week PW (finals.pweek) 16 or 17: wk<PW>.json
    when usable (wkcheck: every roster in RID with an 'st' list, not stale; PD-4b); otherwise wk<G+1>.json, as before, with one WARNING. Never raises."""
    if not _SRC:
        import sys;x=_W8
        try:
            pw=None
            if G>=14:
                if P not in sys.path:sys.path.append(P)
                import finals;pw=finals.pweek(P,G)
            if pw in (16,17):
                try:
                    y=json.load(open(P+f'wk{pw}.json',encoding='utf-8'));wkcheck(y,pw)
                    x=y
                except Exception as ex:print(f'WARNING fut_lu: wk{pw}.json not used ({type(ex).__name__}: {ex}); set lineups = Week {G+1}',file=sys.stderr)
        except Exception:pass
        _SRC.append(x)
    return _SRC[0]
_SOK={}
def setok(w):
    """WP-3c: the lineups as set for week w are usable for the win %: setlineup()'s file (_lsrc) is week w's (wk<G+1>.json in
    Week 15, wk<PW>.json in Weeks 16-17) and passes wkcheck. Otherwise False and one WARNING (callers then use the best lineup)."""
    if w not in _SOK:
        import sys
        try:
            x=_lsrc()
            if not (w==G+1 or x is not _W8):raise ValueError(f'the set lineups are Week {G+1}\'s')
            wkcheck(x,w);_SOK[w]=True
        except Exception as ex:
            print(f'WARNING fut_lu: Week {w} win % from the best lineups ({type(ex).__name__}: {ex})',file=sys.stderr);_SOK[w]=False
    return _SOK[w]
def setfill(t,w):
    """WP-3c (decision 4, Nicklaus 2026-12-11): team t's lineup as set for week w (setlineup), with psim's fill rule (fillrule: a
    starter projected 0 replaced by the best-projected eligible bench player, pool() = no IR / taxi), as psim.h2h players"""
    import psim
    st=setlineup(t,w)
    # a set starter missing from rosters.json (setlineup prints him as an empty slot) is still the player Sleeper has in that slot:
    # counted from the week file's row (the page's lineup shows him), not as 0 (WP-3c review: the 2025 fixtures' end-of-season
    # rosters dropped 1-3 Week 15 starters a team, e.g. YILM TonyNoDimes' Lamar Jackson, so the win % read 0 for them)
    src=(_lsrc().get('out') or {}).get(str(RID[t]),{}).get('st') or []
    for i,q in enumerate(st):
        if q is None and i<len(src) and src[i] and src[i][0] not in ('0',''):
            p=src[i]   # the week file's own projection (po_proj.json covers rostered players only: proj() fell back to points per game)
            st[i]=dict(pid=p[0],name=p[2],pos=p[1],nfl=p[3],pj=float(p[4] or 0),opp=p[6] if len(p)>6 else None,gp=0,inj=INJM.get(p[0]))
    ids={q['pid'] for q in st if q}
    row=lambda q:[q['pid'],q['pos'],q['name'],q['nfl'],q['pj'],0,q['opp'],q['inj']] if q else None
    s,_=psim.fillrule([row(q) for q in st],[row(q) for q in pool(t,w) if q['pid'] not in ids],{})
    return [dict(pid=p[0],pos=p[1],nfl=p[3],pj=p[4],inj=p[7]) for p in s if p and p[0] not in ('0','')]
def ppg(pid):
    a=A.get(pid)
    if not a:return 0.0,0
    gp=a[3][:G].count('1');tot=sum(v for v in a[2][:G] if v is not None)
    return (round(tot/gp,2) if gp else 0.0),gp
def proj(pid,w):
    if PROJ and str(w) in PROJ and pid in PROJ[str(w)]:return PROJ[str(w)][pid][0],PROJ[str(w)][pid][1]
    if not (PROJ and str(w) in PROJ) and pid in FPJ.get(str(w),{}):return float(FPJ[str(w)][pid]),None
    return ppg(pid)[0],None
def src(w):
    """the projection source of week w, as the lineup note says it"""
    return 'Sleeper projections' if (PROJ and str(w) in PROJ) or str(w) in FPJ else f'projection = points per game, Weeks 1–{G} until Sleeper projections are pulled'
def pool(t,w):
    out=[]
    for p in R[t]:
        if p[7] in('IR','TX'):continue
        v,opp=proj(p[0],w);out.append(dict(pid=p[0],name=p[1],pos=p[2],nfl=p[3],pj=v,opp=opp,gp=ppg(p[0])[1],inj=INJM.get(p[0])))
    return out
def held(t,w,tag):
    """team t's players in IR ('IR') or taxi ('TX') slots now, with week w's projection and game; never in pool(), so never
    in a lineup, the Optimal pool or a total (brief Q2, IR / Taxi bands under Bench)"""
    out=[]
    for p in R[t]:
        if p[7]!=tag:continue
        v,opp=proj(p[0],w);out.append(dict(pid=p[0],name=p[1],pos=p[2],nfl=p[3],pj=v,opp=opp,gp=ppg(p[0])[1],inj=INJM.get(p[0])))
    return out
def bye(nfl,w):
    """the NFL team has no game in week w (only when that week's games are known)"""
    return bool(nfl) and str(w) in KICK and nfl not in KICK[str(w)]
def mp(q,w):
    """player dict -> Matchups row format [pid,pos,name,nfl,proj,act,opp,inj,done,ha,week]"""
    if q is None:return None
    if q['opp']:ha='vs' if q['nfl'] in HOMEW.get(str(w),[]) else '@';opp=q['opp']
    elif bye(q['nfl'],w):ha='';opp=None
    else:ha='';opp='TBD'
    return [q['pid'],q['pos'],q['name'],q['nfl'],q['pj'],0,opp,q['inj'],False,ha,w]
def setlineup(t,w):
    """the team's lineup as currently set in Sleeper (wk<PW>.json in Weeks 16-17, else wk<G+1>.json: _lsrc), re-projected for week w"""
    pl={q['pid']:q for q in pool(t,w)}
    allp={p[0]:p for p in R[t]}
    out=[]
    for x in _lsrc()['out'][str(RID[t])]['st']:
        pid=x[0]
        if pid in pl:out.append(pl[pid])
        elif pid in allp:
            p=allp[pid];v,opp=proj(pid,w);out.append(dict(pid=pid,name=p[1],pos=p[2],nfl=p[3],pj=v,opp=opp,gp=ppg(pid)[1],inj=INJM.get(pid)))
        else:out.append(None)
    return out
