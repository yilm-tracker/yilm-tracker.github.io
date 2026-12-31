import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
# Analysis for the Stats tab modules. Pure data; sx_build.py renders it.
import json,re,statistics as stt
from datetime import date,datetime,timezone,timedelta
import numpy as np
P=__DTP__+''
import sys as _s0;_s0.path.insert(0,P);import lg
_s=open(P+'data_block.js',encoding='utf-8').read()
def _g(k):return json.loads(re.search(r'const '+k+r'=(.*?);\n',_s).group(1))
T=_g('T');WK=_g('WK');FUT=_g('FUT');PH=_g('PH')
TEAMS=list(T);G=len(WK[TEAMS[0]]);NOW=G+1
X=json.load(open(P+'cmp_extra.json',encoding='utf-8'))
RN={int(k):v for k,v in X['rn'].items()};RID={v:k for k,v in RN.items()}
SHORT=dict(lg.SHORT)
SHORT0=dict(SHORT);SHORT={k:k for k in SHORT}  # full team names everywhere; SHORT0 keeps the data-file short names
CODE=dict(lg.CODE)
FROM_SHORT=dict(lg.FULL)
HI=json.load(open(P+'hist.json'));HM=HI['m']
AGE=dict(X['age']);AGE.update(json.load(open(P+'age_extra.json')))
R0=json.load(open(P+'rosters.json',encoding='utf-8'))
def _norm(n):
    n=n.replace('’',"'").replace(' 👑','').strip();return {'RIPMFL':'Team RIPMFL'}.get(n,n)
R={_norm(k):v for k,v in R0.items()}
K=json.load(open(P+'ro_ranks.json'));BYE=K.pop('_bye');K.pop('_wk',None)
def age(pid,on=None):
    on=on or date.today()
    b=AGE.get(pid)
    if not b:return None
    y,m,d=map(int,b.split('-'));return (on-date(y,m,d)).days/365.25
def parse(sx):
    o=[]
    for x in sx.split(','):
        if not x:continue
        f=x.split('|');pos,name=HM.get(f[0],['?',f[0]])
        o.append(dict(pid=f[0],pos=pos,name=name,nfl=f[1],proj=float(f[2]),pts=float(f[3])))
    return o
import irtx as _IX
def lineup(t,w):
    """starters, bench of a completed week; the bench leaves out whoever irtx lists as IR / taxi at his kickoff (2026-11-17)"""
    d=HI['w'][str(w)][str(RID[t])];st,bn=parse(d[2]),parse(d[3])
    x=_IX.out(w,RID[t],[(q['pid'],q['nfl']) for q in bn],{q['pid'] for q in st})
    return st,([q for q in bn if q['pid'] not in x] if x else bn)
def optimal(pool):return [q for q in lg.optimal(pool) if q is not None]
def dropped(t):
    """points per week left on the bench, by position: each optimal-lineup player who didn't start is paired with the
    starter he replaces (same position first, then a flex-eligible one, else an empty slot) and credited to his position"""
    a={k:0.0 for k in ('QB','RB','WR','TE','K','DEF')}
    for w in range(1,G+1):
        st,bn=lineup(t,w);op=optimal(st+bn);ids={q['pid'] for q in st};oi={q['pid'] for q in op}
        ins=sorted([q for q in op if q['pid'] not in ids],key=lambda q:-q['pts']);outs=sorted([q for q in st if q['pid'] not in oi],key=lambda q:q['pts'])
        fx=lambda p:any(p in v for v in lg.FLEXES.values())
        for i in ins:
            c=[o for o in outs if o['pos']==i['pos']] or [o for o in outs if any(i['pos'] in v and o['pos'] in v for v in lg.FLEXES.values())] or outs
            o=c[0] if c else None
            if o:outs.remove(o)
            a[i['pos']]+=i['pts']-(o['pts'] if o else 0)
    return {k:v/G for k,v in a.items()}
def result(t,w):
    x=WK[t][w-1];return x[2],x[3],FROM_SHORT[x[1]]
# integrity: starters sum to recorded score
for t in TEAMS:
    for w in range(1,G+1):
        st,_=lineup(t,w);assert abs(sum(q['pts'] for q in st)-WK[t][w-1][2])<0.02,(t,w)

# ---------- 1. playoff odds
def odds(n=20000,seed=7):
    rng=np.random.default_rng(seed)
    sc={t:np.array([w[2] for w in WK[t]]) for t in TEAMS}
    lgm=np.mean(np.concatenate(list(sc.values())))
    pooled=np.mean([np.var(sc[t]) for t in TEAMS])
    mu={t:0.65*sc[t].mean()+0.35*lgm for t in TEAMS}
    sd={t:float(np.sqrt(0.5*np.var(sc[t])+0.5*pooled)) for t in TEAMS}
    idx={t:i for i,t in enumerate(TEAMS)}
    weeks=sorted({f[0] for t in TEAMS for f in FUT[t]})
    W=np.tile(np.array([T[t][0] for t in TEAMS],float),(n,1));PF=np.tile(np.array([T[t][3] for t in TEAMS],float),(n,1))
    for wk in weeks:
        S=np.stack([rng.normal(mu[t],sd[t],n) for t in TEAMS],axis=1)
        PF+=S;seen=set()
        for t in TEAMS:
            f=[x for x in FUT[t] if x[0]==wk]
            if not f or t in seen:continue
            o=FROM_SHORT[f[0][1]];seen|={t,o}
            a,b=idx[t],idx[o];W[:,a]+=S[:,a]>S[:,b];W[:,b]+=S[:,b]>S[:,a]
    key=W*10000+PF  # wins, then points for
    order=np.argsort(-key,axis=1);seed_of=np.empty_like(order)
    rows=np.arange(n)[:,None];seed_of[rows,order]=np.arange(lg.N)[None,:]
    out={}
    for t in TEAMS:
        i=idx[t];s=seed_of[:,i]
        out[t]=dict(po=float((s<lg.PO).mean()*100),bye=float((s<lg.BYE_N).mean()*100),top=float((s==0).mean()*100),
                    w=float(W[:,i].mean()),dist=[float((s==k).mean()*100) for k in range(lg.N)])
    return out,dict(n=n,weeks=weeks,lg=float(lgm))
