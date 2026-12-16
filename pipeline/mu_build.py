import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
# Matchups section: one option per game this week (5). Each shows a side-by-side card for both teams,
# then a switch between the two teams' results so far and remaining schedule (with NFL bye counts from current rosters).
import json,re,html
P=__DTP__+''
import sys as _s0;_s0.path.insert(0,P);import lg
s=open(P+'data_block.js',encoding='utf-8').read()
g=lambda n:json.loads(re.search(r'const '+n+r'=(.*?);\n',s).group(1))
T,H,WK,FUT=g('T'),g('H'),g('WK'),g('FUT')
R=json.load(open(P+'rosters.json',encoding='utf-8'));BYE=json.load(open(P+'ro_ranks.json'))['_bye']
def norm(n):
    n=n.replace('’',"'").replace(' 👑','').strip(); return {'RIPMFL':'Team RIPMFL'}.get(n,n)
R={norm(k):v for k,v in R.items()}
SHORT=dict(lg.SHORT)
SHORT0=dict(SHORT);SHORT={k:k for k in SHORT}  # full team names everywhere; SHORT0 keeps the data-file short names
FULL=dict(lg.FULL)
e=html.escape;DONE=len(WK[H[0]]);W=DONE+1
seed=lambda t:H.index(t)+1
tone=lg.tone
chip=lambda r:f'<i class="ch {tone(r)}"><span class="ct">{r}</span></i>'
def rec(t):return f'{T[t][0]}-{T[t][1]}'
ORD=['QB','RB','WR','TE','K','DEF']
def byes(t,w):return sorted([p for p in R[t] if not p[7] and BYE.get(p[3])==w],key=lambda p:(ORD.index(p[2]),-p[4]))
def form(t,n=5):return ''.join(f'<i class="fm {"w" if x[2]>x[3] else "l"}"></i>' for x in WK[t][-n:])
# this week's games, ordered by the better seed in each game
FIN=not any(FUT.values())  # regular season over (a past season, or the playoffs): no current week, the latest week is a final
WT=DONE if FIN else W        # top of the week menu
games=[];seen=set()
for t in ([] if FIN else H):
    if t in seen: continue
    o=FULL[FUT[t][0][1]];assert FULL[FUT[o][0][1]]==t;seen|={t,o};games.append((t,o))
assert FIN or len(games)==lg.N//2
import sx_data as _SD
# ---------- playoff weeks (MU-15, 2026-12-09; Nicklaus 2026-12-09 09:21 ET "go with recs"). Regular season complete (FIN, DONE >= 14):
# a playoff week lists every Sleeper matchup of that week, winners-bracket games first, then the rest; a roster without a matchup
# id (bye / out) is left out. Finished playoff weeks = po_actual.json 'w' (the past-week component); the bracket's live week PW
# (finals.pweek, the one rule po_build.py / run.py read) = the current-week component fed from wk<PW>.json: W and LW below ARE
# week PW (one source: po_build's _plive / _livelu read MB.W / MB.LW for it). wk<PW>.json missing or unusable (fut_lu.wkcheck):
# that week is not listed + one WARNING, never fatal. Weeks after PW are not listed (pairings undecided).
import sys as _sy
REGW=14
POM=FIN and DONE>=REGW and _dt_os.environ.get('DT_PAST')!='1'   # regular season complete on the live page (MU-15b: not on a past season's page)
POA={};PWK=None;PLW=None
if POM:
    try:POA=json.load(open(P+'po_actual.json',encoding='utf-8'))
    except FileNotFoundError:POA={}
    except Exception as _x:print(f'WARNING mu_build: po_actual.json not read ({_x!r})',file=_sy.stderr);POA={}
    try:
        import finals as _FN;PWK=_FN.pweek(P,DONE)
    except Exception as _x:print(f'WARNING mu_build: playoff week unknown ({_x!r})',file=_sy.stderr)
    if PWK:
        try:
            import fut_lu as _FL;_y=json.load(open(P+f'wk{PWK}.json',encoding='utf-8'));_FL.wkcheck(_y,PWK);PLW=_y
        except Exception as _x:print(f'WARNING mu_build: wk{PWK}.json not used ({type(_x).__name__}: {_x}); Matchups lists no Week {PWK}',file=_sy.stderr)
POW={int(w):v for w,v in (POA.get('w') or {}).items() if REGW<int(w)<=REGW+3 and (PWK is None or int(w)<PWK)}   # finished playoff weeks
if PLW:W=PWK
try:_POT=int(json.load(open(P+'league.json',encoding='utf-8'))['po_teams'])
except Exception:_POT=6
def _prnd(w,a,b):
    """(order key, label) of a playoff-week game (MU-15b): a winners-bracket round (finals.RLAB, the Playoffs tab's game labels:
    Wild Card / Semi Final / Championship), then a placement game (finals.plab: 3rd Place / 5th Place), then Consolation (every other
    game). From Sleeper's brackets (po_actual.json); before any playoff result (no file, Week 15) a game between two playoff seeds is
    the Wild Card round."""
    import finals as _FN
    r,ids=w-REGW,{RID[a],RID[b]}
    for m in POA.get('bracket') or []:
        if m.get('r')==r and {m.get('t1'),m.get('t2')}==ids:
            p=m.get('p')
            if p in (None,1):return (0,r),_FN.RLAB.get(w,'Playoffs')
            return (1,p),_FN.plab(p)
    if not POA.get('bracket') and r==1 and seed(a)<=_POT and seed(b)<=_POT:return (0,1),_FN.RLAB[w]
    return (2,0),'Consolation'
def _pgames(w,mids):
    """a playoff week's games from {roster id: matchup id}: better seed first in each game; ordered by round (winners-bracket rounds,
    placement games, Consolation), then by better seed. -> [(a, b, label, label)] (strip label = card label)"""
    by={}
    for rid,m in mids.items():
        if m not in (None,0,'0',''):by.setdefault(m,[]).append(RN2[int(rid)])
    gl=[]
    for v in by.values():
        if len(v)!=2:continue
        a,b=sorted(v,key=seed);k,rn=_prnd(w,a,b)
        gl.append((k,seed(a),a,b,rn))
    return [(a,b,rn,rn) for k,sd,a,b,rn in sorted(gl,key=lambda x:x[:2])]
def _pbyes(w,G):
    """Week 15's byes: playoff seeds (league po_teams) with no game that week, best seed first; none in other weeks"""
    if w!=REGW+1:return []
    on={t for a,b,*_ in G for t in (a,b)}
    return [t for t in H[:_POT] if t not in on]
# Card team names (MU-15 B, approved 2026-12-09; was po_build.py's OC-1 rule, moved here so Matchups and Playoffs read one copy):
# a name takes its approved short form only when the full name would take two lines (fcfit below). Short forms: _BAB = bracket
# forms approved for the bracket ("Calves" 01:34 ET, "Boogaloos" 08:57 ET 2026-12-03, "Chop Wood" 17:08 ET 2026-12-05), then
# PSN in pos/build_pos.py (single source). A name with neither keeps today's behaviour (wraps).
try:
    import ast as _ast;_PSN=_ast.literal_eval(re.search(r'^PSN=(\{.*?\})',open(P+'pos/build_pos.py',encoding='utf-8').read(),re.M).group(1))
except Exception:_PSN={}
_BAB={'Calves of Destiny':'Calves','Electric Boogaloos':'Boogaloos','Chop Wood, Carry Water':'Chop Wood'}
# Card forms (MU-15c, approved by Nicklaus 2026-12-09 "go recs, approved, ship"): the second short form, for game CARDS only (Matchups
# cards, the matchup builder card, opened playoff cards; never the bracket, never PSN). The fitter takes it after the approved form
# (_BAB / PSN) and the shrink to 11px have failed, at the largest size that fits, then shrinks it to 11px.
_CARDF={"Bill's Block Party":'Block Party','Cheating is Trying':'Cheating','Reverse Apache Master':'Apache','Your Substitute Teacher':'Sub Teacher'}
def _fab(t):
    """a card name's attributes for the fitter: data-f (full name) when it has any short form, data-ab (_BAB, then PSN), data-cf (_CARDF)"""
    ab=_BAB.get(t) or _PSN.get(t);ab=ab if ab and ab!=t else None;cf=_CARDF.get(t)
    return (f' data-f="{e(t)}"' if ab or cf else '')+(f' data-ab="{e(ab)}"' if ab else '')+(f' data-cf="{e(cf)}"' if cf else '')
def fcfit(sel,nm):
    """the card-name fitter for the cards under sel (po_build's FCFIT, OC-1; MU-15b / MU-15c): full name -> the approved short form
    (data-ab) -> 0.5px steps down to 11px -> the card form (data-cf) at full size -> its own 0.5px steps to 11px, each name on its own,
    until it takes one line and its ink ends inside its box (MU-15c: a one-word name such as Mandingoes / TonyNoDimes ran 13-22px past
    its 85px column at 956L on one line); reads, then writes, per step. window[nm] re-runs it (the matchup builder calls it after drawing a card);
    window[nm+"R"] = [[full, form, px, still not fitting]]"""
    return ('<script>(function(){var r=document.createRange();function ml(b){r.selectNodeContents(b);var t={};[].forEach.call(r.getClientRects(),function(x){t[Math.round(x.top)]=1});return Object.keys(t).length>1||r.getBoundingClientRect().right>b.getBoundingClientRect().right+.05}'
       'function sh(W){var Z=W.map(function(b){return parseFloat(getComputedStyle(b).fontSize)});'
       'while(W.length){var n=[],m=[];W.forEach(function(b,i){if(Z[i]>11){Z[i]=Math.max(11,Z[i]-.5);b.style.fontSize=Z[i]+"px";n.push(b);m.push(Z[i])}});if(!n.length)break;'
       'var k=n.map(ml);W=n.filter(function(b,i){return k[i]});Z=m.filter(function(z,i){return k[i]})}return W}'
       'function f(){var B=[].filter.call(document.querySelectorAll("'+sel+' .mcard .mus>b"),function(b){return b.offsetParent});'
       'B.forEach(function(b){if(b.dataset.f){b.textContent=b.dataset.f;b.removeAttribute("title")}b.style.fontSize=""});'
       'var W=B.filter(ml);W.forEach(function(b){if(b.dataset.ab){b.textContent=b.dataset.ab;b.title=b.dataset.f}});W=sh(W.filter(ml));'
       'W=W.filter(function(b){return b.dataset.cf});W.forEach(function(b){b.textContent=b.dataset.cf;b.title=b.dataset.f;b.style.fontSize=""});sh(W.filter(ml));'
       'window.'+nm+'R=B.map(function(b){return [b.dataset.f||b.textContent,!b.dataset.f||b.textContent===b.dataset.f?"full":b.textContent===b.dataset.cf?"card":"ab",b.style.fontSize||"",ml(b)]})}window.'+nm+'=f;'
       'f();["change","panebuilt"].forEach(function(n){document.addEventListener(n,function(){requestAnimationFrame(f)})});'
       'window.addEventListener("resize",function(){requestAnimationFrame(f)});if(document.fonts&&document.fonts.ready)document.fonts.ready.then(f)})()</script>')
def _bsh(t):
    """the bye note's short form of a team: the bracket's name rule (the league's data-file short name, else _BAB, else PSN)"""
    s0=SHORT0.get(t,t)
    return s0 if s0!=t else (_BAB.get(t) or _PSN.get(t) or t)
def _pstrip(g,bye=()):
    """MU-15b: a round's strip in the picker = the lineup's Bench strip (.msh.lbh: label, rule, note), the look's sub-header;
    Week 15: the byes in its note slot, "Bye: A, B" (approved 2026-12-09; full names, the bracket's short forms when they do not fit:
    fitter in the Matchups script)"""
    nt=''
    if bye:
        f='Bye: '+', '.join(bye);ab='Bye: '+', '.join(_bsh(t) for t in bye)
        nt=f'<small class="mpb" data-f="{e(f)}" data-ab="{e(ab)}" title="{e(f)}">{e(f)}</small>'
    return f'<div class="msh lbh mpg" aria-hidden="true"><b>{e(g)}</b><i></i>{nt}</div>'
# picker strip spacing (MU-15b): 18px above (the Bench strip's own margin-top: previous tile's shadow edge -> label ink 35px, the tile gap's
# shadow edge 5-6px); 4.5px under it, so label baseline -> the strip's lower edge (12.5px) = that edge -> the next tile (8px grid gap + 4.5);
# retro/theme.css: 3.5px (its lower rule is the 2px black line, 11.5px under the baseline); first strip flush with the picker's top
_STRIPCSS=('.pane-mu .mpk>.msh.lbh.mpg{grid-column:1/-1;margin:18px 0 4.5px}.pane-mu .mpk>.msh.lbh.mpg:first-child{margin-top:0}'
           '.pane-mu .mpk>.msh.lbh.mpg small.mpb{white-space:nowrap}')
def card(a,b,w=None,rn=None):
    """w: a future week (2026-11-13): that week's byes, the season sim's game and the set lineup's home / road count.
    rn (MU-15): the playoff round of the live week PW's game ("Week 16 · Semi Final" in the header); the pre-game rows are the
    bracket card's (Best lineup / Win chance, _pwin), dropped once either team has started (OC-1 / PD-4b-b)"""
    wk=w or W
    def side(x,cl):
        bl=byes(x,wk)
        lst=''.join(f'<div class="mbr"><i class="pp sm p-{p[2].lower()}"><span class="ct">{p[2]}</span></i><span>{e(p[1])}</span></div>' for p in bl) or '<div class="mbr none">None</div>'
        return (f'<div class="mus {cl}">{chip(seed(x))}<b{_fab(x)}>{e(x)}</b><span class="mrec">{rec(x)}</span><span class="mform">{form(x)}</span></div>',
                f'<div class="mbl {cl}">{lst}</div>')
    sa,ba=side(a,'msl');sb,bb=side(b,'msr')
    on=w is None and _gst(a,b)   # WP-3: the live week's game has started (_gst, live.js's rule)
    if rn is None and not on:ma,mb,pw=_pre(a,b) if w is None else _fsim(a,b,w);pa=round(pw*100);pb=100-pa
    rows=(([] if on else [('Sim pts',f'{ma:.1f}',f'{mb:.1f}',ma,mb),('Sim win',f'{pa}%',f'{pb}%',pa,pb)]) if rn is None else
          [] if _gst(a,b) else [('Best lineup',f'{_bpt(a):.1f}',f'{_bpt(b):.1f}',_bpt(a),_bpt(b)),('Win chance',f'{_pwin(a,b)}%',f'{100-_pwin(a,b)}%',_pwin(a,b),100-_pwin(a,b))])+[
          ('PF / wk',f'{T[a][5]:.1f}',f'{T[b][5]:.1f}',T[a][5],T[b][5]),
          ('PF rank',f'#{T[a][4]}',f'#{T[b][4]}',-T[a][4],-T[b][4]),
          ('All-play',f'{T[a][10]}-{T[a][11]}',f'{T[b][10]}-{T[b][11]}',T[a][10],T[b][10]),
          ('Every-week H2H',*(lambda w,l:(f'{w}-{l}',f'{l}-{w}',w,l))(sum(p[2]>q[2] for p,q in zip(WK[a],WK[b])),sum(p[2]<q[2] for p,q in zip(WK[a],WK[b])))),
          ('Luck',f'{T[a][12]:+.2f}',f'{T[b][12]:+.2f}',None,None),
          *([] if rn else [('On bye',str(len(byes(a,wk))),str(len(byes(b,wk))),-len(byes(a,wk)),-len(byes(b,wk)))]),   # MU-15: no NFL byes in Weeks 15-17
          (HRLAB,*[hrval(hr_count(X['st']),hr_count(optimal(_rpool(X)))) for X in (_lux(a,w),_lux(b,w))],None,None)]
    cmp=''.join(f'<div class="mcr{" msim" if w is None and l in _SIML else ""}"><span class="{"up" if va is not None and va>vb else ""}">{x}</span><em>{l}</em><span class="{"up" if va is not None and vb>va else ""}">{y}</span></div>' for l,x,y,va,vb in rows)
    if w is None and rn is None and not on:   # WP-3b: the SIM SUB row under Sim win (a starter projected 0 that the sim filled)
        sr=_ssub(a,b)
        if sr:i=cmp.index('<em>Sim win</em>');j=cmp.index('</div>',i)+6;cmp=cmp[:j]+sr+cmp[j:]
    hd=f'Week {wk}{" · "+rn if rn else ""}'
    lv=w is None   # WP-3c (Nicklaus 2026-12-11): "· Live" while started and not final (as the finished card's "· Final"); live.js keeps it
    prev=[x for x in WK[a] if FULL[x[1]]==b]
    pv=''.join(f'<div class="mprev">Week {x[0]}: <b class="{"w" if x[2]>x[3] else "l"}">{e(a) if x[2]>x[3] else e(b)}</b> won {max(x[2],x[3]):.1f}–\u2060{min(x[2],x[3]):.1f}</div>' for x in prev)
    return (f'<div class="mcard{" mstd" if on else ""}"{f' data-lv="{e(hd)}"' if lv else ""}><div class="mch"><span>{hd}{" · Live" if lv and on and not _mdone(a,b) else ""}</span></div>'
            f'<div class="mvs">{sa}<span class="mv2">vs</span>{sb}</div><div class="mcmp">{cmp}</div>{pv}{"" if rn else f'<div class="mbys">{ba}{bb}</div>'}</div>')
def sched(t):
    o=['<div class="msh"><span>Results</span></div>'];ww=wl=0
    for x in WK[t]:
        won=x[2]>x[3];ww+=won;wl+=not won;op=FULL[x[1]]
        tag='<i class="mt hi" title="Week high score">HI</i>' if x[4]==1 else '<i class="mt lo" title="Week low score">LO</i>' if x[4]==10 else ''
        o.append(f'<div class="mrow"><span class="mwk">Wk {x[0]}</span><i class="mres {"w" if won else "l"}"><span class="ct">{"W" if won else "L"}</span></i>'
                 f'<span class="mmid"><span class="mop"><span>{e(op)}</span><i class="mrc" title="Record going into Week {x[0]}">{_rw(op,x[0]-1)}</i>{tag}</span><span class="msc">{f"<b>{x[2]:.1f}</b><span>–</span>{x[3]:.1f}" if won else f"{x[2]:.1f}<span>–</span><b>{x[3]:.1f}</b>"}<i class="mdf {"w" if won else "l"}">{"+" if won else "−"}{abs(x[2]-x[3]):.1f}</i></span></span><span class="mrun">{ww}-{wl}</span></div>')
    if FUT[t]:o.append('<div class="msh"><span>Remaining</span></div>')
    for x in FUT[t]:
        op=FULL[x[1]];bl=len(byes(t,x[0]))
        bt=f'<i class="mby">{bl} on bye</i>' if bl else ''
        o.append(f'<div class="mrow fut{" now" if x[0]==W else ""}"><span class="mwk">Wk {x[0]}</span><i class="mres u"></i>'
                 f'<span class="mmid"><span class="mop">{chip(seed(op))}<span>{e(op)}</span></span><span class="mor">{rec(op)} · {T[op][5]:.1f} PF/wk</span></span>{bt}</div>')
    return ''.join(o)

