"""Sleeper ids for name-only pick rows (brief PS-4, 2026-12-16): the Drafts list and board and Team Hub › Draft name players
from history/drafts.json, which keeps names, not ids. Identical file in both trackers. Never raises; no match = no id = the
name stays plain text (no player-sheet press).
- BBP: Paper Trail's draft events (history/paper/events.json, type draft, slot [year, round, pick]) give the exact id per pick
  (MFL years included: the audit maps MFL ids to Sleeper ids), as Team Hub › Draft already reads them.
- Else (YILM, and any BBP pick without an event): the player's name + position in a Sleeper players map
  (history/paper/sleeper_players.json, history/raw/<year>/players.json.gz, newest first), unique matches only."""
import os,json,gzip,glob,re
P=os.path.dirname(os.path.abspath(__file__))+'/'
_SL=None;_NM=None
_SFX=re.compile(r'\s+(jr|sr|ii|iii|iv|v)$')
def key(n):
    n=re.sub(r"[.'’]",'',str(n or '').lower().replace('footballteam','football team')).replace('-',' ')
    return _SFX.sub('',re.sub(r'\s+',' ',n).strip())
def _slots():
    global _SL
    if _SL is None:
        _SL={}
        try:
            for x in json.load(open(P+'history/paper/events.json',encoding='utf-8')):
                if x.get('type')=='draft' and x.get('slot'):
                    pid=next((m[1] for m in x.get('moves') or [] if m[0]=='player'),None)
                    if pid:_SL[tuple(x['slot'])]=str(pid)
        except Exception:pass
    return _SL
def _names():
    global _NM
    if _NM is None:
        _NM={};seen=set()
        src=[P+'history/paper/sleeper_players.json']+sorted(glob.glob(P+'history/raw/*/players.json.gz'),reverse=True)
        for f in src:
            try:
                d=json.load(gzip.open(f) if f.endswith('.gz') else open(f,encoding='utf-8'))
                if len(d)==1 and isinstance(next(iter(d.values())),dict) and str(next(iter(d))).startswith('http'):d=next(iter(d.values()))
            except Exception:continue
            for pid,v in d.items():
                if isinstance(v,dict):nm,pos=v.get('full_name') or f"{v.get('first_name','')} {v.get('last_name','')}",v.get('position')
                elif isinstance(v,list) and len(v)>1:nm,pos=v[0],v[1]
                else:continue
                k=(key(nm),pos)
                if (k,pid) in seen:continue
                seen.add((k,pid))
                if k in _NM and _NM[k]!=pid:_NM[k]=None   # two players, one name: no id
                elif k not in _NM:_NM[k]=pid
    return _NM
def sid(year,rd,pk,name,pos):
    try:
        s=_slots().get((int(str(year)[:4]),int(rd),int(pk)))
        if s:return s
        if not name or pos=='DEF':return None
        return _names().get((key(name),{'PK':'K','Def':'DEF'}.get(pos,pos)))
    except Exception:return None