def simgame(a,b):
    """this week's game under the playoff-odds model (each score ~ Normal(65% own average + 35% league average,
    blended spread)): the model's expected points for each side and a's win chance (what the 20,000 runs converge to)"""
    from math import erf,sqrt
    sc={t:np.array([w[2] for w in WK[t]]) for t in TEAMS};lgm=np.mean(np.concatenate(list(sc.values())))
    pooled=np.mean([np.var(sc[t]) for t in TEAMS])
    mu=lambda t:0.65*sc[t].mean()+0.35*lgm;sd=lambda t:float(np.sqrt(0.5*np.var(sc[t])+0.5*pooled))
    ma,mb=float(mu(a)),float(mu(b));z=(ma-mb)/sqrt(sd(a)**2+sd(b)**2)
    return ma,mb,0.5*(1+erf(z/sqrt(2)))
# ---------- 2. schedule swap
def everyweek():
    """record if a played b every week: a's score vs b's score in each week 1..G -> {a:{b:(w,l,t)}}"""
    E={}
    for a in TEAMS:
        E[a]={}
        for b in TEAMS:
            if a==b:continue
            s=[(WK[a][w][2],WK[b][w][2]) for w in range(G)]
            E[a][b]=(sum(x>y for x,y in s),sum(x<y for x,y in s),sum(x==y for x,y in s))
    return E
SWT={}  # ties of the same comparison (mine == theirs), filled by schedswap() in its loop (2026-11-17); losses = G - wins - ties
def schedswap():
    M={}
    for a in TEAMS:
        M[a]={};SWT[a]={}
        for b in TEAMS:
            wn=0;tn=0
            for w in range(1,G+1):
                opp=result(b,w)[2]
                mine=WK[a][w-1][2]
                theirs=WK[b][w-1][2] if opp==a else WK[opp][w-1][2]
                wn+=mine>theirs;tn+=mine==theirs
            M[a][b]=wn;SWT[a][b]=tn
    return M
# ---------- 3. trades
K1=datetime(2026,9,13,17,0,tzinfo=timezone.utc)  # Sunday 1pm ET of Week 1; a trade counts from the first Sunday slate after it
def eff_week(ts):
    d=datetime.fromtimestamp(ts/1000,timezone.utc)
    for k in range(1,19):
        if d<K1+timedelta(days=7*(k-1)):return k
    return 19
# Points since a trade (2026-11-17): a week counts when the player's game that week kicked off after the trade
# (kick.json[w][team], team = his NFL team that week from his hist.json row, else txp); no game that week (bye) = 0.
# A week kick.json does not have (older files) falls back to eff_week. Stats › Trades and Compare › Trades both use since().
KO=json.load(open(P+'kick.json'))
_TW={}
def _tw(pid,w):
    if w not in _TW:
        d={}
        for x in HI['w'].get(str(w),{}).values():
            for s_ in x[2:4]:
                for e_ in s_.split(','):
                    f_=e_.split('|')
                    if len(f_)>1 and f_[1]:d.setdefault(f_[0],f_[1])
        _TW[w]=d
    return _TW[w].get(pid) or (X['txp'].get(pid) or [None,None,None])[2] or ''
def counts(pid,ts,w):
    """True when the player's week-w game kicked off after ts (ms)"""
    k=KO.get(str(w))
    if not k:return w>=eff_week(ts)
    e_=k.get(_tw(pid,w))
    if not e_ or not e_[0]:return False
    return datetime.fromisoformat(e_[0].replace('Z','+00:00')).timestamp()*1000>ts
def since(pid,ts,G=G):
    wk=X['txw'].get(pid) or []
    return sum(wk[w-1] or 0 for w in range(1,min(G,len(wk))+1) if counts(pid,ts,w))
def first_week(pids,ts):
    """the first week in which a game of one of these players kicked off after ts (the "Week N on" label); no players: eff_week"""
    ws=[next((w for w in range(1,19) if counts(p,ts,w)),19) for p in pids]
    return min(ws) if ws else eff_week(ts)
RD={1:'1st',2:'2nd',3:'3rd',4:'4th'}
def trades():
    out=[]
    for x in sorted(X['tx'],key=lambda x:-x['ts']):
        k=first_week(list(x['adds'] or {}),x['ts']);rids=list(x['rids'])  # two or more teams
        side={r:dict(pl=[],pk=[],faab=0) for r in rids}
        for pid,to in (x['adds'] or {}).items():
            nm,pos,nfl=X['txp'][pid];wk=X['txw'][pid];pts=since(pid,x['ts'])
            nfl='FA' if not nfl or nfl=='None' else nfl
            side[to]['pl'].append(dict(name=nm,pos=pos,nfl=nfl,pts=round(pts,2),pid=pid))
        for y,r,o,new,prev in x['picks']:
            side[new]['pk'].append(f'{y} {RD[r]} ({SHORT[RN[o]]})')
        for f in x['faab']:side[f['receiver']]['faab']+=f['amount']
        out.append(dict(ts=x['ts'],date=datetime.fromtimestamp(x['ts']/1000,timezone.utc).strftime('%b %-d'),eff=k,
            sides=[dict(team=RN[r],**side[r],tot=round(sum(p['pts'] for p in side[r]['pl']),2)) for r in rids]))
    return out
# ---------- 4. lineup decisions
FLEX={'RB','WR','TE'}
def decisions():
    rows=[];per={t:dict(flip=0,lost=0.0) for t in TEAMS}
    for t in TEAMS:
        for w in range(1,G+1):
            st,bn=lineup(t,w);op=optimal(st+bn)
            sc=sum(q['pts'] for q in st);best=sum(q['pts'] for q in op)
            me,them,opp=result(t,w);flip=me<them and best>them
            per[t]['lost']+=best-sc;per[t]['flip']+=flip
            ids={q['pid'] for q in st};oids={q['pid'] for q in op}
            ins=sorted([q for q in op if q['pid'] not in ids],key=lambda q:-q['pts'])
            outs=sorted([q for q in st if q['pid'] not in oids],key=lambda q:q['pts'])
            for i in ins:
                cand=[o for o in outs if o['pos']==i['pos'] or (i['pos'] in FLEX and o['pos'] in FLEX)]
                if not cand:continue
                o=cand[0];outs.remove(o)
                rows.append(dict(team=t,w=w,opp=opp,bench=i,start=o,swing=i['pts']-o['pts'],flip=flip,me=me,them=them,best=best))
    rows.sort(key=lambda r:-r['swing'])
    return rows,per