# ---------- Lineups (Sleeper starters + projections, league scoring)
import sys as _s;_s.path.insert(0,P)
from nfl_colors import team_tiles, badge_c as _badge
from datetime import date as _d
_HMW=set()
def homes(X,w,mod='mu_build'):
    """HM-1b (2026-12-16): the ONE reader of a week file's home-team list (NFL teams at home in week w; vs / @ in the game
    line). X = the week file (wk<w>.json). Its 'home' when present and not empty; else po_home.json[str(w)] (po_write.py);
    else [] and one WARNING <mod> per week. Never raises. A week file with its list gives the same set as before."""
    h=X.get('home') if isinstance(X,dict) else None
    if h:return set(h)
    try:h=json.load(open(P+'po_home.json',encoding='utf-8')).get(str(w)) or []
    except Exception:h=[]
    if not h and (mod,w) not in _HMW:
        _HMW.add((mod,w));print(f'WARNING {mod}: no home-team list for week {w} (wk{w}.json, po_home.json); every game line reads @',file=_sy.stderr)
    return set(h)
LW=PLW if PLW else json.load(open(P+f'wk{W}.json'));DONEG=set(LW['done']);LIVEG=set(LW.get('live',[]));HOME=homes(LW,W)
if POM and not PLW and PWK!=DONE+1:W=0   # MU-15: no live week on the page (championship played, or wk<PW>.json unusable): a finished playoff week's rows never carry live.js hooks
_X=json.load(open(P+'cmp_extra.json',encoding='utf-8'));RID={v:int(k) for k,v in _X['rn'].items()};RN2={int(k):v for k,v in _X['rn'].items()}
_K=json.load(open(P+'ro_ranks.json'));_K.pop('_bye',None);_PG=json.load(open(P+'ro_pg.json'))
MINGP=3  # per-game ranks everywhere: 3+ games (standing rule 17, brief A6)
def _pgr(pid):
    v=_PG.get(pid);return v[0] if v and v[1]>=MINGP else None
# ---------- future weeks (2026-11-13, brief A5): the rest of the regular season, each team's lineup as set in Sleeper now,
# re-projected for that week (fut_lu.py, shared with the Playoffs builder); no results and nothing for live.js to patch
import fut_lu as _FL
FW=sorted({x[0] for t in H for x in FUT[t] if x[0]>W}) if not FIN else []
_FXC={}
def _fx(t,w):
    """team t's week-w lineup in the current week's shape: starters as set in Sleeper now ('st', slot order, None for an
    empty slot), the rest of the roster except IR / taxi on the bench ('bn'), each with week w's projection and game"""
    if (t,w) not in _FXC:
        st=[_FL.mp(q,w) for q in _FL.setlineup(t,w)];ids={p[0] for p in st if p}
        _FXC[(t,w)]={'st':st,'bn':[_FL.mp(q,w) for q in _FL.pool(t,w) if q['pid'] not in ids]}
    return _FXC[(t,w)]
def _lux(t,w=None):return LW['out'][str(RID[t])] if w is None else _fx(t,w)
# Opponent in the game line ("@ NYJ", "vs CLE"): show the team logo when pipeline/logos/{CODE}.png|svg|webp exists
# (same files rebuild.py embeds as CSS for the .nfl.tm badges); otherwise keep the plain text code.
_NICK={'ARI':'Cardinals','ATL':'Falcons','BAL':'Ravens','BUF':'Bills','CAR':'Panthers','CHI':'Bears','CIN':'Bengals','CLE':'Browns',
'DAL':'Cowboys','DEN':'Broncos','DET':'Lions','GB':'Packers','HOU':'Texans','IND':'Colts','JAX':'Jaguars','KC':'Chiefs',
'LV':'Raiders','LAC':'Chargers','LAR':'Rams','MIA':'Dolphins','MIN':'Vikings','NE':'Patriots','NO':'Saints','NYG':'Giants',
'NYJ':'Jets','PHI':'Eagles','PIT':'Steelers','SF':'49ers','SEA':'Seahawks','TB':'Buccaneers','TEN':'Titans','WAS':'Commanders'}
_LOGOS={f.rpartition('.')[0] for f in (_dt_os.listdir(P+'logos') if _dt_os.path.isdir(P+'logos') else []) if f.rpartition('.')[2].lower() in('svg','png','webp')}
HATILE=False  # (old) vertical HOME / ROAD strip beside the points; home/road is now the vs / @ tile in the game line
def _hax(p):
    """'vs' (home) / '@' (road) for a lineup entry, '' when the player has no game"""
    if not p or not p[6]:return ''
    return ((p[9] if len(p)>9 else ('vs' if p[3] in HOME else '@')) or '').strip()
HRLAB='<span class="hrt hrt-h">Home</span><i class="hrd">·</i><span class="hrt hrt-r">Road</span>'
def _hrv(c):
    h,r_=c;return f'<b class="hrn{" hi" if h>r_ else ""}">{h}</b><i class="hrd">·</i><b class="hrn{" hi" if r_>h else ""}">{r_}</b>'
def hrval(c,co=None):
    """home · road count for the actual lineup; with co, the optimal lineup's count too (shown when Optimal is picked)"""
    if co is None:return _hrv(c)
    return f'<span class="hrv-a">{_hrv(c)}</span><span class="hrv-o">{_hrv(co)}</span>'
def _rpool(X):return [p for p in X['st'] if p]+[p for p in X['bn'] if _TAG.get(p[0],'') not in('IR','TX') and (p[4]>0 or p[5]!=0)]
def hr_count(st):
    hs=[_hax(p) for p in st if p];return sum(x=='vs' for x in hs),sum(x=='@' for x in hs)
def _gline(ha,opp):
    ha=(ha or '').strip()
    if not opp:return ha
    if False and HATILE and ha in('vs','@'):
        tile=f'<span class="hat {"h" if ha=="vs" else "r"}" title="{"Home" if ha=="vs" else "Road"}">{"H" if ha=="vs" else "R"}</span>'
        if opp in _LOGOS and opp in _NICK:
            lab=('at ' if ha=='@' else 'vs ')+_NICK[opp]
            return f'{tile}<em class="nfl opp n-{opp}" role="img" aria-label="{lab}" title="{lab}"><span class="ct">{opp}</span></em>'
        return tile+opp
    # home game: green "vs" tile; road game: blue "@" tile (same colours as the HOME / ROAD tiles)
    pre=(f'<span class="gha ht {"h" if ha=="vs" else "r"}" title="{"Home" if ha=="vs" else "Road"}">{ha}</span>' if ha in('vs','@') else
         f'<span class="gha" aria-hidden="true">{ha}</span>' if ha else '')
    if opp not in _LOGOS or opp not in _NICK:return pre+opp
    lab=('at ' if ha=='@' else 'vs ' if ha else '')+_NICK[opp]
    return f'{pre}<em class="nfl opp n-{opp}" role="img" aria-label="{lab}" title="{lab}"><span class="ct">{opp}</span></em>'
_TAG={p[0]:p[7] for t in R for p in R[t]}
def _age(pid):
    b=_X['age'].get(pid)
    if not b:return None
    y,m,dd=map(int,b.split('-'));return (_d.today()-_d(y,m,dd)).days/365.25
SLOTS=[lg.SLAB.get(x,x) for x in lg.SLOTS]
# 2026-11-05: a 1px --row-divider above the first row of each new slot group (QB | RB | WR ...); none inside a group
def lgs(r,i):return r.replace('<div class="cr lu','<div class="cr lu lgs',1) if 0<i<len(SLOTS) and SLOTS[i]!=SLOTS[i-1] else r
# ---------- empty starter slot (brief ES-1, 2026-11-21): a starter slot with nobody in it. Sleeper writes the id '0' (or '') in the
# current week's wk<W>.json and in hist.json; future weeks and Playoffs lineups (fut_lu.setlineup) give None. The row's data is kept
# as it is (it counts 0 everywhere, as before); the current week and past weeks wrap it in _E to carry the slot it fills, so the
# Position view, the Slate view and the Optimal view print the same row (ecell) wherever it lands. No data-* hooks: live.js never reads it.
_SLAB={'SUPER_FLEX':'SFLX','WRRB_FLEX':'W/R','REC_FLEX':'W/T'}   # slot labels as the lineups name them (YILM's SLOTS are already mapped)
def _SL(i):return _SLAB.get(SLOTS[i],SLOTS[i]) if 0<=i<len(SLOTS) else ''
class _E(list):
    """an empty starter slot's row (same data as the file's row) plus the slot label it fills"""
    slot=''
def _emp(p):return p is not None and str(p[0]) in('0','')
def _es(L):
    """a starter list with every empty slot ('0' / '') wrapped as _E, labelled by its slot (SLOTS order); None kept as None"""
    o=[]
    for i,p in enumerate(L):
        if _emp(p):q=_E(p);q.slot=_SL(i);o.append(q)
        else:o.append(p)
    return o
def ecell(slot,side):
    """one side of an empty-slot row: the grey tile (no position class, no team class) with the slot's position and no rank line
    (.w4: a label of 4+ letters, set smaller so it clears the frame as DEF does), the name "Empty" (no visible logo, tag, age or
    chip), no game line, and the band rows' "–" on the points cell's bottom line (_pjl's dash; the big figure slot holds a
    no-break space, as a not-started cell; no delta, no up / dn / lv class, no title; same in every state). The name line and the
    game line keep a player row's boxes (a hidden team logo, a hidden "vs" tile and opponent logo), so the row is a player row's
    height whatever the other side holds. No data-* hooks. Classic CSS: readability.css "2026-11-21 EMPTY LINEUP SLOT"."""
    return (f'<span class="cn {side} emp"><i class="pq{" w4" if len(slot)>=4 else ""}"><span class="pqi"><span>{slot}</span></span></i>'
            f'<span class="cnm"><b><span title="Empty slot" aria-label="Empty slot">Empty</span><em class="nfl tm" aria-hidden="true"></em></b>'
            f'<small><span class="gp"><span class="gha ht h" aria-hidden="true">vs</span><em class="nfl opp" aria-hidden="true"></em></span></small></span></span>'
            f'<span class="cv {side} pjc emp"><span class="fs pj"><em class="fdf"></em>&nbsp;<small><b class="fpj">–</b></small></span></span>')
INJ={'Questionable':'Q','Doubtful':'D','Out':'O','IR':'IR'}
_SGO={}   # SG-1: {player id: (owner's name, fantasy team)} while the side game's lineup is built; empty otherwise
from statline import statline as _sl, fumbles as _fl, fumbles_kept as _fk, detail as _dx
def lval(p):
    done=p[8] if len(p)>8 else p[3] in DONEG
    return (p[5],True) if done else (p[4],False)
def _when(p,done):
    """second-line game status: Final, Live, or kickoff day and time (ET)"""
    if done:return 'Final'
    w=p[10] if len(p)>10 else W
    if w==W and p[3] in LIVEG:return 'Live'
    k=json.load(open(P+'kick.json')).get(str(w),{}).get(p[3]) if '_KJ' not in globals() else _KJ.get(str(w),{}).get(p[3])
    if not k:return 'TBD'
    from zoneinfo import ZoneInfo;from datetime import datetime
    d=datetime.fromisoformat(k[0]).astimezone(ZoneInfo('America/New_York'))
    t=f'{d.hour%12 or 12}'+(f':{d.minute:02d}' if d.minute else '')+(' PM' if d.hour>=12 else ' AM')
    if d.hour>=19 and d.weekday() in (0,3,6):return {0:'MNF',3:'TNF',6:'SNF'}[d.weekday()]
    return t if d.weekday()==6 else f'{d:%a} {t}'
_KJ=json.load(open(P+'kick.json'))
def _dif(a,j):
    d=round(a-j,1);return ('+' if d>=0 else '−')+f'{abs(d):.1f}'  # points vs projection, on the FINAL tile
_PS=['f']   # PS-4: the name opens the player sheet. 'f' = data-ps + role / tabindex / "Open <name>" label at build; 's' = data-ps only
            # (po_build: the Playoffs pane is the first-load pane in Weeks 15-17), psheet.js adds the rest on the page; '' = none
def lcell(p,side,es=''):
    """es: the slot label when p is an empty starter slot given as None (future weeks, Playoffs); None without it = a blank side
    (Bench / band rows with one team shorter)"""
    if p is None:return ecell(es,side) if es else f'<span class="cn {side}"></span><span class="cv {side}"></span>'
    if _emp(p):return ecell(getattr(p,'slot','') or es,side)
    pid,pos,name,tm,proj,act,opp,inj=p[:8]
    r=_K[pid][0] if _K.get(pid) and _K[pid][2]>0 else None
    big=r and (r>=100 or (pos=='DEF' and r>=10))
    g=_pgr(pid)  # points-per-game rank (3+ games); no figure = '–' in both states (2026-11-17: was blank when the season rank was blank too)
    big3=lambda x:x and (x>=100 or (pos=='DEF' and x>=10))
    rk=(f'<b class="rkt{" b3" if big3(r) else ""}">{r}</b>' if r else '<b class="rkt">–</b>')+(f'<b class="rkg{" b3" if big3(g) else ""}">{g}</b>' if g else '<b class="rkg">–</b>')
    sq=f'<i class="pq p-{pos.lower()} t-{tm or "FA"}"><span class="pqi"><span>{pos}</span>{rk}</span></i>'
    a=_age(pid);acl='ay' if a and a<27 else 'ap' if a and a<31 else 'ao'
    ag=f'<em class="pag {acl}">{a:.1f}</em>' if a else ''
    nm=name.split(' ')[-1] if pos!='DEF' else name.split(' ')[-1]
    if nm in('Jr.','Sr.','II','III','IV'):nm=name.split(' ')[-2]
    if pos!='DEF' and len(name.split(' '))>2 and name.split(' ')[-2]=='St.':nm='St. '+nm
    ij=f'<i class="inj i-{INJ[inj]}">{INJ[inj]}</i>' if inj in INJ else ''
    _f=_fl(p[10] if len(p)>10 else W,pid,pos) if lval(p)[1] else 0
    _k=_fk(p[10] if len(p)>10 else W,pid) if lval(p)[1] and pos not in('K','DEF') else 0
    _fl_=f'<i class="flg">{_f if _f>1 else ""}FL</i>' if _f else ''  # lost fumble (red)
    _fk_=f'<i class="flg fk">{_k if _k>1 else ""}FK</i>' if _k else ''  # fumble kept by the offense (grey, no points lost)
    flg=(f'<span class="flgs">{_fl_}{_fk_}</span>' if _f and _k else _fl_ or _fk_)
    v,done=lval(p)
    ha=_gline((p[9] if len(p)>9 else ('vs' if tm in HOME else '@')),opp)
    # finished games: the points tile already says FINAL, so the game line is just home/away + opponent
    wn=_when(p,done)
    st='BYE' if not opp else ha if done or (opp=='TBD' and wn=='TBD') else f'{ha}<i class="gsep">·</i><span class="gwhen">{wn}</span>'   # a week whose games are not known yet: "TBD" once (2026-11-13)
    mk=_badge(tm).replace('<em class="nfl','<em class="nfl tm',1) if tm else ''
    cur=(p[10] if len(p)>10 else W)==W and tm and opp and not _NH[0]  # current week, has a game: the page's live updater may patch it (never in a Playoffs panel, PD-4b)
    dp=f' data-p="{pid}" data-j="{proj:.2f}"' if cur else ''
    if (p[10] if len(p)>10 else W)==W and not _NH[0]:dp+=f' data-x="{_lx(p)[0]:.3f}"'   # build's live projection for this row (live.js falls back to it)
    dt=f' data-t="{tm}"' if cur else ''
    hb=''
    if HATILE and opp and _hax(p) in('vs','@'):  # playoffs: vertical HOME / ROAD strip on the inner edge, next to the points
        wd="HOME" if _hax(p)=="vs" else "ROAD"
        hb=f'<i class="hab {"hab-h" if _hax(p)=="vs" else "hab-r"}" aria-label="{wd.title()}">'+''.join(f'<span>{c}</span>' for c in wd)+'</i>'
    _psl,_psa=('Open ',f' data-ps="{e(pid)}" role="button" tabindex="0"') if _PS[0]=='f' and pid else ('',f' data-ps={e(pid)}') if _PS[0]=='s' and pid else ('','')
    og=_SGO.get(pid)   # SG-1: a side-game row names the roster the player comes from (its owner's name), quiet, a third line under the game line
    if og:   # SG-1c: the owner line is built as a second game line (hidden home tile and logo set its box, the name sits where the kickoff time
             # does), so the bottom-aligned points figure keeps the real rows' offset from the row's last line with no script
        hid='<span class="gha ht h xgh" aria-hidden="true">vs</span><em class="nfl opp xgh" aria-hidden="true"></em>';nmo=f'<span class="gwhen">{e(og[0])}</span>'
        og=f'<small class="xgo" title="{e(og[1])}" aria-label="from {e(og[1])}"><span class="gp">{nmo+hid if side=="a" else hid+nmo}</span></small>'
    else:og=''
    return (f'<span class="cn {side}{" hbx" if hb else ""}">{sq}{flg}<span class="cnm"><b><span title="{e(name)}" aria-label="{_psl}{e(name)}"{_psa}>{e(nm)}</span>{mk}{ij}</b>'
            f'<small><span class="gp{" fin" if done else ""}"{dt}>{st}</span></small>{og}</span>{hb}</span>'+
            (f'<span class="cv {side} act"{dp}><span class="fs {"up" if act>=proj else "dn"}" title="Projected {_pjf(proj)}"><em class="fdf">{_dif(act,proj)}</em>{v:.1f}{_pjl(proj)}</span></span>' if done and not _nbx(proj,act) and not _nog(p,proj,act) else
             f'<span class="cv {side} act"><span class="fs lv" title="Projected {_pjf(proj)}"><em class="fdf"></em>{_r1(act):.1f}{_pjl(proj)}</span></span>' if _lvr(p) else   # PD-4b: a rebuild-only panel prints the in-progress cell live.js writes in Matchups (class act, f1 = _r1)
             f'<span class="cv {side} pjc"{dp}><span class="fs pj"><em class="fdf"></em>&nbsp;{_pjl(proj,_nog(p,proj,act))}</span></span>'))
def _stc(lab,st,na,nb):
    """A slate strip chip. FL-1b: a time with a short form ("8:20 PM" -> "8:20p", the lineup game line's luShort string) carries
    both (data-f / data-s) and the chip's title keeps the full label; stFit (new_tail.js) picks one form per lineup at run time."""
    d,t=lab.split(' ',1) if ' ' in lab else (lab,'')
    s=re.sub(r'(\d)(?::(\d\d))?\s?([AP])M',lambda m:m[1]+(':'+m[2] if m[2] else '')+m[3].lower(),t)
    ti=f'<i data-f="{e(t)}" data-s="{e(s)}">{e(t)}</i>' if s!=t else f'<i>{t}</i>'
    tt=' title="'+e(lab)+'"' if s!=t else ''
    return f'<span class="stc {st.lower()}"{tt}><b>{d}</b>{ti}<em>{na}<u>·</u>{nb}</em></span>'
def _nbx(proj,act):
    """FL-1: a finished band row (IR / Taxi) with no projection ("–") and 0 points prints the not-started cell (no box, no
    colour), not "+0.0" in the green box; with points it keeps the final box. live.js apply() writes the same."""
    return _XB[0] and not proj and not act
