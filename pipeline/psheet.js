/* PLAYER SHEET (brief PS-4, 2026-12-16; MOCK). Identical file in both trackers; paper_build.py emits it with the sheet shell
   (paper_sheet.html), rebuild.py places both OUTSIDE the Paper Trail pane on the current season's page, so a player name on any tab
   opens the sheet without building Paper Trail. Data: window.PT when the page carries it (a past season's one-file page, or the Paper
   Trail chunk once built), else the content-hashed files named in window.PSF (h = Paper Trail's history, s = this season's game logs),
   fetched on the first open. History = the Paper Trail sheet body, unchanged (the code below is moved from paper_build.py as is,
   apart from show / hide / route / the in-sheet click handler). Stats = season tiles + week-by-week table.
   Entry points: any element with data-ps="<sleeper id>" (role=button, tabindex=0): click, Enter or Space opens the player on Stats.
   Hash: #<tab>/player/<id> (Stats; #paper-trail/player/<id> = History, as before), "/history" or "/stats" when the segment is not
   the tab's default; #<tab>/pick/<key> as before. The tab underneath and its scroll never change. */
(function(){
const S=document.querySelector('.pts');if(!S)return;
const C=S.querySelector('.psc'),RS=S.querySelector('#psv-s'),RH=S.querySelector('#psv-h'),SC=S.querySelector('.pssb');
const CANON={'tab-st':'standings','tab-mu':'matchups','tab-po':'playoffs','tab-sx':'stats','tab-lb':'leaderboards','tab-cm':'compare','tab-th':'team-hub','tab-ro':'rosters','tab-pl':'players','tab-wr':'the-wire','tab-df':'drafts','tab-pt':'paper-trail','tab-bt':'bets'};
const RX=/^#([a-z-]+)\/(pick|player)\/([^/]+)(?:\/(stats|history))?$/i;
const WIDE=window.matchMedia('(min-width:922px)');   // the measured side-by-side breakpoint (PS-4 report); below it the switch
const wide=()=>WIDE.matches&&S.classList.contains('pspl');
function base(){const t=document.querySelector('input[name=tab]:checked');return t&&CANON[t.id]||'standings'}
function hashOf(kind,id,tab){const b=base(),d=b==='paper-trail'?'h':'s';return '#'+b+'/'+kind+'/'+encodeURIComponent(id)+(kind==='player'&&tab&&tab!==d?(tab==='h'?'/history':'/stats'):'')}
let OPEN=null,API=null,READY=null,PT0=0,PERR=null,SDP=null,BX=null,PV=0;
// data: fetched once; a 404 (a page older than the deploy: its hashed files are gone) reloads the page once, as lazy.js does for panes
const j=u=>fetch(u).then(r=>{if(!r.ok){const e=new Error(r.status);e.st=r.status;throw e}return r.json()});
const sdl=()=>{const F=window.PSF||{};return SDP||(SDP=F.s?j(F.s).catch(e=>{SDP=null;throw e}):Promise.resolve(null))};
function load(){if(READY)return READY;const F=window.PSF||{};
 READY=Promise.all([window.PT?Promise.resolve(window.PT):F.h?j(F.h):Promise.reject(new Error('no history data')),sdl().catch(e=>{if(e.st===404)throw e;return null})])
  .then(([D,SD])=>API=init(D,SD)).catch(e=>{READY=null;if(e.st===404){try{if(!sessionStorage.getItem('dt-ps404')){sessionStorage.setItem('dt-ps404','1');location.reload()}}catch(_){}}throw e});return READY}
// loading / failure states (PS-4d, the on-demand tabs' pattern): after 300ms without data the sheet opens with its empty panel frames
// (no spinner); a failed fetch shows "Couldn't load. Tap to retry" (--text-dim); the close button and Esc work in both states
const ST0=S.querySelector('.ptst'),SS0=S.querySelector('.ptss'),SB0=S.querySelector('.ptsb'),XB=S.querySelector('.ptsx');
const esc0=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function shell(nm,body){ST0.innerHTML='<span class="ptsn">'+esc0(nm)+'</span>';SS0.innerHTML='';SB0.innerHTML='';C.hidden=true;S.classList.add('pspl');RS.checked=true;SC.innerHTML=body;
 if(S.hidden){S.hidden=false;document.documentElement.classList.add('ptlock')}S.dataset.pend='1';XB.focus({preventScroll:true})}
const frames='<section class="plp plps plpw" aria-busy="true"><div class="plh"><b>Season</b></div><div class="plsm">'+'<div class="plsc"><span class="plsl">Pts</span><span class="plsf"><b class="plsv">0</b></span></div>'.repeat(3)+'</div></section><section class="plp plpg plpw" aria-busy="true"><div class="plh"><b>Game log</b></div><div class="plgz0"></div></section>';
function pclose(){PT0++;if(!S.dataset.pend)return;delete S.dataset.pend;S.hidden=true;if(!document.querySelector('.pts:not([hidden])'))document.documentElement.classList.remove('ptlock');if(OPEN&&OPEN.focus)OPEN.focus({preventScroll:true})}
XB.addEventListener('click',()=>{if(S.dataset.pend)pclose()});
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&S.dataset.pend){ev.preventDefault();pclose()}});
function go(f,nm){const t=++PT0;let shown=false;const tm=setTimeout(()=>{if(t===PT0&&!API){shown=true;shell(nm,frames)}},300);
 return load().then(a=>{clearTimeout(tm);if(t===PT0&&f(a)===false)pclose()}).catch(e=>{clearTimeout(tm);if(t!==PT0)return;
  shell(nm,'<section class="plp plps plpf"><button type="button" class="plgr">Couldn’t load. Tap to retry</button></section>');
  SC.querySelector('.plgr').addEventListener('click',()=>go(f,nm),{once:true})})}
const lab=b=>b?(b.getAttribute('aria-label')||b.title||b.dataset.f||b.textContent||'').replace(/^Open /,'').trim():'';
window.PSH={open(kind,id,o){o=o||{};OPEN=o.from||document.activeElement;const nm=o.name||lab(o.from);return go(a=>a.show(kind,String(id),!!o.push,o.tab,nm),nm)},
 route(){return go(a=>a.route(),'')}};
// entry points (PS-4d): any element with data-ps="<sleeper id>" on a player's name. ONE delegated press handler on the document
// (click in the capture phase, so a row's own click action under the name never runs; Enter / Space on keydown); the names are
// role=button tabindex=0 spans: builders write the attributes, or only data-ps (the Playoffs first-load pane) and arm() adds role,
// tabindex and "Open <name>" when the element enters the page. No visual change at rest; focus ring in the sheet CSS.
document.addEventListener('click',ev=>{const b=ev.target.closest&&ev.target.closest('[data-ps]');if(!b||S.contains(b))return;ev.preventDefault();ev.stopPropagation();PSH.open('player',b.dataset.ps,{push:true,from:b})},true);
document.addEventListener('keydown',ev=>{if(ev.key!=='Enter'&&ev.key!==' ')return;const b=ev.target.closest&&ev.target.closest('[data-ps]');if(!b||S.contains(b))return;ev.preventDefault();ev.stopPropagation();PSH.open('player',b.dataset.ps,{push:true,from:b})},true);
function arm(r){const q=r.querySelectorAll?[...r.querySelectorAll('[data-ps]:not([tabindex])')]:[];if(r.matches&&r.matches('[data-ps]:not([tabindex])'))q.push(r);
 q.forEach(a1);if(r===document||r.closest&&r.closest('.ppx'))pb()}
function a1(e){e.setAttribute('role','button');e.tabIndex=0;const l=lab(e);if(l)e.setAttribute('aria-label','Open '+l)}
// PS-5: builder (.ppx) names get data-ps once in view: one stats-file match on title+pos+NFL team, else no button (build_site.py checks)
function pb(){const x=document.querySelector('.ppx');if(!x)return;
 if(!BX){if(!PV){PV=new IntersectionObserver(n=>{if(n.some(i=>i.isIntersecting)){PV.disconnect();sdl().then(d=>{if(!d)return;BX=new Map;
  for(const k in d.S){const v=d.S[k],y=v[0]+'|'+v[1]+'|'+v[2];BX.set(y,BX.has(y)?0:k)}pb()},()=>{PV=0})}});PV.observe(x)}return}
 x.querySelectorAll('.cn:not(.emp) .cnm>b>span[title]:not([data-ps])').forEach(e=>{const m=/\bp-(\w+) t-(\w+)/.exec(e.closest('.cn').querySelector('.pq')?.className),
  id=m&&BX.get(e.title+'|'+m[1].toUpperCase()+'|'+m[2]);if(id){e.dataset.ps=id;a1(e)}})}