# ---------- 5. projections
def projections():
    tm={};pl={}
    for t in TEAMS:
        d=[];beat=0
        for w in range(1,G+1):
            st,_=lineup(t,w);a=sum(q['pts'] for q in st);p=sum(q['proj'] for q in st);d.append(a-p);beat+=a>p
            for q in st:
                if q['pos'] in('K','DEF'):continue
                r=pl.setdefault((q['pid']),dict(name=q['name'],pos=q['pos'],nfl=q['nfl'],team=t,n=0,diff=0.0,pts=0.0))
                r['n']+=1;r['diff']+=q['pts']-q['proj'];r['pts']+=q['pts'];r['team']=t
        tm[t]=dict(avg=sum(d)/G,beat=beat)
    P3=[dict(r,avg=r['diff']/r['n']) for r in pl.values() if r['n']>=3]
    P3.sort(key=lambda r:-r['avg'])
    return tm,P3[:6],P3[::-1][:6]
# ---------- 6. close games
def close():
    out={};games=[]
    for t in TEAMS:
        c=[0,0];bl=[0,0]
        for w in range(1,G+1):
            me,them,opp=result(t,w);m=me-them
            if m and round(abs(m),2)<=10:c[0 if m>0 else 1]+=1  # close = 10.00 or less (2026-11-10; was under 10)
            if abs(m)>=30:bl[0 if m>0 else 1]+=1
            if m>0:games.append(dict(w=w,win=t,lose=opp,ws=me,ls=them,m=m))
        out[t]=dict(close=c,blow=bl,avgm=sum(result(t,w)[0]-result(t,w)[1] for w in range(1,G+1))/G)
    games.sort(key=lambda g:g['m'])
    return out,games[:5],games[::-1][:3]
# ---------- 7. star dependence (points scored while in the starting lineup)
def stars():
    out={}
    for t in TEAMS:
        c={}
        for w in range(1,G+1):
            st,_=lineup(t,w)
            for q in st:c.setdefault(q['pid'],[q['name'],q['pos'],0.0]);c[q['pid']][2]+=q['pts']
        tot=sum(v[2] for v in c.values());top=sorted(c.values(),key=lambda v:-v[2])
        out[t]=dict(tot=tot,top1=top[0],s1=top[0][2]/tot*100,s3=sum(v[2] for v in top[:3])/tot*100,top3=top[:3])
        assert abs(tot-T[t][3])<0.05,(t,tot,T[t][3])
    return out
# ---------- 8. youth production
def youth():
    out={}
    for t in TEAMS:
        b=[0.0,0.0,0.0,0.0]  # <=25, 26-29, 30+, DEF/unknown
        for w in range(1,G+1):
            st,_=lineup(t,w)
            for q in st:
                a=age(q['pid'])
                if a is None:b[3]+=q['pts']
                else:b[0 if a<26 else 1 if a<30 else 2]+=q['pts']
        tot=sum(b);out[t]=dict(b=b,pct=[x/tot*100 for x in b],tot=tot)
    return out
# ---------- 9. weekly rank heatmap
def heat():return {t:[w[4] for w in WK[t]] for t in TEAMS}
# ---------- 10. bye exposure (core starters by season points, current rosters)
NEED=dict(lg.CORE)
def byes():
    out={}
    for t in TEAMS:
        act=[p for p in R[t] if not p[7]]
        core=[p for pos,n in NEED.items() for p in sorted([p for p in act if p[2]==pos],key=lambda p:-p[4])[:n]]
        out[t]={w:[p for p in core if BYE.get(p[3])==w] for w in range(NOW,15)}
    return out
# ---------- 2026-11-10 form, close games, remaining schedule, prime-time sweat, perfect-lineup record (identical in both repos)
# Exact arithmetic: every score is read as a Fraction of its 2-decimal value and rounded half-up only for display.
from fractions import Fraction as _F
from decimal import Decimal as _D,ROUND_HALF_UP as _RHU
import os as _os
def _fx(v):return _F(str(v))
def q2(x,n=2):
    x=x if isinstance(x,_F) else _fx(x)
    return float((_D(x.numerator)/_D(x.denominator)).quantize(_D(1).scaleb(-n),rounding=_RHU))
REGW=int(getattr(globals().get('lg'),'REG',14))   # last regular-season week
HSEED=_g('H')                                      # H2H standings order (the Standings board's own array)
def seed(t):return HSEED.index(t)+1
def _sc(t,w):return _fx(WK[t][w-1][2])
def _op(t,w):return FROM_SHORT[WK[t][w-1][1]]
FORM_N=4
def form(n=FORM_N):
    """points over the last n completed weeks (fewer early on), ranked high to low, against the H2H seed.
    diff = seed - form rank: positive = playing better than the standings say."""
    wk=list(range(max(1,G-n+1),G+1))
    if not wk:return dict(weeks=[],rows=[])
    tot={t:sum(_sc(t,w) for w in wk) for t in TEAMS}
    rows=[]
    for t in sorted(TEAMS,key=lambda t:(-tot[t],seed(t))):
        r=1+sum(1 for u in TEAMS if tot[u]>tot[t])
        rows.append(dict(team=t,tot=q2(tot[t]),avg=q2(tot[t]/len(wk)),tot1=q2(tot[t],1),avg1=q2(tot[t]/len(wk),1),wk=[q2(_sc(t,w)) for w in wk],rank=r,seed=seed(t),diff=seed(t)-r,
                         season=q2(sum(_sc(t,w) for w in range(1,G+1))/G)))
    return dict(weeks=wk,rows=rows)
