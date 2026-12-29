import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
# Weekly full refresh. Inputs pulled from Sleeper (see pull_*.json); completes week DONE and prepares week NOW=DONE+1.
import json,re,csv,math,sys
from datetime import date
P=__DTP__+''
import sys as _sys
DONE=int(_sys.argv[1]) if len(_sys.argv)>1 else 7;NOW=DONE+1;TODAY=date.today()
L=lambda f:json.load(open(P+f,encoding='utf-8'))
M7=L('pull_m7.json');A=L('pull_pts.json');X8=L('pull8.json');X8a=L('pull8a.json')
PJ,META,S8,K8=X8['PJ'],X8['META'],X8['S8'],X8['K8']
OLD=L(f'wk{DONE}.json') if '--lineups' not in _sys.argv else None;HI=L('hist.json');X=L('cmp_extra.json');RO={r['rid']:r for r in M7['RO']}   # --lineups (PD-3): no wk<DONE>.json needed (a replay writes no wk16.json before Week 17's)
def nm(pid):
    if pid in META and META[pid]:return META[pid][0]
    if pid in HI['m']:return HI['m'][pid][1]
    return pid
def pos(pid):
    if pid in META and META[pid]:return META[pid][1]
    if pid in A:return A[pid][0]
    return HI['m'].get(pid,['?'])[0]
# ---------- 6. current week lineups (wk{NOW}.json) + kickoffs (PD-3, 2026-12-04: a function, so `python3 full_update.py D --lineups`
# can write wk<D+1>.json + kick.json[D+1] alone, sections 1-5 skipped: season_replay.py, the bracket's live week in Weeks 16-17,
# after `node pull.mjs midweek D`; the completed-week run calls it last, as before, with the same output)
def lineups6():
    m8={r[0]:(r[1],r[2]) for r in X8a['m8']}
    mp={r[0]:r[3] for r in X8a['m8'] if len(r)>3}
    INJ={'Questionable','Doubtful','Out','IR','PUP','Sus'}
    home8={h for w_,a_,h in S8 if w_==NOW}
    if not home8:   # HM-1 (2026-12-15): a pull8.json from before the S8 fix had no playoff weeks; po_write.py's po_home.json has them
        try:home8=set(json.load(open(P+'po_home.json')).get(str(NOW)) or [])
        except Exception:home8=set()
        if not home8:print('WARNING full_update.py: no home-team list for week',NOW,'(pull8.json S8, po_home.json); wk%d.json home = []'%NOW,file=sys.stderr)
    out={}
    for rid,(mid,st) in m8.items():
        r=RO[rid]
        def row(pid):
            if pid in('0',''):return [pid,'','','',0,0,None,None]   # an empty starter slot: no position, no name (was '?' / '0'; brief ES-1)
            pj=PJ.get(pid,[0,None]);inj=(META.get(pid) or [None]*4)[3]
            if pid in (r['res'] or []):inj=inj or 'IR'
            tm=(META.get(pid) or [None,None,None])[2] or ''
            return [pid,pos(pid),nm(pid),tm,pj[0],0,pj[1],inj if inj in INJ else None]
        # bench = the roster's own week-NOW matchup list minus starters (current-roster order first), so a player traded after
        # his game kicked off stays with the team he played for (2026-11-17); older pulls without the list: the current roster
        ml=[p for p in (mp.get(rid) or []) if p and p!='0']
        if ml:bn=[p for p in r['pl'] if p in ml and p not in st]+[p for p in ml if p not in r['pl'] and p not in st]
        else:bn=[p for p in r['pl'] if p not in st]
        out[str(rid)]={'mid':mid,'pts':0,'st':[row(p) for p in st],'bn':[row(p) for p in bn]}
    json.dump({'done':[],'out':out,'home':sorted(home8),'done_note':'final + vs/@ for completed games too'},open(P+f'wk{NOW}.json','w'))
    KI=L('kick.json');KI[str(NOW)]=K8;json.dump(KI,open(P+'kick.json','w'))