arm(document);new MutationObserver(M=>{for(const m of M)for(const n of m.addedNodes)if(n.nodeType===1)arm(n)}).observe(document.documentElement,{childList:true,subtree:true});
function onHash(){if(RX.test(location.hash||'')||(API&&!S.hidden))PSH.route()}
addEventListener('popstate',onHash);addEventListener('hashchange',onHash);
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',onHash);else onHash();
function init(D,SD){
const T=D.T,MO=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const PC={QB:'#f7739c',RB:'#3ddcc1',WR:'#5ec6f4',TE:'#fca95c',K:'#c491ff',DEF:'#c98a72'};
const av=i=>{if(i<0)return '<i class="pav ptfa" aria-hidden="true"></i>';const r=typeof AVR!=='undefined'?AVR[T[i]]:null;return '<i class="pav'+(r?' av av-'+r:' nl')+'" aria-hidden="true"></i>'};
const nfl=t=>t?'<em class="nfl n-'+esc(t)+'"><span class="ct">'+esc(t)+'</span></em>':'';
const KN=k=>{const v=D.K[k];return v?v[0]+' R'+v[1]+' ('+T[v[2]]+')':k};
const refh=r=>{const c=r[0],v=r.slice(1);if(c==='p'){const p=D.P[v];return '<button type="button" class="ptr" data-p="'+esc(v)+'">'+esc(p?p[0]:v)+'</button>'}
 if(c==='k')return '<button type="button" class="ptr" data-k="'+esc(v)+'">'+esc(KN(v))+'</button>';if(c==='$')return '<span class="ptr0">$'+esc(v)+' FAAB</span>';return ''};
const lst=a=>a.length?a.join(', '):'nothing';
const dk={s:'Startup draft',r:'Rookie draft',i:'Sleeper import',p:'Supplemental draft',d:'Draft'};
// Trade step (2026-11-24, brief PT-1e; Nicklaus chose V2): no "Traded to" / "From" lines; the row's logo slot holds the
// swap badge (.ptswb, Stats › Trades' .txsw: one component); one headed column per team that got something (sides() in
// the build: [[team, items], ...]; left = the receiving team, right = the From team, any further team under the shorter
// of the two, placed by tPlace()). Head = 18px logo / face (none when the team has no picture) + team name; a 1px rule
// under it, 6px of ink above and below (gapFit); items = what THAT team got, no +/- marks. Items: a ref, or
// [ref, source team] in trades of three or more teams ("from Z" under it; -1 = source unknown, untagged). me = the open
// sheet's own ref: bold, not a link. Pick = "2029 R1 " + "(original team)" (.pttot never breaks inside; data-ab = the SH
// short team name, PT.N). trFit() picks the item forms, hdFit() the head forms and sizes.
const HSF=D.HS||{};  // column-head short forms (heads only), PT.HS from the build
const SWP='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 5.5h9.5M10 3l2.5 2.5L10 8M13 10.5H3.5M6 8l-2.5 2.5L6 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';  // Stats › Trades swap glyph (sx_build.py SWP), repeated
function titem(q,me){const r=typeof q==='string'?q:q[0],o=typeof q==='string'?-1:q[1],c=r[0],v=r.slice(1);let h='';
 if(c==='p'){const p=D.P[v],n=esc(p?p[0]:v);h=r===me?'<b class="pttme" data-n="'+n+'">'+n+'</b>':'<button type="button" class="ptr" data-p="'+esc(v)+'" data-n="'+n+'">'+n+'</button>'}
 else if(c==='k'){const kv=D.K[v],tn=kv?T[kv[2]]:'',ab=tn&&D.N&&D.N[tn],n=kv?kv[0]+' R'+kv[1]+' <span class="pttot"'+(ab?' data-ab="('+esc(ab)+')" data-f="('+esc(tn)+')"':'')+'>('+esc(tn)+')</span>':esc(v);
  h=r===me?'<b class="pttme">'+n+'</b>':'<button type="button" class="ptr" data-k="'+esc(v)+'"'+(kv?' aria-label="'+esc(KN(v))+'"':'')+'>'+n+'</button>'}
 else if(c==='$')h='<span class="ptr0">$'+esc(v)+' FAAB</span>';
 else if(c==='x'){const m=/^(.*?) (\(.*\))$/.exec(v);h='<span class="ptr0">'+(m?esc(m[1])+' <span class="pttot">'+esc(m[2])+'</span>':esc(v))+'</span>'}
 return '<span class="ptti"><span class="pttx">'+h+(o>=0?'<small class="pttcp">from '+esc(T[o])+'</small>':'')+'</span></span>'}
function thead(i){const n=i>=0?T[i]:'',r=typeof AVR!=='undefined'?AVR[n]:null;
 return '<span class="ptth">'+(r?'<i class="pav av av-'+r+'" aria-hidden="true"></i>':'')+'<b class="ptthn" data-f="'+esc(n)+'"'+(HSF[n]?' data-ab="'+esc(HSF[n])+'"':'')+'>'+esc(n)+'</b></span>'}
function tcols(cols,me){cols=cols||[];const col=(c,k)=>'<span class="pttc'+(k>1?' pttc3':'')+'" role="group" aria-label="'+esc(c[0]>=0?T[c[0]]:'')+' received">'+thead(c[0])
  +'<span class="pttl">'+(c[1].length?c[1].map(q=>titem(q,me)).join(''):'<span class="ptti pttno"><span class="pttx">Nothing</span></span>')+'</span></span>';
 return '<span class="pttr"><span class="pttw">'+(cols[0]?col(cols[0],0):'')+cols.slice(2).map((c,k)=>col(c,k+2)).join('')+'</span><span class="pttw">'+(cols[1]?col(cols[1],1):'')+'</span></span>'}
function tcount(cols){const s=new Set();(cols||[]).forEach(c=>{s.add(c[0]);c[1].forEach(q=>{if(typeof q!=='string'&&q[1]>=0)s.add(q[1])})});return s.size}
function line(r,isPick,me){const[y,d,k,a,b,x,w]=r,ta=a>=0?T[a]:'',tb=b>=0?T[b]:'';let l1='',l2='',l3='',who=a;
 if(k==='T'){const m=r[1],n=tcount(x),mm=+m.slice(5,7),dd=+m.slice(8,10),multi=(x||[]).some(c=>c[1].some(q=>typeof q!=='string'));
  return '<div class="pte ptet'+(multi?' ptet3':'')+'"><span class="ptdt"><i>'+MO[mm-1]+'</i><b>'+dd+'</b></span>'+'<i class="ptswb" role="img" aria-label="Trade">'+SWP+'</i>'
   +'<span class="ptxt">'+(multi?'<span class="ptt3">'+n+'-team trade</span>':'')+tcols(x,me)+'</span></div>'}
 // move-type hooks (2026-11-24, briefs PT-2 .. PT-2d): waiver claims and free-agent adds only (Nicklaus 20:57 ET: "the only adds become
 // attention drawing"). Those rows carry .ptk-w / .ptk-a and a type tile i.ptkr in a fourth grid column; the tile says the type, so
 // line 2 drops the word; a waiver row is one line (PT-2f): its bid "$N" (span.ptkf, value only; title / aria-label "$N FAAB") sits in
 // its own track left of the tile, on line 1's baseline (kSnap). A free-agent add has no line 2. Every other row is today's markup and text. Emitted
 // only where the page's stylesheet defines the move tokens (KH): elsewhere today's markup, byte for byte (a span boundary splits the
 // text run and Chromium then moves every later glyph of the line by 1/64px, which changed Classic's anti-aliasing). Line 1's team may
 // carry data-ab (PT.HS) for l1Fit (KH only).
 const KL={w:'Waiver',a:'Free agent'};let kk='',am='';
 const bt=n=>KH&&HSF[n]?'<b data-f="'+esc(n)+'" data-ab="'+esc(HSF[n])+'">'+esc(n)+'</b>':'<b>'+esc(n)+'</b>';
 if(k==='W'){kk=KH?'w':'';l1='Claimed by '+bt(ta);l2=KH?'':'Waivers'+(x[0]?' · $'+esc(x[0])+' FAAB':'');
  if(KH&&x[0])am='<span class="ptkf" data-d="'+String(x[0]).slice(-1)+'" title="$'+esc(x[0])+' FAAB" aria-label="$'+esc(x[0])+' FAAB"><b>$'+esc(x[0])+'</b></span>'}
 else if(k==='A'){kk=KH?'a':'';l1='Added by '+bt(ta);l2=KH?'':'Free agent'}
 else if(k==='CA'){l1='Added by '+bt(ta);l2='Commissioner'}
 else if(k==='D'){l1='Dropped by '+bt(tb);who=b}
 else if(k==='CD'){l1='Removed from '+bt(tb);l2='Commissioner';who=b}
 else if(k==='R'){l1='Drafted by '+bt(ta);l2=(dk[x[1]]||'Draft')+' · '+esc(x[0])+(x[2]&&D.K[x[2]]&&D.K[x[2]][2]!==a?' · '+refh('k'+x[2]):'')}
 else if(k==='U'){l1='Used by '+bt(ta);l2=esc(x[0])+' · '+refh('p'+x[1])}
 else if(k==='M'){l1='Moved to '+bt(ta);l2='From '+esc(tb)+' · commissioner, no trade logged'}
 const m=+d.slice(5,7),dd=+d.slice(8,10),tile=kk?'<i class="ptkr ptkt-'+kk+'">'+KL[kk]+'</i>':'';
 return '<div class="pte'+(kk?' ptk-'+kk:'')+'"><span class="ptdt"><i>'+MO[m-1]+'</i><b>'+dd+'</b></span>'+av(who)+'<span class="ptx1"><span class="pta">'+l1+'</span>'
   +(l2?'<span class="ptb2">'+l2+'</span>':'')+'</span>'+l3+am+tile+'</div>'}
function body(rows,isPick,me){let h='',cur=null;
 for(const r of rows){const y=r[0];if(y!==cur){cur=y;h+='<div class="ptsy"><span>'+y+'</span><span>'+esc(D.S[y]==='MFL'?'MyFantasyLeague':'Sleeper')+'</span></div>'}h+=line(r,isPick,me)}
 return h||'<p class="ptnone">No moves yet.</p>'}
// per-type counts for the header summary (briefs PT-2 .. PT-2e; KH only): own line under the summary, plain text in its style, order
// of frequency (ties in KT order), plurals; none for a sheet with one move. Items are joined by a space (the break opportunity); each
// item is one unbreakable .ptkn whose "· " is its own ::before (a box of --ptsep = the dot + a space); the items' wrapper .ptkw sits
// --ptsep to the left inside .ptkc (overflow hidden), so on every line the first item's dot is cut off and the space before it is the
// one the line break eats: no line starts or ends with a dot. The block balances its lines. data-d = the item's first glyph (its
// count's first digit), data-e = its last glyph (brief PT-2g): the site CSS moves each dot inside its box by the two glyphs' side
// bearings (from the font outlines), so the ink gap before the dot equals the gap after it.
const KT=[['A','free agent','free agents'],['D','drop','drops'],['W','waiver','waivers'],['T','trade','trades'],['R','draft','drafts'],['C','commissioner move','commissioner moves']];
function kcount(rows){if(!KH||rows.length<2)return '';const n={};rows.forEach(r=>{const k=/^(CA|CD|M)$/.test(r[2])?'C':r[2];n[k]=(n[k]||0)+1});
 const L=KT.filter(t=>n[t[0]]).sort((a,b)=>n[b[0]]-n[a[0]]);if(!L.length)return '';
 return '<span class="ptkc"><span class="ptkw">'+L.map(t=>{const w=n[t[0]]===1?t[1]:t[2];return '<span class="ptkn" data-d="'+String(n[t[0]])[0]+'" data-e="'+w.slice(-1)+'">'+n[t[0]]+' '+w.replace(/ /g,' ')+'</span>'}).join(' ')+'</span></span>'}
// move-type hooks on wherever the page's stylesheet defines the move tokens (retro theme.css, YILM readability.css); BBP Classic
// does not, and keeps today's markup (see line())
const KH=getComputedStyle(document.documentElement).getPropertyValue('--mv-w').trim()!=='';
const ST=S.querySelector('.ptst'),SS=S.querySelector('.ptss'),SB=S.querySelector('.ptsb');let back=null,pushed=false,cur=null;
function show(kind,id,push,tab,nm){let t='',s='',rows=[],hm='';const sp=kind==='player'&&SD&&SD.S[id];
 if(kind==='player'){let p=D.P[id];if(!p&&sp)p=[sp[0],sp[1],sp[2],T.indexOf(sp[3])];if(!p&&nm)p=[nm,'','',-1];if(!p)return false;   // a name with an id the data does not hold (e.g. an old draft pick): its name, the empty states
   rows=D.H[id]||[];
   const tn=p[3]>=0?T[p[3]]:sp&&sp[3]||'';
   t='<span class="ptsn">'+esc(p[0])+'</span>'+nfl(p[2]);
   s='<span class="ptsl">'+(p[1]?'<i class="pz p-'+esc(p[1].toLowerCase())+'">'+esc(p[1])+'</i>':'')+(tn?avn(tn)+'<span>On <b>'+esc(tn)+'</b></span>':'<span>Not on a roster</span>')+'</span>';
   // PS-4b: the moves summary is History's, not the header's: it heads the History body (header identical on Stats and History)
   hm=rows.length?'<div class="ptsm pthm">'+rows.length+' move'+(rows.length===1?'':'s')+' since '+rows[0][1].slice(0,4)+kcount(rows)+'</div>':'';
   rows=rows.slice().reverse()}
 else{const v=D.K[id];if(!v)return false;rows=D.C[id]||[];
   t='<span class="ptsn">'+v[0]+' · Round '+v[1]+'</span>';
   s='<span class="ptsl">'+av(v[2])+'<span><b>'+esc(T[v[2]])+'</b>’s pick</span></span>'
     +'<span class="ptsm">'+(!v[4]&&v[6]?'Projected '+esc(v[6])+' · ':'')+(v[4]?'Pick '+esc(v[4])+' · used by '+esc(T[v[3]])+' · '+refh('p'+v[5]):(v[3]===v[2]?'Not traded · ':'')+'Owned by '+esc(T[v[3]]))+'</span>';
   rows=rows.slice().reverse()}
 ST.innerHTML=t;SS.innerHTML=s;SB.innerHTML=hm+body(rows,kind==='pick',(kind==='pick'?'k':'p')+id);SB.scrollTop=0;
 // PS-4: a player sheet carries the Stats / History switch (a pick sheet is History only); the segment comes from the caller
 const pl=kind==='player'&&!!SD;S.classList.toggle('pspl',pl);C.hidden=!pl;SC.innerHTML=pl?stats(id):'';SC.scrollTop=0;   // no stats file (a past season's page): History only, as before
 tab=pl?(tab||'s'):'h';(tab==='h'?RH:RS).checked=true;cur={kind,id};
 if(S.hidden||S.dataset.pend){back=OPEN||document.activeElement;S.hidden=false;delete S.dataset.pend;document.documentElement.classList.add('ptlock')}
 trFit();if(pl)stFit();
 const h=hashOf(kind,id,tab);if(push&&location.hash!==h){history.pushState({pt:1},'',h);pushed=true}
 requestAnimationFrame(()=>{fitT();trFit();if(pl){stFit();smFit()}S.querySelector('.ptsx').focus({preventScroll:true})});return true}
function hide(fromPop){if(S.hidden)return;S.hidden=true;if(!document.querySelector('.pts:not([hidden])'))document.documentElement.classList.remove('ptlock');
 if(!fromPop){if(pushed&&history.state&&history.state.pt){history.back()}else history.replaceState(null,'','#'+base())}pushed=false;cur=null;
 if(back&&back.focus)back.focus({preventScroll:true})}
// trFit (2026-11-10), trade columns of the open sheet, per item: one line at full form -> approved short form (pick:
// the team's SH short name from full_update.py, PT.N; player: generation suffix dropped, then the LUA abbreviation, as
// slotFit) -> the item wraps inside its own column under its text (the mark column gives the hanging indent; a pick
// breaks before its "(team)": the full name again when that fits the column on its own line, else the short one, which
// itself wraps only if it is wider than the column). Never shrinks, clips or ellipsises. Reads, then writes.
function trFit(){if(S.hidden)return;l1Fit();trFit0();hdFit();tPlace();gapFit();kSnap()}
// kSnap (2026-11-24, briefs PT-2c / PT-2e; KH only): the move-type tiles (i.ptkr) sit with their centre on line 1's cap centre (as the
// Picks TIMES TRADED tile sits on the holder name's cap centre), on the device-pixel grid. The tile is laid out centred in its row; on
// a two-line row (waiver + "$N FAAB") that is between the lines. Line 1's baseline is read from a zero-size marker put at its start
// (an inline formatting context: .pta is a block), its cap centre = baseline - cap height / 2 (--ptcap, IBM Plex Sans .698em, Martian
// Mono at size-adjust .875 .70em); the tile's top = cap centre - half its height, rounded to the nearest device pixel (1 / dpr CSS px;
// the row's text is not on the grid, CSS cannot see where a box meets it), written as a relative `top` (moves nothing else). Runs last
// in trFit (after every show() and on resize) and when the fonts are ready. The waiver bid (.ptkf, PT-2f) takes line 1's baseline the
// same way (a relative `top`; 0 on a one-line row, where both are centred in the row). Clears, reads all, then writes.
function kSnap(){if(!KH||S.hidden)return;const l=[...SB.querySelectorAll('.ptkr')];if(!l.length)return;const u=1/(window.devicePixelRatio||1);
 const cap=parseFloat(getComputedStyle(S).getPropertyValue('--ptcap'))||.698;
 l.forEach(t=>t.style.top='');const mk=l.map(t=>{const a=t.parentElement.querySelector('.pta'),i=document.createElement('i');i.style.cssText='display:inline-block;width:0;height:0;margin:0;padding:0;border:0;vertical-align:baseline';a.insertBefore(i,a.firstChild);return [a,i]});
 const d=l.map((t,k)=>{const[a,i]=mk[k],r=t.getBoundingClientRect(),c=i.getBoundingClientRect().bottom-cap*parseFloat(getComputedStyle(a).fontSize)/2;return Math.round((c-r.height/2)/u)*u-r.top});
 const F=[...SB.querySelectorAll('.ptkf')];F.forEach(f=>f.style.top='');const fm=F.map(f=>{const i=document.createElement('i');i.style.cssText='display:inline-block;width:0;height:0;margin:0;padding:0;border:0;vertical-align:baseline';f.firstChild.appendChild(i);
  const a=f.parentElement.querySelector('.pta'),j=document.createElement('i');j.style.cssText=i.style.cssText;a.insertBefore(j,a.firstChild);return [i,j]});
 const fd=fm.map(([i,j])=>j.getBoundingClientRect().bottom-i.getBoundingClientRect().bottom);
 mk.forEach(m=>m[1].remove());fm.forEach(([i,j])=>{i.remove();j.remove()});l.forEach((t,i)=>{if(Math.abs(d[i])>.001)t.style.top=d[i].toFixed(4)+'px'});
 F.forEach((f,i)=>{if(Math.abs(fd[i])>.001)f.style.top=fd[i].toFixed(4)+'px'})}
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(()=>{if(!S.hidden)kSnap()});
// l1Fit (2026-11-24, briefs PT-2b .. PT-2d; KH only): a line 1 that would wrap takes its team's approved head short form (PT.HS);
// still too long: it wraps as before. Reads, then writes.
function l1Fit(){const L=[...SB.querySelectorAll('.pta b[data-ab]')];if(!L.length)return;L.forEach(b=>{b.textContent=b.dataset.f;b.removeAttribute('title')});
 const one=b=>{const a=b.parentElement,lh=parseFloat(getComputedStyle(a).lineHeight);return a.getBoundingClientRect().height<lh*1.5};
 const O=L.filter(b=>!one(b));O.forEach(b=>{b.textContent=b.dataset.ab;b.title=b.dataset.f})}
function trFit0(){const A=typeof LUA!=='undefined'?LUA:{},N=[...SB.querySelectorAll('.pttx')];if(!N.length)return;
 N.forEach(n=>{n.classList.remove('pttwr','pttwr2');const o=n.querySelector('.pttot[data-f]');if(o)o.textContent=o.dataset.f;const p=n.querySelector('[data-n]');if(p){p.textContent=p.dataset.n;p.removeAttribute('title')}});
 const ov=n=>{const e=n.firstElementChild;return e?e.getBoundingClientRect().width>n.getBoundingClientRect().width+.05:false};
 const O=N.filter(ov);
 O.forEach(n=>{const o=n.querySelector('.pttot[data-ab]'),p=n.querySelector('[data-n]');
  if(o){o.textContent=o.dataset.ab;if(!ov(n))return}
  if(p){const full=p.dataset.n;let w=full.split(' ');const set=t=>{p.textContent=t;p.title=full;return !ov(n)};
   const sx=w.length>2&&/^(Jr\.?|Sr\.?|II|III|IV|V)$/.test(w[w.length-1]);if(sx){w=w.slice(0,-1);if(set(w.join(' ')))return}
   const j=w.findIndex(x=>A[x]);if(j>=0){w[j]=A[w[j]];if(set(w.join(' ')))return}
   p.textContent=full;p.removeAttribute('title')}
  n.classList.add('pttwr');const q=n.querySelector('.pttot'),wd=()=>q.getBoundingClientRect().width>n.getBoundingClientRect().width+.05;
  if(q&&q.dataset.f){q.textContent=q.dataset.f;if(wd())q.textContent=q.dataset.ab}
  if(q&&wd())n.classList.add('pttwr2')})}
// hdFit (2026-11-24): column heads, per head: full name at 12.5px -> the approved head short form (HSF = PT.HS) at 12.5px
// -> shrink in 0.25px steps to 11px (the text floor). Never ellipsised: a head that still does not fit at 11px overflows.
function hdFit(){const Hs=[...SB.querySelectorAll('.ptthn')];if(!Hs.length)return;
 Hs.forEach(h=>{h.style.fontSize='';h.textContent=h.dataset.f;h.removeAttribute('title')});
 const ov=h=>{const r=document.createRange();r.selectNodeContents(h);return r.getBoundingClientRect().right>h.parentElement.getBoundingClientRect().right+.05};
 const O=Hs.filter(ov);
 O.forEach(h=>{if(h.dataset.ab){h.textContent=h.dataset.ab;h.title=h.dataset.f;if(!ov(h))return}let s=parseFloat(getComputedStyle(h).fontSize)||12.5;while(ov(h)&&s>11){s-=.25;h.style.fontSize=s+'px'}})}
// gapFit (2026-11-24): the 1px rule under each column head sits 6px of ink under the head (its picture's lowest ink:
// the box + --ptak, the ring and hard shadow below it; with no picture, the name's lowest glyph) and 6px of ink over the
// column's first item (its highest glyph). Glyph ink from the fonts' own outlines (GT: [top, bottom] per character in
// thousandths of an em above / below the baseline; IBM Plex Sans 400 / 600, and Martian Mono 400 / 600 at wdth 75 with the
// retro face's 87.5% size-adjust), baselines from zero-size markers; padding-bottom of the head and margin-top of the
// item list by layout, no transforms. Reads everything, then writes.
const GT=(()=>{const o={},R={"P400":["!\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~’‘“”–—éèáíóúñçÉ·…",[698,-12,740,460,698,0,780,-82,710,-12,710,-12,740,460,760,-137,760,-137,747,388,548,62,117,-133,347,261,117,-12,740,-151,710,-12,698,0,710,0,710,-12,698,0,698,-12,698,-12,698,0,710,-12,710,0,528,-12,528,-133,566,-12,440,172,566,-12,710,-12,708,-121,698,0,698,0,710,-12,698,0,698,0,698,0,710,-12,698,0,698,0,698,-12,698,0,698,0,698,0,698,0,710,-12,698,0,710,-164,698,0,710,-12,698,0,698,-12,698,0,698,0,698,0,698,0,698,0,760,-138,740,-151,760,-138,698,296,-95,-165,779,585,528,-12,740,-12,528,-12,740,-12,528,-12,740,0,586,-212,740,0,740,0,740,-200,740,0,740,0,528,0,528,0,528,-12,528,-200,528,-200,516,0,528,-12,659,0,516,-12,516,0,516,0,516,0,516,-200,516,0,760,-138,760,-138,760,-138,374,236,750,500,740,490,740,490,750,500,342,266,342,266,779,-12,779,-12,779,-12,779,0,779,-12,779,-12,728,0,528,-207,949,0,369,240,117,-12]],"P600":["!\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~’‘“”–—éèáíóúñçÉ·…",[698,-12,740,428,698,0,780,-82,710,-12,710,-12,740,428,760,-138,760,-138,747,282,549,63,154,-143,368,241,154,-11,740,-151,710,-12,698,0,710,0,710,-12,698,0,698,-12,698,-12,698,0,710,-12,710,0,534,-11,534,-143,593,-5,468,142,593,-5,710,-12,709,-121,698,0,698,0,710,-12,698,0,698,0,698,0,710,-12,698,0,698,0,698,-11,698,0,698,0,698,0,698,0,710,-12,698,0,710,-178,698,0,710,-12,698,0,698,-12,698,0,698,0,698,0,698,0,698,0,760,-138,740,-151,760,-138,698,283,-75,-183,805,581,534,-12,740,-12,534,-12,740,-12,534,-12,740,0,614,-212,740,0,746,0,746,-200,740,0,740,0,534,0,534,0,534,-12,534,-200,534,-200,522,0,534,-12,665,0,522,-12,522,0,522,0,522,0,522,-200,522,0,760,-138,760,-138,760,-138,392,219,750,465,740,455,740,455,750,465,358,250,358,250,805,-12,805,-12,805,-12,805,0,805,-12,805,-12,744,0,534,-211,969,0,386,221,154,-11]],"M400":["!\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~’‘“”–—éèáíóúñçÉ·…",[700,-6,742,401,700,0,788,-88,714,-14,714,-14,742,401,805,-140,805,-140,508,103,516,96,166,-158,350,262,166,-7,742,-149,714,-14,700,0,714,0,714,-14,700,0,700,-14,700,-14,700,0,714,-14,714,0,532,-7,532,-158,552,60,464,149,552,60,714,-6,714,-189,700,0,700,0,714,-14,700,0,700,0,700,0,714,-10,700,0,700,0,700,-14,700,0,700,0,700,0,700,0,714,-14,700,0,714,-189,700,0,714,-14,700,0,700,-14,700,0,700,0,700,0,700,0,700,0,788,-122,742,-149,788,-122,714,472,-44,-131,742,500,539,-12,742,-14,539,-14,742,-14,539,-14,756,0,539,-189,742,0,749,0,749,-189,742,0,742,0,539,0,539,0,539,-14,539,-175,539,-175,539,0,539,-14,662,-14,525,-14,525,0,525,0,525,0,525,-189,525,0,798,-133,752,-52,798,-133,398,214,756,432,742,418,742,418,756,432,350,262,350,262,735,-14,735,-14,735,-12,735,0,735,-14,735,-14,733,0,539,-189,910,0,436,262,166,-7]],"M600":["!\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~’‘“”–—éèáíóúñçÉ·…",[700,-7,742,384,700,0,788,-88,716,-16,716,-14,742,384,830,-166,830,-166,522,86,533,79,203,-162,363,250,203,-9,742,-149,716,-16,700,0,716,0,716,-16,700,0,700,-16,700,-16,700,0,716,-16,716,0,542,-9,542,-162,567,46,476,136,567,46,716,-7,716,-182,700,0,700,0,716,-16,700,0,700,0,700,0,716,-12,700,0,700,0,700,-16,700,0,700,0,700,0,700,0,716,-16,700,0,716,-191,700,0,716,-16,700,0,700,-16,700,0,700,0,700,0,700,0,700,0,806,-141,742,-149,806,-141,716,466,-44,-157,742,472,549,-12,742,-14,549,-16,742,-14,549,-16,758,0,548,-191,742,0,769,0,769,-191,742,0,742,0,549,0,549,0,549,-16,548,-175,548,-175,548,0,549,-16,672,-16,534,-16,534,0,534,0,534,0,534,-191,534,0,823,-158,752,-52,823,-158,409,203,758,393,742,377,742,377,758,393,360,252,360,252,747,-16,747,-16,747,-12,747,0,747,-16,747,-16,744,0,549,-191,913,0,455,244,203,-9]]};for(const k in R){const[c,v]=R[k],m={};[...c].forEach((ch,i)=>m[ch]=[v[2*i]/1000,v[2*i+1]/1000]);o[k]=m}return o})();
const gTab=el=>{const c=getComputedStyle(el);return GT[(/Martian/.test(c.fontFamily)?'M':'P')+(+c.fontWeight>=550?600:400)]};
function gInk(t,tab){let a=0,b=0;for(const ch of t){const g=tab[ch];if(g){if(g[0]>a)a=g[0];if(g[1]<b)b=g[1]}else if(ch.trim())a=Math.max(a,.83)}return [a,b]}
function gapFit(){const C=[...SB.querySelectorAll('.pttc')];if(!C.length)return;
 const Q=C.map(c=>{const h=c.querySelector('.ptth'),l=c.querySelector('.pttl'),x=l.querySelector('.pttx'),f=x.firstElementChild,t=f&&!f.classList.contains('pttcp')?f:x,m=document.createElement('i');
  m.style.cssText='display:inline-block;width:0;height:0;vertical-align:baseline';x.insertBefore(m,x.firstChild);h.style.paddingBottom='';l.style.marginTop='';return {h,l,t,m}});
 const R=Q.map(q=>{const h=q.h,n=h.querySelector('.ptthn'),a=h.querySelector('.pav'),z=h.currentCSSZoom||1,cs=getComputedStyle(h),fn=parseFloat(getComputedStyle(n).fontSize),ft=parseFloat(getComputedStyle(q.t).fontSize),
  hb=h.getBoundingClientRect().bottom/z,nb=n.getBoundingClientRect().bottom/z,mb=q.m.getBoundingClientRect().top/z,
  lo=a?a.getBoundingClientRect().bottom/z+(parseFloat(cs.getPropertyValue('--ptak'))||0):nb-gInk(n.textContent,gTab(n))[1]*fn,
  hi=mb-gInk((q.t.textContent||'').replace(/\s+/g,' ').trim(),gTab(q.t))[0]*ft;
  return {pb:parseFloat(cs.paddingBottom),mt:parseFloat(getComputedStyle(q.l).marginTop),rt:hb-1,lo,hi,b:mb}});
 Q.forEach(q=>q.m.remove());
 // the rule's top and the first item's baseline land on device pixels (the engines paint borders and text baselines there)
 const px=window.devicePixelRatio||1,sn=v=>Math.round(v*px)/px;
 Q.forEach((q,i)=>{const r=R[i],dp=sn(r.lo+6)-r.rt,rb=r.rt+dp+1,b=r.hi+dp+(r.b-r.hi),db=sn(rb+6+(r.b-r.hi))-b;
  q.h.style.paddingBottom=(r.pb+dp).toFixed(3)+'px';q.l.style.marginTop=(r.mt+db).toFixed(3)+'px'})}
// tPlace (2026-11-24): a third (fourth ...) team's column goes under the shorter of the first two (tie = left)
function tPlace(){SB.querySelectorAll('.pttr').forEach(R=>{const X3=[...R.querySelectorAll('.pttc3')];if(!X3.length)return;const W=R.querySelectorAll(':scope>.pttw');
 X3.forEach(c=>c.remove());X3.forEach(c=>{const a=W[0].getBoundingClientRect().height,b=W[1].getBoundingClientRect().height;(b<a?W[1]:W[0]).appendChild(c)})})}
function fitT(){const n=ST.querySelector('.ptsn');if(!n)return;n.style.fontSize='';let s=parseFloat(getComputedStyle(n).fontSize);while(ST.scrollWidth>ST.clientWidth+.5&&s>17){s-=.5;n.style.fontSize=s+'px'}}
// links inside the sheet open their own sheet on the segment now shown (a pick sheet: History)
document.addEventListener('click',ev=>{const b=ev.target.closest&&ev.target.closest('[data-k],[data-p]');
 if(b&&S.contains(b)){ev.preventDefault();b.dataset.k?show('pick',b.dataset.k,true):show('player',b.dataset.p,true,RH.checked&&!C.hidden&&!wide()?'h':'s')}});
S.querySelector('.ptsx').addEventListener('click',()=>hide(false));
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&!S.hidden){ev.preventDefault();hide(false)}});
function route(){const m=RX.exec(location.hash||'');if(m){const pt=m[1].toLowerCase()==='paper-trail',k=m[2].toLowerCase(),sg=(m[4]||'').toLowerCase();
  if(!show(k,decodeURIComponent(m[3]),false,sg==='history'?'h':sg==='stats'?'s':pt?'h':'s'))hide(true)}else hide(true)}