CLOSE_PTS=10
def closegames(lim=CLOSE_PTS):
    """every game settled by lim points or less (margin rounded to 0.01; ties excluded), per team, in week order"""
    out={t:[] for t in TEAMS}
    for t in TEAMS:
        for w in range(1,G+1):
            me,them=_sc(t,w),_fx(WK[t][w-1][3]);m=me-them
            if m!=0 and abs(m)<=lim:out[t].append(dict(w=w,opp=_op(t,w),me=q2(me),them=q2(them),m=q2(abs(m)),win=m>0))
    return out
def sos():
    """remaining regular-season schedule, hardest first: mean points-for per week of the opponents still to play"""
    wk=sorted({f[0] for t in TEAMS for f in FUT[t] if NOW<=f[0]<=REGW})
    if not wk or not G:return dict(weeks=[],rows=[],lg=None)
    pfw={t:sum(_sc(t,w) for w in range(1,G+1))/G for t in TEAMS}
    rows=[]
    for t in TEAMS:
        op={f[0]:FROM_SHORT[f[1]] for f in FUT[t] if NOW<=f[0]<=REGW}
        v=sum(pfw[o] for o in op.values())/len(op)
        rows.append(dict(team=t,opp=[op.get(w) for w in wk],x=v,v=q2(v),v1=q2(v,1)))
    rows.sort(key=lambda r:(-r['x'],seed(r['team'])))
    for r in rows:r['rank']=1+sum(1 for u in rows if u['x']>r['x'])
    return dict(weeks=wk,rows=rows,lg=q2(sum(pfw.values())/len(TEAMS)),lg1=q2(sum(pfw.values())/len(TEAMS),1),pfw={t:q2(v) for t,v in pfw.items()},pfw1={t:q2(v,1) for t,v in pfw.items()},pfw0={t:int(q2(v,0)) for t,v in pfw.items()})
# prime-time sweat (2026-11-13): who still had starters to play when the matchup's last game with a starter of either
# side kicked off, if that game is prime time (kick.json: the week's NFL kickoffs by team, written by full_update.py from Sleeper's schedule; a team
# without a game is on bye)
try:KICKS=json.load(open(P+'kick.json'))
except Exception:KICKS={}
try:
    from zoneinfo import ZoneInfo as _ZI;_ET=_ZI('America/New_York')
except Exception:_ET=timezone(timedelta(hours=-5))
PRIME_H=19                     # a prime-time game kicks off at or after 7:00 PM ET (Thu, Sun, Mon, Saturdays in December)
OVERLAP=timedelta(hours=3.5)   # a starter's game that kicked off less than this before the snapshot may still be on
def _kicks(t,w):
    """kickoffs of the games in which team t has a starter in week w (bye players: none)"""
    K=KICKS.get(str(w),{});out=set()
    for x in HI['w'][str(w)][str(RID[t])][2].split(','):
        if not x:continue
        k=K.get(x.split('|')[1])
        if k and k[0]:out.add(datetime.fromisoformat(k[0]))
    return out
def prime_kick(a,b,w):
    """snapshot of matchup a v b in week w: kickoff of the matchup's last game with a starter of either side, when that game
    is prime time, moved back to an earlier starter's kickoff that may still be in progress (less than OVERLAP before it);
    None = not a candidate (no starter with a game, or the last such game is not prime time, e.g. a Thursday-night
    starter with Sunday-afternoon starters still to come)"""
    ks=_kicks(a,w)|_kicks(b,w)
    if not ks or max(ks).astimezone(_ET).hour<PRIME_H:return None
    cut=max(ks)
    while True:
        e=[k for k in ks if cut-OVERLAP<k<cut]
        if not e:return cut
        cut=min(e)
def _side(t,w,cut):
    d=HI['w'][str(w)][str(RID[t])];pre=_F(0);left=[];K=KICKS.get(str(w),{})
    for x in d[2].split(','):
        if not x:continue
        f=x.split('|');k=K.get(f[1]);k=datetime.fromisoformat(k[0]) if k and k[0] else None
        if k is not None and k>=cut:left.append(dict(pid=f[0],proj=_fx(f[2]),pts=_fx(f[3])))
        else:pre+=_fx(f[3])
    return pre,left
LIVE_X=1   # a live sweat: the side behind needs no more than LIVE_X times its remaining starters' projection
def sweats(kind='live',mult=None):
    """per matchup of every completed week, at its snapshot (prime_kick: kickoff of the matchup's last game with a starter,
    when that game is prime time; otherwise not a candidate). 'of' = every matchup of those weeks.
    kind 'any'  : not settled at the snapshot = at least one starter on either side still to play (bye players are done)
    kind 'trail': the side behind at the snapshot (either side when level) still had a starter to play
    kind 'live' : 'trail' and the gap was no more than LIVE_X times what that side's remaining starters were projected to score
                  (Sleeper projections; a level game with a starter left on either side counts), plus any game the side
                  behind went on to win anyway, so no comeback is ever left out
    kind 'proj' : 'live' without the comeback clause
    kind 'swing': hindsight: the gap was no more than the points all remaining starters went on to score"""
    per={t:dict(n=0,w=0,l=0,cb=0,co=0,mg=[],games=[]) for t in TEAMS};ng=0;tot=0
    for w in range(1,G+1):
        seen=set()
        for a in TEAMS:
            b=_op(a,w)
            if a in seen:continue
            seen|={a,b};tot+=1
            cut=prime_kick(a,b,w)
            if cut is None:continue
            pa,la=_side(a,w,cut);pb,lb=_side(b,w,cut)
            if not (la or lb):continue
            gap=abs(pa-pb);tl=la if pa<pb else lb if pb<pa else la+lb
            if kind!='any':
                if kind=='swing':
                    if gap>sum(q['pts'] for q in la+lb):continue
                elif not tl:continue
                elif kind in('live','proj') and gap>(LIVE_X if mult is None else mult)*sum(q['proj'] for q in tl):
                    if kind=='proj' or not ((pa<pb and _sc(a,w)>_sc(b,w)) or (pb<pa and _sc(b,w)>_sc(a,w))):continue
            ng+=1
            for t,o,x,y,lt,lo in ((a,b,pa,pb,la,lb),(b,a,pb,pa,lb,la)):
                fa,fb=_sc(t,w),_sc(o,w);p=per[t];won=fa>fb;p['n']+=1;p['w' if won else 'l']+=fa!=fb and 1 or 0
                p['mg'].append(x-y)
                cb=x<y and won;co=x>y and fa<fb;p['cb']+=cb;p['co']+=co
                p['games'].append(dict(w=w,ko=cut.isoformat(),opp=o,pre=q2(x),opre=q2(y),m=q2(x-y),left=len(lt),oleft=len(lo),me=q2(fa),them=q2(fb),win=won,cb=cb,co=co))
    for p in per.values():p['avg']=q2(sum(p['mg'])/len(p['mg'])) if p['mg'] else None;p['avg1']=q2(sum(p['mg'])/len(p['mg']),1) if p['mg'] else None;p['mg']=[q2(x) for x in p['mg']]
    return dict(per=per,n=ng,of=tot)