if '--lineups' in _sys.argv:lineups6();print('ok: wk%d.json lineups only'%NOW);_sys.exit(0)
# ---------- 1. completed week -> hist.json, weeks.json
oldp={p[0]:p for X_ in OLD['out'].values() for p in X_['st']+X_['bn']}
topp={};home=set(OLD['home'])
for p in oldp.values():
    if p[6]:topp[p[3]]=p[6]
def opps(tm):
    o=topp.get(tm)
    if not o:return ''
    return o if tm in home else '@'+o
ROSTERED={x for r_ in RO.values() for x in (r_['pl'] or [])}
def team_of(pid):
    # a bench row taken from the matchup list (2026-11-17) for a player on no current roster can carry no team (META has
    # none): such a row falls through to his stat line team (A), else the next pull's team (META), exactly as before that
    # change, when he was not in oldp (2026-11-17, job 1b: YILM Week 1 Najee Harris had lost "NYG / DAL")
    if pid in oldp and (oldp[pid][3] or pid in ROSTERED):return oldp[pid][3]
    if pid in A:return A[pid][1]
    # a player Sleeper lists with no NFL team (team null) is a free agent: "FA", as Sleeper shows it (2026-11-17, job 2; a null used to
    # be written as the string "None", e.g. YILM Tyreek Hill Weeks 4-6)
    return (META[pid][2] or 'FA') if META.get(pid) else ''
hw={};wact={};wmx={};pairs={}
import irtx as _IX;XO={}  # IR / taxi at each player's kickoff leave the best lineup and Bench (2026-11-17; no irtx.json: nothing)
import sys as _sy;_sy.path.insert(0,P);import lg
def optimal(pool):return [q for q in lg.optimal(pool) if q is not None]
# a player in two rosters' players_points in one week would be counted twice (Sleeper keeps a player traded after his
# game kicked off on the roster he played for, so this should never happen); warn, never stop (2026-11-17)
_seen={}
for m in M7['M7']:
    for pid in m['pp']:_seen.setdefault(pid,[]).append(m['rid'])
for pid,rs in _seen.items():
    if len(rs)>1:print('WARNING full_update.py: week',DONE,'player',pid,'in players_points of rosters',rs,file=sys.stderr)
for m in M7['M7']:
    rid=m['rid'];st=m['st'];pp=m['pp']
    def ent(pid):
        tm=team_of(pid);pj=oldp[pid][4] if pid in oldp else 0
        return f"{pid}|{tm}|{pj}|{pp.get(pid,0)}|{opps(tm)}"
    bn=[p for p in pp if p not in st]
    hw[str(rid)]=[m['mid'],m['pts'],','.join(ent(p) for p in st),','.join(ent(p) for p in bn)]
    for pid in pp:
        if pid not in HI['m']:HI['m'][pid]=[pos(pid),nm(pid)]
    s=round(sum(pp.get(p,0) for p in st if p and p!='0'),2)
    if abs(s-m['pts'])>=0.02:print('WARNING full_update.py: roster',rid,'starters sum',s,'!= Sleeper total',m['pts'],'; starters without points:',[p for p in st if p and p!='0' and p not in pp],file=sys.stderr)  # warn, never stop the build (2026-11-08)
    wact[rid]=m['pts']
    XO[rid]=_IX.out(DONE,rid,[(p,team_of(p)) for p in pp],set(st))
    op=optimal([{'pos':pos(p),'pts':v} for p,v in pp.items() if p not in XO[rid]]);wmx[rid]=round(sum(q['pts'] for q in op),2)
    assert wmx[rid]>=m['pts']-1e-9
    pairs.setdefault(m['mid'],[]).append(rid)