def _lvr(p):
    """PD-4b: a row of a rebuild-only Playoffs panel (_NH) whose game is in progress now (the week file's live list): shown with
    its points so far, as live.js shows it in Matchups (in Matchups the build prints the not-started cell and live.js patches it)"""
    return _NH[0] and bool(p[6]) and not lval(p)[1] and p[3] in LIVEG and _pw(p)==W
def _nog(p,proj,act):
    """MU-15c (approved 2026-12-09): a row with no game this week (no opponent), no projection and 0 points = the not-started cell with "–" (FL-1's
    _nbx rule for band rows, extended to starters). live.js never sees it: the cell carries no data-p (no game), so apply() skips it"""
    return not p[6] and not proj and not act
def _pjl(proj,ng=False):
    """LV-1 / LV-2 (2026-11-20): the points cell's bottom line = the pre-game projection (the figure live.js reads as data-j), small,
    in every state; no PROJ / LIVE / FINAL word. The big figure slot shows real points only (not started: a no-break space keeps
    its line). A band row (IR / Taxi) without a projection: "–". One decimal by _r1 on the data-j value (= live.js f1(data-j))."""
    t='–' if (_XB[0] or ng) and not proj else _pjf(proj)
    return f'<small><b class="fpj">{t}</b></small>'
def _pjf(proj):
    """The pre-game projection to one decimal as live.js prints data-j (f1): _r1 of the 2-decimal data-j value. Used by the bottom
    line and the final cell's title, so the two never differ (they did by 0.1 on exact .x5 ties: '.1f' vs ties to even)."""
    return f'{_r1(float(f"{proj:.2f}")):.1f}'
def _swp(r,side):
    """Optimal lineup: a bench player moved in. Marks the cell (.swp) and adds BN as the third line of its position tile (2026-11-06)."""
    i=r.index(f'<span class="cn {side}">');r=r[:i]+f'<span class="cn {side} swp">'+r[i+len(f'<span class="cn {side}">'):]
    j=r.index('</span></i>',i);return r[:j]+'<b class="pbn">BN</b>'+r[j:]
def lrow(pa,pb,slot,es=('','')):
    w=''
    if pa and pb:
        va,vb=lval(pa)[0],lval(pb)[0];w=' wa' if va>vb+1e-9 else ' wb' if vb>va+1e-9 else ''
    def sl(p,side):
        if _emp(p):return ''
        if p and not lval(p)[1] and (p[10] if len(p)>10 else W)==W and p[6] and not _NH[0]:return f'<span class="slz sl{side}" data-sp="{p[0]}" data-pos="{p[1]}"></span>'
        if not p or not (lval(p)[1] or _lvr(p)):return ''   # PD-4b: an in-progress row of a rebuild-only panel takes its stat line so far (live.js fills Matchups')
        t=_sl(p[10] if len(p)>10 else W,p[0],p[1])
        return f'<span class="sln sl{side}">{t}</span>' if t else ''
    def dx(p,side):
        if not p or _emp(p) or not lval(p)[1]:return ''
        t=_dx(p[10] if len(p)>10 else W,p[0],p[1])
        return f'<span class="sdx sdx{side}">{t}</span>' if t else ''
    return f'<div class="cr lu{w}">{lcell(pa,"a",es[0])}{lcell(pb,"b",es[1])}{sl(pa,"a")}{sl(pb,"b")}{dx(pa,"a")}{dx(pb,"b")}</div>'

def optimal(pool):return lg.optimal(pool,pos=lambda p:p[1],pts=lambda p:lval(p)[0])

# ---------- slate view: group starters by kickoff window (ET)
from zoneinfo import ZoneInfo as _Z
from datetime import datetime as _dt
KICK=json.load(open(P+'kick.json'))
_PO={'QB':0,'RB':1,'WR':2,'TE':3,'K':4,'DEF':5}
def _slate(w,tm):
    if str(w) not in KICK:return ('8','TBD'),'Kickoff TBD'
    k=KICK.get(str(w),{}).get(tm)
    if not k:return None
    d=_dt.fromisoformat(k[0]).astimezone(_Z('America/New_York'))
    late=d.weekday()==6 and 15<=d.hour<17
    key=(d.date().isoformat(),'16:00' if late else f'{d.hour:02d}:{d.minute:02d}')
    t='4 PM' if late else (d.strftime('%-I:%M %p').replace(':00 ',' '))
    return key,f'{d:%a} {t}'
def _pw(p):return p[10] if len(p)>10 else W
# Slate figures (2026-12-04, SO-1; DESIGN.md §6 "Slate view figures"): in the SLATE and RUNNING TOTAL rows the three figures run, outer
# to inner, change, projection, points (points at the centre label, both teams read in one glance; mirrored on the right). Each figure is
# a slot (.sq, inline-block) as wide as the card's widest string of its kind: hidden zero-height copies in ::before (data-w, every distinct
# string of the card, digits as 0: tabular figures), so both rows and both sides share one x per figure kind. The points slot also holds
# the other row's strings in that row's font (.sqo). A row with no change keeps the empty change slot. data-l / data-r = the figure's
# first / last character, for the ink offsets by side bearing (CSS --bl / --br tables). The Needs over proj row carries two hidden copies
# of the card's groups (b.slw) so its grid matches the other two rows'.
_DLR=re.compile(r'<i class="dlt (\w+)">([^<]*)</i>')
def _nz(t):return re.sub(r'\d','0',t)
def _slcard(S,R):
    """S, R = [(points, projection, change html)] for sides a, b of a card's Slate and Running total rows ->
    ([[slate a, slate b], [total a, total b]] span contents, the Needs row's two hidden group copies)"""
    P={0:set(),1:set()};J=set();C=set()
    for ri,Z in enumerate((S,R)):
        for pts,pj,d in Z:
            P[ri].add(_nz(pts));J.add(_nz(f'({pj})'))
            for m in _DLR.finditer(d):C.add(_nz(m.group(2)))
    wa=lambda st:'&#10;'.join(sorted(st))
    lr=lambda t:f'data-l="{t[0]}" data-r="{t[-1]}"'
    def grp(sd,pts,pj,d,ri):
        m=_DLR.search(d)
        c=(f'<i class="dlt {m.group(1)} sq" data-w="{wa(C)}" {lr(m.group(2))}>{m.group(2)}</i>' if m else f'<i class="dlt sq" data-w="{wa(C)}"></i>') if C else ''
        sm=f'<small class="sq" data-w="{wa(J)}">{pj and f"({pj})"}</small>'
        pv=f'<i class="sq sqo" data-w="{wa(P[1-ri])}"><i class="sq slv" data-w="{wa(P[ri])}"{" "+lr(pts) if pts else ""}>{pts}</i></i>'
        return f'{c}{sm}{pv}' if sd=='a' else f'{pv}{sm}{c}'
    out=[[grp(sd,*x,ri) for sd,x in zip('ab',Z)] for ri,Z in enumerate((S,R))]
    sw=max(map(len,P[0]|P[1]))>=5 and max(map(len,J))>=7 and C and max(map(len,C))>=5   # widest figures (e.g. 171.2 / (118.2) / +52.9): narrow-screen fallback b
    gh=grp('a','','','',1)   # the Running total group's slots, empty: the Needs row's grid copy
    return out,f'<b class="slw" aria-hidden="true">{gh}</b>'*2,(' data-sw' if sw else '')
def sview(sa,sb,sid_a=None,sid_b=None,fut=False):
    """Starters grouped by slate. sa/sb: player lists (None allowed). Shows per-slate actual (projected) and running totals."""
    groups={}
    for side,L in (('a',sa),('b',sb)):
        for p in L:
            if not p:continue
            s=_slate(_pw(p),p[3]);k=s[0] if s else ('9','~');lab=s[1] if s else 'No game'
            g=groups.setdefault(k,{'lab':lab,'a':[],'b':[]});g[side].append(p)
    o=[];ca=cb=pa=pb=0.0;strip=[];rda=[0.0,False];rdb=[0.0,False]
    # Needs over proj, slate by slate (2026-11-13, Nicklaus; replaces the same-figure-on-every-unfinished-slate rule).
    # Slates in kickoff order; Final = every game in it finished. Current slate = the first slate not Final (live, or the
    # next to start). Finished slate S: the gap between G_A(S) and G_B(S), G_X(S) = actual points of X's starters in slates
    # <= S + pre-game projection of X's starters after S (No game group included at its projection, as .llv does), each
    # side to 0.1 as shown, on the side trailing at that point; trailing side with no starter in a slate after S: '–'.
    # Current slate: the live gap |llv A - llv B| as shown (_llr), as the Points band. Later slates and No game: empty
    # line. Level (under 0.05): empty. live.js applies the same rule on every poll.
    KS=sorted(groups);LA,LB=_llr(sa),_llr(sb);LD=_r1(LA-LB) if LA>=LB else -_r1(LB-LA)
    def _st(k):
        g=groups[k]
        if g['lab']=='No game':return 'Bye'
        dn=[lval(p)[1] for p in g['a']+g['b']]
        return 'Final' if all(dn) else ('Live' if any(dn) or any(_lvr(p) for p in g['a']+g['b']) else 'Upcoming')   # _lvr: PD-4b panels only
    STS={k:_st(k) for k in KS}
    CUR=next((k for k in KS if STS[k] not in('Final','Bye')),None)   # None: every slate finished
    if fut:CUR=()   # a projected week (Matchups future weeks 2026-11-13, Playoffs 2026-11-14): no current slate, every slate is later (no need line, running total "– (proj)")
    def _G(L,k):   # G_X(S) for the finished slate k, to 0.1 as shown
        return _r1(sum((p[5] if (_slk(p)<=k and STS[_slk(p)]!='Bye') else p[4]) for p in L if p))
    def _slk(p):
        s=_slate(_pw(p),p[3]);return s[0] if s else ('9','~')
    def _after(L,k):   # a starter with a game in a slate after k (as things stood when k ended: fixed once k is finished)
        return any(p and p[6] and _slk(p)>k and STS[_slk(p)]!='Bye' for p in L)
    def need_row(k,gh=''):
        cell=['','']
        st=STS[k]
        if st=='Bye' or (CUR is not None and k>CUR):d=None              # later slates and No game: empty line
        elif k==CUR:d=LD;lf=lambda t:_left((sa,sb)[t])                   # current slate: the live gap
        else:ga,gb=_G(sa,k),_G(sb,k);d=_r1(ga-gb) if ga>=gb else -_r1(gb-ga);lf=lambda t:_after((sa,sb)[t],k)  # finished slate: frozen at its end
        if d is not None:
            tr=0 if d<=-0.05 else 1 if d>=0.05 else None
            if tr is not None:
                v=f'+{abs(d):.1f}';cell[tr]=f'<i class="dlt dn" data-l="+" data-r="{v[-1]}">{v}</i>' if lf(tr) else '–'   # live.js writes the same string
        return f'<div class="mcr slc sltw">{gh}<span>{cell[0]}</span><em>Needs over proj</em><span>{cell[1]}</span></div>'
    for ki,k in enumerate(KS):
        g=groups[k]
        for sd in 'ab':g[sd].sort(key=lambda p:(_PO.get(p[1],9),-p[4]))
        st=STS[k]
        xa=sum(p[5] for p in g['a'] if lval(p)[1] or _lvr(p));xb=sum(p[5] for p in g['b'] if lval(p)[1] or _lvr(p))   # _lvr: points so far, PD-4b panels only
        ja=sum(p[4] for p in g['a']);jb=sum(p[4] for p in g['b'])
        ca+=xa;cb+=xb;pa+=ja;pb+=jb
        da=[p for p in g['a'] if lval(p)[1]];db=[p for p in g['b'] if lval(p)[1]]
        sda=sum(p[5]-p[4] for p in da) if da else None;sdb=sum(p[5]-p[4] for p in db) if db else None
        if sda is not None:rda[0]+=sda;rda[1]=True
        if sdb is not None:rdb[0]+=sdb;rdb[1]=True
        started=st in('Final','Live')
        def dl(v):
            if v is None:return ''
            c='up' if v>=0.05 else 'dn' if v<=-0.05 else 'ev'
            return f'<i class="dlt {c}">{"+" if v>=0.05 else "−" if v<=-0.05 else "±"}{abs(v):.1f}</i>'
        fa=lambda x,j:(f'{x:.1f}' if started else '–')+f' <small>({j:.1f})</small>'
        _lt=CUR is not None and (st=='Bye' or k>CUR)   # later slate, and No game until every slate is Final: no actual, no margin (as the SLATE row of an upcoming slate)
        ((h1a,h1b),(h2a,h2b)),gh,sw=_slcard([(f"{xa:.1f}" if started else "–",f"{ja:.1f}",dl(sda)),(f"{xb:.1f}" if started else "–",f"{jb:.1f}",dl(sdb))],
            [("–",f"{pa:.1f}",""),("–",f"{pb:.1f}","")] if _lt else [(f"{ca:.1f}",f"{pa:.1f}",dl(rda[0] if rda[1] else None)),(f"{cb:.1f}",f"{pb:.1f}",dl(rdb[0] if rdb[1] else None))])
        o.append(f'<div class="slx sx-{st.lower()}"{sw}><div class="slg"><b>{g["lab"]}</b><em>{len(g["a"])}<u>·</u>{len(g["b"])} starters</em><i class="ss {st.lower()}">{st}</i></div><div class="mcr slh"><span class="{"up" if started and xa>xb else ""}">{h1a}</span><em>Slate</em><span class="{"up" if started and xb>xa else ""}">{h1b}</span></div>'
                 +f'<div class="mcr slc"><span>{h2a}</span><em>Running total</em><span>{h2b}</span></div>'+need_row(k,gh))
        for i in range(max(len(g['a']),len(g['b']))):
            x=g['a'][i] if i<len(g['a']) else None;y=g['b'][i] if i<len(g['b']) else None;r=lrow(x,y,'')
            if sid_a is not None and x and x[0] not in sid_a:r=_swp(r,'a')
            if sid_b is not None and y and y[0] not in sid_b:r=_swp(r,'b')
            o.append(r)
        o.append('</div>')
        strip.append(_stc(g['lab'],st,len(g['a']),len(g['b'])))
    return '<div class="lsv"><div class="stl">'+''.join(strip)+'</div>'+''.join(o)+'</div>'
VSW='<div class="lvw pseg" role="group" aria-label="Lineup order"><label for="lv-p">Position</label><label for="lv-s">Slate</label></div>'
LSW='<div class="lsw pseg" role="group" aria-label="Lineup"><label for="lo-a">Actual</label><label for="lo-o">Optimal</label></div>'
LDW='<div class="ldw pseg" role="group" aria-label="Stats"><label for="ld-l">Lean</label><label for="ld-d">Detailed</label></div>'
RKW='<div class="lrw pseg" role="group" aria-label="Position rank by"><label for="rk-t">Pts</label><label for="rk-g">/ Gm</label></div>'
LCW='<div class="lcw pseg" role="group" aria-label="Tile colors"><label for="lc-p">Position</label><label for="lc-t">Team</label></div>'
def CTL(rows):
    """lineup switches in one grid: switch | its title | title | switch per row, titles meeting in the middle"""
    return '<div class="lctl lgrid">'+''.join(f'{a}<i class="lt">{ta}</i><i class="lt ltr">{tb}</i>{b}' for a,ta,tb,b in rows)+'</div>'
def ptsrow(sa,sb,big=True,ra=None,rb=None):
    """Points (projected): tally of players whose game has started, '–' if none; original projection in brackets."""
    sa=[p for p in sa if p];sb=[p for p in sb if p]
    pl=lambda X:any(lval(p)[1] or (p[3] in LIVEG and (len(p)<11 or p[10]==W)) or p[5]!=0 for p in X)
    va,vb=sum(p[5] for p in sa),sum(p[5] for p in sb);a_,b_=pl(sa),pl(sb)
    pa,pb=sum(p[4] for p in sa),sum(p[4] for p in sb)
    fa=f'{va:.1f}' if a_ else '–';fb=f'{vb:.1f}' if b_ else '–'
    ua=big and (a_ or b_) and va>vb;ub=big and (a_ or b_) and vb>va
    da=f' data-r="{ra}"' if ra else '';db=f' data-r="{rb}"' if rb else ''
    if big:  # scoreboard band: live points large, the pre-game projection under each
        la,lb=_llv(sa),_llv(sb)   # live projection: points so far plus what is left to play
        fin=lambda X:bool(X) and all(lval(p)[1] for p in X if not _emp(p))   # every starter on that side has finished (an empty slot never holds it open: live.js skips it too, brief ES-1b)
        lva=('<small class="llv fz">Final</small>' if fin(sa) else f'<small class="llv" title="Live projection">{_r1(la):.1f}</small>')
        lvb=('<small class="llv fz">Final</small>' if fin(sb) else f'<small class="llv" title="Live projection">{_r1(lb):.1f}</small>')
        return (f'<div class="mcr ltot lsb"><span class="{"up" if ua else ""}"{da}><span class="ltr"><small class="lpg" title="Pre-game projection">({_r1(pa):.1f})</small><b class="lt-v">{fa}</b></span>{lva}</span>'
                f'<em>Points</em><span class="{"up" if ub else ""}"{db}><span class="ltr"><b class="lt-v">{fb}</b><small class="lpg" title="Pre-game projection">({_r1(pb):.1f})</small></span>{lvb}</span></div>')
    return (f'<div class="mcr {"ltot" if big else "ltot2"}"><span class="{"up" if ua else ""}"{da}><b class="lt-v">{fa}</b> <small>({pa:.1f})</small></span>'
            f'<em>Points <i class=pj>(projected)</i></em><span class="{"up" if ub else ""}"{db}><small>({pb:.1f})</small> <b class="lt-v">{fb}</b></span></div>')
BH_CUR='<div class="msh lbh"><b>Bench</b><i></i><small>active players with a game</small></div>'
BH_HIST='<div class="msh lbh"><b>Bench</b><i></i><small>points left on the bench</small></div>'
# IR / Taxi bands under Bench (brief Q2, 2026-11-14 mock): the Bench band component and lineup rows, one band per slot type
# the league has, only when either team has a player in it. Never in Bench, the Optimal pool, a total, .llv or Needs over proj
# (they sit outside .lpv / .lsv, so live.js proj() never reads them; apply() may still patch their score cell).
XSL={'IR':int(lg.L.get('reserve_slots') or 0),'TX':int(lg.L.get('taxi_slots') or 0)}   # Sleeper league settings, via league.json
XB=(('IR','Injured reserve','not eligible to start'),('TX','Taxi squad','not eligible to start'))
try:_SCH={(x[0],t):(o,h) for x in json.load(open(P+'pull8.json'))['S8'] for t,o,h in ((x[1],x[2],'@'),(x[2],x[1],'vs'))}
except Exception:_SCH={}
def _xg(p):
    """band row with no Sleeper projection (most IR players): the projection carries the opponent, so the row read BYE / TBD
    while his team plays; take the game from the NFL schedule (pull8.json S8, weeks it covers)"""
    if (p[6] and p[6]!='TBD') or (_pw(p),p[3]) not in _SCH:return p
    o,h=_SCH[(_pw(p),p[3])];p=list(p);p[6]=o
    if len(p)>9:p[9]=h
    return p
def _xr(r):  # a band row: data-xb marks it for luFit's own band group (starters and Bench keep their sizes)
    i=r.index('">');return r[:i]+'" data-xb>'+r[i+2:]