// ---------------- Stats (PS-4) ----------------
// one table per player: Wk | Opp (the lineup game line's vs / @ tile + NFL logo) | Pts | the position's stat columns under their group
// heads. Phones: when the table is wider than the sheet, columns drop in DROP order (1 first) until it fits; from 760px never.
const TT={ca:'Completions-attempts',pass_yd:'Passing yards',pass_td:'Passing touchdowns',pass_int:'Interceptions thrown',rush_att:'Rushing attempts',rush_yd:'Rushing yards',rush_td:'Rushing touchdowns',rec_tgt:'Targets',rec:'Receptions',rec_yd:'Receiving yards',rec_td:'Receiving touchdowns',fg:'Field goals made-attempted',xp:'Extra points made-attempted',lng:'Longest field goal',pts_allow:'Points allowed',sack:'Sacks',int:'Interceptions',fum_rec:'Fumble recoveries',td:'Defensive and special teams touchdowns'};
const DROP={QB:{rush_td:1,ca:2},RB:{rec_tgt:1,rush_att:2,rec_td:3},WR:{rush_yd:1,rec_tgt:2},TE:{rush_yd:1,rec_tgt:2},K:{lng:1},DEF:{fum_rec:1}};
const fb=v=>{v=String(v);return '<b data-e="'+esc(v.slice(-1))+'">'+esc(v)+'</b>'};
const r2=x=>{const v=Math.round((Math.abs(x)+1e-9)*100)/100;return (x<0&&v>0?'-':'')+v.toFixed(2)};
const ord=n=>n+(n%100>=11&&n%100<=13?'th':({1:'st',2:'nd',3:'rd'}[n%10]||'th'));
function sc(k,v,pos){
 if(v==null||v==='–')return ['plgz',''];
 if(k==='pts_allow')return v<=6?['plgmi','6 or fewer points allowed']:v>=35?['plgng','35+ points allowed']:['',''];
 if(v===0||v==='0-0')return ['plgz',''];
 if(k==='pass_td'||k==='rush_td'||k==='rec_td'||k==='td')return v>=1?['plgtd','1+ TD']:['plgz',''];
 if(k==='pass_int')return v>=1?['plgng','Interception thrown']:['plgz',''];
 if(k==='pass_yd')return v>=300?['plgmi','300+ passing yards']:['',''];
 if(k==='rush_yd')return v>=100?['plgmi','100+ rushing yards']:['',''];
 if(k==='rec_yd')return v>=100?['plgmi','100+ receiving yards']:['',''];
 if(k==='rec'){const th=pos==='RB'?6:8;return v>=th?['plgmi',th+'+ receptions']:['','']}
 if(k==='rec_tgt'){const th=pos==='RB'?8:10;return v>=th?['plgmi',th+'+ targets']:['','']}
 if(k==='sack')return v>=5?['plgmi','5+ sacks']:['',''];
 if(k==='int')return v>=2?['plgmi','2+ interceptions']:['',''];
 if(k==='fum_rec')return v>=2?['plgmi','2+ fumble recoveries']:['',''];
 if(k==='lng')return v>=50?['plgmi','50+ yard field goal']:['',''];
 if(k==='fg'||k==='xp'){const[m,a]=String(v).split('-').map(Number);if(!a)return ['plgz',''];
  if(k==='xp')return m<a?['plgng','Missed extra point']:['',''];
  return m>=4&&a-m<=1?['plgmi','4+ field goals made']:(m===0||(a-m>=2&&m<3))?['plgng',a-m===1?'Missed field goal':'Missed field goals']:['','']}
 return ['',''];
}
function opp(r){if(r[1]==='b')return '<span class="plgb">Bye</span>';if(!r[2])return '';const h=r[3]==='vs';   // no r[2]: DNP with no NFL team that week, no opponent
 return '<span class="cnm plgo"><small><span class="gp"><span class="gha ht '+(h?'h':'r')+'" title="'+(h?'Home':'Road')+'">'+(h?'vs':'@')+'</span><em class="nfl opp n-'+esc(r[2])+'" role="img" aria-label="'+(h?'vs ':'at ')+esc(r[2])+'" title="'+(h?'vs ':'at ')+esc(r[2])+'"><span class="ct">'+esc(r[2])+'</span></em></span></small></span>'}