HI['w'][str(DONE)]=hw
json.dump(HI,open(P+'hist.json','w'),separators=(',',':'))
WJ=L('weeks.json') if __import__('os').path.exists(P+'weeks.json') else {}
WJ[str(DONE)]={'act':wact,'mx':wmx,'sched':[sorted(v) for k,v in sorted(pairs.items())]}
json.dump(WJ,open(P+'weeks.json','w'))
# ---------- 2. data_block.js
import importlib,sys;sys.path.insert(0,P)
import season;importlib.reload(season)
D=season.build(DONE)
s=open(P+'data_block.js',encoding='utf-8').read()
FUT=json.loads(re.search(r'const FUT=(\{.*?\});\n',s).group(1))
SH=dict(lg.RN)  # FUT opponents use full team names
m8={r[0]:(r[1],r[2]) for r in X8a['m8']}
mp={r[0]:r[3] for r in X8a['m8'] if len(r)>3}  # each roster's week-NOW matchup players (2026-11-17); empty for older pulls
def projtot(rid):return round(sum(PJ.get(p,[0])[0] for p in m8[rid][1]),2)
NF={}
for t,L_ in FUT.items():
    NF[t]=[x for x in L_ if x[0]>DONE]
    rid=season.RID[t]
    if NF[t] and NF[t][0][0]==NOW:
        opp=[r for r,(mid,_) in m8.items() if mid==m8[rid][0] and r!=rid][0]
        a,b=projtot(rid),projtot(opp);sd=0.215*(a+b);z=(a-b)/sd if sd else 0
        pct=round(100*0.5*(1+math.erf(z/math.sqrt(2))))
        assert NF[t][0][1]==SH[opp],(t,NF[t][0],SH[opp])
        NF[t][0]=[NOW,SH[opp],a,b,pct]
for t in NF:  # make win% pairs sum to 100
    if not NF[t]:continue
    rid=season.RID[t];x=NF[t][0]
    if x[0]==NOW:
        opp=[r for r,(mid,_) in m8.items() if mid==m8[rid][0] and r!=rid][0]
        if rid>opp:x[4]=100-[y for y in NF[season.RN[opp]] if y[0]==NOW][0][4]
def C(k,v):return f'const {k}='+json.dumps(v,ensure_ascii=False,separators=(',',':'))+';\n'
out=(f'const G={DONE};\n// [w,l,top5W,pf,pfRk,pfAvg,pa,paRk,paAvg,oppRk,apW,apL,luck]\n'+C('T',D['T'])+C('H',D['H'])+C('M',D['M'])+
 '// per team: [week, opp, score, oppScore, scoreWeekRank, oppScoreWeekRank]\n'+C('WK',D['WK'])+
 f'// remaining schedule: [week, opp, projScore, oppProj, winPct] (week {NOW}: Sleeper projections for set lineups; later weeks: only week and opponent are used)\n'+C('FUT',NF)+
 '// standings order after the previous week, for movement arrows\n'+C('PH',D['PH'])+C('PM',D['PM'])+
 '// could have [won, lost] from weekly Max PF\n'+C('CH',D['CH'])+'// standings position after each week (from Week 1), per view\n'+C('POS',D['POS']))