def perfect():
    """record if every team had started its best lineup every week (weekly Max PF against Max PF), from the same
    season.mx that Could have and Tot Eff use"""
    import season as SE
    out={t:dict(o=[0,0,0],a=[0,0,0],opt=_F(0),act=_F(0),flip=[]) for t in TEAMS}
    for w in range(1,G+1):
        for a,b in SE.sched[w]:
            for x,y in ((a,b),(b,a)):
                mx,my,ax,ay=_fx(SE.mx[w][x]),_fx(SE.mx[w][y]),_fx(SE.act[w][x]),_fx(SE.act[w][y]);o=out[x]
                o['o'][0 if mx>my else 1 if mx<my else 2]+=1;o['a'][0 if ax>ay else 1 if ax<ay else 2]+=1
                o['opt']+=mx;o['act']+=ax
                if (mx>my)!=(ax>ay):o['flip'].append(dict(w=w,opp=y,win=mx>my,mx=q2(mx),omx=q2(my)))
    for t,o in out.items():
        o['dw']=o['o'][0]-o['a'][0];o['bench']=q2(o['opt']-o['act']);o['bench1']=q2(o['opt']-o['act'],1);o['eff']=q2(100*o['act']/o['opt'],1) if o['opt'] else None
        o['opt']=q2(o['opt']);o['act']=q2(o['act'])
    return out
def couldhave():
    """per team, from the same weekly Max PF as the Standings card's Could have (season.py CH):
    won  = losses this team's best lineup would have won (its Max PF above the opponent's actual score)
    lost = wins the opponent's best lineup would have taken (the opponent's Max PF above this team's actual score)"""
    import season as SE
    out={t:dict(won=[],lost=[]) for t in TEAMS}
    for w in range(1,G+1):
        for a,b in SE.sched[w]:
            for x,y in ((a,b),(b,a)):
                ax,ay,mx,my=_fx(SE.act[w][x]),_fx(SE.act[w][y]),_fx(SE.mx[w][x]),_fx(SE.mx[w][y])
                if ax>ay:
                    if ax<my:out[x]['lost'].append(dict(w=w,opp=y,me=q2(ax),them=q2(ay),best=q2(my),bench=q2(my-ay),own=q2(mx)))
                elif mx>ay:out[x]['won'].append(dict(w=w,opp=y,me=q2(ax),them=q2(ay),best=q2(mx),bench=q2(mx-ax),obest=q2(my)))
    CH=_g('CH')
    for t in TEAMS:assert [len(out[t]['won']),len(out[t]['lost'])]==list(CH[t]),(t,CH[t])   # one definition: the Standings card's
    return out
def highs():
    """season highs faced (2026-11-16): a team's season high = its highest score (2 decimals) over the completed weeks in
    season.act; a team faced a season high in week w when its opponent scored exactly the opponent's season high that
    week (every tied week counts). Recomputed every build: a later, bigger score moves the high."""
    import season as SE
    wk=sorted(w for w in SE.act if w in SE.sched and (w<=G or G>=REGW))
    sc={t:{w:q2(_fx(SE.act[w][t])) for w in wk if t in SE.act[w]} for t in TEAMS}
    out={}
    for t in TEAMS:
        s=sc[t];hi=max(s.values()) if s else None
        out[t]=dict(hi=hi,hw=[w for w in wk if s.get(w)==hi] if s else [],faced=[])
    for w in wk:
        for a,b in SE.sched[w]:
            for x,y in ((a,b),(b,a)):
                if y in out and w in out[y]['hw']:
                    me,them=sc[x][w],sc[y][w]
                    out[x]['faced'].append(dict(w=w,opp=y,them=them,me=me,won=me>them,tie=me==them))
    for t,o in out.items():
        f=o['faced'];o['w']=sum(g['won'] for g in f);o['t']=sum(g['tie'] for g in f);o['l']=len(f)-o['w']-o['t']
    return out
def medsplit():
    """median splits (2026-11-16, brief MS): per completed week the league median = statistics.median of every team's
    score (2 decimals, exact); above = score > median, below = < median, equal = neither. Won below = won H2H scoring below
    the median; lost above = lost H2H scoring above it (H2H ties count as neither). Opp above = the H2H opponent scored
    above the median; oaw/oal/oat = this team's record in those games. Weeks as highs()."""
    import season as SE
    wk=sorted(w for w in SE.act if w in SE.sched and (w<=G or G>=REGW))
    sc={w:{t:_fx(SE.act[w][t]) for t in TEAMS if t in SE.act[w]} for w in wk}
    sc={w:{t:_fx(str(q2(v))) for t,v in s.items()} for w,s in sc.items()}
    md={w:stt.median(sorted(sc[w].values())) for w in wk}
    out={t:dict(ab=0,be=0,eq=0,wb=[],la=[],oa=0,oaw=0,oal=0,oat=0) for t in TEAMS}
    for w in wk:
        m=md[w]
        for a,b in SE.sched[w]:
            for x,y in ((a,b),(b,a)):
                if x not in out or x not in sc[w] or y not in sc[w]:continue
                me,them=sc[w][x],sc[w][y];o=out[x]
                g=dict(w=w,opp=y,me=q2(me),them=q2(them),med=q2(m))
                o['ab' if me>m else 'be' if me<m else 'eq']+=1
                if me>them and me<m:o['wb'].append(g)
                if me<them and me>m:o['la'].append(g)
                if them>m:
                    o['oa']+=1;o['oaw' if me>them else 'oal' if me<them else 'oat']+=1
    for t in TEAMS:
        if out[t]['ab']!=T[t][2]:
            import sys;print(f'WARNING medsplit: {t} above {out[t]["ab"]} != Top-N wins {T[t][2]}',file=sys.stderr)
    return out