function rk(r,pos){if(r[1]==='b'||!r[2]||!SD.dvp||!SD.dvp[pos]||!SD.dvp[pos][r[2]])return '';
 const[rank,avg]=SD.dvp[pos][r[2]],n=Object.keys(SD.dvp[pos]).length,tn=rank<=10?'g':rank>n-10?'b':'';
 const ttl='Points allowed to '+pos+': rank '+rank+' of '+n+' (1 = easiest, '+r2(avg)+' pts/gm)';
 return '<i class="ch plgrk'+(tn?' '+tn:'')+'" title="'+esc(ttl)+'" aria-label="Matchup rank '+rank+' of '+n+'"><span class="ct">'+rank+'</span></i>'}
// PS-4c framing: two framed panels on the sheet plate (the Bets panel + strip recipe): SEASON (a scoreboard of three wells) and GAME LOG
// (strip, head band, zebra rows, column-group separators). An empty state is one SEASON panel with the message.
const strip=(t,q)=>'<div class="plh"><b>'+t+'</b>'+(q?'<span class="plq">'+q+'</span>':'')+'</div>';
function stats(id){const p=SD&&SD.S[id];if(!p||!p[6].length)return '<section class="plp plps plp0">'+strip('Season')+'<p class="plge">No stat lines this season.</p></section>';
 const pos=p[1],cols=((SD.cols&&SD.cols[pos])||[]).filter(c=>!(p[7]||[]).includes(c[2])),rows=p[6],dr=DROP[pos]||{},pl=rows.filter(r=>(r[1]==='f'||r[1]==='l')&&r[4]!=null),gms=rows.filter(r=>r[1]!=='b'&&r[1]!=='u').length;
 const tot=pl.reduce((a,r)=>a+(r[4]||0),0),gp=pl.length;
 // PS-4b summary strip: three unframed columns (label over figure + its position rank chip / "of N"), 1px rules between; tileFit sizes
 // the chips to the figure's cap height; smFit centres each column's ink. A rank that does not exist (per game: under 3 games) has no chip.
 const chip=(r,t)=>r?' <b class="ch plgc" title="'+t+'" aria-label="'+t+'">'+esc(pos)+r+'</b>':'';
 const col=(l,f,x)=>'<div class="plsc"><span class="plsl">'+l+'</span><span class="plsf"><b class="plsv">'+f+'</b>'+x+'</span></div>';
 const wl=Math.max(SD.D||0,...pl.map(r=>r[0]));
 let h='<section class="plp plps" aria-label="Season">'+strip('Season',(SD.season?SD.season+' · ':'')+'Wk 1–'+wl)+'<div class="plsm">'+col('Pts',gp?r2(tot):'–',chip(p[4],ord(p[4]||0)+' '+esc(pos)+' in points this season'))
  +col('Pts / G',gp?r2(tot/gp):'–',chip(p[5],ord(p[5]||0)+' '+esc(pos)+' in points per game (3+ games)'))
  +col('GP',gp,' <span class="plso">of '+gms+'</span>')+'</div></section>';
 // group heads only over two or more columns
 const grp=[];cols.forEach((c,i)=>{const g=grp[grp.length-1];if(g&&g[0]===c[0])g[1].push(i);else grp.push([c[0],[i]])});grp.forEach(g=>{if(g[1].length<2)g[0]=''});
 const gOf={};grp.forEach((g,gi)=>g[1].forEach(i=>gOf[i]=gi));
 const gs=new Set(cols.map((c,i)=>i===0||c[0]!==cols[i-1][0]?i:-1).filter(i=>i>=0)),   // first column of each stat group: a separator before it
  da=(c,i)=>(dr[c[2]]?' data-d="'+dr[c[2]]+'"':'')+(gs.has(i)?' data-s="1"':'');
 h+='<section class="plp plpg" aria-label="Game log">'+strip('Game log',SD.dvp&&SD.dvp[pos]?'Rk · 1 easiest · 32 toughest':'')+'<div class="plgw"><table class="plgx plgx-'+esc(pos.toLowerCase())+'"><thead>'+(grp.some(g=>g[0])?'<tr class="plgg"><th colspan="4"></th>'+grp.map((g,gi)=>'<th colspan="'+g[1].length+'" data-g="'+g[1].join(' ')+'" data-gi="'+gi+'">'+(g[0]?'<span>'+esc(g[0])+'</span>':'')+'</th>').join('')+'</tr>':'')
  +'<tr class="plgh"><th class="plgk" scope="col">Wk</th><th class="plgo2" scope="col">Opp</th><th class="plgr2" scope="col" title="Opponent matchup rank (1 = easiest, 32 = toughest; pts/gm allowed to '+esc(pos)+(SD.dvpg?', Wks 1–'+SD.dvpg:'')+')">Rk</th><th class="plgp" scope="col">Pts</th>'+cols.map((c,i)=>'<th scope="col"'+(/^(ca|fg|xp)$/.test(c[2])||c[1].length>4?'':' class="plgn"')+' data-gi="'+gOf[i]+'"'+(c[0]==='Rushing'&&c[2]==='rush_yd'?' data-f0="'+esc(c[1])+'" data-f1="Rush Yd"':'')+da(c,i)+' title="'+esc(TT[c[2]]||((c[0]?c[0]+' ':'')+c[1]))+'">'+esc(c[1])+'</th>').join('')+'</tr></thead><tbody>';
 const n=cols.length+1;
 rows.forEach(r=>{const st=r[1];
  h+='<tr class="ps-'+st+(r[0]>wl?' ps-fut':'')+'"><td class="plgk">'+fb(r[0])+'</td><td class="plgo2">'+opp(r)+'</td><td class="plgr2">'+rk(r,pos)+'</td>';
  if(st==='b')h+='<td class="plgp"></td>'+cols.map((c,i)=>'<td'+da(c,i)+'></td>').join('');
  else if(st==='n')h+='<td class="plgm" colspan="'+n+'"><span class="plgb" title="Did not play">DNP</span></td>';   // played week, no stat line
  else if(st==='u')h+='<td class="plgm" colspan="'+n+'"><span class="plgt" title="Kickoff (ET)">'+esc(r[5]||'TBD')+'</span></td>';   // not yet played: kickoff
  else if(r[4]==null)h+='<td class="plgp plgz" title="Points not known yet">'+fb('–')+'</td>'+cols.map((c,i)=>'<td'+da(c,i)+'></td>').join('');   // a finished playoff week with no points in the data yet
  else h+='<td class="plgp"'+(st==='l'?' title="Live"':'')+'>'+fb(r2(r[4]))+'</td>'+cols.map((c,i)=>{if(r.length<=5)return '<td'+da(c,i)+'></td>';const v=r[5+i],[cl,tt]=sc(c[2],v,pos);return '<td'+(cl?' class="'+cl+'"':'')+(tt?' title="'+tt+'"':'')+da(c,i)+'>'+fb(v==null?'–':v)+'</td>'}).join('');   // points only (playoff weeks): stat cells empty
  h+='</tr>'});
 return h+'</tbody></table></div></section>'}
