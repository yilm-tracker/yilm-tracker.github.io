/* GAME BOX-SCORE SHEET (RC-1). Identical file in both trackers; rebuild.py places the sheet shell + this script
   OUTSIDE the panes right after Player Sheet (.pts). Lazy-fetches window.GLF once on first click (or reads inline
   window.GLD on non-lazy past-season pages). Tapping a current-season player (data-ps) opens Player Sheet on top. */
(function(){
const S=document.getElementById('gls'),BK=document.getElementById('glbk');if(!S)return;
const T=document.getElementById('glsT'),SS=S.querySelector('.ptss'),SWC=S.querySelector('.gl-swc'),SW=S.querySelector('.gl-sw');
const CA=S.querySelector('.gl-col-a'),CB=S.querySelector('.gl-col-b'),XB=S.querySelector('.ptsx');
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fmt=x=>{const v=Math.round((Math.abs(+x||0)+1e-9)*100)/100;return (+x<0&&v>0?'\u2212':'')+v.toFixed(2)};
const av=t=>{const r=typeof AVR!=='undefined'?AVR[t]:null;if(r)return '<i class="pav av av-'+r+'" aria-hidden="true"></i>';const u=DATA&&DATA.av&&DATA.av[t];return (u&&/^data:image\//.test(u))?'<i class="pav" style="background-image:url(\''+esc(u)+'\');background-size:cover" aria-hidden="true"></i>':''};
const nfl=c=>c?'<em class="nfl n-'+esc(c)+'"><span class="ct">'+esc(c)+'</span></em>':'';

let DATA=null,PEND=null,TOK=0,BACK=null;

function load(){
  if(DATA)return Promise.resolve(DATA);
  if(window.GLD){DATA=window.GLD;return Promise.resolve(DATA)}
  if(PEND)return PEND;
  const u=window.GLF;
  if(!u)return Promise.reject(new Error('no lineup data'));
  PEND=fetch(u).then(r=>{
    if(!r.ok){const e=new Error(r.status);e.st=r.status;throw e}
    return r.json();
  }).then(d=>{DATA=d;return d}).catch(e=>{
    PEND=null;
    if(e.st===404){try{if(!sessionStorage.getItem('dt-gl404')){sessionStorage.setItem('dt-gl404','1');location.reload()}}catch(_){}}
    throw e;
  });
  return PEND;
}

const FRAMES='<section class="plp gl-p plpw" aria-busy="true"><div class="plh"><b>Starters</b></div><div class="gl-sk"></div></section>'
  +'<section class="plp gl-p gl-bn plpw" aria-busy="true"><div class="plh"><b>Bench</b></div><div class="gl-sk"></div></section>';

function openShell(title,sub,body){
  T.textContent=title||'Game lineups';
  SS.innerHTML=sub?'<span class="ptsm">'+esc(sub)+'</span>':'';
  if(SWC)SWC.hidden=true;
  SW.innerHTML='';
  CA.innerHTML=body;CB.innerHTML='';
  S.dataset.side='a';
  if(S.hidden){
    S.hidden=false;
    if(BK)BK.hidden=false;
    document.documentElement.classList.add('ptlock');
  }
  XB.focus({preventScroll:true});
}

function close(){
  TOK++;
  if(S.hidden)return;
  S.hidden=true;
  if(BK)BK.hidden=true;
  if(!document.querySelector('.pts:not([hidden])'))document.documentElement.classList.remove('ptlock');
  const b=BACK;BACK=null;
  if(b&&b.focus)b.focus({preventScroll:true});
}

function rowHtml(r){
  const [name,pos,nc,pts,pid,sl]=r;
  const emp=!pos&&name==='Empty slot';
  const pill=emp?'<i class="gl-ep" aria-hidden="true">\u2013</i>':(pos?'<i class="pz p-'+esc(pos.toLowerCase())+'">'+esc(pos)+'</i>':'<i class="gl-ep" aria-hidden="true">\u2013</i>');
  const pa=pid?' data-ps="'+esc(pid)+'" role="button" tabindex="0" aria-label="Open '+esc(name)+'"':'';
  const pc=pts<0?' ng':(pts===0?' z':'');
  const flx=sl?'<span class="gl-flx">'+esc(sl)+'</span>':'';
  return '<div class="gl-r">'+pill+'<span class="gl-nm"><span class="gl-pn'+(emp?' emp':'')+'"'+pa+'>'+esc(name)+'</span>'+nfl(nc)+flx+'</span><b class="gl-pt'+pc+'">'+fmt(pts)+'</b></div>';
}

function colHtml(side,res){
  const wl=res==='t'?'<i class="wl t">T</i>':(res==='w'?'<i class="wl w">W</i>':'<i class="wl l">L</i>');
  const stSum=side.st.reduce((a,r)=>a+(+r[3]||0),0);
  const bnSum=side.bn.reduce((a,r)=>a+(+r[3]||0),0);
  const hdr='<div class="gl-th">'+av(side.t)+'<span class="gl-thn">'+esc(side.t)+'</span><span class="gl-thr">'+wl+'<b class="gl-ths">'+fmt(side.s)+'</b></span></div>';
  const stSec='<section class="plp gl-p" aria-label="'+esc(side.t)+' starters"><div class="plh"><b>Starters</b><span class="gl-tot">'+fmt(stSum)+'</span></div>'
    +(side.st.length?'<div class="gl-list">'+side.st.map(rowHtml).join('')+'</div>':'<p class="plge">No starters recorded.</p>')+'</section>';
  const bnSec='<section class="plp gl-p gl-bn" aria-label="'+esc(side.t)+' bench"><div class="plh"><b>Bench</b><span class="gl-tot">'+fmt(bnSum)+'</span></div>'
    +(side.bn.length?'<div class="gl-list">'+side.bn.map(rowHtml).join('')+'</div>':'<p class="plge">No bench players recorded.</p>')+'</section>';
  return hdr+stSec+bnSec;
}

function setSide(sd){
  S.dataset.side=sd;
  SW.querySelectorAll('.gl-tab').forEach(b=>b.setAttribute('aria-selected',String(b.dataset.side===sd)));
  (sd==='a'?CA:CB).scrollTop=0;
}

function render(g,focusTeam){
  const tie=Math.abs(g.a.s-g.b.s)<1e-6;
  const margin=Math.abs(g.a.s-g.b.s);
  const ra=tie?'t':'w',rb=tie?'t':'l';
  T.textContent=g.y+' \u00b7 Week '+g.w;
  const parts=['Regular season',tie?'Tie':'Margin '+fmt(margin)];
  const isCur=DATA&&g.y===DATA.cy;
  if(!isCur){
    if(g.src&&g.src!=='Regular season')parts.push(g.src);
    if(g.wh)parts.push('Whole-point');
  }
  SS.innerHTML='<span class="ptsm">'+esc(parts.join(' \u00b7 '))+'</span>';

  const tab=(sd,side,res)=>{
    const wl=res==='t'?'<i class="wl t">T</i>':(res==='w'?'<i class="wl w">W</i>':'<i class="wl l">L</i>');
    return '<button type="button" class="gl-tab" role="tab" aria-selected="false" data-side="'+sd+'">'
      +'<span class="gl-t1">'+av(side.t)+'<span class="gl-tn">'+esc(side.t)+'</span></span>'
      +'<span class="gl-t2">'+wl+'<b class="gl-sc">'+fmt(side.s)+'</b></span></button>';
  };
  SW.innerHTML=tab('a',g.a,ra)+tab('b',g.b,rb);
  if(SWC)SWC.hidden=false;

  CA.innerHTML=colHtml(g.a,ra);
  CB.innerHTML=colHtml(g.b,rb);
  CA.scrollTop=0;CB.scrollTop=0;

  const initSide=(focusTeam&&g.b.t===focusTeam)?'b':'a';
  setSide(initSide);

  if(S.hidden){
    S.hidden=false;
    if(BK)BK.hidden=false;
    document.documentElement.classList.add('ptlock');
  }
  requestAnimationFrame(()=>XB.focus({preventScroll:true}));
}

function open(key,focusTeam,from){
  BACK=from||document.activeElement;
  const t=++TOK;
  const p=String(key||'').split('|');
  const title=p.length>=2?(p[0]+' \u00b7 Week '+p[1]):'Game lineups';
  const tm=setTimeout(()=>{if(t===TOK&&!DATA)openShell(title,'Loading lineups\u2026',FRAMES)},300);
  load().then(d=>{
    clearTimeout(tm);
    if(t!==TOK)return;
    const g=d&&d.G&&d.G[key];
    if(!g){openShell(title,'','<section class="plp gl-p"><p class="plge">Lineup data not available for this game.</p></section>');return}
    render(g,focusTeam);
  }).catch(()=>{
    clearTimeout(tm);
    if(t!==TOK)return;
    openShell(title,'','<section class="plp gl-p plpf"><button type="button" class="plgr">Couldn\u2019t load. Tap to retry</button></section>');
    const btn=CA.querySelector('.plgr');
    if(btn)btn.addEventListener('click',()=>open(key,focusTeam,BACK),{once:true});
  });
}

SW.addEventListener('click',ev=>{
  const b=ev.target.closest&&ev.target.closest('.gl-tab[data-side]');
  if(b)setSide(b.dataset.side);
});
XB.addEventListener('click',close);
if(BK)BK.addEventListener('click',close);

document.addEventListener('keydown',ev=>{
  if(ev.key==='Escape'&&!S.hidden){
    const ps=document.querySelector('.pts:not(.gls)');
    if(ps&&!ps.hidden)return;
    ev.preventDefault();close();return;
  }
  if(ev.key!=='Enter'&&ev.key!==' ')return;
  const psTgt=ev.target.closest&&ev.target.closest('[data-ps]');
  if(psTgt)return;
  const b=ev.target.closest&&ev.target.closest('[data-gl]');
  if(!b||S.contains(b))return;
  ev.preventDefault();
  open(b.dataset.gl,b.dataset.glf||'',b);
});

document.addEventListener('click',ev=>{
  const psTgt=ev.target.closest&&ev.target.closest('[data-ps]');
  if(psTgt)return;
  const b=ev.target.closest&&ev.target.closest('[data-gl]');
  if(!b||S.contains(b))return;
  ev.preventDefault();
  open(b.dataset.gl,b.dataset.glf||'',b);
});

window.GLS={open,close};
})();