# ---------- 2026-11-30 league records + TD reliance (brief NS-1; identical in both repos; warnings only, never fatal)
import glob as _glob,gzip as _gz,sys as _sys
def _warn(m):print('WARNING '+m,file=_sys.stderr)
_ROOT=P.split('/.season/')[0]+'/pipeline/' if '/.season/' in P else P   # the repo's pipeline/ (YILM builds in a .season workspace)
def _cyear():
    """the current season's year: lg.SEASON (YILM), else the league object of BBP's committed Sleeper capture"""
    s=getattr(globals().get('lg'),'SEASON',None)
    if s:return int(s)
    f=sorted(_glob.glob(_ROOT+'history/paper/sleeper_*.json'))
    for x in f[::-1]:
        try:return int(json.load(open(x))['league']['season'])
        except Exception:pass
    return None
CYEAR=_cyear()
_OVR={}   # year -> {team: (season PF, season PA)} where the source keeps its own season totals
_PAV={}   # YILM: a past manager with no current team -> (year, roster id) of his last past season, for his own face (NS-1c)
def _past_games():
    """{year: [(week, a, b, pa, pb)]} regular-season games of every completed past season, current team names.
    BBP: history/mfl_<y>.json (weeks <= lastRegular) + history/sleeper_<y>.json (weeks < playoff_week_start), names via
    history/teams.json (the loop of history_summary.py, lifted: importing it writes summary.json).
    YILM: history/raw/<y>/core.json.gz for every y before the current season (weeks < playoff_week_start), a past
    roster named by its manager's current team (owner id), as Paper Trail does."""
    out={};H=_ROOT+'history/'
    try:TM=json.load(open(H+'teams.json'))
    except Exception:TM=None
    if TM:
        for f in sorted(_glob.glob(H+'mfl_*.json')):
            y=int(re.search(r'(\d{4})',f.rsplit('/',1)[1]).group(1))
            if CYEAR and y>=CYEAR:continue
            d=json.load(open(f));N=TM['mfl'];LR=d['lastRegular'];g=[]
            for w,ms in d['weeks'].items():
                if int(w)>LR:continue
                for m in ms:
                    a,b=m['f'];g.append((int(w),N[a['id']],N[b['id']],_fx(a['score']),_fx(b['score'])))
            out[y]=g
        for f in sorted(_glob.glob(H+'sleeper_*.json')):
            y=int(re.search(r'(\d{4})',f.rsplit('/',1)[1]).group(1))
            if CYEAR and y>=CYEAR:continue
            s=json.load(open(f));N=TM['sleeper_roster'];PW=s['playoff_week_start'];g=[]
            for w,ms in s['weeks'].items():
                w=int(w)
                if w>=PW:continue
                by={}
                for m in ms:by.setdefault(m['mid'],[]).append(m)
                for mid,pr in by.items():
                    if mid is None or len(pr)!=2:continue
                    a,b=pr;g.append((w,N[str(a['rid'])],N[str(b['rid'])],_fx(a['pts']),_fx(b['pts'])))
            out[y]=g
            # Sleeper's own season PF / PA (stat corrections made after the weekly scores were saved), as history_summary.py
            _OVR[y]={N[str(r['rid'])]:(_fx(r['pf']),_fx(r['pa'])) for r in s.get('rosters') or [] if 'pf' in r and 'pa' in r}
        return out
    RAW=_ROOT+'history/raw/'
    yrs=sorted(int(y) for y in _os.listdir(RAW) if y.isdigit() and _os.path.exists(RAW+y+'/core.json.gz')) if _os.path.isdir(RAW) else []
    if not yrs or not CYEAR:return out
    C={y:json.load(_gz.open(RAW+f'{y}/core.json.gz')) for y in yrs if y<=CYEAR}
    def gk(c,suf):return next((v for k,v in c.items() if re.search(r'/league/\d+'+suf+'$',k)),None)
    RNc=dict(getattr(globals().get('lg'),'RN',{}) or {})
    NOWN={}
    if CYEAR in C:
        for r in gk(C[CYEAR],'/rosters') or []:NOWN[r['owner_id']]=RNc.get(r['roster_id'])
    for y,c in C.items():
        if y>=CYEAR:continue
        U={u['user_id']:u for u in gk(c,'/users') or []};lgo=gk(c,'') or {}
        PW=int((lgo.get('settings') or {}).get('playoff_week_start') or 15)
        nm={}
        for r in gk(c,'/rosters') or []:
            u=U.get(r['owner_id']) or {};md=u.get('metadata') or {}
            nm[r['roster_id']]=NOWN.get(r['owner_id']) or md.get('team_name') or u.get('display_name') or f'Team {r["roster_id"]}'
            if not NOWN.get(r['owner_id']):_PAV[nm[r['roster_id']]]=(y,r['roster_id'])
        g=[]
        for w in range(1,PW):
            ms=gk(c,f'/matchups/{w}') or [];by={}
            for m in ms:by.setdefault(m.get('matchup_id'),[]).append(m)
            for mid,pr in by.items():
                if mid is None or len(pr)!=2:continue
                a,b=pr;g.append((w,nm[a['roster_id']],nm[b['roster_id']],_fx(str(a.get('points') or 0)),_fx(str(b.get('points') or 0))))
        if g:out[y]=g
    return out