_XB=[False]   # True while xbands() writes band rows: a band row without a projection shows "–" over PROJ (2026-11-17), not 0.0
def xbands(rows):
    """rows(tag) -> (team a's rows, team b's rows) in the lineup row format; '' when the league has neither slot type or
    nobody in it. Order as Bench (points / projection, highest first), then position, then name."""
    o=''
    for tag,lab,note in XB:
        if not XSL.get(tag):continue
        ra,rb=(sorted(map(_xg,L),key=lambda p:(-lval(p)[0],_PO.get(p[1],9),p[2])) for L in rows(tag))
        if not(ra or rb):continue
        _XB[0]=True
        try:o+=f'<div class="msh lbh"><b>{lab}</b><i></i><small>{note}</small></div>'+''.join(_xr(lrow(ra[k] if k<len(ra) else None,rb[k] if k<len(rb) else None,'')) for k in range(max(len(ra),len(rb))))
        finally:_XB[0]=False
    return o
def optblock(sa,sb,pool_a,pool_b,ta,tb,proj=False,bhead='',bkeep=lambda p:True,bsl='',fut=False,xb=''):
    oa,ob=optimal(pool_a),optimal(pool_b)
    sid_a={p[0] for p in sa};sid_b={p[0] for p in sb}
    va=sum(lval(p)[0] for p in oa if p);vb=sum(lval(p)[0] for p in ob if p)
    lab='Optimal'
    flip=(va>vb)!=(ta>tb)
    sg=lambda d:('+' if d>=0 else '−')+f'{abs(d):.1f}'
    res=f'<div class="mcr ltot2"><span>{sg(va-ta)}</span><em>Points gained</em><span>{sg(vb-tb)}</span></div>'
    o=[f'<div class="mcr ltot"><span class="{"up" if va>vb else ""}">{va:.1f}</span><em>{lab}</em><span class="{"up" if vb>va else ""}">{vb:.1f}</span></div>',
       ptsrow(sa,sb,False),res]
    o.append('<div class="lpv">')
    for i,(x,y) in enumerate(zip(oa,ob)):
        r=lgs(lrow(x,y,'',(_SL(i),)*2),i)   # a slot the pool cannot fill: the empty-slot row (brief ES-1)
        if x and x[0] not in sid_a:r=_swp(r,'a')
        if y and y[0] not in sid_b:r=_swp(r,'b')
        o.append(r)
    sv=sview([x for x in oa if x],[y for y in ob if y],sid_a,sid_b,fut)
    o.append('</div>'+sv)
    oid_a={p[0] for p in oa if p};oid_b={p[0] for p in ob if p}
    ba=sorted([p for p in pool_a if p[0] not in oid_a and (bkeep(p) or p[0] in sid_a)],key=lambda p:-lval(p)[0])
    bb=sorted([p for p in pool_b if p[0] not in oid_b and (bkeep(p) or p[0] in sid_b)],key=lambda p:-lval(p)[0])
    if ba or bb:
        o.append(bhead)
        o+=[lrow(ba[k] if k<len(ba) else None,bb[k] if k<len(bb) else None,bsl) for k in range(max(len(ba),len(bb)))]
    o.append(xb)
    return '<div class="lus-o">'+''.join(o)+'</div>'
# PD-4b (2026-12-05): True while lineups() builds a Playoffs game panel of the bracket's live week (ctl given): the current-week
# component without live.js hooks (no data-r on the Points band, no data-p / data-j / data-x / data-t on the rows, no empty
# stat-line slot data-sp), so the panel is rebuild-only and live.js never patches it
_NH=[False]
def lineups(a,b,w=None,ctl=None):
    """w: a future week (2026-11-13): the set lineup re-projected for week w (_fx), the Playoffs builder's note line, no
    data-r / data-p hooks (live.js never touches it), every slate a later slate.
    ctl (PD-4b): the Playoffs control rows; the current week's lineups (W, LW) built for the opened bracket game panel, no hooks"""
    if ctl is None:return _lineups(a,b,w)
    _NH[0]=True
    try:return _lineups(a,b,w,ctl)
    finally:_NH[0]=False
def _lineups(a,b,w=None,ctl=None):
    A,B=_lux(a,w),_lux(b,w)
    A,B=dict(A,st=_es(A['st'])),dict(B,st=_es(B['st']))   # empty slots carry their slot label (brief ES-1); data unchanged
    nn=lambda L:[p for p in L if p]
    tot=lambda X:sum(lval(p)[0] for p in nn(X['st']))
    ta,tb=tot(A),tot(B)
    note='boxed = final · grey = projected' if w is None else f'set lineup = starters as set in Sleeper now · {_FL.src(w)}'
    hdr=f'<div class="msh lsh">Lineups</div>{CTL([(VSW,'Order','Lineup',LSW),(LDW,'Stats','Rank',RKW),(LCW,'Colors','','')] if ctl is None else ctl)}<div class="lnote">{note}</div>'
    o=[ptsrow(nn(A['st']),nn(B['st']),True,*((RID[a],RID[b]) if w is None and ctl is None else (None,None)))]
    o+=['<div class="lpv">']+[lgs(lrow(pa,pb,sl if sl!='FLEX' else 'FLX',(_SL(i),)*2),i) for i,(pa,pb,sl) in enumerate(zip(A['st'],B['st'],SLOTS))]+['</div>',sview(nn(A['st']),nn(B['st']),fut=w is not None)]
    keep=lambda p:_TAG.get(p[0],'')=='' and (p[4]>0 or (p[3] in DONEG and p[5]>0))   # IR / taxi never on Bench (brief Q2; a finished IR / taxi player with points used to be)
    bn=lambda X:sorted([p for p in X['bn'] if keep(p)],key=lambda p:-lval(p)[0])
    ba,bb=bn(A),bn(B)
    if ba or bb:
        o.append(BH_CUR)
        for k in range(max(len(ba),len(bb))):
            o.append(lrow(ba[k] if k<len(ba) else None,bb[k] if k<len(bb) else None,'BN'))
    xb=xbands((lambda tag:tuple([p for p in X['bn'] if _TAG.get(p[0],'')==tag] for X in (A,B))) if w is None else
              (lambda tag:tuple([_FL.mp(q,w) for q in _FL.held(t,w,tag)] for t in (a,b))))
    o.append(xb)
    pool=lambda X:[p for p in nn(X['st']) if not _emp(p)]+[p for p in X['bn'] if _TAG.get(p[0],'') not in('IR','TX') and (p[4]>0 or p[5]!=0)]
    return ('<div class="lus">' if w is None else f'<div class="lus" data-fw="{w}">')+hdr+'<div class="lus-a">'+''.join(o)+'</div>'+optblock(nn(A['st']),nn(B['st']),pool(A),pool(B),ta,tb,True,BH_CUR,keep,'BN',w is not None,xb)+'</div>'
def panel(i,a,b,w=None,rn=None):
    m,k=(f'mup-{i}',f'mt{i}') if w is None else (f'fwp{w}-{i}',f'mt{w}-{i}')
    return (f'<div class="mup {m}">{lineups(a,b,w)}{card(a,b,w,rn)}'
            f'<input type="radio" name="{k}" id="{k}a" class="lr msa" checked><input type="radio" name="{k}" id="{k}b" class="lr msb">'
            f'<div class="msw"><label for="{k}a">{e(a)}</label><label for="{k}b">{e(b)}</label></div>'
            f'<div class="msch msch-a">{sched(a)}</div><div class="msch msch-b">{sched(b)}</div></div>')
def _ppair(w,mids):
    """MU-16 (2026-12-15): the live playoff week's pairs, as {roster id: game id} for _pgames. Sleeper's matchup ids for a playoff
    week can be placeholders (2026 Week 15: seed 1 v seed 4, ...), so (1) the winners bracket's games are the Playoffs tab's
    (finals.bracket: Week 15 seeds 3 v 6 and 4 v 5, seeds 1-2 on a bye; Weeks 16-17 the advancing teams from the played weeks in
    po_actual.json, po_build.win's rule for a played game) plus the bracket's placement games of that round (Sleeper's winners
    bracket 'p' 3 / 5 entries with both teams set); (2) consolation = Sleeper's losers bracket games of that round
    (finals.brackets: po_actual.json, pull_po.json, else YILM's capture); MU-16b: with no losers bracket, no consolation game is
    listed. When Sleeper's ids agree with every bracket game, Sleeper has set the week: its pairs are used as they are (the output
    before MU-16, consolation included). A game that agrees with Sleeper keeps Sleeper's id. Each Sleeper pair not used that
    touches a bracket game or a bye (or, with a losers bracket, any pair not used) = one WARNING mu_build line (the Sleeper pair,
    the pairs used); never fatal."""
    import finals as _FN
    sm={}
    for rid,m in mids.items():
        if m not in (None,0,'0',''):sm.setdefault(m,[]).append(RN2[int(rid)])
    sp={frozenset(v):m for m,v in sm.items() if len(v)==2}
    def _won(a,b,x):   # a played game's winner (po_build.win for a played game: the higher score, a tie = the first team)
        X=POW.get(x) or {};pa,pb=X.get(str(RID[a])),X.get(str(RID[b]))
        if not (pa and pb):raise KeyError(f'Week {x} {a} v {b} has no result in po_actual.json')
        return a if pa[1]>=pb[1] else b
    try:
        bg=[tuple(g) for g in _FN.bracket(H,_won,w)[w]];WB,LB=_FN.brackets(P);r=w-REGW
        tm=lambda m:m.get('t1') in RN2 and m.get('t2') in RN2 and m.get('t1')!=m.get('t2')
        bg+=[(RN2[m['t1']],RN2[m['t2']]) for m in WB if m.get('r')==r and m.get('p') not in (None,1) and tm(m)]
        on={t for g in bg for t in g};by=set(_pbyes(w,bg));on|=by
        agree=all(frozenset(g) in sp for g in bg)
        if agree:cg=[tuple(g) for g in sp if not set(g)&on];src='Sleeper pair, bracket ids agree'
        elif LB:cg=[g for g in ((RN2[m['t1']],RN2[m['t2']]) for m in LB if m.get('r')==r and tm(m)) if not on&set(g)];src='losers bracket'
        else:cg=[];src=''
    except Exception as x:
        print(f'WARNING mu_build: Week {w} bracket pairs unknown ({type(x).__name__}: {x}); Sleeper\'s matchup ids used',file=_sy.stderr);return mids
    used=bg+cg;out={};gi={}
    for i,(a,b) in enumerate(used):
        k=sp.get(frozenset((a,b)),f'mu16-{i}');gi[a]=gi[b]=(a,b)
        out[str(RID[a])]=out[str(RID[b])]=k
    def say(t):
        if t in gi:a,b=gi[t];return f'{t} v {b if a==t else a}'
        return f'{t} on a bye' if t in by else f'{t} no game listed'
    uf={frozenset(u) for u in used}
    for g,m in sp.items():
        if g in uf or not (LB or g&on):continue   # MU-16b: no losers bracket = no consolation game; a non-bracket pair is expected, not a fault
        a,b=sorted(g,key=seed);print(f'WARNING mu_build: Week {w} Sleeper matchup {m} {a} v {b} not used; used: {say(a)}; {say(b)}',file=_sy.stderr)
    for a,b in used:
        if frozenset((a,b)) not in sp and not any(a in g or b in g for g in sp):
            print(f'WARNING mu_build: Week {w} {a} v {b} ({"bracket" if (a,b) in bg else src}) has no Sleeper matchup; used',file=_sy.stderr)
    return out
