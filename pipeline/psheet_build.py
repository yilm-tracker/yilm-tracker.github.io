import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
# PLAYER SHEET data (briefs PS-4 .. PS-4d, 2026-12-16). Identical file in both trackers.
# Writes psheet_stats.json: one entry per player who can be opened from any tab (Paper Trail's players, every rostered
# player, every lineup row of the season's week files, Players (pull_top), The Wire (pull_wire), every player with an NFL
# stat line this season), with this season's week-by-week game log:
#   {v, D, W, live, cols: {pos: [[group, label, key], ...]}, S: {pid: [name, pos, nfl, team, rank, pgrank, rows]}}
#   row = [week, state, opponent, 'vs' | '@' | '', points or null, value, ...]; a points-only row (no stat line yet) stops at points
#   state: 'f' played (a completed week, or the live week's final), 'l' live, 'u' not started (+ kickoff label), 'b' bye,
#   'n' did not play (opponent '' when his NFL team that week is not known: a released player).
#   S[pid][7] = column keys left out of this player's sheet (the kicker's long when the site has none for him).
# Sources: nfl_wk.json.gz via nflx (stat lines, weeks 1..D; since PS-4d through the finished playoff weeks, at most 17;
# schedule all 18 weeks); fantasy points = the league's scoring_settings over the stat line (sleeper.mjs leagueScore); BBP
# stats_detail.json for the kicker's long (lineup players only); a finished playoff week without stat lines yet: points from
# po_actual.json (rostered players); the live week from wk<W>.json (points only);
# ranks from ro_ranks.json / ro_pg.json where they exist (rostered players), else the same rule over every player here
# (competition ranks, per game: 3+ games). Never fatal: a missing source = one WARNING, the sheet shows what exists.
import json,gzip,glob,re,sys,collections
P=__DTP__
sys.path.insert(0,P)
ROOT=P.split('/.season/')[0]+'/pipeline/' if '/.season/' in P else P
def warn(m):print('WARNING psheet: '+m,file=sys.stderr)
def jl(f,d=None):
    try:return json.load(open(P+f,encoding='utf-8'))
    except Exception:return d
import nflx as NX
N=NX.load()
if not N['ok']:warn('no nfl_wk data: stats tab empty')
D=N['D'] or 0
SCHED=collections.defaultdict(dict)   # week -> team -> (opp, 'vs' | '@')
for w,a,h in N['sched']:SCHED[w][a]=(h,'@');SCHED[w][h]=(a,'vs')
def scoring():
    try:
        f=sorted(glob.glob(ROOT+'history/paper/sleeper_20*.json'))
        if f:return json.load(open(f[-1]))['league']['scoring_settings']
        f=sorted(glob.glob(ROOT+'history/raw/*/core.json.gz'))
        if f:
            c=json.load(gzip.open(f[-1]));lo=next(v for k,v in c.items() if re.search(r'/league/\d+$',k));return lo['scoring_settings']
    except Exception as x:warn(f'scoring settings unreadable ({x})')
    return {}
SS=scoring()
def fpts(s):return round(sum(v*SS[k] for k,v in s.items() if SS.get(k) is not None and isinstance(v,(int,float)))+1e-9,2)
SD=jl('stats_detail.json',{}) or {}
# ---- names / positions / NFL teams, first source wins
INFO={}
def put(pid,name,pos,nfl):
    pid=str(pid)
    if pid in INFO or not name:return
    INFO[pid]=[name,pos or '',nfl or '']
PT=jl('paper_pt.json',{}) or {}
for pid,p in (PT.get('P') or {}).items():put(pid,p[0],p[1],p[2])
M8=(jl('pull8.json',{}) or {}).get('META') or {}
for pid,m in M8.items():put(pid,m[0],m[1],m[2])
TOP=(jl('pull_top.json',{}) or {}).get('P') or {}
for pid,p in TOP.items():put(pid,p[0],p[1],p[2])
for r in (jl('pull_wire.json',{}) or {}).get('W') or []:put(r[0],r[1],r[2],r[3])
RO=jl('rosters.json',{}) or {}
HOLD={}
for t,rows in RO.items():
    for r in rows:put(r[0],r[1],r[2],r[3]);HOLD[str(r[0])]=t
WKF=sorted(int(m.group(1)) for f in glob.glob(P+'wk*.json') for m in [re.search(r'wk(\d+)\.json$',f)] if m)
for w in WKF:
    for rid,o in ((jl(f'wk{w}.json',{}) or {}).get('out') or {}).items():
        for r in (o.get('st') or [])+(o.get('bn') or []):
            if r and r[0] not in ('0','') and r[2]:put(r[0],r[2],r[1],r[3])
# ---- stat lines: pid -> {week: Line}
LN=collections.defaultdict(dict)
for w in N['weeks']:
    for pid,l in N['lines'][w].items():LN[pid][w]=l