def _cur_games():
    """the current season's completed regular-season games (season.act / season.sched, weeks <= min(G, REGW))"""
    try:
        import season as SE
    except Exception as x:_warn(f'records: no current season ({x})');return []
    g=[]
    for w in sorted(SE.sched):
        if w>min(G,REGW) or w not in SE.act:continue
        for a,b in SE.sched[w]:
            if a in SE.act[w] and b in SE.act[w]:g.append((w,a,b,_fx(SE.act[w][a]),_fx(SE.act[w][b])))
    return g
REC_N=5
def _top(rows,key,hi):
    """rows ranked by key (exact Fractions), ties share a rank, every row ranked <= REC_N kept"""
    v=lambda r:r[key]
    for r in rows:r['rank']=1+sum(1 for u in rows if (v(u)>v(r) if hi else v(u)<v(r)))
    return sorted([r for r in rows if r['rank']<=REC_N],key=lambda r:(r['rank'],r.get('year',0),r.get('w',0)))
RECT=(('pfhi','pf',True),('pflo','pf',False),('pahi','pa',True),('palo','pa',False))
def records():
    """league records (2026-11-30, brief NS-1). Regular season only. season = top 5 completed seasons per type
    (pfhi / pflo / pahi / palo; the current season joins once G >= REGW); chase = current teams whose straight-line pace
    (tot / g * REGW) would enter a top 5 while the season is incomplete; week = top 5 high / low single-week scores of
    every completed week (current season included); byteam = each team's own bests and the league #1s it holds;
    note21 = the years scored in whole points. Empty dict when there is no data."""
    try:
        past=_past_games()
    except Exception as x:_warn(f'records: past seasons unreadable ({x})');past={}
    if not past:_warn('records: no past-season data, current season only')
    cur=_cur_games();games=dict(past)
    if cur and CYEAR:games[CYEAR]=cur
    if not games:_warn('records: no games');return {}
    done={y for y in games if y!=CYEAR or G>=REGW}
    ST={}   # (year, team) -> pf, pa, g
    WKR=[]
    for y,gs in games.items():
        for w,a,b,pa,pb in gs:
            for x,o,px,po in ((a,b,pa,pb),(b,a,pb,pa)):
                s=ST.setdefault((y,x),dict(pf=_F(0),pa=_F(0),g=0));s['pf']+=px;s['pa']+=po;s['g']+=1
                WKR.append(dict(team=x,year=y,w=w,x=px,pts=q2(px),opp=o,opts=q2(po),won=px>po,tie=px==po))
    for y,o in _OVR.items():
        for t,(pf,pa) in o.items():
            if (y,t) in ST:ST[(y,t)]['pf'],ST[(y,t)]['pa']=pf,pa
    rows=[dict(team=t,year=y,pf=v['pf'],pa=v['pa'],g=v['g']) for (y,t),v in ST.items() if y in done]
    def fmt(r,k):return dict(team=r['team'],year=r['year'],tot=q2(r[k]),g=r['g'],avg=q2(r[k]/r['g']),rank=r['rank'],x=r[k])
    season={nm:[fmt(r,k) for r in _top([dict(r) for r in rows],k,hi)] for nm,k,hi in RECT}
    chase={}
    if CYEAR in games and CYEAR not in done and G:
        left=REGW-G
        for nm,k,hi in RECT:
            L=season[nm];c=[]
            if not L:chase[nm]=c;continue
            fifth=L[-1]['x'];first=L[0]['x']
            for t in TEAMS:
                s=ST.get((CYEAR,t))
                if not s:continue
                pace=s[k]/s['g']*REGW
                if (pace>=fifth) if hi else (pace<=fifth):
                    wr=1+sum(1 for u in rows if (u[k]>pace if hi else u[k]<pace))   # the all-time rank the pace figure would take
                    r=dict(team=t,tot=q2(s[k]),g=s['g'],pace=q2(pace),left=left,x=pace,wr=wr)
                    if hi and s[k]<=first:r['need']=q2(first-s[k]+_F(1,100))   # points still needed to pass #1 (2-decimal scoring)
                    if not hi and s[k]<first:r['need']=q2(first-s[k])          # stays under #1 while scoring / allowing less than this
                    c.append(r)
            for r in c:r['wr0']=r['wr']
            for r in c:r['wr']=r['wr0']+sum(1 for u in c if u is not r and (u['x']>r['x'] if hi else u['x']<r['x']))   # the other current teams' paces of this list that are better (2026-12-01, NS-1c); ties share
            for r in c:r.pop('wr0')
            c=[r for r in c if r['wr']<=REC_N]   # only paces that would make the top 5 (NS-1d)
            c.sort(key=lambda r:(r['wr'],-r['x'] if hi else r['x']));chase[nm]=c
    week=dict(hi=[{k:v for k,v in r.items() if k!='x'} for r in _top([dict(r) for r in WKR],'x',True)],
              lo=[{k:v for k,v in r.items() if k!='x'} for r in _top([dict(r) for r in WKR],'x',False)])
    allt=sorted({t for (_,t) in ST})
    byteam={}
    for t in allt:
        sr=[r for r in rows if r['team']==t];wr=[r for r in WKR if r['team']==t];b={'n':len(sr)}   # n = complete seasons
        for nm,k,hi in RECT:
            if sr:
                r=(max if hi else min)(sr,key=lambda r:(r[k],-r['year']) if hi else (r[k],r['year']))
                b[nm]=dict(tot=q2(r[k]),year=r['year'],g=r['g'],rank=1+sum(1 for u in rows if (u[k]>r[k] if hi else u[k]<r[k])))
                if len(sr)==1:   # one complete season: its standing in the opposite list too (Team Hub "Season PF / PA" tiles)
                    b[nm]['orank']=1+sum(1 for u in rows if (u[k]<r[k] if hi else u[k]>r[k]))
        if wr:
            for nm,hi in (('wkhi',True),('wklo',False)):
                r=(max if hi else min)(wr,key=lambda r:r['x']);b[nm]=dict(pts=r['pts'],year=r['year'],w=r['w'],opp=r['opp'],rank=1+sum(1 for u in WKR if (u['x']>r['x'] if hi else u['x']<r['x'])))
        held=[]
        for nm,k,hi in RECT:
            for r in season[nm]:
                if r['rank']==1 and r['team']==t:held.append(dict(type=nm,fig=r['tot'],year=r['year']))
        for nm,src in (('wkhi','hi'),('wklo','lo')):
            for r in week[src]:
                if r['rank']==1 and r['team']==t:held.append(dict(type=nm,fig=r['pts'],year=r['year'],w=r['w']))
        b['held']=held;byteam[t]=b
    for nm in season:
        for r in season[nm]:r.pop('x',None)
    for nm in chase:
        for r in chase[nm]:r.pop('x',None)
    note21=sorted(y for y,gs in games.items() if all(a.denominator==1 and b.denominator==1 for _,_,_,a,b in gs))
    yrs=sorted(games)
    sums={y:(q2(sum(v['pf'] for (yy,_),v in ST.items() if yy==y)),q2(sum(v['pa'] for (yy,_),v in ST.items() if yy==y))) for y in yrs}
    gcount={y:sorted({v['g'] for (yy,_),v in ST.items() if yy==y}) for y in yrs}
    return dict(season=season,chase=chase,week=week,byteam=byteam,note21=note21,years=yrs,done=sorted(done),sums=sums,gcount=gcount,cy=CYEAR if CYEAR in games else None,cg=min(G,REGW))