open(P+'data_block.js','w',encoding='utf-8').write(out)
json.dump(D['EFF'],open(P+'eff.json','w'),indent=0)
# ---------- 3. position totals (pos.csv) and skill efficiency from hist
rows=list(csv.DictReader(open(P+'pos/pos.csv',encoding='utf-8')));PO=list(lg.POS)
agg={};stc={};sk={}
ngs={};_DET=json.load(open(P+'stats_detail.json')) if _dt_os.path.exists(P+'stats_detail.json') else {}  # per-start averages leave out starts with no game
for w in range(1,DONE+1):
    for rid,v in HI['w'][str(w)].items():
        def par(sx):
            o=[]
            for x in sx.split(','):
                if not x:continue
                f=x.split('|')
                if f[0] not in HI['m']:print(f'WARNING position totals: week {w} roster {rid}: {f[0] or "empty"} has no player entry (empty starter slot?), left out',file=sys.stderr);continue  # guard (2026-11-24); never fatal
                o.append({'pid':f[0],'pos':HI['m'][f[0]][0],'pts':float(f[3]),'opp':f[4] if len(f)>4 else 'x','nfl':f[1] if len(f)>1 else ''})
            return o
        st_,bn_=par(v[2]),par(v[3])
        _x=_IX.out(w,rid,[(q['pid'],q['nfl']) for q in bn_],{q['pid'] for q in st_});bn_=[q for q in bn_ if q['pid'] not in _x]
        for q in st_:
            a=agg.setdefault(rid,{});a[q['pos']]=a.get(q['pos'],0)+q['pts'];c=stc.setdefault(rid,{});c[q['pos']]=c.get(q['pos'],0)+1
            if not q['opp'] or (q['pts']==0 and not _DET.get(str(w),{}).get(q['pid'],{}).get('gp',1)):  # no game: bye week (or inactive)
                n_=ngs.setdefault(rid,{});n_[q['pos']]=n_.get(q['pos'],0)+1
        F=set(lg.SKILL);pool=[q for q in st_+bn_ if q['pos'] in F]
        best=lg.optsum(pool,slots=lg.SKILL_SLOTS)
        # skill starters actually used: RB/WR/TE in the lineup, less one that sits in a SUPER_FLEX spot while a QB doesn't
        sk_st=sorted([q['pts'] for q in st_ if q['pos'] in F],reverse=True)[:len(lg.SKILL_SLOTS)]
        actv=sum(sk_st)
        e=sk.setdefault(rid,{'act':0,'opt':0,'hits':0,'wk':[]});e['act']+=actv;e['opt']+=best;e['wk'].append(round(best-actv,2));e['hits']+=abs(best-actv)<0.005
T=D['T']
for r in rows:
    rid=r['roster_id'];t=season.RN[int(rid)]
    for p_ in PO:
        r[p_]=round(agg[rid].get(p_,0),2);r['starts_'+p_]=stc[rid].get(p_,0);r['nogame_'+p_]=ngs.get(rid,{}).get(p_,0);r['avg_'+p_]=round(r[p_]/max(1,r['starts_'+p_]-r['nogame_'+p_]),2)
    r['wins']=T[t][0];r['total']=round(sum(agg[rid].values()),2)
    assert abs(r['total']-T[t][3])<0.05,(t,r['total'],T[t][3])
for key in ['total']+PO+['avg_'+p for p in PO]:
    for r in rows:r[(key if key=='total' else key)+'_rank']=1+sum(float(o[key])>float(r[key])+1e-9 for o in rows)
with open(P+'pos/pos.csv','w',encoding='utf-8',newline='') as f:
    w_=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w_.writeheader();w_.writerows(rows)
SK={'_note':f'Weeks 1-{DONE}, Sleeper matchups. act = points from the RB/WR/TE/FLEX starters; opt = best legal RB/WR/TE/FLEX group from the roster; lost = opt - act; hits = weeks with nothing lost; wk = per-week lost'}
for rid,e in sk.items():SK[season.RN[int(rid)]]={'act':round(e['act'],2),'opt':round(e['opt'],2),'hits':e['hits'],'wk':e['wk']}
json.dump(SK,open(P+'skill_opt.json','w'))
# ---------- 4. rosters, ranks, per-game ranks (weeks 1..DONE, or through min(D0, 17) in playoffs via nfl_wk.json.gz)
REG=int(lg.L.get('po_start',15))-1
_cur_s=_dt_os.environ.get('DT_SEASON') or str(lg.L.get('season') or '2026')
import nflx as _NX;_N=_NX.load(P+'nfl_wk.json.gz')
if DONE>=REG and _N['ok'] and _N['D']>DONE and (not _N.get('season') or str(_N.get('season'))==str(_cur_s)):
    rk_d=min(_N['D'],REG+3)
    _root=P.split('/.season/')[0]+'/pipeline/' if '/.season/' in P else P
    _SS=_NX.scoring(_root,_N.get('season'))
    tot,gp,ap,ltm={},{},{},{}
    for w in range(1,rk_d+1):
        for q,l in _N['lines'].get(w,{}).items():
            if not ((l.s.get('gp') or 0)>0):continue
            tot[q]=round(tot.get(q,0.0)+_NX.fpts(l.s,_SS),2)
            gp[q]=gp.get(q,0)+1
            ap[q]=l.pos
            if l.team:ltm[q]=l.team