# ---- live week: the newest week file after the last completed week (the playoff live week on both sites)
W=max([w for w in WKF if w>D],default=None)
LIVE={}
if W:
    wf=jl(f'wk{W}.json',{}) or {};done=set(wf.get('done') or []);lv=set(wf.get('live') or [])
    for rid,o in (wf.get('out') or {}).items():
        for r in (o.get('st') or [])+(o.get('bn') or []):
            if not r or r[0] in ('0',''):continue
            tm=r[3];LIVE[r[0]]=(('f' if tm in done else 'l' if tm in lv else 'u'),r[5] if tm in done|lv else None,tm)
# ---- columns per position: [group, label, key]; the order is the drop order's reverse (see psheet.js DROP)
COLS={'QB':[['Passing','C-A','ca'],['Passing','Yd','pass_yd'],['Passing','TD','pass_td'],['Passing','Int','pass_int'],['Rushing','Yd','rush_yd'],['Rushing','TD','rush_td']],
      'RB':[['Rushing','Att','rush_att'],['Rushing','Yd','rush_yd'],['Rushing','TD','rush_td'],['Receiving','Tgt','rec_tgt'],['Receiving','Rec','rec'],['Receiving','Yd','rec_yd'],['Receiving','TD','rec_td']],
      'WR':[['Receiving','Tgt','rec_tgt'],['Receiving','Rec','rec'],['Receiving','Yd','rec_yd'],['Receiving','TD','rec_td'],['','Rush Yd','rush_yd']],
      'K':[['','FG','fg'],['','XP','xp'],['','Lng','lng']],
      'DEF':[['','PA','pts_allow'],['','Sack','sack'],['','Int','int'],['','FR','fum_rec'],['','TD','td']]}
COLS['TE']=COLS['WR']
def val(k,s,w,pid):
    g=lambda x:s.get(x,0) or 0
    n=lambda x:int(x) if float(x).is_integer() else x
    if k=='ca':return f"{n(g('pass_cmp'))}-{n(g('pass_att'))}"
    if k=='fg':return f"{n(g('fgm'))}-{n(g('fgm')+g('fgmiss'))}"
    if k=='xp':return f"{n(g('xpm'))}-{n(g('xpm')+g('xpmiss'))}"
    if k=='lng':
        x=((SD.get(str(w)) or {}).get(pid) or {}).get('fgm_lng')
        return n(x) if x else ('–' if not g('fgm') else None)   # None = not in the data (stats_detail covers lineup players only)
    if k=='td':return n(g('def_td')+g('def_st_td'))
    return n(g(k))
# a week's NFL team per player from the week files' rows (a lineup / bench row names his team that week)
WTM=collections.defaultdict(dict)
for w in WKF:
    for rid,o in ((jl(f'wk{w}.json',{}) or {}).get('out') or {}).items():
        for r in (o.get('st') or [])+(o.get('bn') or []):
            if r and r[0] not in ('0','') and len(r)>3 and r[3]:WTM[r[0]][w]=r[3]
def team_at(pid,w,nfl):
    """the player's NFL team in week w (PS-4d): his stat line that week (gms_active rows included), else his week-file row that week,
    else the team of his stat lines on BOTH sides of w when they agree (inactive in between), else, with no later line, his team today
    when it is his last stat line's team (still there); else None (unknown: e.g. released). No stat line all season: today's team."""
    L=LN.get(pid) or {}
    if w in L:return L[w].team
    if WTM.get(pid,{}).get(w):return WTM[pid][w]
    if not L:return nfl
    e=[x for x in L if x<w];l=[x for x in L if x>w]
    a=L[max(e)].team if e else None;b=L[min(l)].team if l else None
    if a and b:return a if a==b else None
    if a and not l:return a if a==nfl else None
    if b and not e:return b if b==nfl else None
    return None
# finished playoff weeks without stat lines yet: po_actual.json, every rostered player's points and opponent per week
# (player entry 'pid|team|proj|pts|opp', '@X' on the road), the Playoffs tab's results file
POA={}
for w,m in ((jl('po_actual.json',{}) or {}).get('w') or {}).items():
    for rid,v in m.items():
        for q in (v[2] or [])+(v[3] or []) if len(v)>3 else (v[2] or []):
            f=str(q).split('|')
            if len(f)>=5 and f[0] not in ('0',''):
                try:POA.setdefault(f[0],{})[int(w)]=(f[1],float(f[3]) if f[3] not in ('','None') else None,f[4])
                except ValueError:pass
FW=sorted({w for v in POA.values() for w in v})
KJ=jl('kick.json',{}) or {}
def kick(w,tm):
    """kickoff label as mu_build._when writes the lineup game line (ET): Sunday "1 PM", prime time "SNF" / "MNF" / "TNF", else "Sat 8:20 PM" """
    k=(KJ.get(str(w)) or {}).get(tm)
    if not k:return 'TBD'
    from zoneinfo import ZoneInfo;from datetime import datetime
    d=datetime.fromisoformat(k[0]).astimezone(ZoneInfo('America/New_York'))
    t=f'{d.hour%12 or 12}'+(f':{d.minute:02d}' if d.minute else '')+(' PM' if d.hour>=12 else ' AM')
    if d.hour>=19 and d.weekday() in (0,3,6):return {0:'MNF',3:'TNF',6:'SNF'}[d.weekday()]
    return t if d.weekday()==6 else f'{d:%a} {t}'