def _scoring():
    """the league's scoring settings: BBP history/paper/sleeper_<season>.json league, else the YILM capture's league object"""
    try:
        f=_ROOT+f'history/paper/sleeper_{CYEAR}.json'
        if _os.path.exists(f):return json.load(open(f))['league']['scoring_settings']
        f=_ROOT+f'history/raw/{CYEAR}/core.json.gz'
        if _os.path.exists(f):
            c=json.load(_gz.open(f));lo=next(v for k,v in c.items() if re.search(r'/league/\d+$',k))
            return lo['scoring_settings']
    except Exception as x:_warn(f'tdrel: scoring settings unreadable ({x})')
    return None
def tdrel():
    """TD reliance (2026-11-30, brief NS-1): starters' points from touchdowns (every scored key whose name contains 'td',
    bonuses included: stat x points, stat lines from nfl_wk.json.gz) against the rest, completed weeks 1..min(G, REGW).
    Starters from hist.json; rest = points - TD points. Empty dict + one WARNING without scoring settings or NFL data."""
    ss=_scoring()
    if not ss:_warn('tdrel: no scoring settings, TD reliance not built');return {}
    try:
        import nflx as _NX;d=_NX.load()
    except Exception as x:_warn(f'tdrel: nflx unreadable ({x})');return {}
    if not d.get('ok'):_warn('tdrel: no nfl_wk data, TD reliance not built');return {}
    tk={k:_fx(v) for k,v in ss.items() if 'td' in k and v}
    base=[k for k in tk if not re.search(r'\d|bonus',k)]   # touchdown counts (bonus keys re-count the same TD)
    wk=[w for w in range(1,min(G,REGW)+1) if w in d['weeks']]
    if len(wk)<min(G,REGW):_warn(f'tdrel: nfl_wk has weeks {d["weeks"][:1]}..{d["weeks"][-1:]} of 1..{min(G,REGW)}')
    out={};miss=0
    for t in TEAMS:
        td=rest=_F(0);n=0;W=[]
        for w in wk:
            st,_=lineup(t,w);wt=wtot=_F(0)
            for q in st:
                p=_fx(q['pts']);L=_NX.line(w,q['pid'])
                if L is None:
                    if p:miss+=1
                    x=_F(0)
                else:
                    x=sum((_fx(_NX.stat(L,k))*v for k,v in tk.items()),_F(0));n+=sum(_NX.stat(L,k) for k in base)
                wt+=x;wtot+=p
            td+=wt;rest+=wtot-wt;W.append((w,q2(wt),q2(wtot)))
        tot=td+rest;g=len(wk) or 1
        out[t]=dict(td=q2(td),rest=q2(rest),tot=q2(tot),pct=float(td/tot*100) if tot else 0.0,tdw=q2(td/g),restw=q2(rest/g),wk=W,n=int(n),x=td/tot if tot else 0,xr=rest/g)
    for t in TEAMS:out[t]['rank']=1+sum(1 for u in TEAMS if out[u]['x']>out[t]['x'])
    for t in TEAMS:out[t]['nrank']=1+sum(1 for u in TEAMS if out[u]['xr']>out[t]['xr'])   # Non-TD points per week, 1 = most, ties share (NS-1c)
    for t in TEAMS:out[t].pop('x');out[t].pop('xr')
    if miss:_warn(f'tdrel: {miss} starter-weeks with points and no stat line')
    lt=sum(_fx(out[t]['tot']) for t in TEAMS);ltd=sum(_fx(out[t]['td']) for t in TEAMS)
    return dict(teams=out,pct=float(ltd/lt*100) if lt else 0.0,weeks=wk,miss=miss)
if __name__=='__main__':
    o,m=odds()
    for t in sorted(TEAMS,key=lambda t:-o[t]['po']):print(f"{t:24s} po {o[t]['po']:5.1f} bye {o[t]['bye']:5.1f} #1 {o[t]['top']:5.1f} W {o[t]['w']:.2f}")
    M=schedswap();print({SHORT[a]:[M[a][b] for b in TEAMS] for a in TEAMS})
    for a in TEAMS:assert M[a][a]==T[a][0],(a,M[a][a],T[a][0])
    for x in trades()[:4]:print(x)
    rows,per=decisions();print(rows[:3]);print(per)
    tm,hi,lo=projections();print(tm);print([(r['name'],round(r['avg'],1),r['n']) for r in hi]);print([(r['name'],round(r['avg'],1)) for r in lo])
    c,cl,bl=close();print(c);print(cl)
    s=stars();print({SHORT[t]:(s[t]['top1'][0],round(s[t]['s1'],1),round(s[t]['s3'],1)) for t in TEAMS})
    y=youth();print({SHORT[t]:[round(x) for x in y[t]['pct']] for t in TEAMS})
    b=byes();print({SHORT[t]:{w:len(v) for w,v in b[t].items()} for t in TEAMS})