else:
    rk_d=DONE;ltm={}
    tot={p:round(sum(v for v in a[2][:DONE] if v is not None),2) for p,a in A.items()}
    gp={p:a[3][:DONE].count('1') for p,a in A.items()};ap={p:a[0] for p,a in A.items()}
K={};PG={}
pgv=lambda q:tot[q]/gp[q] if gp[q] else 0
OLDR=L('rosters.json');keys={}
for k in OLDR:
    n=k.replace('’',"'").replace(' 👑','').strip();n={'RIPMFL':'Team RIPMFL'}.get(n,n);keys[season.RID[n]]=k
R={}
for rid,r in RO.items():
    pl=[]
    for pid in r['pl']:
        p_=pos(pid);p_=p_ if p_ in ('QB','RB','WR','TE','K','DEF') else ap.get(pid,p_)
        pts=tot.get(pid,0.0);g=gp.get(pid,0)
        same=[q for q in tot if ap[q]==p_]
        rk=1+sum(1 for q in same if tot[q]>pts+1e-9) if pid in tot else len(same)+1
        tie=int(sum(1 for q in same if abs(tot[q]-pts)<1e-9)>1) if pid in tot else 0
        ordn=1+sum(1 for q in same if tot[q]>pts+1e-9 or (abs(tot[q]-pts)<1e-9 and q<pid)) if pid in tot else len(same)+1
        if pid in tot:K[pid]=[rk,tie,pts]
        if g:PG[pid]=[1+sum(1 for q in same if gp[q]>=3 and pgv(q)>pgv(pid)+1e-9) if g>=3 else None,g]  # per-game rank: 3+ games (pool and player alike), ties share; fewer = None (shown "–")
        else:PG[pid]=None
        tag='IR' if pid in (r['res'] or []) else 'TX' if pid in (r['taxi'] or []) else ''
        tm=(META.get(pid) or [None,None,None])[2] or ltm.get(pid) or (A[pid][1] if pid in A else '')
        pl.append([pid,nm(pid),p_,tm,pts,ordn,g,tag])
    R[keys[rid]]=pl
json.dump(R,open(P+'rosters.json','w'),ensure_ascii=False)
OK=L('ro_ranks.json');K['_bye']=OK['_bye'];K['_wk']=rk_d
json.dump(K,open(P+'ro_ranks.json','w'));json.dump(PG,open(P+'ro_pg.json','w'))
# ---------- 5. compare extras: bench per week, traded players' weekly points, ages
for m in M7['M7']:
    t=season.RN[m['rid']];b=round(sum(v for p,v in m['pp'].items() if p not in m['st'] and p not in XO.get(m['rid'],{})),2)
    if len(X['bench'][t])<DONE:X['bench'][t].append(b)
for pid in X['txw']:
    a=A.get(pid);X['txw'][pid]=[(v if v is not None else 0) for v in a[2][:DONE]] if a else (X['txw'][pid]+[0]*DONE)[:DONE]
for pid,v in META.items():
    if v and v[4] and pid not in X['age']:X['age'][pid]=v[4]
json.dump(X,open(P+'cmp_extra.json','w'),ensure_ascii=False)
lineups6()
print('ok',{season.RN[r]:(wact[r],wmx[r]) for r in wact})