PG=_pgames(W,_ppair(W,{r:X.get('mid') for r,X in LW['out'].items()})) if PLW else None   # MU-15: the live playoff week's games (a, b, group, round); MU-16: pairs from the bracket
if PG is not None:games=[(a,b) for a,b,g,rn in PG]
radios=''.join(f'<input type="radio" name="mus" id="mu-{i}" class="lr"{" checked" if i==0 else ""}>' for i in range(len(games) or lg.N//2))
def _rw(t,w):
    g=WK[t][:w];return f'{sum(x[2]>x[3] for x in g)}-{sum(x[2]<x[3] for x in g)}'
def _pres(t,upto):
    """MU-15b: team t's results W / L, regular season (WK) then the playoff weeks played up to and including week upto (po_actual.json,
    bracket and consolation alike; the opponent = the other roster with the same matchup id); a week without a game adds nothing"""
    r=['W' if x[2]>x[3] else 'L' for x in WK[t]]
    for w in sorted(POW):
        if w>upto:break
        X=POW[w];me=X.get(str(RID[t]))
        if not me or me[0] in (None,0,'0',''):continue
        op=[v for k,v in X.items() if k!=str(RID[t]) and v[0]==me[0]]
        if op:r.append('W' if me[1]>op[0][1] else 'L')
    return r
def _pstk(t,upto):
    """streak() over _pres (the streak tile of a playoff-week tile)"""
    res=_pres(t,upto)
    if not res:return ''
    k=1
    while k<len(res) and res[-k-1]==res[-1]:k+=1
    return f'{res[-1]}{k}'
def _pfm(t,upto,n=5):return ''.join(f'<i class="fm {"w" if x=="W" else "l"}"></i>' for x in _pres(t,upto)[-n:])   # form() / _hfm over _pres
def streak(t,upto=None):
    g=WK[t][:upto] if upto else WK[t];res=['W' if x[2]>x[3] else 'L' for x in g]
    if not res:return ''
    k=1
    while k<len(res) and res[-k-1]==res[-1]:k+=1
    return f'{res[-1]}{k}'
def nmx(t):
    full=e(SHORT[t]);sh=e(SHORT0.get(t,t))
    return f'<span class="nf">{full}</span><span class="ns">{sh}</span>'
try:
    import lg as _LG;_AVR={t:_LG.RID[t] for t,f in _LG.AV.items() if f}   # manager faces (leagues that have them)
except Exception:_AVR={}
SMT0='Pre-game sim: average score over 20,000 simulated games (Sleeper and FantasyPros projections blended)'
SMTP="Pre-game sim: average score over 20,000 simulated games, each team's best lineup by Sleeper projections (the card's Win chance)"   # WP-3: playoff weeks (psim.h2h)
SMTF="Season sim: average score over 20,000 simulated seasons, each team's best lineup by Sleeper projections"   # future weeks (psim 'fut')
def prow_(fr,a,b,ra,rb,ta,tb,va,vb,final=False,ca='',cb='',pa=None,ja=None,jb=None,fa='',fb='',sm=None,oa=None,ob=None,done=False,smt=None,cw=True,sdk=False,st=False):
    """MU-15: sdk = the chip is the regular-season seed on a finished playoff week (not the week score rank)"""
    """one game in the picker (about Sleeper's matchup-card height), two mirrored halves:
    1) face (if any); win chance under the pre-game projection (in brackets); live points with the live projection
       (points so far + projection for what's left) under them, or FINAL once the game is over, at the inner edge
    2) a bar: sim win chance this week, the result for a finished week
    3) the full team name   4) record, streak, last 5, seed"""
    fz=final or done;ua,ub=(va>vb,vb>va) if fz else (False,False)
    def half(t,r,tg,v,hi,rc,pj,fm,cl,pw,won,og):
        og,low=(pj,'Final') if final else (og,'Final' if (done or (cw and _tdone(t))) else '' if pj is None else f'{pj:.1f}')
        if fz:lab,cls,wd=('Won','w',100) if won else ('Lost','l',100)
        else:lab,cls,wd=(f'{pw}% win','w' if pw>50 else 'l' if pw<50 else 'e',pw)
        av=f'<i class="av g4a av-{_AVR[t]}" aria-hidden="true"></i>' if t in _AVR else ''
        return (f'<span class="gs {cl}">'
                f'<span class="g4t">{av}<i class="gsd {tone(r) if not final or sdk else ""}" title="{"Week score rank" if final and not sdk else "Seed"}">{r}</i><span class="g4o" title="Pre-game projection">{"" if og is None else f"({og:.1f})"}</span>'
                f'<span class="sc{" hi" if hi else ""}" data-r="{RID[t]}">{"–" if v is None else f"{v:.1f}"}</span>'
                f'<span class="gpj{" fz" if low=="Final" else ""}" title="{"" if low=="Final" else "Live projection"}">{low}</span></span>'
                f'<span class="g4w"><span class="g4p {cls}">{lab}</span><span class="g4b"><i class="{cls}" style="width:{wd}%"></i></span></span>'
                f'<b class="gn">{e(SHORT[t])}</b>'
                f'<span class="gb"><span class="grc">{rc}</span><i class="stk {tg[:1].lower()}">{tg}</i><span class="gfm">{fm}</span></span></span>')
    # WP-3: st = the game has started (_gst: a starter's NFL game in progress or over, the week file's lists = live.js's rule): the
    # label carries mstd and the Sim chip is not printed; live.js sets the same mstd when a game starts between rebuilds
    return (f'<label for="{fr}" class="g4{" fin" if fz else ""}{" mstd" if st else ""}">{half(a,ra,ta,va,ua,ca,ja,fa,"gl",pa,ua,oa)}<span class="g4m"><i class="g4vs">vs</i>{f'<span class="g4sim msim" title="{smt or SMT0}"><small>Sim</small><b>{sm[0]:.0f}<i>–</i>{sm[1]:.0f}</b></span>' if sm else ''}</span>'
            f'{half(b,rb,tb,vb,ub,cb,jb,fb,"gr",None if pa is None else 100-pa,ub,ob)}</label>')
# In-week projection and win chance, the way Sleeper does them: finished players count their points, live players their
# points plus the projection for the share of their game still to play (game clock), the rest their projection. Each team's
# uncertainty is a 27-point spread for a full week (actual minus projected starter totals, this league), shrinking as games end.
_LEFT=LW.get('left',{});TSD=27.0
import psim as _PSM
_PSG={}
for _a,_b,_ma,_mb,_pa in _PSM.run()['games']:_PSG[(_a,_b)]=(_ma,_mb,_pa/100);_PSG[(_b,_a)]=(_mb,_ma,1-_pa/100)
_PRE={}
for _a,_b,_ma,_mb,_pa in _PSM.run().get('pre',[]):_PRE[(_a,_b)]=(_ma,_mb,_pa/100);_PRE[(_b,_a)]=(_mb,_ma,1-_pa/100)
_FPS={}   # future weeks (2026-11-13): the season sim's mean points and a's win chance, {(week, a, b): (ma, mb, p)}
for _w,_a,_b,_ma,_mb,_pa in _PSM.run().get('fut',[]):_FPS[(_w,_a,_b)]=(_ma,_mb,_pa/100);_FPS[(_w,_b,_a)]=(_mb,_ma,1-_pa/100)
def _fsim(a,b,w):return _FPS.get((w,a,b)) or _SD.simgame(a,b)
def _pre(a,b):
    """the pre-game sim score for this week's game (the 20,000-run sim before kickoff); stays fixed through the week"""
    return _PRE.get((a,b)) or _sg(a,b)
def _sg(a,b):
    """this week's game in the player-level sim (live): mean points each side and a's win chance; the team model otherwise"""
    return _PSG.get((a,b)) or _SD.simgame(a,b)
def _lx(p):
    if lval(p)[1]:return p[5],0.0
    if p[3] in LIVEG and _pw(p)==W:f=float(_LEFT.get(p[3],0.5));return p[5]+p[4]*f,f   # a game in progress this week (not a later week's row)
    return p[4],1.0
def _llv(X):return sum(_lx(p)[0] for p in X if p)   # a lineup's live projection: the Points band's small figure (.llv)
def _r1(x):   # one decimal: float noise removed (to 1e-5), then nearest, exact ties to even (as Python's '.1f' on a clean value); live.js r1 is the same
    v=round(abs(x)*1e5);q,r=divmod(v,10000)
    if r>5000 or (r==5000 and q%2):q+=1
    return (-q if x<0 else q)/10
def _llr(X):return _r1(_llv(X))          # ... as the page shows it (one decimal)
def _left(X):return any(p and p[6] and not lval(p)[1] for p in X)   # a starter with a game still to finish
def _rtp(x):
    """a Running total span's (points, projection), whatever the figure order and slot markup (SO-1); None if unread"""
    m=re.findall(r'<small[^>]*>\(([\-\d.]+)\)</small>',x)
    r=re.sub(r'<[^>]+>','',re.sub(r'<small[^>]*>[^<]*</small>|<i class="dlt[^"]*"[^>]*>[^<]*</i>','',x)).strip()
    return (r,m[0]) if len(m)==1 and re.fullmatch(r'–|-?[\d.]+',r) else None
def needchk(h,where):
    import sys
    try:_needchk(h,where)
    except Exception as x:print(f'WARNING needs-check {where}: check failed ({x!r})',file=sys.stderr)   # never fatal
def _needchk(h,where):
    import sys
    """build check (2026-11-13, slate by slate), never fatal. In every slate view (Actual and Optimal): a finished slate's
    'Needs over proj' figure = |G A - G B| recomputed from the Running total rows (G(S) = actual through S + pre-game
    projection after S = running actual(S) + running projection(last) - running projection(S)), on the side trailing at
    that point, to 0.35 (three figures shown to 0.1 per side); the current slate (first not Final) = |llv A - llv B| as
    shown in the Points band (Actual only; a side whose band says Final reads its total), to 0.1; later slates and No game:
    empty"""
    n=bad=0;mx=0.0;nf=0
    num=lambda x:float(x.replace('−','-'))
    h=re.sub(r'<b class="slw"[^>]*>.*?</b>','',h)   # the Needs row's hidden group copies (slate figures, SO-1)
    sg=re.split(r'<div class="lus"((?: data-fw="\d+")?)>',h)
    for fw,lu in zip(sg[1::2],sg[2::2]):
        parts=lu.split('<div class="lus-o">',1)
        pj=fw or 'starters as set in Sleeper now' in lu[:3000]   # projected lineups (Matchups future weeks, Playoffs, 2026-11-14): no need figure
        if pj:   # every slate a later slate: need line empty, running total "– (proj)"
            for part in parts:
                if '<div class="lsv">' not in part:continue
                for sl in part.split('<div class="lsv">',1)[1].split('<div class="slx ')[1:]:
                    rt=re.search(r'<div class="mcr slc"><span>(.*?)</span><em>Running total</em><span>(.*?)</span></div>',sl).groups()
                    ca,cb=re.search(r'<div class="mcr slc sltw"><span>(.*?)</span><em>Needs over proj</em><span>(.*?)</span></div>',sl).groups()
                    nf+=1
                    if ca or cb or not all(_rtp(x) and _rtp(x)[0]=='–' for x in rt):bad+=1;print(f'WARNING needs-check {where}: projected lineup{fw} shows "{ca}{cb}" / {rt!r}',file=sys.stderr)
            continue
        for pi,part in enumerate(parts):
            if '<div class="lsv">' not in part:continue
            la=lb=None
            m=re.search(r'<div class="mcr ltot lsb">(.*?)<em>Points</em>(.*?)</div>',part) if pi==0 else None
            if m:
                def lv(x):
                    v=re.search(r'class="llv[^"]*"[^>]*>([^<]*)<',x).group(1)
                    return float(re.search(r'class="lt-v">([^<]*)<',x).group(1).replace('–','0')) if v=='Final' else float(v)
                la,lb=lv(m.group(1)),lv(m.group(2))
            sv=part.split('<div class="lsv">',1)[1]
            rows=[]
            for sl in sv.split('<div class="slx ')[1:]:
                sx=sl[:sl.index('"')]
                rt=re.search(r'<div class="mcr slc"><span>(.*?)</span><em>Running total</em><span>(.*?)</span></div>',sl).groups()
                ca,cb=re.search(r'<div class="mcr slc sltw"><span>(.*?)</span><em>Needs over proj</em><span>(.*?)</span></div>',sl).groups()
                rv=[_rtp(x) for x in rt]
                if not all(rv):bad+=1;print(f'WARNING needs-check {where}: unread running total {rt!r}',file=sys.stderr);continue
                rows.append((sx,[(None if r[0]=='–' else float(r[0]),float(r[1])) for r in rv],ca,cb))
            if not rows:continue
            ptot=[rows[-1][1][0][1],rows[-1][1][1][1]]
            cur=next((i for i,r in enumerate(rows) if r[0] not in('sx-final','sx-bye')),None)
            for i,(sx,rv,ca,cb) in enumerate(rows):
                fig=[re.search(r'\+([\d.]+)<',c) for c in (ca,cb)]
                if sx=='sx-bye' or (cur is not None and i>cur):
                    if ca or cb:bad+=1;print(f'WARNING needs-check {where}: {sx} slate {i+1} (later / No game) shows "{ca}{cb}"',file=sys.stderr)
                    continue
                if i==cur:
                    if la is None:continue   # Optimal: no live projection on the page
                    ga,gb=la,lb;tol=0.1
                else:
                    if rv[0][0] is None or rv[1][0] is None:bad+=1;print(f'WARNING needs-check {where}: finished slate {i+1} has no running actual',file=sys.stderr);continue
                    ga=rv[0][0]+ptot[0]-rv[0][1];gb=rv[1][0]+ptot[1]-rv[1][1];tol=0.35
                d=ga-gb;tr=0 if d<=-0.05 else 1 if d>=0.05 else None
                for s in (0,1):
                    f=fig[s];c=(ca,cb)[s]
                    if s!=tr:
                        if c and abs(d)>=0.05+tol:bad+=1;print(f'WARNING needs-check {where}: {sx} slate {i+1} side {"ab"[s]} shows "{c}" but is not trailing ({ga:.2f} vs {gb:.2f})',file=sys.stderr)
                        continue
                    if not f:
                        if c!='–' and abs(d)>=0.05+tol:bad+=1;print(f'WARNING needs-check {where}: {sx} slate {i+1} side {"ab"[s]} empty, gap {abs(d):.2f}',file=sys.stderr)
                        continue
                    n+=1;e=abs(float(f.group(1))-abs(d));mx=max(mx,e)
                    if e>tol+1e-9:bad+=1;print(f'WARNING needs-check {where}: {sx} slate {i+1} side {"ab"[s]} shows +{f.group(1)}, recomputed {abs(d):.2f} ({ga:.2f} vs {gb:.2f})',file=sys.stderr)
    print(f'needs-check {where}: {n} figures checked, {bad} off, max diff {mx:.2f}'+(f', {nf} projected slates empty' if nf else ''),file=sys.stderr)   # stderr: the build runs this with stdout discarded
def _lp(t):
    st=[p for p in LW['out'][str(RID[t])]['st'] if p];x=[_lx(p) for p in st];s2=sum(p[4]**2 for p in st)
    return sum(e for e,_ in x),(TSD**2*sum(w*p[4]**2 for (_,w),p in zip(x,st))/s2 if s2 else 0.0)
def _lwin(a,b):
    if (a,b) in _PSG:return max(1,min(99,round(_PSG[(a,b)][2]*100))) if 0<_PSG[(a,b)][2]<1 else round(_PSG[(a,b)][2]*100)
    from math import erf,sqrt
    (ea,va),(eb,vb)=_lp(a),_lp(b)
    if va+vb<1e-6:return 100 if ea>eb else 0 if eb>ea else 50
    return max(1,min(99,round(50*(1+erf((ea-eb)/sqrt(2*(va+vb)))))))
_pj=lambda t:round(_lp(t)[0],1)   # live projected total (Sleeper's figure under the score)
_pg=lambda t:round(sum(p[4] for p in LW['out'][str(RID[t])]['st'] if p),1)   # pre-game projection
_tdone=lambda t:all(lval(p)[1] for p in LW['out'][str(RID[t])]['st'] if p)   # every starter on this team has finished
_mdone=lambda a,b:all(lval(p)[1] for t in (a,b) for p in LW['out'][str(RID[t])]['st'] if p)
_cur=lambda t:round(sum(p[5] for p in LW['out'][str(RID[t])]['st'] if p),2)  # points scored so far
# MU-15: playoff week figures (the bracket card's rule, OC-1): before kickoff the bracket's Best lineup and win chance; once either
# team has started (a starter finished or with points, po_build._plive's test) no win chance and no pre-game rows
_BPT={}
def _bpt(t):
    """the best-lineup projection of team t for the live week W (= po_build PT for an unplayed game: the Playoffs pool, optimal)"""
    if t not in _BPT:_BPT[t]=round(sum(p[4] for p in optimal([_FL.mp(q,W) for q in _FL.pool(t,W)]) if p),1)
    return _BPT[t]
_BLU={}
def _blu(t):
    """WP-3: team t's best lineup for the live week W as psim.h2h players (the rows _bpt sums: po_build BEST for an unplayed game)"""
    if t not in _BLU:_BLU[t]=[dict(pid=p[0],pos=p[1],nfl=p[3],pj=p[4],inj=p[7]) for p in optimal([_FL.mp(q,W) for q in _FL.pool(t,W)]) if p]
    return _BLU[t]
def _slu(t):
    """WP-3: team t's set lineup this week, live (wk file): finished = points, in progress = points + the share of his game left"""
    o=[]
    for p in LW['out'][str(RID[t])]['st']:
        if not p or _emp(p):continue
        lf=0.0 if lval(p)[1] else float(_LEFT.get(p[3],0.5)) if p[3] in LIVEG and _pw(p)==W else 1.0
        o.append(dict(pid=p[0],pos=p[1],nfl=p[3],pj=p[4],inj=p[7],pts=p[5],left=lf))
    return o
def _pre2(a,b):
    """WP-3c (decision 4): the playoff live week's game before kickoff, psim.h2h on the lineups as set with the fill rule
    (fut_lu.setfill; po_build's bracket chips and opened card read the same); the best lineups only when the set lineups are
    unusable (fut_lu.setok: one WARNING)"""
    return _PSM.h2h(_FL.setfill(a,W),_FL.setfill(b,W)) if _FL.setok(W) else _PSM.h2h(_blu(a),_blu(b))
def _pwin(a,b):return _pre2(a,b)[2]
def _psm(a,b):
    """WP-3: the playoff week's Sim chip = the card's model before kickoff (_pre2's means)"""
    x=_pre2(a,b);return x[0],x[1]
def _plw(a,b):
    """WP-3: the playoff week's picker bar: before kickoff = the card's Win chance (_pwin); once either team has started, the same
    model on the set lineups as they stand (points so far + the rest of each game)"""
    return _PSM.h2h(_slu(a),_slu(b))[2] if _gst(a,b) else _pwin(a,b)
def _ton(t):return any(lval(p)[1] or p[5]!=0 for p in LW['out'][str(RID[t])]['st'] if p)
def _gon(a,b):return _ton(a) or _ton(b)
# WP-3b: started = a starter's NFL game in progress or over (the week file's done / live lists, the rule live.js applies from the
# scores feed); Playoffs keeps _plive's test (_gon above), see the WP-3b report
def _tst(t):return any(lval(p)[1] or ((p[3] in DONEG or p[3] in LIVEG) and _pw(p)==W) for p in LW['out'][str(RID[t])]['st'] if p and not _emp(p))
def _gst(a,b):return _tst(a) or _tst(b)
def _rbar(a,b):
    """WP-3b: the regular-season picker bar before kickoff prints the card's Sim win figure (the pre-game sim, one number); once
    the game has started, the live sim as before"""
    return _lwin(a,b) if _gst(a,b) else round(_pre(a,b)[2]*100)
# WP-3 / WP-3b: the pre-game sim's filled starters (psim.json fillpre: [week, team, starter id, fill id]) of this week's games that
# have not started; the card's SIM SUB row says which bench player the sim counted for a starter projected 0
_SIML={'Sim pts','Sim win','Best lineup','Win chance'}
def _opp(t):return next((y if x==t else x for x,y in games if t in (x,y)),None)
_FPF={};_FPT={}
for _w,_t,_s,_f in _PSM.run().get('fillpre',[]):
    try:
        if _w!=W or _t not in RID or _opp(_t) is None or _gst(_t,_opp(_t)):continue
        _o=LW['out'][str(RID[_t])];_S=next(p for p in _o['st'] if p and p[0]==_s);_F=next(p for p in _o['bn'] if p and p[0]==_f)
        _FPF[_s]=(_S,_F);_FPT.setdefault(_t,[]).append((_S,_F))
    except StopIteration:pass
def _snm(p):   # the lineup's surname (lcell's rule)
    x=p[2].split(' ');nm=x[-1]
    if nm in('Jr.','Sr.','II','III','IV'):nm=x[-2]
    if p[1]!='DEF' and len(x)>2 and x[-2]=='St.':nm='St. '+nm
    return nm
def _ssub(a,b):
    """WP-3b: the SIM SUB row (one card row, .mcr): per side that team's fills, each a pair - line 1 the bench player counted and his
    projection (the on-bye list's player line .mbr; no position pill: with it the 1440 Classic card ran within 11.17px of the label,
    WP-3b report), line 2 "for <starter>" (the card
    footer's quiet style); a side without a fill shows "–". Names in the lineup's own forms: surname (data-f), the approved LUA form
    (data-u); team defences by nickname. '' when neither team has a fill"""
    if not (_FPT.get(a) or _FPT.get(b)):return ''
    def side(t,cl):
        L=_FPT.get(t)
        if not L:return '<span>–</span>'
        o=''
        for S,F in L:
            fu,fs=_snm(F),_snm(S);tt=e(f"The sim counts {F[2]} ({F[4]:.1f}) in place of {S[2]}, who is projected 0.")
            o+=(f'<span class="msp" title="{tt}" aria-label="{tt}"><span class="mbr">'
                f'<span><span class="mfn" data-f="{e(fu)}" data-u="{e(_LUA.get(fu,fu))}">{e(fu)}</span> {F[4]:.1f}</span></span>'
                f'<span class="msf">for <span class="mfn" data-f="{e(fs)}" data-u="{e(_LUA.get(fs,fs))}">{e(fs)}</span></span></span>')
        return f'<span><span class="mbl {cl}">{o}</span></span>'
    return f'<div class="mcr msim mss">{side(a,"msl")}<em>Sim sub</em>{side(b,"msr")}</div>'
# LUA (new_tail.js), the lineup's approved surname forms, read once as text (one source)
try:_LUA=json.loads(re.search(r"LUA=(\{[^;]*\});",open(P+'new_tail.js',encoding='utf-8').read()).group(1).replace("'",'"'))
except Exception:_LUA={}
def _gpk(G,lab,bye=()):
    """picker labels with a round strip before the first game of each round (playoff weeks only); bye = Week 15's byes (first strip)"""
    o='';g0=None
    for i,(a,b,g,rn) in enumerate(G):
        if g!=g0:o+=_pstrip(g,bye if g0 is None else ());g0=g
        o+=lab(i,a,b)
    return o
# ---------- SG-1 (2026-12-15, mock): a one-off side game in the live playoff week. pipeline/sidegame.json (BBP only; absent = nothing
# built, output byte-identical) = {week, label, sides: [{name, teams, lineup: [[slot, player id, fantasy team]]}] x 2}. Each side's
# lineup = the named players' own rows of this week's wk<W>.json (projection, points, game, done / live), so it scores as every Matchups
# game does: at build time from the week file, and live from live.js (cells by player id; the two totals from players_points over the
# side's ids, data-xg). One more picker tile after the last round strip ("Side game"), one card, one lineup (Order / Stats / Rank /
# Colors switches; no Optimal, Bench or IR / Taxi: a side has no roster). Win chance = psim.h2h on the two lists (its own seed, memoised:
# no real game's figures change).
SGX=None
if PLW and PG is not None:
    try:_SGJ=json.load(open(P+'sidegame.json',encoding='utf-8'))
    except FileNotFoundError:_SGJ=None
    except Exception as _x:print(f'WARNING mu_build: sidegame.json not read ({_x!r})',file=_sy.stderr);_SGJ=None
    if _SGJ and int(_SGJ.get('week') or 0)==W:
        try:
            try:_OWN=json.load(open(P+'owners.json',encoding='utf-8'))
            except Exception:_OWN={}
            _SGS=[]
            for _sd in _SGJ['sides'][:2]:
                L=[];O={}
                for _sgk,_pid,_tm in _sd['lineup']:
                    _tm=norm(_tm);_pid=str(_pid);row=None
                    for _r in ([str(RID[_tm])] if _tm in RID else [])+[str(x) for x in RN2]:
                        X=LW['out'].get(_r) or {}
                        row=next((list(q) for q in (X.get('st') or [])+(X.get('bn') or []) if q and str(q[0])==_pid),None)
                        if row:
                            if _r!=str(RID.get(_tm)):print(f'WARNING mu_build: side game {_sd["name"]}: {_pid} is on {RN2[int(_r)]}, not {_tm}',file=_sy.stderr)
                            break
                    if not row:print(f'WARNING mu_build: side game {_sd["name"]}: {_sgk} {_pid} not in wk{W}.json; empty slot',file=_sy.stderr);L.append(None);continue
                    L.append(row);O[_pid]=(_OWN.get(_tm) or SHORT0.get(_tm,_tm),_tm)
                _SGS.append(dict(name=_sd['name'],teams=[norm(t) for t in _sd.get('teams',[])],slots=[x[0] for x in _sd['lineup']],L=L,O=O))
            if len(_SGS)==2:SGX=dict(label=_SGJ.get('label') or 'Side game',S=_SGS)
        except Exception as _x:print(f'WARNING mu_build: side game not built ({type(_x).__name__}: {_x})',file=_sy.stderr);SGX=None
def _sgst(S):return [p for p in S['L'] if p]
def _sgh(S,live):
    """a side as psim.h2h players: before kickoff the projections; live = points so far + the share of each game left (_slu's rule)"""
    o=[]
    for p in _sgst(S):
        lf=0.0 if lval(p)[1] else float(_LEFT.get(p[3],0.5)) if p[3] in LIVEG else 1.0
        o.append(dict(pid=p[0],pos=p[1],nfl=p[3],pj=p[4],inj=p[7],pts=p[5] if live else 0.0,left=lf if live else 1.0))
    return o
def _sgon(A,B):return any(lval(p)[1] or p[3] in DONEG or p[3] in LIVEG for S in (A,B) for p in _sgst(S))   # started: _tst's rule
def _sgdone(A,B):return all(lval(p)[1] for S in (A,B) for p in _sgst(S))
def _sgsl(S):
    """a side's slots in lineup order; an unresolved player = an empty slot (ecell) with the file's slot label"""
    o=[]
    for sl,p in zip(S['slots'],S['L']):
        if p is None:q=_E(['0','','','',0,0,None,None]);q.slot=_SLAB.get(sl,sl);o.append(q)
        else:o.append(p)
    return o
def sglineups(A,B):
    sa,sb=_sgsl(A),_sgsl(B);nn=lambda L:[p for p in L if p and not _emp(p)]
    _SGO.clear();_SGO.update(A['O']);_SGO.update(B['O'])
    try:
        hdr=f'<div class="msh lsh">Lineups</div>{CTL([(VSW,"Order","",'<div class="lsw pseg lgx" aria-hidden="true"><label>Actual</label><label>Optimal</label></div>'),(LDW,"Stats","Rank",RKW),(LCW,"Colors","","")])}<div class="lnote">boxed = final · grey = projected</div>'
        band=ptsrow(nn(sa),nn(sb),True,'sga','sgb')
        for k,S in (('sga',A),('sgb',B)):band=band.replace(f'data-r="{k}"',f'data-r="{k}" data-xg="{",".join(p[0] for p in _sgst(S))}"',1)
        o=[band,'<div class="lpv">']+[lgs(lrow(pa,pb,''),i) for i,(pa,pb) in enumerate(zip(sa,sb))]+['</div>',sview(nn(sa),nn(sb))]
        return '<div class="lus">'+hdr+'<div class="lus-a">'+''.join(o)+'</div></div>'
    finally:_SGO.clear()
def _sgpre(A,B):return _PSM.h2h(_sgh(A,False),_sgh(B,False))
def _sglw(A,B):return _PSM.h2h(_sgh(A,True),_sgh(B,True))[2] if _sgon(A,B) else _sgpre(A,B)[2]
def sgcard(A,B,lab):
    on=_sgon(A,B);pj=lambda S:_r1(sum(p[4] for p in _sgst(S)))
    rows=[]
    if not on:
        ma,mb,pw=_sgpre(A,B)
        rows+=[('Proj pts',f'{pj(A):.1f}',f'{pj(B):.1f}',pj(A),pj(B),' msim'),('Win chance',f'{pw}%',f'{100-pw}%',pw,100-pw,' msim')]
    rows.append((HRLAB,hrval(hr_count(_sgst(A))),hrval(hr_count(_sgst(B))),None,None,''))
    cmp=''.join(f'<div class="mcr{c}"><span class="{"up" if va is not None and va>vb else ""}">{x}</span><em>{l}</em><span class="{"up" if va is not None and vb>va else ""}">{y}</span></div>' for l,x,y,va,vb,c in rows)
    def tm(S):   # SG-1b: the side's teams, one ruled card row like the figure rows: short names stacked, the label centred on the row
        return '<span><span class="xgtl">'+''.join(f'<b>{e(SHORT0.get(t,t))}</b>' for t in S['teams'])+'</span></span>'
    cmp=f'<div class="mcr xgtm">{tm(A)}<em>Teams</em>{tm(B)}</div>'+cmp
    hd=f'Week {W} · {lab}'
    return (f'<div class="mcard xgc{" mstd" if on else ""}" data-lv="{e(hd)}"><div class="mch"><span>{hd}{" · Live" if on and not _sgdone(A,B) else ""}</span></div>'
            f'<div class="mvs"><div class="mus msl"><b>{e(A["name"])}</b></div><span class="mv2">vs</span><div class="mus msr"><b>{e(B["name"])}</b></div></div><div class="mcmp">{cmp}</div></div>')
def sgtile(i,A,B):
    """the side game's picker tile: prow_'s markup (no picture, seed, record, streak or last 5: a side has none); the owners' names
    on the record line"""
    on=_sgon(A,B);dn=_sgdone(A,B);pw=_sglw(A,B);sm=None if on else _sgpre(A,B)[:2]
    pts=lambda S:sum(p[5] for p in _sgst(S));pre=lambda S:sum(p[4] for p in _sgst(S));llv=lambda S:_llv(_sgst(S))
    va,vb=pts(A),pts(B)
    def half(S,k,cl,w):
        lab,cls,wd=(f'{w}% win','w' if w>50 else 'l' if w<50 else 'e',w)
        low='Final' if all(lval(p)[1] for p in _sgst(S)) else f'{_r1(llv(S)):.1f}'   # the band's figures (_r1), so tile, band and card agree
        ow=' · '.join(_OWNM.get(t,SHORT0.get(t,t)) for t in S['teams'])
        av=''.join(f'<i class="av av-{_AVR[t]}"></i>' for t in reversed(S['teams']) if t in _AVR)   # SG-1b: the side's three pictures in the avatar slot (listed first = in front)
        return (f'<span class="gs {cl}"><span class="g4t"><span class="g4a xgav" aria-hidden="true">{av}</span><i class="gsd xgph" aria-hidden="true"></i><span class="g4o" title="Pre-game projection">({_r1(pre(S)):.1f})</span>'
                f'<span class="sc" data-r="{k}" data-xg="{",".join(p[0] for p in _sgst(S))}">{pts(S):.1f}</span>'
                f'<span class="gpj{" fz" if low=="Final" else ""}" title="{"" if low=="Final" else "Live projection"}">{low}</span></span>'
                f'<span class="g4w"><span class="g4p {cls}">{lab}</span><span class="g4b"><i class="{cls}" style="width:{wd}%"></i></span></span>'
                f'<b class="gn">{e(S["name"])}</b><span class="gb"><span class="xgow">{e(ow)}</span><i class="stk xgph" aria-hidden="true"></i></span></span>')   # xgph: hidden seed / streak boxes, so the tile has the real tiles' rows
    return (f'<label for="mu-{i}" class="g4 xgt{" mstd" if on else ""}">{half(A,"sga","gl",pw)}<span class="g4m"><i class="g4vs">vs</i>'
            f'{f"<span class=\"g4sim msim\" title=\"Pre-game sim: average score over 20,000 simulated games of the two lineups (Sleeper projections)\"><small>Sim</small><b>{sm[0]:.0f}<i>–</i>{sm[1]:.0f}</b></span>" if sm else ""}</span>'
            f'{half(B,"sgb","gr",100-pw)}</label>')
try:_OWNM=json.load(open(P+'owners.json',encoding='utf-8'))
except Exception:_OWNM={}
if PG is None:
    chips='<div class="mpk muc2" role="tablist" aria-label="Game">'+''.join(prow_(f'mu-{i}',a,b,seed(a),seed(b),streak(a),streak(b),_cur(a),_cur(b),False,rec(a),rec(b),_rbar(a,b),_pj(a),_pj(b),form(a),form(b),None if _gst(a,b) else _pre(a,b)[:2],_pg(a),_pg(b),_mdone(a,b),st=_gst(a,b)) for i,(a,b) in enumerate(games))+'</div>'
else:   # MU-15b live playoff week: the regular-season tile in every state (win bar _lwin, Sim chip _pre); streak and last 5 include
        # the playoff weeks already played (_pstk / _pfm); a round strip before each round (_gpk)
    chips='<div class="mpk muc2" role="tablist" aria-label="Game">'+_gpk(PG,lambda i,a,b:prow_(f'mu-{i}',a,b,seed(a),seed(b),_pstk(a,W-1),_pstk(b,W-1),_cur(a),_cur(b),False,rec(a),rec(b),_plw(a,b),_pj(a),_pj(b),_pfm(a,W-1),_pfm(b,W-1),None if _gst(a,b) else _psm(a,b),_pg(a),_pg(b),_mdone(a,b),st=_gst(a,b),smt=SMTP),_pbyes(W,PG))+(_pstrip(SGX['label'])+sgtile(len(games),*SGX['S']) if SGX else '')+'</div>'
if SGX:radios+=f'<input type="radio" name="mus" id="mu-{len(games)}" class="lr">'   # SG-1: the side game's radio, after the real games'
cur='' if FIN and PG is None else f'<div class="mwx mwx-{W}">'+radios+chips+''.join(panel(i,a,b,None,PG[i][3] if PG else None) for i,(a,b) in enumerate(games))+(f'<div class="mup mup-{len(games)} xgm">{sglineups(*SGX["S"])}{sgcard(*SGX["S"],SGX["label"])}</div>' if SGX else '')+'</div>'
css=''.join(f'#mu-{i}:checked~.muc2 label[for="mu-{i}"]{{border-color:var(--chalk);box-shadow:inset 0 0 0 1px var(--chalk),var(--sh-hard)}}#mu-{i}:checked~.mup-{i}{{display:block}}' for i in range(len(games)+(1 if SGX else 0) or lg.N//2))   # MU-15b: no games (a past season's page) = main's rules; SG-1: + the side game
# ---------- historical weeks
HS=json.load(open(P+'hist.json'));META=HS['m']
def hp(sp,inj=None):
    pid,tm,proj,act,o=sp.split('|')
    if pid in('0',''):return [pid,'','',tm,float(proj or 0),float(act or 0),None,inj,True,'',HW[0]]   # an empty starter slot (brief ES-1; META has no '0')
    pos,name=META[pid]
    ha='@' if o.startswith('@') else 'vs';opp=o.lstrip('@') or None
    return [pid,pos,name,tm,float(proj),float(act),opp,inj,True,ha,HW[0]]
import irtx as _IX
def hbench(A,B,ra=None,rb=None):
    """a completed week's Bench rows per side (hist format), without the players irtx lists as IR / taxi at their own
    kickoff (2026-11-17), and the Injured reserve / Taxi squad bands for those (xbands; '' when none). Week = HW[0]."""
    S=[]
    for X,r in ((A,ra),(B,rb)):
        st={x.split('|')[0] for x in X[2].split(',') if x};rows=[hp(x) for x in X[3].split(',') if x]
        d=_IX.out(HW[0],r,[(p[0],p[3]) for p in rows],st) if r is not None else {}
        S.append((sorted([p for p in rows if p[0] not in d],key=lambda q:-q[5]),d,rows))
    xb=xbands(lambda tag:tuple([p for p in R_ if d_.get(p[0])==tag] for _,d_,R_ in S)) if S[0][1] or S[1][1] else ''
    return S[0][0],S[1][0],xb
def hlineups(A,B,ra=None,rb=None):
    sa=_es([hp(x) for x in A[2].split(',')]);sb=_es([hp(x) for x in B[2].split(',')])
    ta,tb=A[1],B[1];pa,pb=sum(x[4] for x in sa),sum(x[4] for x in sb)
    hdr=f'<div class="msh lsh">Lineups</div>{CTL([(VSW,'Order','Lineup',LSW),(LDW,'Stats','Rank',RKW),(LCW,'Colors','','')])}<div class="lnote">green = beat projection · red = fell short</div>'
    o=[ptsrow(sa,sb)]
    o+=['<div class="lpv">']+[lgs(lrow(x,y,''),i) for i,(x,y) in enumerate(zip(sa,sb))]+['</div>',sview(sa,sb)]
    ba,bb,xb=hbench(A,B,ra,rb)
    if ba or bb:
        o.append(BH_HIST)
        o+=[lrow(ba[k] if k<len(ba) else None,bb[k] if k<len(bb) else None,'') for k in range(max(len(ba),len(bb)))]
    o.append(xb)
    return '<div class="lus">'+hdr+'<div class="lus-a">'+''.join(o)+'</div>'+optblock(sa,sb,[p for p in sa if not _emp(p)]+ba,[p for p in sb if not _emp(p)]+bb,ta,tb,False,BH_HIST,xb=xb)+'</div>'
def pcard(w,a,b,A,B,rn):
    """MU-15: a finished playoff game's card = hcard with the round in the header and the regular-season seed in place of the week
    score rank (po_build.fcard's "Seed" line)"""
    wa=A[1]>B[1]
    side=lambda x,X,cl,won:(f'<div class="mus {cl}"><span class="hres {"w" if won else "l"}">{"WON" if won else "LOST"}</span><b{_fab(x)}>{e(x)}</b>'
        f'<span class="hsc">{X[1]:.1f}</span><span class="hrk">Seed <i class="ch psd {tone(seed(x))}"><span class="ct">{seed(x)}</span></i></span></div>')
    return (f'<div class="mcard"><div class="mch"><span>Week {w} · {rn} · Final</span></div>'
            f'<div class="mvs">{side(a,A,"msl",wa)}<span class="mv2">vs</span>{side(b,B,"msr",not wa)}</div>'
            f'<div class="hmar">Margin <b>{abs(A[1]-B[1]):.1f}</b></div></div>')
def hcard(w,a,b,A,B):
    xa=WK[a][w-1];xb=WK[b][w-1]
    side=lambda x,X,cl,won:(f'<div class="mus {cl}"><span class="hres {"w" if won else "l"}">{"WON" if won else "LOST"}</span><b{_fab(x)}>{e(x)}</b>'
        f'<span class="hsc">{X[1]:.1f}</span><span class="hrk">Week rank <i class="ch {tone(xa[4] if x==a else xb[4])}"><span class="ct">{xa[4] if x==a else xb[4]}</span></i></span></div>')
    wa=A[1]>B[1]
    return (f'<div class="mcard"><div class="mch"><span>Week {w} · Final</span></div>'
            f'<div class="mvs">{side(a,A,"msl",wa)}<span class="mv2">vs</span>{side(b,B,"msr",not wa)}</div>'
            f'<div class="hmar">Margin <b>{abs(A[1]-B[1]):.1f}</b></div></div>')
_hpj=lambda X:round(sum(float(x.split('|')[2]) for x in X[2].split(',') if x),1)  # projected total of the starters that week
_hfm=lambda t,w:''.join(f'<i class="fm {"w" if x[2]>x[3] else "l"}"></i>' for x in WK[t][:w][-5:])
# future weeks (2026-11-13): one block per week, the current week's picker and panels with projections only
fut=''
for w in FW:
    gl=[];sn=set()
    for t in H:
        if t in sn:continue
        x=[f for f in FUT[t] if f[0]==w]
        if not x:continue
        o=FULL[x[0][1]];sn|={t,o};gl.append((t,o))
    fr=''.join(f'<input type="radio" name="fw{w}" id="fw{w}-{i}" class="lr"{" checked" if i==0 else ""}>' for i in range(len(gl)))
    _fp=lambda t:round(sum(p[4] for p in _fx(t,w)['st'] if p),1)   # projected total of the set lineup
    def _fpw(a,b):
        p=_fsim(a,b,w)[2];return max(1,min(99,round(p*100))) if 0<p<1 else round(p*100)
    fc=f'<div class="mpk fwc{w}" role="tablist" aria-label="Game">'+''.join(prow_(f'fw{w}-{i}',a,b,seed(a),seed(b),streak(a),streak(b),None,None,False,rec(a),rec(b),_fpw(a,b),_fp(a),_fp(b),form(a),form(b),_fsim(a,b,w)[:2],_fp(a),_fp(b),False,SMTF,False) for i,(a,b) in enumerate(gl))+'</div>'
    fut=f'<div class="mwx mwx-{w}">'+fr+fc+''.join(panel(i,a,b,w) for i,(a,b) in enumerate(gl))+'</div>'+fut
    css+=''.join(f'#fw{w}-{i}:checked~.fwc{w} label[for="fw{w}-{i}"]{{border-color:var(--chalk);box-shadow:inset 0 0 0 1px var(--chalk),var(--sh-hard)}}#fw{w}-{i}:checked~.fwp{w}-{i}{{display:block}}' for i in range(len(gl)))
WM=max(FW or [WT])   # top of the week menu (2026-11-13: every remaining regular-season week)
if POM:WM=WT=W if PLW else max(POW or [DONE])   # MU-15: the live playoff week, else the last finished one (Week 17 after the championship)
hist=''
HW=[0]
for w in range(DONE,0,-1):
    HW[0]=w
    R2=HS['w'][str(w)];byg={}
    for rid,v in R2.items():byg.setdefault(v[0],[]).append(int(rid))
    gl=[]
    for mid in sorted(byg):
        r1,r2=byg[mid];a,b=RN2[r1],RN2[r2]
        if H.index(b)<H.index(a):a,b=b,a
        gl.append((a,b))
    gl.sort(key=lambda g:H.index(g[0]))
    hr=''.join(f'<input type="radio" name="hw{w}" id="hw{w}-{i}" class="lr"{" checked" if i==0 else ""}>' for i in range(len(gl)))
    _hx=lambda t:WK[t][w-1]
    hc=f'<div class="mpk hwc{w}" role="tablist">'+''.join(prow_(f'hw{w}-{i}',a,b,_hx(a)[4],_hx(b)[4],streak(a,w),streak(b,w),R2[str(RID[a])][1],R2[str(RID[b])][1],True,_rw(a,w),_rw(b,w),None,_hpj(R2[str(RID[a])]),_hpj(R2[str(RID[b])]),_hfm(a,w),_hfm(b,w)) for i,(a,b) in enumerate(gl))+'</div>'
    hpn=''.join(f'<div class="mup hwp{w}-{i}">{hlineups(R2[str(RID[a])],R2[str(RID[b])],RID[a],RID[b])}{hcard(w,a,b,R2[str(RID[a])],R2[str(RID[b])])}</div>' for i,(a,b) in enumerate(gl))
    hist+=f'<div class="mwx mwx-{w}">'+hr+hc+hpn+'</div>'
    css+=''.join(f'#hw{w}-{i}:checked~.hwc{w} label[for="hw{w}-{i}"]{{border-color:var(--chalk);box-shadow:inset 0 0 0 1px var(--chalk)}}#hw{w}-{i}:checked~.hwp{w}-{i}{{display:block}}' for i in range(len(gl)))
# MU-15: finished playoff weeks (po_actual.json 'w', same row format as hist.json): the past-week component, picker grouped
# Playoffs / Consolation, the seed chip (regular-season seed) in place of the week score rank, the round in the card header
if POW:META.update({k:v for k,v in (POA.get('m') or {}).items() if k not in META})
pof=''
for w in sorted(POW):
    HW[0]=w;R2=POW[w];PGF=_pgames(w,{r:v[0] for r,v in R2.items()})
    hr=''.join(f'<input type="radio" name="hw{w}" id="hw{w}-{i}" class="lr"{" checked" if i==0 else ""}>' for i in range(len(PGF)))
    hc=(f'<div class="mpk hwc{w}" role="tablist">'+_gpk(PGF,lambda i,a,b:prow_(f'hw{w}-{i}',a,b,seed(a),seed(b),_pstk(a,w),_pstk(b,w),R2[str(RID[a])][1],R2[str(RID[b])][1],True,_rw(a,w),_rw(b,w),None,
        _hpj(R2[str(RID[a])]),_hpj(R2[str(RID[b])]),_pfm(a,w),_pfm(b,w),sdk=True),_pbyes(w,PGF))+'</div>')
    hpn=''.join(f'<div class="mup hwp{w}-{i}">{hlineups(R2[str(RID[a])],R2[str(RID[b])],RID[a],RID[b])}{pcard(w,a,b,R2[str(RID[a])],R2[str(RID[b])],rn)}</div>' for i,(a,b,g,rn) in enumerate(PGF))
    pof=f'<div class="mwx mwx-{w}">'+hr+hc+hpn+'</div>'+pof
    css+=''.join(f'#hw{w}-{i}:checked~.hwc{w} label[for="hw{w}-{i}"]{{border-color:var(--chalk);box-shadow:inset 0 0 0 1px var(--chalk)}}#hw{w}-{i}:checked~.hwp{w}-{i}{{display:block}}' for i in range(len(PGF)))
hist=pof+hist
wr=''.join(f'<input type="radio" name="mwk" id="mw-{w}" class="lr"{" checked" if w==WT else ""}>' for w in range(1,WM+1))
_wtg=lambda w:"Proj" if w>W and not FIN else "Now" if w==W and (PLW or not POM) else "Final"   # menu tag; the label's tier class follows it (2026-11-18, brief PL-1)
_WKC={"Proj":"wkf","Now":"wkn","Final":"wkp"}   # future / now / past: styled only in the retro theme (retro/theme.css); Classic and YILM have no rule
dd=('<details class="dd wdd"><summary>'+''.join(f'<span class="sv wsv-{w}">Week {w}</span>' for w in range(1,WM+1))+
    '<svg viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></summary>'
    '<div class="ddm">'+''.join(f'<label for="mw-{w}" class="{_WKC[_wtg(w)]}"><i>{_wtg(w)}</i>Week {w}</label>' for w in range(WM,0,-1))+'</div></details>')
sec=('<section class="mux" aria-labelledby="muh">'+'<input type="radio" name="lcol" id="lc-p" class="lr" checked><input type="radio" name="lcol" id="lc-t" class="lr"><input type="radio" name="lopt" id="lo-a" class="lr" checked><input type="radio" name="lopt" id="lo-o" class="lr"><input type="radio" name="lview" id="lv-p" class="lr" checked><input type="radio" name="lview" id="lv-s" class="lr"><input type="radio" name="ldet" id="ld-l" class="lr" checked><input type="radio" name="ldet" id="ld-d" class="lr"><input type="radio" name="lrank" id="rk-t" class="lr" checked><input type="radio" name="lrank" id="rk-g" class="lr">'+wr+f'<div class="posh"><b id="muh">Matchups</b><span id="mlive" class="mlive" data-w="{W}" hidden></span>{dd}</div>'+fut+cur+hist+'</section>')
# team names in the game boxes: the largest size (up to 16px) that fits each half, re-fitted when a week is shown or the width changes
sec+=('<script>(function(){function fit(){document.querySelectorAll(".g4 .gn").forEach(function(el){if(!el.clientWidth)return;'
      'if(el.dataset.fw==el.clientWidth)return;el.dataset.fw=el.clientWidth;el.style.fontSize="";var f=parseFloat(getComputedStyle(el).fontSize);'
      'var rg=document.createRange();rg.selectNodeContents(el);while(rg.getBoundingClientRect().width>el.clientWidth-0.5&&f>11){f-=0.5;el.style.fontSize=f+"px"}})}'
      'fit();document.addEventListener("change",function(){requestAnimationFrame(fit)});window.addEventListener("resize",function(){requestAnimationFrame(fit)});'
      'if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){document.querySelectorAll(".g4 .gn").forEach(function(el){el.dataset.fw=""});fit()})})()</script>')
css+=''.join(f'#mw-{w}:checked~.posh .wsv-{w}{{display:inline}}#mw-{w}:checked~.mwx-{w}{{display:block}}@media (min-width:1100px){{#mw-{w}:checked~.mwx-{w}{{display:grid}}}}#mw-{w}:checked~.posh label[for="mw-{w}"]{{background:var(--chalk);color:var(--ink)}}#mw-{w}:checked~.posh label[for="mw-{w}"] i{{color:inherit}}' for w in range(1,WM+1))
sec+=fcfit('.mux','__fcfM')
# WP-3: the pre-game sim figures leave once a game has started (mstd on the picker label and the card, from the build (_gst) or
# from live.js on a poll); the SIM SUB row (WP-3b) and its fitter
css+=('.g4.mstd .g4sim{display:none}.mcard.mstd .msim{display:none}'
      # SIM SUB row (WP-3b): the on-bye list's .mbl / .mbr declarations (new_head.html), pairs 6px apart, line 2 = .mprev's size and colour
      '.mcmp .mss>span{font-weight:400}.mcmp .mss .mbl{gap:6px}.mcmp .mss .msp{display:flex;flex-direction:column;gap:2px;min-width:0}'
      '.mcmp .mss .mbl.msr .msp{align-items:flex-end}.mcmp .mss .mbr,.mcmp .mss .msf,.mcmp .mss>em{white-space:nowrap}'
      '.mcmp .mss .msf{display:block;font-size:12.5px;color:var(--steel);line-height:1.2}')
sec+=('<script>(function(){var r=document.createRange();'
      'function rr(e){r.selectNodeContents(e);return r.getBoundingClientRect()}'
      'function lines(e){r.selectNodeContents(e);var t={};[].forEach.call(r.getClientRects(),function(x){if(x.width>.5)t[Math.round(x.top)]=1});return Object.keys(t).length}'
      'function chk(w){var em=w.querySelector(":scope>em"),L=rr(em),S=w.querySelectorAll(":scope>span"),g=1e9,ok=true;'
      '[].forEach.call(S,function(sp,k){var b=sp.getBoundingClientRect();sp.querySelectorAll(".mbr,.msf").forEach(function(l){var a=rr(l),t=l.classList.contains("mbr")?l.lastElementChild:l;'
      'if(lines(t)>1||a.right>b.right+.05||a.left<b.left-.05)ok=false;g=Math.min(g,k?a.left-L.right:L.left-a.right)})});return [ok&&g>=12,g]}'
      'function f(){var R=[];[].forEach.call(document.querySelectorAll(".mux .mss"),function(w){if(!w.offsetParent)return;var c=0,x;'
      'var B=w.querySelectorAll(".mbr"),F=w.querySelectorAll(".msf"),z=function(v){B.forEach(function(e){v?e.style.setProperty("font-size",v+"px","important"):e.style.removeProperty("font-size")});F.forEach(function(e){v?e.style.setProperty("font-size",Math.max(11,v-1.5)+"px","important"):e.style.removeProperty("font-size")})};z(0);var px=0;'
      'for(;c<2;c++){w.querySelectorAll(".mfn").forEach(function(n){n.textContent=n.getAttribute(c?"data-u":"data-f")});x=chk(w);if(x[0])break}'
      'if(c>1){for(px=13.5;px>=11;px-=.5){z(px);x=chk(w);if(x[0])break}if(px<11)px=11}'   # last step, both lines down to the 11px floor (line 2 1.5px under line 1)
      'R.push([w.closest(".mcard").querySelector(".mch").textContent,c>1?"u":c?"u":"f",px?px+"px":"full size",x[0]?"ok":"STILL OVER",Math.round(x[1]*100)/100])});window.__mss=R}'
      'f();["change","panebuilt"].forEach(function(n){document.addEventListener(n,function(){requestAnimationFrame(f)})});'
      'window.addEventListener("resize",function(){requestAnimationFrame(f)});if(document.fonts&&document.fonts.ready)document.fonts.ready.then(f)})()</script>')   # MU-15 B / MU-15b: the card-name rule on every Matchups card (full -> short form -> shrink to 11px)
if POM:   # MU-15b: round strips in the picker (the Bench strip .msh.lbh, the look's sub-header); spacing: _STRIPCSS
    css+=_STRIPCSS
    sec+=('<script>(function(){function f(){var S=[].filter.call(document.querySelectorAll(".mux .mpk>.msh.mpg"),function(x){return x.offsetParent&&x.querySelector("small.mpb")});'
        'S.forEach(function(x){var s=x.querySelector("small.mpb");s.textContent=s.dataset.f});'
        'var o=S.filter(function(x){var s=x.querySelector("small.mpb"),i=x.querySelector("i");return i.getBoundingClientRect().width<11.99||s.getBoundingClientRect().right>x.getBoundingClientRect().right-parseFloat(getComputedStyle(x).paddingRight)+.05});'
        'o.forEach(function(x){var s=x.querySelector("small.mpb");s.textContent=s.dataset.ab});window.__mpb=S.map(function(x){var s=x.querySelector("small.mpb");return [s.textContent,x.querySelector("i").getBoundingClientRect().width]})}'
        'f();document.addEventListener("change",function(){requestAnimationFrame(f)});document.addEventListener("panebuilt",function(){requestAnimationFrame(f)});'
        'window.addEventListener("resize",function(){requestAnimationFrame(f)});if(document.fonts&&document.fonts.ready)document.fonts.ready.then(f)})()</script>')
    css+='.mux .hrk>.ch.psd{margin-left:4px}'   # the finished playoff card's seed tile sits where the Playoffs card's does (global .ch margin; Matchups' .mux .ch zeroes it)
# Slate figures (SO-1, 2026-12-04; DESIGN.md §6 "Slate view figures"). Side bearings (em, first / last character of a figure; --br includes
# letter-spacing) of Barlow Condensed 700 / 600 tabular figures (read from the font file's tnum glyphs) and IBM Plex Sans 500 parentheses:
# position:relative offsets put every figure's ink on its slot edge (layout and row heights unchanged). retro/theme.css restates them for
# Martian Mono (BBP).
css+='.lsv>.slx>.mcr.slh>span .slv[data-l="0"]{--bl:0.045}.lsv>.slx>.mcr.slh>span .slv[data-r="0"]{--br:0.046}.lsv>.slx>.mcr.slh>span .slv[data-l="1"]{--bl:0.067}.lsv>.slx>.mcr.slh>span .slv[data-r="1"]{--br:0.129}.lsv>.slx>.mcr.slh>span .slv[data-l="2"]{--bl:0.046}.lsv>.slx>.mcr.slh>span .slv[data-r="2"]{--br:0.038}.lsv>.slx>.mcr.slh>span .slv[data-l="3"]{--bl:0.044}.lsv>.slx>.mcr.slh>span .slv[data-r="3"]{--br:0.054}.lsv>.slx>.mcr.slh>span .slv[data-l="4"]{--bl:0.019}.lsv>.slx>.mcr.slh>span .slv[data-r="4"]{--br:0.019}.lsv>.slx>.mcr.slh>span .slv[data-l="5"]{--bl:0.053}.lsv>.slx>.mcr.slh>span .slv[data-r="5"]{--br:0.043}.lsv>.slx>.mcr.slh>span .slv[data-l="6"]{--bl:0.052}.lsv>.slx>.mcr.slh>span .slv[data-r="6"]{--br:0.043}.lsv>.slx>.mcr.slh>span .slv[data-l="7"]{--bl:0.045}.lsv>.slx>.mcr.slh>span .slv[data-r="7"]{--br:0.043}.lsv>.slx>.mcr.slh>span .slv[data-l="8"]{--bl:0.05}.lsv>.slx>.mcr.slh>span .slv[data-r="8"]{--br:0.051}.lsv>.slx>.mcr.slh>span .slv[data-l="9"]{--bl:0.039}.lsv>.slx>.mcr.slh>span .slv[data-r="9"]{--br:0.055}.lsv>.slx>.mcr.slh>span .slv[data-l="-"]{--bl:0.024}.lsv>.slx>.mcr.slh>span .slv[data-r="-"]{--br:0.024}.lsv>.slx>.mcr.slh>span .slv[data-l="–"]{--bl:0.024}.lsv>.slx>.mcr.slh>span .slv[data-r="–"]{--br:0.023}.lsv>.slx>.mcr.slh>span .slv[data-l="+"]{--bl:0.024}.lsv>.slx>.mcr.slh>span .slv[data-r="+"]{--br:0.023}.lsv>.slx>.mcr.slh>span .slv[data-l="−"]{--bl:0.024}.lsv>.slx>.mcr.slh>span .slv[data-r="−"]{--br:0.023}.lsv>.slx>.mcr.slh>span .slv[data-l="±"]{--bl:0.024}.lsv>.slx>.mcr.slh>span .slv[data-r="±"]{--br:0.023}.lsv>.slx>.mcr.slc>span .slv[data-l="0"]{--bl:0.046}.lsv>.slx>.mcr.slc>span .slv[data-r="0"]{--br:0.046}.lsv>.slx>.mcr.slc>span .slv[data-l="1"]{--bl:0.066}.lsv>.slx>.mcr.slc>span .slv[data-r="1"]{--br:0.132}.lsv>.slx>.mcr.slc>span .slv[data-l="2"]{--bl:0.048}.lsv>.slx>.mcr.slc>span .slv[data-r="2"]{--br:0.038}.lsv>.slx>.mcr.slc>span .slv[data-l="3"]{--bl:0.044}.lsv>.slx>.mcr.slc>span .slv[data-r="3"]{--br:0.057}.lsv>.slx>.mcr.slc>span .slv[data-l="4"]{--bl:0.023}.lsv>.slx>.mcr.slc>span .slv[data-r="4"]{--br:0.022}.lsv>.slx>.mcr.slc>span .slv[data-l="5"]{--bl:0.057}.lsv>.slx>.mcr.slc>span .slv[data-r="5"]{--br:0.044}.lsv>.slx>.mcr.slc>span .slv[data-l="6"]{--bl:0.056}.lsv>.slx>.mcr.slc>span .slv[data-r="6"]{--br:0.044}.lsv>.slx>.mcr.slc>span .slv[data-l="7"]{--bl:0.046}.lsv>.slx>.mcr.slc>span .slv[data-r="7"]{--br:0.043}.lsv>.slx>.mcr.slc>span .slv[data-l="8"]{--bl:0.052}.lsv>.slx>.mcr.slc>span .slv[data-r="8"]{--br:0.052}.lsv>.slx>.mcr.slc>span .slv[data-l="9"]{--bl:0.039}.lsv>.slx>.mcr.slc>span .slv[data-r="9"]{--br:0.058}.lsv>.slx>.mcr.slc>span .slv[data-l="-"]{--bl:0.027}.lsv>.slx>.mcr.slc>span .slv[data-r="-"]{--br:0.027}.lsv>.slx>.mcr.slc>span .slv[data-l="–"]{--bl:0.027}.lsv>.slx>.mcr.slc>span .slv[data-r="–"]{--br:0.026}.lsv>.slx>.mcr.slc>span .slv[data-l="+"]{--bl:0.027}.lsv>.slx>.mcr.slc>span .slv[data-r="+"]{--br:0.026}.lsv>.slx>.mcr.slc>span .slv[data-l="−"]{--bl:0.027}.lsv>.slx>.mcr.slc>span .slv[data-r="−"]{--br:0.026}.lsv>.slx>.mcr.slc>span .slv[data-l="±"]{--bl:0.027}.lsv>.slx>.mcr.slc>span .slv[data-r="±"]{--br:0.026}.lsv>.slx>.mcr>span .dlt[data-l="0"]{--bl:0.045}.lsv>.slx>.mcr>span .dlt[data-r="0"]{--br:0.046}.lsv>.slx>.mcr>span .dlt[data-l="1"]{--bl:0.067}.lsv>.slx>.mcr>span .dlt[data-r="1"]{--br:0.129}.lsv>.slx>.mcr>span .dlt[data-l="2"]{--bl:0.046}.lsv>.slx>.mcr>span .dlt[data-r="2"]{--br:0.038}.lsv>.slx>.mcr>span .dlt[data-l="3"]{--bl:0.044}.lsv>.slx>.mcr>span .dlt[data-r="3"]{--br:0.054}.lsv>.slx>.mcr>span .dlt[data-l="4"]{--bl:0.019}.lsv>.slx>.mcr>span .dlt[data-r="4"]{--br:0.019}.lsv>.slx>.mcr>span .dlt[data-l="5"]{--bl:0.053}.lsv>.slx>.mcr>span .dlt[data-r="5"]{--br:0.043}.lsv>.slx>.mcr>span .dlt[data-l="6"]{--bl:0.052}.lsv>.slx>.mcr>span .dlt[data-r="6"]{--br:0.043}.lsv>.slx>.mcr>span .dlt[data-l="7"]{--bl:0.045}.lsv>.slx>.mcr>span .dlt[data-r="7"]{--br:0.043}.lsv>.slx>.mcr>span .dlt[data-l="8"]{--bl:0.05}.lsv>.slx>.mcr>span .dlt[data-r="8"]{--br:0.051}.lsv>.slx>.mcr>span .dlt[data-l="9"]{--bl:0.039}.lsv>.slx>.mcr>span .dlt[data-r="9"]{--br:0.055}.lsv>.slx>.mcr>span .dlt[data-l="-"]{--bl:0.024}.lsv>.slx>.mcr>span .dlt[data-r="-"]{--br:0.024}.lsv>.slx>.mcr>span .dlt[data-l="–"]{--bl:0.024}.lsv>.slx>.mcr>span .dlt[data-r="–"]{--br:0.023}.lsv>.slx>.mcr>span .dlt[data-l="+"]{--bl:0.024}.lsv>.slx>.mcr>span .dlt[data-r="+"]{--br:0.023}.lsv>.slx>.mcr>span .dlt[data-l="−"]{--bl:0.024}.lsv>.slx>.mcr>span .dlt[data-r="−"]{--br:0.023}.lsv>.slx>.mcr>span .dlt[data-l="±"]{--bl:0.024}.lsv>.slx>.mcr>span .dlt[data-r="±"]{--br:0.023}.lsv>.slx>.mcr>span small{--bl:0.0625;--br:0.0547}'
css+=('.lsv>.slx>.mcr:is(.slh,.slc){--sl-gap:30.47px;--sl-gap-min:10.35px;'   # min = 12px of ink (12 - 1.65): fallback a, taken by the grid only where a card needs the room (360P; YILM also 956L)
      # label-column spacer = the Points band's figure-to-label ink gap on its tighter side (32.12px, YILM 402P / 440P / 1440) minus the widest label's ink inset in its column (1.65px: first-glyph bearing + the .1em padding)
      'grid-template-columns:1fr minmax(var(--sl-gap-min),var(--sl-gap)) auto minmax(var(--sl-gap-min),var(--sl-gap)) 1fr!important}'
      '@media (max-width:440px){.lsv>.slx>.mcr:is(.slh,.slc){--sl-gap:22.47px}}'   # phone step: the band's tighter-side gap at that width (24.12px)
      '.lsv>.slx>.mcr:is(.slh,.slc)>span:first-of-type{grid-area:1/1;white-space:nowrap;text-align:right}'
      '.lsv>.slx>.mcr:is(.slh,.slc)>span:last-of-type{grid-area:1/5;white-space:nowrap;text-align:left}'
      '.lsv>.slx>.mcr:is(.slh,.slc)>em{grid-area:1/3;padding:0 0 0 .1em;white-space:nowrap}'   # left padding = the label's letter-spacing (new_head.html .mcr em): its trailing spacing no longer pulls the ink off the column centre
      '.lsv>.slx>.mcr:is(.slh,.slc)>em::before{content:"Running total"}.lsv>.slx>.mcr:is(.slh,.slc)>em::after{content:"Needs over proj"}'   # one label column: the widest of the three labels
      '.lsv>.slx>.mcr:is(.slh,.slc)>em::before,.lsv>.slx>.mcr:is(.slh,.slc)>em::after{display:block;height:0;overflow:hidden;visibility:hidden}'
      '.lsv>.slx>.mcr.sltw>b.slw{grid-area:1/1;visibility:hidden;white-space:nowrap;font-family:var(--display);font-weight:600;font-size:14px;font-variant-numeric:tabular-nums}'   # = .slc>span (new_head.html)
      '.lsv>.slx>.mcr.sltw>b.slw+b.slw{grid-area:1/5}.lsv>.slx>.mcr.sltw>b.slw .sq{vertical-align:top}'
      '.lsv>.slx>.mcr :is(.slv,.sq){font-style:normal}'
      '.lsv>.slx>.mcr .sq{display:inline-block;position:relative}'
      '.lsv>.slx>.mcr .sq::before{content:attr(data-w);display:block;height:0;overflow:hidden;visibility:hidden;white-space:pre}'
      '.lsv>.slx>.mcr .dlt.sq:empty,.lsv>.slx>.mcr small.sq:empty{vertical-align:top}'
      '.lsv>.slx>.mcr.slh .sqo::before{font-size:14px;font-weight:600}.lsv>.slx>.mcr.slc .sqo::before{font-size:18px;font-weight:700}'   # the other row's figure font (new_head.html .slc>span / .slh>span)
      '.lsv>.slx>.mcr:is(.slh,.slc)>:is(span:first-of-type,b.slw) :is(.dlt,small.sq){margin:0 5px 0 0}'
      '.lsv>.slx>.mcr:is(.slh,.slc)>span:last-of-type :is(.dlt,small.sq){margin:0 0 0 5px}.lsv>.slx>.mcr.sltw>span .dlt{margin:0}'
      '.lsv>.slx>.mcr:is(.slh,.slc)>span:first-of-type .sq{text-align:right}.lsv>.slx>.mcr:is(.slh,.slc)>span:first-of-type .dlt.sq{text-align:left}'
      '.lsv>.slx>.mcr:is(.slh,.slc)>span:last-of-type .sq{text-align:left}.lsv>.slx>.mcr:is(.slh,.slc)>span:last-of-type .dlt.sq{text-align:right}'
      '.lsv>.slx>.mcr:is(.slh,.slc)>span .dlt{position:relative}'
      '@media (max-width:440px){.lsv>.slx[data-sw]>.mcr:is(.slh,.slc)>:is(span:first-of-type,b.slw) .dlt{margin-right:.2em}.lsv>.slx[data-sw]>.mcr:is(.slh,.slc)>span:last-of-type .dlt{margin-left:.2em}}'   # fallback b, widest cards at the phone step: change to projection = the change font's word space (Barlow Condensed .2em) instead of 5px
      '.lsv>.slx>.mcr:is(.slh,.slc)>span:first-of-type :is(.slv,small){left:calc(var(--br,0)*1em)}.lsv>.slx>.mcr:is(.slh,.slc)>span:last-of-type :is(.slv,small){left:calc(var(--bl,0)*-1em)}'
      '.lsv>.slx>.mcr:is(.slh,.slc):not(.sltw)>span:first-of-type .dlt{left:calc(var(--bl,0)*-1em)}.lsv>.slx>.mcr:is(.slh,.slc):not(.sltw)>span:last-of-type .dlt{left:calc(var(--br,0)*1em)}'
      '.lsv>.slx>.mcr.sltw>span:first-of-type .dlt{left:calc(var(--br,0)*1em)}.lsv>.slx>.mcr.sltw>span:last-of-type .dlt{left:calc(var(--bl,0)*-1em)}')
css+=('.mup>.mcard{margin-top:20px}.mup>.lus{margin-top:4px}'
     '.mpk{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px;margin:0 0 12px}.mpk label:last-child:nth-child(odd){grid-column:1/-1;justify-self:center;width:calc(50% - 2.5px)}'
      '.mop .mrc{font-style:normal;flex:none;color:var(--steel);font-size:.86em;font-variant-numeric:tabular-nums;margin-left:6px}'
      '.msc .mdf{font-style:normal;margin-left:8px;font-weight:600;font-variant-numeric:tabular-nums}.msc .mdf.w{color:var(--win)}.msc .mdf.l{color:var(--loss)}'
      '.mpk label{display:flex;flex-direction:column;gap:4px;padding:7px 9px;box-sizing:border-box;border-radius:6px;border:1px solid var(--line);background:var(--ink);cursor:pointer;'
      'font-family:var(--display);font-weight:700;font-size:13.5px;letter-spacing:.03em;text-transform:uppercase;color:var(--label);white-space:nowrap;min-width:0}'
      '.mpk .pr2{display:grid;grid-template-columns:1.3em minmax(0,1fr) auto auto 3.1em;align-items:center;gap:5px;min-width:0;line-height:1.15}'
      '.mpk .prc{color:var(--steel);font-weight:600;font-size:.86em;font-variant-numeric:tabular-nums;letter-spacing:0}'
      '.mpk .pr2>b{min-width:0;overflow:hidden;text-overflow:ellipsis;font-weight:700}'
      '.mpk .dv{display:block;height:1px;background:currentColor;opacity:.15;margin:0 0 0 calc(1.3em + 5px)}'
      '.mpk .mrk{font-style:normal;text-align:right;color:var(--steel);font-variant-numeric:tabular-nums}'
      '.mpk .mrk.gold{color:#e8c15a}.mpk .mrk.g{color:var(--win)}.mpk .mrk.b{color:#ff8a9a}'
      '.mpk .stk{font-style:normal;font-size:10.5px;letter-spacing:0;display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;width:2.5em;height:1.6em;padding:0 0 1.5px;border-radius:3px;line-height:1}'
      '.mpk .stk.w{color:var(--win);background:rgba(63,214,155,.12)}.mpk .stk.l{color:var(--loss);background:rgba(255,93,115,.12)}'
      '.mpk .sc{text-align:right;font-variant-numeric:tabular-nums;color:var(--label)}.mpk .fin .sc{color:var(--steel)}.mpk .fin .sc.hi{color:var(--chalk)}'
      '.mpk .pr2>b{color:var(--chalk)}.mpk .sc{color:var(--chalk)}.mpk .fin .sc{color:var(--steel)}.mpk .fin .sc.hi{color:var(--chalk)}'
      '.mpk label{transition:background-color .15s,border-color .15s}'
      '.mpk .nf{display:none}'
      '@media(max-width:449px){.mpk label{font-size:12.5px;letter-spacing:.01em}.mpk .pr2{grid-template-columns:1.1em minmax(0,1fr) auto auto 2.7em;gap:3px}.mpk .dv{margin-left:calc(1.2em + 3px)}}'
      '@media(max-width:399px){.mpk label{padding:7px 6px;font-size:12px;letter-spacing:0}}@media(max-width:389px){.mpk label{font-size:11.5px;letter-spacing:0}.mpk .pr2{gap:2px}}@media(max-width:374px){.mpk label{font-size:10.5px;letter-spacing:0;padding:7px 5px}.mpk .pr2{grid-template-columns:1em minmax(0,1fr) auto auto 2.55em}.mpk .pr2{gap:4px}}'
      +'')
css+=('.mcr em .hrt{display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;height:1.6em;font-family:var(--display);font-weight:700;font-size:inherit;letter-spacing:.08em;line-height:1;padding:0 calc(6.5px - .08em) 1.75px 6px;border-radius:4px;font-style:normal;vertical-align:middle}'
      '.mcr em .hrt-h{background:rgba(63,214,155,.14);color:#7fdcb6;box-shadow:inset 0 0 0 1px rgba(63,214,155,.5)}'
      '.mcr em .hrt-r{background:rgba(150,160,255,.13);color:#b9c1ff;box-shadow:inset 0 0 0 1px rgba(150,160,255,.5)}'
      '.mcr .hrd{font-style:normal;margin:0 6px;opacity:.6}'
      '.hrv-o{display:none}#lo-o:checked~.mwx .hrv-a{display:none}#lo-o:checked~.mwx .hrv-o{display:inline}'
      '.mcr .hrn{font-weight:500;color:var(--steel)}.mcr .hrn.hi{font-weight:700;color:var(--chalk)}')
css+=('.cr.lu .cn .hab{position:absolute;top:-8px;bottom:-8px;width:14px;box-sizing:border-box;border-radius:4px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-style:normal;pointer-events:none}'
      '.cr.lu .cn.a .hab{right:0}.cr.lu .cn.b .hab{left:0}'
      '.cr.lu .cn .hab span{display:block;font-family:var(--display);font-weight:700;font-size:10.5px;line-height:10px;height:10px;text-align:center}'
      '.cr.lu .cn .hab.hab-h{background:rgba(63,214,155,.14);color:#7fdcb6;box-shadow:inset 0 0 0 1px rgba(63,214,155,.5)}'
      '.cr.lu .cn .hab.hab-r{background:rgba(150,160,255,.13);color:#b9c1ff;box-shadow:inset 0 0 0 1px rgba(150,160,255,.5)}'
      '.cr.lu:has(.sln) .cn .hab{bottom:-4px}'
      '.cr.lu .cn.a.hbx .cnm{padding-right:15px}.cr.lu .cn.b.hbx .cnm{padding-left:15px}')
css+=('.hat{display:inline-block;min-width:14px;box-sizing:border-box;text-align:center;font-style:normal;font-family:var(--display);font-weight:700;font-size:11px;line-height:1;padding:2px 2px 1.5px;border-radius:3px;margin-right:2px;vertical-align:1px}'
      '.hat.h{color:#7fdcb6;background:rgba(63,214,155,.13);box-shadow:inset 0 0 0 1px rgba(63,214,155,.4)}'
      '.hat.r{color:#b3bcff;background:rgba(150,160,255,.12);box-shadow:inset 0 0 0 1px rgba(150,160,255,.38)}')
css+=('#lc-p:checked~.mwx .lcw label[for="lc-p"],#lc-t:checked~.mwx .lcw label[for="lc-t"]{background:var(--chalk);color:var(--ink)}'+team_tiles('#lc-t:checked~.mwx'))
css+=('.mug.muc label>span{white-space:nowrap!important}@media(max-width:419px){.muc label>span{letter-spacing:.02em!important}.mug.muc label{padding-inline:2px!important}}'
      '.muc .mrk{display:inline-block;margin-right:4px;text-align:right;font-style:normal;'
      'font-family:var(--display);font-weight:700;font-size:inherit;letter-spacing:0;color:var(--steel);font-variant-numeric:tabular-nums}'
      '.muc .mrk.gold{color:#e8c15a}.muc .mrk.g{color:var(--win)}.muc .mrk.b{color:#ff8a9a}'
      +''.join(f'#mu-{i}:checked~.muc label[for="mu-{i}"] .mrk{{color:var(--ink);opacity:.55}}' for i in range(lg.N//2)))
# picker: one card per game at about Sleeper's height, two mirrored halves
css+=('.mpk{grid-template-columns:1fr!important;gap:8px}.mpk label:last-child:nth-child(odd){grid-column:auto;justify-self:stretch;width:auto}'
      '.mpk label.g4{position:relative;display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);column-gap:6px;align-items:start;padding:11px 10px 10px;'
      'font-size:15px;letter-spacing:.02em;min-height:92px;box-sizing:border-box}'
      '.g4 .g4m{align-self:stretch;display:flex;flex-direction:column;align-items:center}'
      '.g4 .g4vs{margin:auto 0;width:28px!important;height:28px;font-style:normal;display:grid;place-items:center;width:30px;height:28px;border-radius:7px;background:var(--ink);box-shadow:inset 0 0 0 1px var(--line);'
      'font-family:var(--display);font-weight:700;font-size:12px;letter-spacing:.06em;color:var(--text-dim)}'
      '.g4 .g4sim{display:flex;flex-direction:column;align-items:center;gap:2px;line-height:1;font-family:var(--display);font-weight:700;font-size:11.5px;color:var(--label);font-variant-numeric:tabular-nums;white-space:nowrap}'
      '.g4 .g4sim small{font-size:9.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--text-dim)}.g4 .g4sim b{font-weight:700;white-space:nowrap}.g4 .g4sim i{font-style:normal;margin:0 1px;color:var(--text-dim)}'
      '.g4 .gs{display:flex;flex-direction:column;min-width:0}'
      '.g4 .g4t{display:grid;grid-template-columns:auto minmax(0,1fr) auto auto;grid-template-areas:"av . o sc" "av sd sd pj";column-gap:4px;row-gap:2px;align-items:baseline;min-height:34px;line-height:1}'
      '.g4 .gr .g4t{grid-template-areas:"sc o . av" "pj sd sd av";grid-template-columns:auto auto minmax(0,1fr) auto}'
      '.g4 .g4a{grid-area:av;align-self:center}.g4 .g4t .gsd{grid-area:sd;justify-self:start;align-self:end}.g4 .gr .g4t .gsd{justify-self:end}.g4 .g4o{grid-area:o;justify-self:end}.g4 .gr .g4o{justify-self:start}.g4 .g4t .sc{grid-area:sc;justify-self:end}.g4 .gr .g4t .sc{justify-self:start}'
      '.g4 .g4w{display:flex;align-items:center;gap:7px;margin:5px 0 6px}.g4 .gr .g4w{flex-direction:row-reverse}.g4 .g4w .g4b{flex:1;margin:0}.g4 .g4p{flex:none;line-height:1;padding:0}.g4 .g4t .gpj{grid-area:pj;justify-self:end}.g4 .gr .g4t .gpj{justify-self:start}'
      '.g4 .g4o{font-family:var(--body);font-weight:500;font-size:11.5px;color:var(--text-dim);font-variant-numeric:tabular-nums;white-space:nowrap;line-height:1}'
      '.g4 .gpj.fz{font-family:var(--display);font-weight:700;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--steel)}'
      '.g4 .gsp{flex:1}'
      '.g4 .g4a{width:32px;height:32px;flex:none;align-self:center}'
      '.g4 .g4p{font-family:var(--display);font-weight:700;font-size:12.5px;letter-spacing:.04em;white-space:nowrap;padding-bottom:1px}'
      '.g4 .g4p.w{color:var(--win)}.g4 .g4p.l{color:#ff8a9a}.g4 .g4p.e{color:var(--steel)}'
      '.g4 .g4s{display:flex;flex-direction:column;align-items:flex-end;gap:1px;line-height:1}.g4 .gr .g4s{align-items:flex-start}'
      '.g4 .sc{font-size:19px;font-variant-numeric:tabular-nums;color:var(--chalk)}.g4 .g4t>*{flex-shrink:0}.g4 .gsp{flex:1 1 0;min-width:0}.g4.fin .sc{color:var(--steel)}.g4.fin .sc.hi{color:var(--chalk)}'
      '.g4 .gpj{font-family:var(--body);font-weight:500;font-size:12px;letter-spacing:0;color:var(--text-dim);font-variant-numeric:tabular-nums}'
      '.g4 .g4b{display:block;height:5px;margin:7px 0 8px;min-width:0;border-radius:2px;background:var(--line);overflow:hidden}.g4 .gr .g4b{display:flex;justify-content:flex-end}'
      '.g4 .g4b i{display:block;height:100%;border-radius:2px;background:var(--steel)}.g4 .g4b i.w{background:var(--win)}.g4 .g4b i.l{background:#ff8a9a}'
      '.g4.fin .g4b i.l{opacity:.55}'
      '.g4 .gn{display:block;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:700;font-size:17px;line-height:20px;height:20px;color:var(--chalk)}.g4 .gr .gn{text-align:right}'
      '.g4 .gb{display:flex;align-items:center;gap:5px;margin-top:6px;min-width:0;line-height:1;font-family:var(--body);font-weight:500;font-size:12px;letter-spacing:0;text-transform:none;color:var(--steel)}'
      '.g4 .gr .gb{flex-direction:row-reverse}'
      '.g4 .grc{flex:none;font-size:14px;font-weight:600;color:var(--label);font-variant-numeric:tabular-nums}'
      '.g4 .stk{flex:none;width:24px;height:18px;font-size:10.5px}'
      '.g4 .gfm{display:inline-flex;gap:2px;flex:none}.g4 .gr .gfm{flex-direction:row-reverse}'
      '.g4 .gfm .fm{display:block;width:6px;height:6px;border-radius:1.5px;background:var(--neutral-bar)}.g4 .gfm .fm.w{background:var(--win)}.g4 .gfm .fm.l{background:var(--loss)}'
      '.g4 .gsd{flex:none;display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;min-width:24px;height:18px;padding:0 3px 1px;border-radius:3px;'
      'font-style:normal;font-family:var(--display);font-weight:600;font-size:11px;font-variant-numeric:tabular-nums;background:var(--line);color:var(--steel)}'
      '.g4 .gsd.gold{color:#e8c15a;background:rgba(232,193,90,.14)}.g4 .gsd.g{color:var(--win);background:rgba(63,214,155,.12)}.g4 .gsd.b{color:#ff8a9a;background:rgba(255,93,115,.12)}'
      '@media(max-width:384px){.mpk label.g4{padding:10px 8px 9px;column-gap:5px}.g4 .g4vs{width:26px}.g4 .gn{font-size:15px}.g4 .sc{font-size:17.5px}.g4 .g4a{width:26px;height:26px}.g4 .g4t{column-gap:3px}.g4 .g4o{font-size:10.5px}.g4 .g4p{font-size:11.5px}.g4 .gfm{display:none}}')
if SGX:   # SG-1 side game: lineup stays Actual (no Optimal), the owner label (third line of a row), the tile's owners line
    css+=('#lo-o:checked~.mwx .xgm .lus-a{display:block}'
          # SG-1c: the owner line = a second game line, 2px nearer (19px block: 4px column gap - 2px + 17px line); each points cell is a real
          # cell's height at the row's foot (margin-top 19px), so its figures keep the real rows' places and offset from the last line
          '.xgm .cr.lu .cnm>small.xgo{flex:none;white-space:nowrap;margin-top:-2px}.xgm .cr.lu .cnm>small.xgo .xgh{visibility:hidden}'
          '.xgm .cr.lu .cv>.fs{margin-top:19px}'
          '.xgm .cr.lu .cnm>small.xgo .gwhen{color:var(--text-dim)!important}'
          '.g4.xgt .xgow{min-width:0;white-space:nowrap}'
          # SG-1b: tile = the real tile's rows (hidden seed and streak boxes); the avatar slot holds the side's three pictures
          '.xgm .lctl>.lgx{visibility:hidden}'   # SG-1b: the Lineup switch's slot kept empty (a hidden copy holds the column's width, as on a real lineup)
          '.g4.xgt .xgph{visibility:hidden}.g4.xgt .gb .stk.xgph{width:0!important;padding:0;margin:0;overflow:hidden}'
          '.g4.xgt .xgav{position:relative;display:block}.g4.xgt .xgav>.av{position:absolute;width:62.5%;height:62.5%}'
          '.g4.xgt .xgav>.av:nth-child(1){left:0;top:0}.g4.xgt .xgav>.av:nth-child(2){right:0;top:0}.g4.xgt .xgav>.av:nth-child(3){left:18.75%;bottom:0}'
          # SG-1b: card Teams row (one ruled row; names 14px, 4px apart)
          '.xgm .mcr.xgtm .xgtl{display:flex;flex-direction:column;gap:4px}.xgm .mcr.xgtm>span:last-of-type .xgtl{align-items:flex-end}'
          '.xgm .mcr.xgtm .xgtl>b{font-weight:inherit;font-size:14px;line-height:1.15;white-space:nowrap}'
          '')
if __name__=='__main__':needchk(sec,'Matchups')   # once per build (po_build imports this file)
open(P+'mu_section.html','w',encoding='utf-8').write(sec);open(P+'mu_css.css','w',encoding='utf-8').write(css)
if __name__=='__main__':
    for a,b in games: print(a,'v',b,len(byes(a,W)),len(byes(b,W)))