// smFit: the summary strip's chips (tileFit = the site's rank-tile fitter: chip height = the figure's cap height), then every column's label
// and figure line centred in the column by glyph ink (first / last glyph side bearings from the canvas; the chip's box is its ink).
// Reads all, then writes (relative left offsets only).
const _pcv=document.createElement('canvas').getContext('2d');   // one canvas, reused (fitter memory rule 4)
function smFit(){const M=SC.querySelector('.plsm');if(!M||!M.offsetParent)return;if(window.tileFit)window.tileFit();

 const L=[...M.querySelectorAll('.plsl,.plsf')];L.forEach(e=>e.style.left='');
 const ink=e=>{const R=document.createRange();R.selectNodeContents(e);const b=R.getBoundingClientRect();let l=b.left,r=b.right;
  const tx=[...e.querySelectorAll('*')].concat([e]).flatMap(x=>[...x.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()));
  if(tx.length){const f=tx[0],g=tx[tx.length-1],cv=_pcv,m=(n,ch,s)=>{const c=getComputedStyle(n.parentElement);cv.font=c.fontWeight+' '+parseFloat(c.fontSize)*20+'px '+c.fontFamily;const t=cv.measureText(ch);return s?t.actualBoundingBoxLeft/-20:(t.width-t.actualBoundingBoxRight)/20};
   const fc=f.textContent.trimStart()[0],lc=g.textContent.trimEnd().slice(-1);
   const sx=n=>{const s=getComputedStyle(n.parentElement).textShadow,q=s&&s!=='none'?s.match(/(-?[\d.]+)px/):null;return q?parseFloat(q[1]):0};   // retro: the 1px text shadow is part of the ink (RETRO rule 11)
   if(!e.querySelector('.ch')||e.lastElementChild!==e.querySelector('.ch'))r+=-m(g,lc,0)+Math.max(0,sx(g));l+=m(f,fc,1)+Math.min(0,sx(f))}
  return [l,r]};
 const W=L.map(e=>{const c=e.parentElement.getBoundingClientRect(),[l,r]=ink(e);return (c.left+c.right)/2-(l+r)/2});
 L.forEach((e,i)=>{if(Math.abs(W[i])>.01)e.style.left=W[i].toFixed(3)+'px'})}
