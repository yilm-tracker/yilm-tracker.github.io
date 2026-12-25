import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
# Light in-week score update: python3 score.py live.json  (live.json = output of score_pull.js)
import json,sys,subprocess
P=__DTP__+''
L=json.load(open(sys.argv[1]));W=str(L['w'])
wk=json.load(open(P+f'wk{W}.json'));st=json.load(open(P+'stats.json'))
n=0
if 'starters' in L:
    # A starter may be missing from his roster's rows: added after wk{W}.json was written, possibly from another
    # roster (2026-11-08: Malik Washington, dropped by roster 1 and added by roster 7, still on roster 1's bench in
    # wk9.json, so pullLive did not send him as extra and roster 7 was 3.10 short). Take his row from extra, else from the
    # roster that still lists him, else a minimal row (never drop a starter), and take him off his old roster.
    rows={p[0]:(r,p) for r,X in wk['out'].items() for p in X['st']+X['bn'] if p and p[0] and p[0]!='0'}
    ST={r:set(i for i in ids if i and i!='0') for r,ids in L['starters'].items()}
    for rid,ids in L['starters'].items():
        X=wk['out'][rid];have={p[0]:p for p in X['st']+X['bn'] if p and p[0] and p[0]!='0'}
        for i in ids:
            if not i or i=='0' or i in have:continue
            if i in L.get('extra',{}):have[i]=list(L['extra'][i])
            elif i in rows:have[i]=list(rows[i][1])
            if i in have:continue
            have[i]=[i,'','Player '+i,'',0,0,None,None];print('WARNING score.py: no data for starter',i,'of roster',rid,file=sys.stderr)
        X['st']=[['0','','','',0,0,None,None] if (not i or i=='0') else have[i] for i in ids if not i or i=='0' or i in have]
        X['bn']=[p for k,p in have.items() if k not in ST[rid]]
    # a player who starts for one roster is on no other roster's rows (his old roster's bench row goes)
    OWN={i:r for r,ids in ST.items() for i in ids}
    for r,X in wk['out'].items():
        X['st']=[p for p in X['st'] if OWN.get(p[0],r)==r];X['bn']=[p for p in X['bn'] if OWN.get(p[0],r)==r]
# points: each row from its own roster's players_points (ppr, 2026-11-17: a player traded after his game keeps his points
# on the team he played for; a row its roster's map does not list keeps its value); live.json without ppr, or a roster
# missing from it: the merged map
PPR=L.get('ppr') or {}
for rid,X in wk['out'].items():
    own=PPR.get(rid)
    for p in X['st']+X['bn']:
        if not p or not p[0] or p[0]=='0':continue
        v=own.get(p[0]) if own is not None else L['pp'].get(p[0])
        if v is not None and abs(v-p[5])>1e-9:p[5]=round(v,2);n+=1
    X['pts']=L['tp'].get(rid,X['pts'])  # Sleeper's team total is authoritative
    s=round(sum(p[5] for p in X['st']),2)
    if abs(s-X['pts'])>=0.02:  # warn, never stop the build (a failed live run freezes the site)
        ids=L.get('starters',{}).get(rid,[]);got={p[0] for p in X['st']}
        print('WARNING score.py: roster',rid,'starters sum',s,'!= Sleeper total',X['pts'],
              '; starter ids without a row:',[i for i in ids if i and i!='0' and i not in got],
              '; without points:',[i for i in ids if i and i!='0' and i not in L['pp']],file=sys.stderr)
wk['done']=sorted(set(L['done']));wk['live']=sorted(set(L.get('live',[])));wk['left']=L.get('left',{})
st[W]={k:('x' if v=='0' else v) for k,v in L['S'].items()}
json.dump(wk,open(P+f'wk{W}.json','w'));json.dump(st,open(P+'stats.json','w'),separators=(',',':'))
print('updated',n,'player scores; final teams',wk['done'],'; live',L['live'])
for c in ([] if '--no-build' in sys.argv else (['python3',P+'rebuild.py'],['node',P+'gen.js'],['python3',P+'build_static.py'])):
    subprocess.run(c,check=True,stdout=subprocess.DEVNULL,cwd=P)
print({r:X['pts'] for r,X in wk['out'].items()})