S={};pool=collections.defaultdict(list)
ids=set(INFO)|{p for p in LN if p in INFO}
for pid in sorted(ids,key=lambda x:(len(x),x)):
    name,pos,nfl=INFO[pid];pos={'PK':'K','Def':'DEF'}.get(pos,pos)
    if pos not in COLS:continue
    rows=[];tot=0;gp=0;cols=COLS[pos];pa=POA.get(pid) or {}
    for w in range(1,D+1):
        l=(LN.get(pid) or {}).get(w)
        if l and l.s.get('gp'):   # gp = played a snap; gms_active alone (active, no snap) = did not play
            o=SCHED[w].get(l.team) or ((l.opp,'') if l.opp else None)
            p=fpts(l.s);tot+=p;gp+=1
            rows.append([w,'f',o[0] if o else '',o[1] if o else '',p]+[val(c[2],l.s,w,pid) for c in cols]);continue
        tm=team_at(pid,w,nfl)
        if tm is None:rows.append([w,'n','','',None]);continue   # no NFL team known that week: DNP with no opponent
        o=SCHED[w].get(tm)
        if not o:rows.append([w,'b','','',None]);continue
        rows.append([w,'n',o[0],o[1],None])
    # playoff weeks after the stat lines (points only until the next pull brings their stat lines): finished weeks from
    # po_actual.json, then the live week from its week file
    for w in [x for x in FW if x>D]:
        if w in pa:
            t,pt,op=pa[w];o=(op.lstrip('@'),'@' if op.startswith('@') else 'vs') if op else SCHED[w].get(t)
            if not o:rows.append([w,'b','','',None])
            elif pt is None:rows.append([w,'n',o[0],o[1],None])
            else:rows.append([w,'f',o[0],o[1],pt]);tot+=pt;gp+=1
        else:
            # not in the results file (not rostered): his game is played, its points are not known until the stat lines come: '–'
            tm=team_at(pid,w,nfl);o=SCHED[w].get(tm) if tm else None
            rows.append([w,'b','','',None] if tm and not o else [w,'f',o[0],o[1],None] if o else [w,'n','','',None])
    if W and W>max([D]+FW):
        lv=LIVE.get(pid);tm=lv[2] if lv else nfl;o=SCHED[W].get(tm)
        if not tm:rows.append([W,'n','','',None])   # no NFL team: DNP with no opponent
        elif not o:rows.append([W,'b','','',None])
        elif lv and lv[1] is not None:rows.append([W,lv[0],o[0],o[1],lv[1]]);tot+=lv[1];gp+=lv[0]=='f'
        else:rows.append([W,'u',o[0],o[1],None,kick(W,tm)])   # not yet played: the kickoff in the lineup game line's form
    if not LN.get(pid) and not pa and not (LIVE.get(pid) and LIVE[pid][1] is not None):rows=[]   # no stat line this season (retired, unsigned): no game log
    # the kicker's long exists only where stats_detail has it for him: no value in any played week = no Lng column (never a column of '–')
    drop=[]
    if pos=='K':
        k=[i for i,c in enumerate(cols) if c[2]=='lng'][0]
        if not any(r[1]=='f' and len(r)>5+k and r[5+k] not in (None,'–') for r in rows):
            drop=['lng'];rows=[r[:5+k]+r[6+k:] if r[1]=='f' and len(r)>5+k else r for r in rows]
    S[pid]=[name,pos,nfl,HOLD.get(pid,''),None,None,rows]+([drop] if drop else [])
    pool[pos].append((pid,round(tot,2),gp))
# ---- ranks: ro_ranks / ro_pg (the site's own, rostered players) where they exist, else the same rule over this pool
RK=jl('ro_ranks.json',{}) or {};PG=jl('ro_pg.json',{}) or {}
for pos,L in pool.items():
    for pid,t,g in L:
        r=RK.get(pid);q=PG.get(pid)
        cr=1+sum(1 for _,u,_g in L if u>t+1e-9) if t>0 else None
        pp=[u/gg for _,u,gg in L if gg>=3]
        cq=1+sum(1 for x in pp if x>t/g+1e-9) if g>=3 else None
        S[pid][4]=r[0] if r and r[2]>0 else cr
        S[pid][5]=q[0] if q and q[1]>=3 else (cq if not q else None)
LW=max([D]+FW)   # the last week with data for every player (the SEASON strip's "Wk 1–n"; psheet.js adds his own live / final live-week row)
OUT={'v':2,'season':N.get('season'),'D':LW,'W':W if W and W>max([D]+FW) else None,'cols':COLS,'S':S}
if __name__=='__main__':
    json.dump(OUT,open(P+'psheet_stats.json','w',encoding='utf-8'),separators=(',',':'),ensure_ascii=False)
    print(f'psheet: {len(S)} players, stat lines weeks 1-{D}'+(f', playoff points weeks {",".join(map(str,[w for w in FW if w>D]))}' if any(w>D for w in FW) else '')+(f' + live week {W}' if OUT['W'] else ''),file=sys.stderr)