// stFit: (1) every narrow stat column (one- to three-digit figures: all but C-A / FG / XP) takes ONE width, the widest of them, so the
// figures stand on an even rhythm; the Opp column takes the slack. (2) Phones (< 760px): the smallest drop level (0 = every column)
// at which the table fits its wrapper; group-head colspans follow the visible columns. Reads, then writes, per level.
function stFit(){const t=SC.querySelector('.plgx');if(!t||!SC.offsetParent)return;const w=t.parentElement;t.removeAttribute('data-drop');
 t.querySelectorAll('.plgg th').forEach(g=>g.style.paddingLeft='');
 const H=[...t.querySelectorAll('.plgh th')],F=H.slice(4),u=1/(devicePixelRatio||1);
 // dynamic data-s and group-head colspans per active drop level k (runs BEFORE eq() so 1-col survivors like QB Rush Yd never inflate narrow columns)
 const syncS=k=>{const seen=new Set(),sIdx=new Set();let lastCi=-1,lastGi=null;
  F.forEach((h,j)=>{const vis=!(h.dataset.d&&+h.dataset.d<=k),first=vis&&!seen.has(h.dataset.gi);if(vis){seen.add(h.dataset.gi);lastCi=4+j;lastGi=h.dataset.gi}
   if(first){h.setAttribute('data-s','1');sIdx.add(4+j)}else h.removeAttribute('data-s')});
  H.forEach((h,ci)=>{if(ci===lastCi)h.setAttribute('data-last','1');else h.removeAttribute('data-last')});
  t.querySelectorAll('tbody tr').forEach(tr=>{if(tr.querySelector('.plgm'))return;[...tr.children].forEach((td,ci)=>{if(ci<4)return;if(sIdx.has(ci))td.setAttribute('data-s','1');else td.removeAttribute('data-s');if(ci===lastCi)td.setAttribute('data-last','1');else td.removeAttribute('data-last')})});
  t.querySelectorAll('.plgg th[data-g]').forEach(g=>{const all=g.dataset.g.split(' ').map(Number),vis=all.filter(i=>{const c=H[4+i];return !(c.dataset.d&&+c.dataset.d<=k)});
   g.colSpan=Math.max(1,vis.length);g.hidden=!vis.length;if(vis.length&&g.dataset.gi===lastGi)g.setAttribute('data-last','1');else g.removeAttribute('data-last');const sp=g.querySelector('span');if(sp)sp.hidden=vis.length<2;
   all.forEach(i=>{const c=H[4+i];if(c.dataset.f1){const solo=vis.length===1&&vis[0]===i;c.textContent=solo?c.dataset.f1:c.dataset.f0;c.classList.toggle('plgn',!solo)}})})};
 // widths: Wk, Opp, Rk at content; Pts capped at +4px slack; narrow stat columns one shared width; remaining slack shared across stat columns
 const K=H[0],R=H[2],P=H[3],eq=()=>{F.forEach(h=>h.style.width='');K.style.width='';R.style.width='';P.style.width='';t.style.width='auto';
   const kw=K.getBoundingClientRect().width,rw=R.getBoundingClientRect().width,pw=P.getBoundingClientRect().width;
   const v=F.filter(h=>h.offsetParent),cs=v.map(h=>getComputedStyle(h)),
    c=v.map((h,i)=>h.getBoundingClientRect().width-parseFloat(cs[i].paddingLeft)-parseFloat(cs[i].paddingRight)),
    m=Math.max(0,...c.filter((x,i)=>v[i].classList.contains('plgn'))),nat=t.getBoundingClientRect().width,
    cn=c.map((x,i)=>v[i].classList.contains('plgn')?m:x),grow=cn.reduce((a,x,i)=>a+x-c[i],0),
    rem=w.getBoundingClientRect().width-nat-grow,
    ps=rem>0?Math.min(4,Math.floor(rem/(v.length+1)/u)*u):0,
    s=v.length?Math.max(0,Math.floor((rem-ps)/v.length/u)*u):0;
   v.forEach((h,i)=>h.style.width=(cn[i]+s+parseFloat(cs[i].paddingLeft)+parseFloat(cs[i].paddingRight)).toFixed(4)+'px');
   K.style.width=kw.toFixed(4)+'px';R.style.width=rw.toFixed(4)+'px';P.style.width=(pw+ps).toFixed(4)+'px';t.style.width='';return [m,s,nat+grow]};
 const max=Math.max(0,...H.filter(x=>x.dataset.d).map(x=>+x.dataset.d));let k=0;syncS(0);let m=eq();
 const fits=()=>t.getBoundingClientRect().width<=w.getBoundingClientRect().width+.05&&t.style.width===''&&m[1]>=0;
 const nat=()=>{t.style.width='auto';const o=t.querySelector('.plgh .plgo2'),ow=o.style.width;o.style.width='1px';const r=t.getBoundingClientRect().width;o.style.width=ow;t.style.width='';return r};
 if(innerWidth<760)while((nat()>w.getBoundingClientRect().width+.05||m[2]>w.getBoundingClientRect().width+.05)&&k<max){k++;t.dataset.drop=k;syncS(k);m=eq()}
 // DNP / kickoff cells (colspan from the Pts column) start where the column's widest Pts figure starts
 {const P=[...t.querySelectorAll('tbody td.plgp>b')],hp=H[3].getBoundingClientRect(),cs=getComputedStyle(H[3]);t.style.removeProperty('--plgm');
  if(P.length){const wm=Math.max(...P.map(b=>b.getBoundingClientRect().width));t.style.setProperty('--plgm',(hp.right-parseFloat(cs.paddingRight)-wm-hp.left).toFixed(3)+'px')}}
 // column-group separators (PS-4c): one 1px rule before the first column of each stat group, at the middle of the gap between the
 // previous column's rightmost figure and this column's leftmost one (so the ink gaps either side are equal), device-pixel snapped,
 // the full height of the head band (frame colour: the band is the divider colour) and of the rows (--row-divider)
 {w.querySelectorAll('.plgsep').forEach(e=>e.remove());t.querySelectorAll('thead th').forEach(c=>{c.classList.remove('plgs');c.style.removeProperty('--sx')});const wr=w.getBoundingClientRect(),G=[];
  const ink=(i,side)=>{let v=side?-1e9:1e9;t.querySelectorAll('tr').forEach(tr=>{const c=[...tr.children];let k=0,cell=null;for(const x of c){if(k===i&&x.colSpan===1){cell=x;break}k+=x.colSpan}
    if(!cell||!cell.textContent.trim()||!cell.offsetParent||tr.parentElement.tagName==='THEAD'&&tr.classList.contains('plgg'))return;const R=document.createRange();R.selectNodeContents(cell);const r=R.getBoundingClientRect();if(!r.width)return;v=side?Math.max(v,r.right):Math.min(v,r.left)});return v};
  H.forEach((h,i)=>{if(!h.dataset.s||!h.offsetParent)return;let p=i-1;while(p>=0&&!H[p].offsetParent)p--;const a=ink(p,1),b=ink(i,0),x=Math.round(((a+b)/2-.5-wr.left)/u)*u;
   G.push([+(x-(a-wr.left)).toFixed(3),+((b-wr.left)-x-1).toFixed(3)]);
   // rows: one segment per run of rows without a merged cell or Bye row (DNP / kickoff / Bye read cleanly with no rule through them)
   // head band (PS-4d: sticky): the rule is drawn by the band's own cells (::before at --sx), so it moves with the band
   const sb=c=>{if(!c)return;const r=c.getBoundingClientRect();c.classList.add('plgs');c.style.setProperty('--sx',(x-(r.left-wr.left)).toFixed(3)+'px')};
   const gh=t.querySelector('.plgg th[data-gi="'+h.dataset.gi+'"]');
   sb(h);sb(gh);
   // super-header span alignment (PS-6 Pass 2): align span left edge flush with first visible column's leftmost ink (clamped so it never clips/widens)
   if(gh&&!gh.hidden){const sp=gh.querySelector('span');if(sp&&!sp.hidden){const gr=gh.getBoundingClientRect(),pr=parseFloat(getComputedStyle(gh).paddingRight)||0,R=document.createRange();R.selectNodeContents(sp);
     const sw=R.getBoundingClientRect().width,sx=x-(gr.left-wr.left),maxPl=Math.max(0,gr.width-pr-sw),pl=Math.min(Math.max(sx+9,b-gr.left),maxPl);
     gh.style.paddingLeft=Math.max(0,pl).toFixed(3)+'px'}}
   const segs=[];let s0=null,s1=null;
   [...t.tBodies[0].rows].forEach(tr=>{const r=tr.getBoundingClientRect();if(tr.querySelector('.plgm')||tr.classList.contains('ps-b')){if(s0!==null)segs.push(['plgsep plgsr',s0-wr.top,s1-s0]);s0=null}else{if(s0===null)s0=r.top;s1=r.bottom}});
   if(s0!==null)segs.push(['plgsep plgsr',s0-wr.top,s1-s0]);
   segs.forEach(([c,top,hh])=>{const e=document.createElement('i');e.className=c;e.setAttribute('aria-hidden','true');e.style.cssText='left:'+x.toFixed(3)+'px;top:'+top.toFixed(3)+'px;height:'+hh.toFixed(3)+'px';w.appendChild(e)})});
  t.dataset.sep=JSON.stringify(G)}
 // band (PS-4d): row 2 sticks right under row 1 (one block, --plg1); the band's surface is ONE box (the first head cell's ::after,
 // the band's full width x height: --plbw / --plbz), so its fill and the retro grain run on across cells and rows with no seam
 {const g=t.querySelector('.plgg'),gh=g?g.getBoundingClientRect().height:0;t.style.setProperty('--plg1',gh+'px');
  t.style.setProperty('--plbw',t.getBoundingClientRect().width+'px');t.style.setProperty('--plbz',t.tHead.getBoundingClientRect().height+'px')}
 window.__psFit={pos:t.className,drop:k,nat:+nat().toFixed(3),box:+w.getBoundingClientRect().width.toFixed(3),fits:nat()<=w.getBoundingClientRect().width+.05,sep:JSON.parse(t.dataset.sep||'[]'),col:+m[0].toFixed(3),add:+m[1].toFixed(3),min:+m[2].toFixed(3)}}
const avn=n=>{const r=typeof AVR!=='undefined'?AVR[n]:null;return '<i class="pav'+(r?' av av-'+r:' nl')+'" aria-hidden="true"></i>'};
S.addEventListener('change',ev=>{if(ev.target.name!=='psv'||!cur)return;const h=hashOf(cur.kind,cur.id,RH.checked?'h':'s');if(location.hash!==h)history.replaceState(history.state,'',h);requestAnimationFrame(()=>{trFit();stFit();smFit()})});
addEventListener('resize',()=>requestAnimationFrame(()=>{if(!S.hidden){fitT();trFit();stFit();smFit()}}));
// the page's tile fitter also runs on clicks / changes (and rewrites the chips): refit the strip after it
['click','change'].forEach(t=>document.addEventListener(t,()=>{if(!S.hidden)requestAnimationFrame(()=>requestAnimationFrame(smFit))}));
return {show,route};
}
})();