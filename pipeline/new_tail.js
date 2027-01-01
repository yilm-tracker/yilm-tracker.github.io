// FL(): the web fonts are still loading. The page stays hidden until they have loaded and the fitters have run on them, and every
// fitter runs again on fonts.ready, so a fitter's first pass while they load is never seen: it is skipped (2026-11-04, WebKit memory).
const FL=()=>!!(document.fonts&&document.fonts.status==='loading');
const fn=n=>n;  // data files use full team names
const OPEN=new Set();
const MAX=Math.max(...Object.values(T).map(d=>d[3]));
const esc=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;");
const V=Object.values(T);
const MAXPA=Math.max(...V.map(d=>d[6]));
const MAXLUCK=Math.max(...V.map(d=>Math.abs(d[12])));
const ALLSC=Object.values(WK).flat().flatMap(g=>[g[2],g[3]]);
const SCHI=Math.max(...ALLSC),SCLO=30;
const rankOf=(v,i,low)=>1+V.filter(d=>low?d[i]<v-1e-9:d[i]>v+1e-9).length;
const tied=(v,i)=>V.filter(d=>Math.abs(d[i]-v)<1e-9).length>1;
// SIM-1 (2026-12-02): no SO on the page = the season's sim is settled (rebuild.py SIM_SETTLED): no sim columns, no Season sim block
const SIM=typeof SO!=='undefined';
// SIM-1b: a final season's facts in the sim's places (rebuild.py FINP from finals.py): {team:[place, round]}; none = plain removal
const FIN=!SIM&&typeof FINP!=='undefined'?FINP:null,SEED=!SIM&&!FIN&&typeof SEEDP!=='undefined'?SEEDP:null,ordS=n=>n+(n%100>=10&&n%100<=20?'th':({1:'st',2:'nd',3:'rd'}[n%10]||'th')),PRK={Champion:4,'Runner-up':3,'Semi-final':2,'Wild card':1,Missed:0};
const CPO=!!((FIN||SEED)&&H.slice(0,typeof PO!=='undefined'?PO:6).some(t=>((FIN||SEED)[t]||[])[1]==='Missed'));
// the Playoffs column's "Missed" in the muted text colour (a final-season rule only, so current-season pages keep their CSS byte for byte)
if(FIN){const st=document.createElement('style');st.textContent='.dtt td.dmi:not(#z){color:var(--text-dim)!important}';document.head.appendChild(st)}
const tone=r=>r==1?'gold':r<=3?'g':r>=NT?'b last':r>NT-3?'b':'';
const rkt=(v,dp)=>`<b class="rkb ${tone(Math.round(v))}">${dp?v.toFixed(dp):v}</b>`;
const dpR=(i,t)=>{const v=DP[t][i];return 1+Object.keys(DP).filter(u=>DP[u][i]<v-1e-9).length},dpT=(i,t)=>Object.keys(DP).filter(u=>u!==t&&Math.abs(DP[u][i]-DP[t][i])<1e-9).length>0;
const chip=(r,t)=>`<span class="ch ${tone(r)}"><span class="ct">${t?'T':''}${r}</span></span>`;
const luck=v=>`${v>0?'+':v<0?'−':''}${Math.abs(v).toFixed(2)}`;
const seg=r=>`<div class="seg10 ${tone(r)}" role="img" aria-label="Rank ${r} of ${NT}">${Array.from({length:NT},(_,k)=>`<i${k<NT+1-r?' class="on"':''}></i>`).join('')}</div>`;
const rankSk=t=>1+Object.values(SK).filter(v=>v[0]>SK[t][0]+1e-9).length;
const tiedSk=t=>Object.values(SK).filter(v=>Math.abs(v[0]-SK[t][0])<1e-9).length>1;
const rankEf=t=>1+Object.values(EF).filter(v=>v[0]>EF[t][0]+1e-9).length;
const tiedEf=t=>Object.values(EF).filter(v=>Math.abs(v[0]-EF[t][0])<1e-9).length>1;
const pct=x=>(Math.max(0,Math.min(1,x))*100).toFixed(1)+'%';

const star=(cx,cy,R,r)=>Array.from({length:10},(_,k)=>{const a=-Math.PI/2+k*Math.PI/5,q=k%2?r:R;return (cx+q*Math.cos(a)).toFixed(2)+","+(cy+q*Math.sin(a)).toFixed(2)}).join(" ");
function season(t){
  // Columns: paired bars (team score: green win / red loss; opponent score: grey), week number, team score rank tile, opponent score rank tile.
  const N=14,S=25,L=44,bw=13,top=4,base=36,y=v=>base-(base-top)*Math.max(0,Math.min(1,(v-SCLO)/(SCHI-SCLO)));
  const WY=47,R1=61,R2=76,TW=19,TH=13,H=84;
  const bl=(cy,fs)=>(cy+0.349*fs).toFixed(2); // alphabetic baseline that centres cap-height glyphs on cy
  // Opponent tick: thin white line; week high = darker gold, week low = burgundy, both with a white frame.
  // Every tick sits on a thin navy keyline so it separates cleanly from the green/red bar behind it.
  const KL=.8;
  const tick=(x,yy,k)=>{const big=k!=='n',w=bw+(big?6.5:6),h=big?4:2,x0=x-(big?3.25:3),y0=yy-h/2;
    let o=`<rect x="${(x0-KL).toFixed(2)}" y="${(y0-KL).toFixed(2)}" width="${(w+2*KL).toFixed(2)}" height="${(h+2*KL).toFixed(2)}" rx="${big?1.6:.9}" fill="var(--deck)"/>`;
    if(k==='n')return o+`<rect x="${x0}" y="${y0.toFixed(2)}" width="${w}" height="${h}" fill="var(--chalk)"/>`;
    return o+`<rect x="${x0+.45}" y="${(y0+.45).toFixed(2)}" width="${w-.9}" height="${h-.9}" rx="1" fill="${k==='hi'?'#cf9a2c':'#a24253'}" stroke="var(--chalk)" stroke-width=".9"/>`};
  const tile=(cx,cy,r,mode)=>{const k=r===1?'gold':r<=3?'g':r===NT?'last':r>NT-3?'b':'n';
    const st={gold:['rgba(244,196,81,.16)','#f4c451','rgba(244,196,81,.5)'],g:['var(--win-bg)','var(--win)',''],b:['var(--loss-bg)','var(--loss)',''],last:['var(--loss-bg)','var(--loss)','rgba(255,93,115,.6)'],n:['var(--line)','var(--steel)','']}[k];
    return `<rect${mode==='opp'?' opacity=".55"':''} x="${cx-TW/2}" y="${cy-TH/2}" width="${TW}" height="${TH}" rx="3" fill="${st[0]}"${st[2]?` stroke="${st[2]}" stroke-width="1"`:''}/>`+
           `<text x="${cx}" y="${bl(cy,9.5)}" text-anchor="middle" font-size="9.5" font-weight="500" ${mode==='opp'?'style="fill:var(--text-dim)"':`fill="${st[1]}"`}>${r}</text>`};
  const played=Object.fromEntries(WK[t].map(g=>[g[0],g]));
  const lab=(cy,txt)=>`<text x="0" y="${bl(cy,12.5)}" font-family="var(--display)" font-size="12.5" font-weight="600" letter-spacing=".6" fill="var(--steel)">${txt}</text>`;
  let s=`<svg class="szn" viewBox="0 0 ${L+N*S} ${H}" role="img" aria-label="Season: ${WK[t].map(g=>`Wk ${g[0]} ${g[2]>g[3]?'W':'L'} ${g[2].toFixed(2)}-${g[3].toFixed(2)}, score rank ${g[4]}, opponent rank ${g[5]}`).join('; ')}">`+
    lab(WY,'WK')+lab(R1,'RANK')+lab(R2,'OPP');
  for(let wk=1;wk<=N;wk++){const cx=L+(wk-.5)*S,x=cx-bw/2,g=played[wk];
    if(g){const won=g[2]>g[3],LAST=NT,hi=g[4]===1,lo=g[4]===LAST,ohi=g[5]===1,olo=g[5]===LAST,
      // paired bars: the team (green win / red loss) beside its opponent (grey)
      c=won?'var(--win)':'var(--loss)',oc='var(--steel)',oo='.42',
      w1=7.5,w2=5,gp=1,xa=cx-(w1+w2+gp)/2,xb=xa+w1+gp;
      s+=`<rect x="${xa}" y="${y(g[2]).toFixed(1)}" width="${w1}" height="${(base-y(g[2])).toFixed(1)}" rx="1.2" fill="${c}"/>`+
         `<rect x="${xb}" y="${y(g[3]).toFixed(1)}" width="${w2}" height="${(base-y(g[3])).toFixed(1)}" rx="1.2" fill="${oc}" opacity="${oo}"/>`+
         `<text x="${cx}" y="${bl(WY,12)}" text-anchor="middle" font-size="12" fill="var(--steel)">${wk}</text>`+
         tile(cx,R1,g[4],'me')+tile(cx,R2,g[5],'opp');
    }else{
      s+=`<rect x="${x+.5}" y="${top+.5}" width="${bw-1}" height="${base-top-1}" rx="1.5" fill="none" stroke="var(--line)" stroke-dasharray="2 2"/>`+
         `<text x="${cx}" y="${bl(WY,12)}" text-anchor="middle" font-size="12" fill="var(--text-dim)">${wk}</text>`;}
  }
  return s+`</svg>`;
}
function draw(med){
  if(med==='s')return sgDraw();if(med==='m')med=true;else if(med==='h')med=false;
  const o=med?M:H;
  const wl=x=>{const e=T[x];return med?[e[0]+e[2],e[1]+G-e[2]]:[e[0],e[1]]};
  document.getElementById('list').innerHTML=o.map((t,i)=>{
    const d=T[t],w=d[0],l=d[1],mw=d[2],[rw0,rl0]=wl(t);
    const refs=[[0,'1st'],[1,'Bye'],[5,'Play-Off']];
    const gbOf=k=>{const [rw,rl]=wl(o[k]);const g=((rw-rw0)+(rl0-rl))/2;return g%1?g.toFixed(1):String(g)};
    const rf=refs.filter(([k])=>i>k);
    const gbH='';  // Games back (and the leader's 'Leader' label) removed from the card 2026-11-02
    // Could have in both modes (2026-11-17, job 2); Median adds one values-only line under the streak row, H2H then Top-N (the
    // desktop table's Median W-L values), full wording in title / aria-label. rrFit then hangs Could have below that line.
    const bkt=`H2H ${w}-${l} · Top-${(typeof NT!=='undefined'?NT:10)/2} ${mw}-${G-mw}`;
    const bk=med?`<div class="bkl" title="${bkt}" aria-label="${bkt}">${w}-${l} · ${mw}-${G-mw}</div>`:'';
    const sub=`<div class="chl">Could have</div><div class="cw">Won <b>${CH[t][0]}</b></div><div class="cw">Lost <b>${CH[t][1]}</b></div>`;
    const P=med?PM:PH,dl=P.indexOf(t)-i,a=(med?POS.M:POS.H)[t];
    const tri=p=>`<svg class="tri" viewBox="0 0 8 7" aria-hidden="true"><path d="${p}"/></svg>`;
    const mv=dl>0?`<span class="mv up">${tri('M4 0L8 7H0Z')}${dl}</span>`:dl<0?`<span class="mv dn">${tri('M0 0H8L4 7Z')}${-dl}</span>`:`<span class="mv eq">–</span>`;
    const r=WK[t].map(g=>g[2]>g[3]?'W':'L'),lastR=r[r.length-1];let n=0;for(let k=r.length-1;k>=0&&r[k]===lastR;k--)n++;
    const BYT=0;  // YILM has no byes (as on the league's own site): playoff line only, no Bye odds
    const miss=CPO&&((FIN||SEED)[t]||[])[1]==='Missed';
    const tc=CPO?(miss?'tier-out':'tier-po'):(i<BYT?'tier-bye':i<PO?'tier-po':'tier-out');
    const th=CPO?(i===0?['tier-po']:null):(i===0?['tier-po']:i===PO?['tier-out','po','Playoff line',`Top ${PO} in`]:null);  // YILM: no bye; one line under the last playoff seed
    // a cutoff line (YILM-site style: label, rule, count) under the last seed of a tier; no tier banners
    const tierHtml=th?`${i?`</section><div class="pline pl-${th[1]}" role="separator" aria-label="${th[2]}: ${th[3]}"><b>${th[2]}</b><i></i><span>${th[3]}</span></div>`:''}<section class="tcard ${th[0]}">`:'';
    const op=OPEN.has(t);
    const strip=WK[t].map(g=>{const won=g[2]>g[3];return `<div class="gm"><div class="h"><span>Wk ${g[0]}</span><span class="res ${won?'w':'l'}"><span class="ct">${won?'W':'L'}</span></span></div><div class="sc">${g[2].toFixed(2)}${chip(g[4])}</div><div class="vs">vs ${esc(fn(g[1]))}</div><div class="os">${g[3].toFixed(2)}${chip(g[5])}</div></div>`}).join('')
      +FUT[t].map(g=>`<div class="gm fut"><div class="h"><span>Wk ${g[0]}</span></div><div class="up">Upcoming</div><div class="vs">vs ${esc(fn(g[1]))}</div></div>`).join('');
    return tierHtml+`<div class="r ${tc}${AVR[t]?" hav":""}${(CPO?miss:i>=PO)?' out':''}${op?' open':''}" data-t="${esc(t)}" tabindex="0" role="button" aria-expanded="${op}">
      <div class="rk">${i+1}</div>
      ${AVR[t]?`<i class="av rav av-${AVR[t]}" aria-hidden="true"></i>`:""}<div class="nm"><span class="tn">${esc(t)} ${mv}</span>${typeof FAAB!=='undefined'&&FAAB[t]!=null?`<label for="tab-wr" class="fab" title="FAAB left: $${FAAB[t]} of $${FAABB} (opens The Wire)"><b>$${FAAB[t]}</b><small>FAAB</small></label>`:''}</div>
      <span class="hl">${NIK[t]?`<em class="mgr">${esc(NIK[t])}</em>`:""}</span>
      <div class="sb s-pf"><div class="stx"><em class="lb">PF</em><span class="pf">${d[3].toFixed(2)}</span>${chip(d[4])} <i class="pw"><span class="pws">· </span><b class="pwv">${d[5].toFixed(2)}</b>/wk <b class="psd" title="Weekly spread: standard deviation of the team's weekly scores">±${SDV(t).toFixed(0)}</b></i></div>${seg(d[4])}</div>
      <div class="sb s-pa"><div class="stx"><em class="lb">PA</em><span class="v">${d[6].toFixed(2)}</span>${chip(d[7])} <i class="pw"><span class="pws">· </span><b class="pwv">${d[8].toFixed(2)}</b>/wk</i></div>${seg(d[7])}</div>
      <div class="sb s-lu"><div class="stx"><em class="lb">Tot Eff</em><span class="v">${EF[t][0].toFixed(0)}%</span>${chip(rankEf(t),tiedEf(t))} <i class="pw"><span class="pws">· </span><b class="lw">${EF[t][1].toFixed(2)}</b>/wk</i></div>${seg(rankEf(t))}</div>
      <div class="sb s-sk"><div class="stx spl dps"><span class="dpb dpd"><span class="dph"><em class="lb dpl">Dropped pts</em><i class="pw pu">/wk</i></span><span class="dpg">${['QB','RB','WR','TE'].map((k,i)=>LPOS.includes(k)?`<span class="dpc p-${k.toLowerCase()}"><b>${k}</b><span class="${DP[t][i]>=0.005?'':'z'}">${DP[t][i].toFixed(2)}</span>${chip(dpR(i,t),dpT(i,t))}</span>`:'').join('')}</span></span>${SIM?`<span class="dpb dso"><span class="dph"><em class="lb dpl">Season sim</em></span><span class="dpg sog">${[['Finish',SO[t][0].toFixed(1)],['#1',pctS(SO[t][1])],['Bye',pctS(SO[t][2])],['Playoffs',pctS(SO[t][3])]].map(([k,v],i)=>k==='Bye'?'':`<span class="dpc so s${i}"><b>${k}</b><span class="${i&&v==='0%'?'z':''}">${i?v:`<span class="sof ${tone(Math.round(SO[t][0]))}">${v}</span>`}</span></span>`).join('')}</span></span>`:FIN&&FIN[t]?`<span class="dpb dso sfn"><span class="dph"><em class="lb dpl">Final</em></span><span class="dpg sog"><span class="dpc so s1"><b>Finish</b><span>${ordS(FIN[t][0])}</span></span><span class="dpc so s3"><b>Playoffs</b><span${FIN[t][1]==='Missed'?' class="z"':''}>${FIN[t][1]}</span></span></span></span>`:SEED&&SEED[t]?`<span class="dpb dso sfn"><span class="dph"><em class="lb dpl">Seeded</em></span><span class="dpg sog"><span class="dpc so s1"><b>Seed</b><span>${ordS(SEED[t][0])}</span></span><span class="dpc so s3"><b>Playoffs</b><span${SEED[t][1]==='Missed'||SEED[t][2]?' class="z"':''}${SEED[t][2]?` title="${SEED[t][2]}" aria-label="${SEED[t][2]}"`:''}>${SEED[t][1]}</span></span></span></span>`:''}</div></div>
      <div class="st s2"><span><em class="lb">Opp<i class="lrk"> rk</i></em><span class="v">${d[9].toFixed(1)}</span>${chip(rankOf(d[9],9,true),tied(d[9],9))}</span><span><em class="lb">All-play</em><span class="v">${d[10]}-${d[11]}</span>${chip(rankOf(d[10],10,false),tied(d[10],10))}</span><span><em class="lb">Luck</em><span class="v">${luck(d[12])}<i class="lku" title="Expected wins (xW): all-play win rate × games played. Luck = actual wins − xW">${(d[10]/(d[10]+d[11])*(d[0]+d[1])).toFixed(2)} xW</i></span>${chip(rankOf(d[12],12,false),tied(d[12],12))}</span></div>
      <div class="side"><div class="rr${(String(rw0)+String(rl0)).length>2?" rr4":""}"><b>${rw0}-${rl0}</b></div><div class="l5r"><span class="sk ${lastR==='W'?'w':'l'}"><span class="ct">${lastR}${n}</span></span><span class="l5d" aria-label="Last 5 results">${WK[t].slice(-5).map(g=>`<i class="${g[2]>g[3]?'w':'l'}"></i>`).join('')}</span></div>${bk}${gbH}<div class="subw">${sub}</div></div>
      <div class="szw">${season(t)}</div>
      <div class="strip"${op?'':' hidden'}>${strip}</div></div>`}).join('')+'</section>';  // each tier is its own card (section.tcard)
}
// sim odds as shown: whole percent, '<1%' / '>99%' instead of a rounded 0 or 100 that the sim did not actually reach
function pctS(x){return x<=0?'0%':x>=100?'100%':x<1?'<1%':x>99?'>99%':Math.round(x)+'%'}
// weekly spread: standard deviation of a team's weekly scores (completed weeks)
function SDV(t){const a=WK[t].map(g=>g[2]),m=a.reduce((x,y)=>x+y,0)/a.length;return Math.sqrt(a.reduce((x,y)=>x+(y-m)*(y-m),0)/a.length)}
// ---- desktop (wide screens only, see the @media block in the head): every team in one sortable table above the cards
function dtab(med){
  let box=document.getElementById('dtab');
  if(!box){box=document.createElement('div');box.id='dtab';box.className='dtab';const l=document.getElementById('list');l.parentNode.insertBefore(box,l)}
  const o=med?M:H,N=o.length,PN=typeof PO!=='undefined'?PO:6,BY=0;  // YILM: no bye tier in the table either
  const wl=x=>{const e=T[x];return med?[e[0]+e[2],e[1]+G-e[2]]:[e[0],e[1]]};
  const sd=t=>{const a=WK[t].map(g=>g[2]),m=a.reduce((x,y)=>x+y,0)/a.length;return Math.sqrt(a.reduce((x,y)=>x+(y-m)*(y-m),0)/a.length)};
  const pc=x=>x<=0?'0%':x>=100?'100%':x<1?'<1%':x>99?'>99%':Math.round(x)+'%';
  const so=t=>typeof SO!=='undefined'&&SO[t]?SO[t]:null;
  const av=t=>typeof AVR!=='undefined'&&AVR[t]?`<i class="av dav av-${AVR[t]}" aria-hidden="true"></i>`:'';
  const tier=(i,t)=>CPO?(((FIN||SEED)[t]||[])[1]==='Missed'?'out':'po'):(i<BY?'bye':i<PN?'po':'out');
  const rows=o.map((t,i)=>{const d=T[t],[w,l]=wl(t),r=WK[t].map(g=>g[2]>g[3]?'W':'L'),lr=r[r.length-1];let n=0;for(let k=r.length-1;k>=0&&r[k]===lr;k--)n++;
    return {t,i,w,l,hw:d[0],hl:d[1],mw:d[2],pf:d[3],pfr:d[4],pw:d[5],sd:sd(t),pa:d[6],par:d[7],paw:d[8],apw:d[10],apl:d[11],apr:rankOf(d[10],10,false),xw:d[10]/Math.max(1,d[10]+d[11])*G,lk:d[12],ef:EF[t][0],st:lr+n,l5:WK[t].slice(-5).map(g=>g[2]>g[3]),s:so(t)}});
  const cols=[['seed','',r=>r.i],['team','Team',r=>r.t],['wl','W-L',r=>r.w-r.l/100],['st','Strk',null],['l5','Last 5',null],['pf','PF',r=>r.pf],['pw','Per wk ±',r=>r.pw],
    ['pa','PA',r=>r.pa],['paw','PA/wk',r=>r.paw],['ap','All-play',r=>r.apw],['xw','xWins',r=>r.xw],['lk','Luck',r=>r.lk],['ef','Tot eff',r=>r.ef],['fin','Finish',r=>r.s?-r.s[0]:0],['top','#1',r=>r.s?r.s[1]:0],['po','Playoffs',r=>r.s?r.s[3]:0]].slice(0,SIM?undefined:-3).concat(FIN?[['fx','Finish',r=>-FIN[r.t][0]],['pr','Playoffs',r=>PRK[FIN[r.t][1]]*100-FIN[r.t][0]]]:[]);
  const key=box.dataset.k||'seed',dir=+(box.dataset.d||1);
  const f=cols.find(c=>c[0]===key)[2];
  const sorted=key==='seed'?rows:[...rows].sort((a,b)=>dir*((key==='team'?a.t.localeCompare(b.t):f(b)-f(a))));
  const tcls={bye:'Bye · seeds 1–'+BY,po:'Playoffs · seeds '+(BY+1)+'–'+PN,out:'Chasing · seeds '+(PN+1)+'–'+N};
  let h='<table class="dtt"><thead>'+(SIM?'<tr class="dtg">'+cols.slice(0,-3).map(()=>'<th></th>').join('')+'<th colspan="3" class="dsim"><span>20k simulations</span></th></tr>':'')+'<tr>'+cols.map(c=>`<th data-k="${c[0]}"${c[2]?' class="srt'+(c[0]===key?' on':'')+(c[0]==='seed'?' rst'+(key!=='seed'?' act':''):'')+'"':''}${c[0]==='seed'?' title="Reset to standings order"':''}>${c[0]==='seed'?'<svg class="rsi" viewBox="0 0 16 16" aria-label="Reset sort"><path d="M3.2 8a4.8 4.8 0 1 0 1.5-3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M2.6 1.9v3.4H6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>':c[1]}</th>`).join('')+'</tr></thead><tbody>',lt='';
  for(const r of sorted){
    if(key==='seed'&&!CPO&&tier(r.i,r.t)!==lt){const pv=lt;lt=tier(r.i,r.t);if(pv){const pl=pv==='bye'?['bye','Bye line','Top '+BY+' bye']:['po','Playoff line','Top '+PN+' in'];h+=`<tr class="dtl"><td colspan="${cols.length}"><div class="pline pl-${pl[0]}" role="separator"><b>${pl[1]}</b><i></i><span>${pl[2]}</span></div></td></tr>`}}
    const k_=(h.match(/class="dtr /g)||[]).length;
    h+=`<tr class="dtr ${tier(r.i,r.t)}${k_%2?'':' dra'}" data-t="${esc(r.t)}"><td class="dsd">${typeof RNI!=='undefined'&&RNI[r.i+1]?`<img class="rni dri" src="${RNI[r.i+1]}" alt="${r.i+1}" aria-label="Rank ${r.i+1}">`:r.i+1}</td><td class="dtm"><span>${av(r.t)}${esc(r.t)}</span></td>`+
       `<td class="dwl"><b>${r.w}-${r.l}</b>${med?`<small class="wlb" title="H2H ${r.hw}-${r.hl} · Top-${N/2} ${r.mw}-${G-r.mw}">${r.hw}-${r.hl} · ${r.mw}-${G-r.mw}</small>`:''}</td><td><i class="dsk ${r.st[0]==='W'?'w':'l'}">${r.st}</i></td><td><span class="dl5">${r.l5.map(x=>`<i class="${x?'w':'l'}"></i>`).join('')}</span></td>`+
       `<td>${r.pf.toFixed(2)}${chip(r.pfr)}</td><td><b>${r.pw.toFixed(2)}</b><small>±${r.sd.toFixed(0)}</small></td><td>${r.pa.toFixed(2)}${chip(r.par)}</td><td><b>${r.paw.toFixed(2)}</b></td>`+
       `<td>${r.apw}-${r.apl}${chip(r.apr)}</td><td><b>${r.xw.toFixed(2)}</b></td><td class="${r.lk>=0.05?'up':r.lk<=-0.05?'dn':''}">${(r.lk>=0?'+':'−')+Math.abs(r.lk).toFixed(2)}</td><td>${r.ef.toFixed(0)}%</td>`+
       (SIM?(r.s?`<td class="dfin">${rkt(r.s[0],1)}</td><td class="c1">${pc(r.s[1])}</td><td class="c3">${pc(r.s[3])}</td>`:'<td class="dfin"></td><td></td><td></td>'):FIN?`<td class="dfx">${ordS(FIN[r.t][0])}</td><td class="dpr${FIN[r.t][1]==='Missed'?' dmi':''}">${FIN[r.t][1]}</td>`:'')+'</tr>'}
  box.innerHTML='<div class="dtp">'+h+'</tbody></table></div>';
  if(!box.dataset.w){box.dataset.w=1;box.addEventListener('click',e=>{
    const th=e.target.closest('th.srt');if(th){const k=th.dataset.k;box.dataset.d=box.dataset.k===k?-(+box.dataset.d||1):1;box.dataset.k=k===box.dataset.k&&+box.dataset.d===1?'seed':k;if(box.dataset.k==='seed')box.dataset.d=1;dtab(document.getElementById('bm').getAttribute('aria-pressed')==='true');return}
    const sg=e.target.closest('.sgt');if(sg){sgGo(sg.dataset.sg);return}
    const tr=e.target.closest('tr.dtr');if(!tr)return;const c=document.querySelector('#list .r[data-t="'+CSS.escape(tr.dataset.t)+'"]');
    if(c){c.scrollIntoView({behavior:'smooth',block:'start'});c.classList.remove('dfl');void c.offsetWidth;c.classList.add('dfl')}})}
}
const list=document.getElementById('list');
function toggle(row){const t=row.dataset.t;OPEN.has(t)?OPEN.delete(t):OPEN.add(t);const op=OPEN.has(t);row.classList.toggle('open',op);row.setAttribute('aria-expanded',op);row.querySelector('.strip').hidden=!op}
// shotgun rows (SG-1): the row's own button opens / closes its weeks; rows toggle independently
function sgTog(row){const t=row.dataset.t,b=row.querySelector('.sgh'),x=row.querySelector('.sgx');if(!b||!x)return;SGO.has(t)?SGO.delete(t):SGO.add(t);const op=SGO.has(t);
  row.classList.toggle('open',op);b.setAttribute('aria-expanded',op);x.hidden=!op;sgFit()}   // on close too (SG-3): a fresh draw of the open set
// a tally press (card or desktop table): Shotgun mode with that team open, its row top under the nav band (+16px), focus on its button
function sgGo(t){SGO=new Set([t]);set('s');const r=document.querySelector('#list .sgr[data-t="'+CSS.escape(t)+'"]');if(!r)return;
  const y=r.getBoundingClientRect().top+scrollY-((parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--tnh'))||0)+16);
  scrollTo({top:y,behavior:'instant'});const b=r.querySelector('.sgh');b&&b.focus({preventScroll:true})}
list.addEventListener('click',e=>{const sg=e.target.closest('.sgt');if(sg){e.stopPropagation();sgGo(sg.dataset.sg);return}
  const sh=e.target.closest('.sgh');if(sh){sgTog(sh.closest('.sgr'));return}if(e.target.closest('.sgr'))return;
  if(e.target.closest('.strip'))return;if(e.target.closest('.fab')){setTimeout(()=>{const n=document.querySelector('nav.tabs');n&&n.scrollIntoView({block:'start'})},0);return}const r=e.target.closest('.r');if(r)toggle(r)});
list.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.classList.contains('r')){e.preventDefault();toggle(e.target)}});
const bh=document.getElementById('bh'),bm=document.getElementById('bm');
// Shotgun (SG-1): a third button, only where SGT exists (BBP current season); YILM and past seasons keep the two-button switch byte-identical
let bs=null;if(typeof SGT!=='undefined'){bs=document.createElement('button');bs.id='bs';bs.setAttribute('aria-pressed','false');bs.innerHTML='Shotgun';bm.after(bs);bm.parentElement.classList.add('tg3');
}
// MODE = 'h' | 'm' | 's' (Shotgun). set() takes a mode; a boolean still means Median (true) / H2H (false)
let MODE='h';
function set(med){const md=med===true?'m':med===false?'h':med;MODE=md;const s=md==='s';
  bh.setAttribute('aria-pressed',md==='h');bm.setAttribute('aria-pressed',md==='m');if(bs)bs.setAttribute('aria-pressed',s);
  const pn=document.querySelector('.pane-st');if(pn&&pn.classList.contains('sgm')!==s){pn.classList.toggle('sgm',s);const dn=pn.querySelector('.dens');if(dn)dn.inert=s}
  if(!s)SGO=new Set();
  draw(md);if(s){const d=document.getElementById('dtab');if(d)d.innerHTML=''}else dtab(md==='m');
  if(window.tileFit)tileFit();tnFit();s2Fit();sbFit();if(window.rrFit)rrFit();if(window.nrdFit)nrdFit();if(typeof rniSnap==='function')rniSnap();if(window.dsFit)dsFit();if(s)sgFit()}  // names, Could have, streak tiles, desktop Nerd stack and the rank art's pixel snap too, in load order (2026-11-16, J1: rrFit ran 2 frames later on unfitted names, then tnFit moved the stat lines under it; a click fires no change, so rniSnap never ran)  // draw() rebuilds the rows: size their chips, then re-fit the stat lines as on load (2026-11-13; a press left Luck cut until a resize)
bh.onclick=()=>set(false);bm.onclick=()=>set(true);if(bs)bs.onclick=()=>{SGO=new Set();set('s')};
draw(false);if(!FL())dtab(false);
if(typeof AVR!=='undefined')document.querySelectorAll('.pav[data-avt]').forEach(e=>{const r=AVR[e.dataset.avt];if(r)e.classList.add('av','av-'+r);else e.classList.add('nl')});
function pfit(){document.querySelectorAll('.pr .pav.av+.psn').forEach(el=>{if(!el.offsetParent)return;el.style.fontSize='';let f=parseFloat(getComputedStyle(el).fontSize);while((el.scrollHeight>el.clientHeight+1||el.scrollWidth>el.clientWidth+1)&&f>11){f-=0.5;el.style.fontSize=f+'px'}})}
pfit();document.addEventListener('change',()=>requestAnimationFrame(pfit));
// standings card names: shrink a long name just enough to show in full (never an ellipsis)
// cap-height centre of a text box's line, measured from the bottom of the line box (font metrics via canvas)
function capC(e){const c=getComputedStyle(e),fs=parseFloat(c.fontSize);_cv.font=`${c.fontWeight} ${fs}px ${c.fontFamily}`;const m=_cv.measureText('H'),a=m.fontBoundingBoxAscent,d=m.fontBoundingBoxDescent,lh=c.lineHeight==='normal'?a+d:parseFloat(c.lineHeight);
  return {lh,c:(lh-a-d)/2+d+m.actualBoundingBoxAscent/2}}
function mvAl(){
  document.querySelectorAll('.board .r:not(.sg0) .nm').forEach(n=>{if(!n.offsetParent)return;const t=n.querySelector('.tn'),v=n.querySelector('.mv'),f=n.querySelector('.fab');if(!t)return;
  const cap=e=>{const c=getComputedStyle(e);_cv.font=`${c.fontWeight} ${c.fontSize} ${c.fontFamily}`;return _cv.measureText('H').actualBoundingBoxAscent};
  if(v)v.style.verticalAlign=((cap(t)-cap(v))/2)+'px';
  // top of the name's capitals level with the top of the team logo
  n.style.marginTop='0px';const lg=n.closest('.r').querySelector('.rav');if(lg&&lg.getBoundingClientRect().height>0){
    const c=getComputedStyle(t);_cv.font=`${c.fontWeight} ${c.fontSize} ${c.fontFamily}`;const m=_cv.measureText('H'),a=m.fontBoundingBoxAscent,d=m.fontBoundingBoxDescent,lh=parseFloat(c.lineHeight)||a+d;
    const off=(lh-a-d)/2+a-m.actualBoundingBoxAscent;n.style.marginTop=(dsK(n)===1?(lg.getBoundingClientRect().top-(t.getBoundingClientRect().top+off)):((lg.getBoundingClientRect().top-t.getBoundingClientRect().top)/dsK(n)-off))+'px'}})}
function tnFit(){
  // overflow = the name's content (a Range) ends past its box (2026-11-14), not scrollWidth > clientWidth: WebKit (Safari) reports
  // scrollWidth 1px over at fractional box widths (desktop rows, zoom 1.1), which shrank six names that fit to 20-21px. Tolerance 0.05px: a name never runs past its box (Chromium 440: 0.22px over = too long)
  const tnRg=document.createRange();
  // FAAB tiles: one width (the widest balance), so the FAAB labels beside them line up down the board
  const fb=[...document.querySelectorAll('.board .r .nm .fab b')].filter(b=>b.offsetParent);fb.forEach(b=>b.style.width='');const fw=Math.max(0,...fb.map(b=>b.getBoundingClientRect().width/dsK(b)));fb.forEach(b=>b.style.width=fw+'px');
  // names end 6px short of the widest record tile (W3 4-3) on the board, the same on every row. Widest of BOTH modes (2026-11-17, job 2):
  // every row's record is laid out once as H2H and once as Median (the strings and .rr4 rule of draw()), read in one layout each, then
  // put back, so a name never refits when H2H / Median switches (Median "10-10" is wider than "5-5")
  const R=[...document.querySelectorAll('.board .r')].map(r=>[r.querySelector(':scope>.nm'),r.querySelector('.side .rr'),r.dataset.t]).filter(([n,k])=>n&&k&&n.offsetParent);
  R.forEach(([n])=>n.style.paddingRight='');const gap=([n,k])=>(n.getBoundingClientRect().right-Math.min(...[...k.children].filter(c=>!c.classList.contains('sgm')).map(c=>c.getBoundingClientRect().left)))/dsK(n)+6;
  const kb=R.map(([,k])=>[k.firstElementChild,k.firstElementChild&&k.firstElementChild.textContent,k.classList.contains('rr4')]);let pr=0;
  // Shotgun mode (SG-1b): the right column holds the count + mug, not a record: names end 6px before its ink box, measured as it stands
  const SGR_=R.length&&R[0][0].closest('.sgr');
  if(!SGR_&&typeof T!=='undefined'&&typeof G!=='undefined')[0,1].forEach(md=>{R.forEach(([,k,t],i)=>{const e=T[t],b=kb[i][0];if(!e||!b)return;const a=md?[e[0]+e[2],e[1]+G-e[2]]:[e[0],e[1]];
    b.textContent=a[0]+'-'+a[1];k.classList.toggle('rr4',(String(a[0])+String(a[1])).length>2)});pr=Math.max(pr,...R.map(gap))});
  R.forEach(([,k],i)=>{const [b,tx,c4]=kb[i];if(b)b.textContent=tx;k.classList.toggle('rr4',c4)});if(SGR_){const P=R.map(([n,k])=>(n.getBoundingClientRect().right-k.getBoundingClientRect().left)/dsK(n)+12);R.forEach(([n],i)=>n.style.paddingRight=P[i]+'px')}else{pr=Math.max(pr,...R.map(gap));R.forEach(([n])=>n.style.paddingRight=pr+'px')}
  // the ▲/▼ change marker differs by mode too (H2H "▲1", Median "–"): each row's marker keeps the width of the wider of its two
  // (min-width in em of the marker's own size; the glyphs do not move), so the name fits the same in both modes (2026-11-17, job 2)
  if(typeof PH!=='undefined'&&typeof PM!=='undefined'&&typeof H!=='undefined'&&typeof M!=='undefined'){const tri=p=>`<svg class="tri" viewBox="0 0 8 7" aria-hidden="true"><path d="${p}"/></svg>`;
    const mk=(t,md)=>{const dl=(md?PM:PH).indexOf(t)-(md?M:H).indexOf(t);return dl>0?['mv up',tri('M4 0L8 7H0Z')+dl]:dl<0?['mv dn',tri('M0 0H8L4 7Z')+(-dl)]:['mv eq','–']};
    const V=R.map(([n,,t])=>[n.querySelector('.tn .mv'),t]).filter(([v])=>v);V.forEach(([v])=>v.style.minWidth='');
    const em=()=>V.map(([v])=>v.getBoundingClientRect().width/(parseFloat(getComputedStyle(v).fontSize)*(v.currentCSSZoom||1)||1));
    const cur=V.map(([v])=>[v.className,v.innerHTML]),wd=[0,1].map(md=>{V.forEach(([v,t])=>{const [c,h]=mk(t,md);v.className=c;v.innerHTML=h});return em()});
    V.forEach(([v],i)=>{v.className=cur[i][0];v.innerHTML=cur[i][1];v.style.minWidth=Math.max(wd[0][i],wd[1][i]).toFixed(4)+'em'})}
  document.querySelectorAll('.board .r .tn').forEach(e=>{if(!e.offsetParent)return;e.style.fontSize='';e.style.whiteSpace='nowrap';e.style.lineHeight='';
  const f0=parseFloat(getComputedStyle(e).fontSize),ov=()=>{tnRg.selectNodeContents(e);return tnRg.getBoundingClientRect().right>e.getBoundingClientRect().right+.05};let f=f0;while(ov()&&f>f0*.85){f-=.5;e.style.fontSize=f+'px'}
  if(ov()){e.style.whiteSpace='normal';e.style.lineHeight='1.12';f=f0;e.style.fontSize=f+'px';
    const fit=n=>{let g=f0;const bad=()=>ov()||e.getBoundingClientRect().height>n*1.12*g+1||(n>2&&n*1.12*g>52);e.style.fontSize=g+'px';while(bad()&&g>11){g-=.5;e.style.fontSize=g+'px'}return g};
    f=fit(2);if(f<15){const g=fit(3);if(g<=f)e.style.fontSize=(f=fit(2))+'px'}}});if(typeof ravFit==='function')ravFit();mvAl()}
// tabs: one shared font size, shrunk just enough that the longest label keeps at least 8px from its frame on each side
function tabFit(){const L=[...document.querySelectorAll('nav.tabs label')].filter(l=>l.offsetParent);if(!L.length)return;L.forEach(l=>l.style.fontSize='');
let k=1;L.forEach(l=>{const rg=document.createRange();rg.selectNodeContents(l);const tw=rg.getBoundingClientRect().width;const ls=parseFloat(getComputedStyle(l).letterSpacing)||0;const room=l.getBoundingClientRect().width-2-16;const w=tw-ls;if(w>room)k=Math.min(k,room/w)});
if(k<1){const f=parseFloat(getComputedStyle(L[0]).fontSize)*k;L.forEach(l=>l.style.fontSize=(Math.floor(f*4)/4)+'px')}}
if(!FL())tabFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(tabFit);document.fonts&&document.fonts.addEventListener('loadingdone',()=>{tabFit();tnFit()});addEventListener('resize',()=>requestAnimationFrame(tabFit));
// standings logo: top on the team name's cap line, bottom on the Hi/Lo/Avg baseline (measured from the glyphs, per row)
const _cv=document.createElement('canvas').getContext('2d');
function _ink(el,txt){const c=getComputedStyle(el);_cv.font=c.fontStyle+' '+c.fontWeight+' '+c.fontSize+' '+c.fontFamily;const m=_cv.measureText(txt);const rg=document.createRange();rg.selectNodeContents(el);const r=rg.getClientRects()[0]||el.getBoundingClientRect();
  const base=r.top+(r.height-(m.fontBoundingBoxAscent+m.fontBoundingBoxDescent))/2+m.fontBoundingBoxAscent;return {cap:base-_cv.measureText('H').actualBoundingBoxAscent,base}}
function ravFit(){let mx=0;const bd=document.querySelector('.board');document.querySelectorAll('.board .r').forEach(r=>{const a=r.querySelector('.rav.av'),tn=r.querySelector('.tn'),lb=r.querySelector('.hl .lb');if(!a||!tn||!lb||!r.offsetParent)return;
  a.style.transform='';const z=a.currentCSSZoom||1;const top=_ink(tn,'H').cap,bot=_ink(lb,'H').base;const H=Math.max(12,bot-top)/z;mx=Math.max(mx,H);a.style.flex='0 0 '+H.toFixed(2)+'px';
  a.style.width=a.style.height=H.toFixed(2)+'px';const at=a.getBoundingClientRect().top;a.style.transform='translateY('+((top-at)/z).toFixed(2)+'px)'});if(bd&&mx)document.querySelectorAll('.board').forEach(b=>b.style.setProperty('--ravc',mx.toFixed(2)+'px'))}
// standings stat lines: one shared text scale (1 = 15px), lowered in small steps until no line is clipped
// desktop (>=1100px): only the left-hand lines (PF, PA) set the shared scale; Tot Eff sits in the wide right-hand column.
// If even the floor (0.68) cannot make a line fit, the scale goes back to 1: shrinking every line for a lost cause made the
// text and dots jump between full size and the floor on a 1px width change.
const SBQ=matchMedia('(min-width:1100px)');
function sbLines(bd){return [...bd.querySelectorAll('.sb .stx:not(.spl)')].filter(x=>x.offsetParent&&!(SBQ.matches&&x.closest('.s-lu')))}
// The scale and text column are set on the elements that use them (.sb / .st lines), not on the board (2026-11-04): a custom
// property or class on .board restyles all ~3,500 board elements at every step, and WebKit keeps that peak (Safari +400 MB on load).
// Same computed values: every consumer of --sbs / --stw2 / --s2s sits in one of these elements; .sbm is set on the .sb blocks themselves.
const sbEls=bd=>bd.querySelectorAll('.r .sb,.r .st'),sbBlk=bd=>bd.querySelectorAll('.r>.sb');
// A line overflows when its content (a Range over it) ends past its own box (2026-11-14). Not scrollWidth > clientWidth: in WebKit
// (Safari) a zoomed row (desktop, zoom 1.1) with a fractional column width (378.98px) reports scrollWidth one pixel over clientWidth
// however short the text, so every line took the (then) wrap state and its per-week part dropped out of the 16px line box.
// A line also counts as too long when the flex row has squeezed a rank chip so far that its digits come within 1.75px of the chip's
// edge (the tile rule's smallest gap; a chip's own padding if that is smaller) or pass it (2026-11-14: at 360P PA / Tot Eff fitted
// only by squeezing chips to 10.48px, digits up to 4.08px outside). WebKit's wider chips (advance-box padding) may give up width above that.
const sbRg=document.createRange(),sbOvR=x=>{sbRg.selectNodeContents(x);return sbRg.getBoundingClientRect().right>x.getBoundingClientRect().right+.5},
  sbOv=x=>{if(sbOvR(x))return true;for(const c of x.querySelectorAll(':scope>.ch')){const t=c.firstElementChild;if(!t)continue;sbRg.selectNodeContents(t);const a=sbRg.getBoundingClientRect(),b=c.getBoundingClientRect(),cs=getComputedStyle(c);
    if(b.right-a.right<Math.min(1.75,parseFloat(cs.paddingRight))-.05||a.left-b.left<Math.min(1.75,parseFloat(cs.paddingLeft))-.05)return true}return false};
// .sbt on the Dropped pts block while any line runs past its box: keeps the spacing that block had under the old wrap state ("/wk"
// flush to its label), so the Dropped pts / Season sim pair stays on one row (WebKit, 440 CSS px Nerd: +17.7px per row without it)
const sbT=bd=>bd.querySelectorAll('.r>.sb.s-sk');
// .sbx: the line shows no per-week part (display:none); the full line is kept in the line's title and aria-label (role group)
// One decision per line type (2026-11-14, brief Q1): PF, PA and Tot Eff are separate types; if any row's line of a type does not fit,
// that type drops its per-week part on every row of the board (all tiers, rows hidden by mode included), so lines read the same down the board
const SBK=['s-pf','s-pa','s-lu'],sbK=x=>{const b=x.closest('.sb');return b?SBK.find(k=>b.classList.contains(k)):null},
  sbXT=(bd,k)=>{let n=0;bd.querySelectorAll('.r>.sb.'+k).forEach(b=>{if(!b.classList.contains('sbx')){sbX(b,1);n++}});return n};
function sbX(e,on){const x=e.querySelector(':scope>.stx');if(!x)return;e.classList.toggle('sbx',!!on);
  if(on){const pw=x.querySelector('.pw'),f=x.querySelector('.pf,.v'),c=x.querySelector('.ch');if(!pw)return;const t=(x.querySelector('.lb').textContent+' '+(f?f.textContent:'')+(c?', rank '+c.textContent:'')+', '+pw.textContent.replace(/^\s*·\s*/,'')).replace(/\s+/g,' ').trim();
    x.title=t;x.setAttribute('aria-label',t);x.setAttribute('role','group')}else if(x.hasAttribute('title')){x.removeAttribute('title');x.removeAttribute('aria-label');x.removeAttribute('role')}}
function sbSet(bd,k){bd.__sbs=k;const v=typeof k==='number'?k.toFixed(2):k;sbEls(bd).forEach(e=>e.style.setProperty('--sbs',v))}
function sbFit(){document.querySelectorAll('.board').forEach(bd=>{if(!bd.offsetParent)return;const B=sbBlk(bd);B.forEach(e=>e.classList.add('sbm'));sbSet(bd,'1');const L=sbLines(bd);let k=1;
  B.forEach(e=>{e.style.removeProperty('--stw2');sbX(e,0)});sbT(bd).forEach(e=>e.classList.remove('sbt'));
  // 2026-11-05 text floor: stat lines are never scaled below 1. 2026-11-14 (Q1): one decision per line type: if any line of a type does not
  // fit the full text column (read here with every row's lines shown, .sbm), that type drops its per-week part on every row (.sbx; the value
  // stays in the line's title / aria-label); a type whose lines all fit keeps its whole text. Desktop: Tot Eff (right column) decides too.
  const tight=L.some(sbOvR),so=new Set([...bd.querySelectorAll('.r>.sb .stx:not(.spl)')].filter(sbOv).map(sbK).filter(Boolean));
  // then the text column shrinks to the longest line (read with every per-week part shown), so the dots sit just after the text (all lines
  // aligned); while any line runs past its box the column keeps its full width (each line's own box): the dots never move between lines or modes
  const mw=Math.max(0,...L.filter(x=>x.closest('.sb')).map(x=>{const b=x.getBoundingClientRect();if(tight)return b.width/dsK(x);sbRg.selectNodeContents(x);return (sbRg.getBoundingClientRect().right-b.left)/dsK(x)}));
  so.forEach(k=>sbXT(bd,k));if(tight)sbT(bd).forEach(e=>e.classList.add('sbt'));
  if(mw)B.forEach(e=>e.style.setProperty('--stw2',Math.ceil(mw+2)+'px'));B.forEach(e=>e.classList.remove('sbm'))});if(typeof tileFit==='function'){tileFit();
  // the rank tiles resize with the text: if a line now overflows, step the scale down again (a few passes at most)
  for(let n=0;n<4;n++){let again=false;document.querySelectorAll('.board').forEach(bd=>{if(!bd.offsetParent)return;const L=sbLines(bd);
    if(L.some(sbOvR))sbT(bd).forEach(e=>{if(!e.classList.contains('sbt')){e.classList.add('sbt');again=true}});
    new Set(L.filter(sbOv).map(sbK)).forEach(k=>{if(k&&sbXT(bd,k))again=true})});if(!again)break;tileFit()}}}
// Opp rk · All-play · Luck line: full size always; if it does not fit, Luck wraps to a second line (all rows together)
function s2Fit(){document.querySelectorAll('.board').forEach(bd=>{const A=bd.querySelectorAll('.r>.st.s2'),S=v=>A.forEach(e=>e.style.setProperty('--s2s',v));const L=[...A].filter(x=>x.offsetParent);S('1');L.forEach(x=>x.classList.remove('wrp'));let k=1;
  const over=()=>L.some(x=>x.classList.contains('dsc')||x.closest('.dsc')?(sbRg.selectNodeContents(x),sbRg.getBoundingClientRect().right>x.getBoundingClientRect().right+.5):x.scrollWidth>x.clientWidth+.5);  // scaled desktop rows (dsFit): content Range vs box, as sbOv (WebKit reports scrollWidth 1px over at their fractional widths and wrapped Luck at 1100); elsewhere unchanged.  // 2026-11-05 text floor: never scaled below 1
  if(over())L.forEach(x=>x.classList.add('wrp'))});if(typeof tileFit==='function')tileFit()}
if(!FL())s2Fit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(s2Fit);addEventListener('resize',()=>requestAnimationFrame(s2Fit));document.addEventListener('change',()=>requestAnimationFrame(s2Fit));document.fonts&&document.fonts.addEventListener('loadingdone',s2Fit);
// dropdown labels (Compare team pickers etc.): shrink a long name to fit instead of an ellipsis
function ddFit(){document.querySelectorAll('.dd summary .sv').forEach(v=>{if(!v.offsetParent)return;v.style.fontSize='';let f=parseFloat(getComputedStyle(v).fontSize);while(v.scrollWidth>v.clientWidth+.5&&f>11){f-=.5;v.style.fontSize=f+'px'}})}
if(!FL())ddFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(ddFit);addEventListener('resize',()=>requestAnimationFrame(ddFit));document.addEventListener('change',()=>requestAnimationFrame(ddFit));document.fonts&&document.fonts.addEventListener('loadingdone',ddFit);
if(!FL())sbFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(sbFit);addEventListener('resize',()=>requestAnimationFrame(sbFit));document.addEventListener('change',()=>requestAnimationFrame(sbFit));document.fonts&&document.fonts.addEventListener('loadingdone',sbFit);
if(!FL())ravFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(ravFit);addEventListener('resize',()=>requestAnimationFrame(ravFit));document.addEventListener('change',()=>requestAnimationFrame(ravFit));document.fonts&&document.fonts.addEventListener('loadingdone',ravFit);
if(!FL())tnFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(tnFit);addEventListener('resize',()=>requestAnimationFrame(tnFit));document.addEventListener('change',()=>requestAnimationFrame(tnFit));
// rank tiles never taller than the figure they rank: tile top = the figure's digit top, tile bottom = its baseline
(function(){
const FM={};
const FMC=document.createElement('canvas').getContext('2d');  // one canvas for all metric reads (2026-11-04: a new canvas per font, per run, was ~25 live canvases in Safari)
function fm(cs){const k=cs.fontStyle+' '+cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;if(FM[k])return FM[k];const c=FMC;c.font=k;const m=c.measureText('0123456789');return FM[k]={cap:m.actualBoundingBoxAscent,asc:m.fontBoundingBoxAscent,desc:m.fontBoundingBoxDescent}}
function txt(n){if(n.nodeType===3)return n;const w=document.createTreeWalker(n,NodeFilter.SHOW_TEXT,{acceptNode:x=>x.textContent.trim()&&!x.parentElement.closest('.lku')?1:3});let l=null,x;while(x=w.nextNode())l=x;return l}
function ref(t){if(t.closest('.csr'))return null;  // Compare > Schedule > Week by week: neither seed chip sits beside a figure ("Wk 10" is a label; 2026-11-13)
  let n=t.previousSibling;while(n&&n.nodeType===3&&!n.textContent.trim())n=n.previousSibling;
  if(n&&n.nodeType===1&&n.matches('.ch,.rkb,svg,.av,.pav,.pz,.nfl,.pba,img'))return null;
  if(!n){if(t.classList.contains('rkb'))return {own:true,el:t.parentElement};const ps=t.parentElement.previousElementSibling;if(ps&&!t.previousElementSibling){const tn=txt(ps);if(tn&&/[0-9]/.test(tn.textContent))return {tn,el:tn.parentElement}}return null}
  const tn=txt(n);if(!tn||!/[0-9A-Za-z%]/.test(tn.textContent))return null;return {tn,el:tn.parentElement}}
function fit(){
  for(const k in FM)delete FM[k];  // font metrics are re-read each run: a run before the web fonts load must not leave the fallback font's metrics cached
  const tiles=[...document.querySelectorAll('.ch,.rkb')].filter(t=>t.offsetParent&&!t.closest('.gm,.sxm,.lbr,.hmx,.tqgrid,.mx,.bym,.pskey'));
  const jobs=[];
  for(const t of tiles)t.style.removeProperty('transform');  // clear old offsets first: a stale one makes a tile look off its line and it would be skipped for good
  // reads first, writes after (2026-11-04): a marker inserted or an attribute set between two tiles' reads forced a layout per tile,
  // ~1,900 layouts on load, and WebKit keeps the memory those passes use (Safari +400 MB)
  const oh=[];
  for(const t of tiles){const r=ref(t);if(!r)continue;const cs=getComputedStyle(r.el),m=fm(cs),z=t.currentCSSZoom||1;
    if(!t.dataset.oh){const ct0=t.querySelector('.ct')||t;oh.push([t,t.getBoundingClientRect().height/z,parseFloat(getComputedStyle(ct0).fontSize)])}
    let inline=false;
    if(r.tn){const g=document.createRange();g.selectNodeContents(r.tn);const rr=g.getBoundingClientRect(),tr=t.getBoundingClientRect();inline=tr.bottom>rr.top&&tr.top<rr.bottom}
    if(!inline)continue;jobs.push({t,cap:m.cap,tn:r.tn,zc:r.el.currentCSSZoom||z,z,fx:r.tn.parentElement===r.el&&/flex|grid/.test(cs.display)})}
  for(const [t,h,f] of oh){t.dataset.oh=h;t.dataset.of=f}
  for(const j of jobs){const pb=document.createElement('i');pb.style.cssText='display:inline-block;width:0;height:0;padding:0;margin:0;border:0;vertical-align:baseline';
    // a text run that is itself a flex/grid item (e.g. Matchups "Week rank", 2026-11-13): a marker beside it would be an item of its own at the top,
    // so the run and its marker go into one temporary unstyled element (no page CSS can match it), the same box as the run's anonymous item; unwrapped after the read
    if(j.fx){const w=document.createElement('fit-w');w.style.cssText='all:unset';j.tn.before(w);w.append(j.tn,pb);j.w=w}else j.tn.after(pb);j.pb=pb}
  inkBatch(jobs.map(j=>[j.t,Math.floor(j.cap*4)/4]));  // as tall as the figure beside it and never taller: tile height = its cap height (to 0.25px)
  for(const j of jobs)j.t.style.removeProperty('transform');  // measure from the untransformed spot, so a re-run never stacks offsets
  for(const j of jobs){j.mid=j.pb.getBoundingClientRect().bottom-j.cap*j.zc/2}  // read after sizing, so the line has settled: the figure's real baseline (a zero-size marker on it), not one estimated from font metrics: those are rounded differently by layout
  for(const j of jobs){j.pb.remove();if(j.w)j.w.replaceWith(j.tn)}
  for(const j of jobs){  // centre every tile on the figure's cap height (a flex row centres on the line box, which sits lower)
    const tr=j.t.getBoundingClientRect(),d=(j.mid-(tr.top+tr.bottom)/2)/j.z;if(Math.abs(d)>0.01)j.t.style.setProperty('transform','translateY('+d.toFixed(2)+'px)','important')}
}
// size one rank tile from the digits' ink: outer height H, the same gap from ink to edge on top and bottom, the same on
// left and right, never closer than 1.75px to the frame (the number shrinks to make room); width fixed for two digits so a column lines up
const INK=document.createElement('canvas').getContext('2d');
function inkPlan(t,H){if(!(window.CSS&&CSS.supports('text-box','trim-both cap alphabetic')))return null;  // reads only
  const txt=t.textContent.trim();if(!txt)return null;const cs=getComputedStyle(t.querySelector('.ct')||t),fam=cs.fontFamily,wt=cs.fontWeight;
  const b=getComputedStyle(t),bw=(parseFloat(b.borderTopWidth)||0)+(parseFloat(b.borderBottomWidth)||0);const Ho=H;H-=bw;  // H is the outer height: a bordered (outlined) tile loses its border from it
  const P=Math.max(1.75,Math.min(3.5,(H-6)/2-1)),cap=H-2*P;  // gap from digit ink to frame: 1.75-3.5px, so the digits fill the tile
  INK.font=`${wt} 100px ${fam}`;const _d=INK.measureText('0123456789');const fs=Math.floor(cap/((_d.actualBoundingBoxAscent+_d.actualBoundingBoxDescent)/100)*4)/4;  // sized on the digits' ink (they can rise above the H cap), so the outer height never exceeds H
  INK.font=`${wt} ${fs}px ${fam}`;const m=INK.measureText(txt),m2=INK.measureText('88'),Hc=INK.measureText('H').actualBoundingBoxAscent;
  const m3=INK.measureText(t.dataset.ref||'88');const iw=m.actualBoundingBoxLeft+m.actualBoundingBoxRight,iw2=Math.max(m2.actualBoundingBoxLeft+m2.actualBoundingBoxRight,m3.actualBoundingBoxLeft+m3.actualBoundingBoxRight),W=Math.max(iw,iw2)+2*(P+0.5);
  return {t,Ho,P,fs,iw,W,gl:m.actualBoundingBoxLeft*-1,gr:m.width-m.actualBoundingBoxRight,gt:Hc-m.actualBoundingBoxAscent,gb:-m.actualBoundingBoxDescent,z:t.currentCSSZoom||1}}
function inkPad(p,e){return `${(p.P-p.gt+e).toFixed(2)}px ${((p.W-p.iw)/2-p.gr).toFixed(2)}px ${(p.P-p.gb+e).toFixed(2)}px ${((p.W-p.iw)/2-p.gl).toFixed(2)}px`}
function inkSet(p){const t=p.t,s=t.style,set=(k,v)=>s.setProperty(k,v,'important');  // writes only
  set('display','inline-block');set('text-box','trim-both cap alphabetic');set('line-height','1');set('height','auto');set('min-height','0');set('min-width','0');set('width','auto');
  set('box-sizing','content-box');set('font-size',p.fs+'px');set('letter-spacing','0');set('font-variant-numeric','normal');set('font-feature-settings','normal');set('top','0');set('transform','none');set('vertical-align','baseline');
  set('padding',inkPad(p,0));
  const ct=t.querySelector('.ct');if(ct){for(const [k,v] of [['font-size','inherit'],['line-height','1'],['display','inline'],['height','auto'],['letter-spacing','0'],['font-variant-numeric','normal'],['text-box','none']])ct.style.setProperty(k,v,'important')}}
// outer height exactly H: split the rounding error between top and bottom (frames are inset shadows, inside H)
function inkErr(p){return (p.Ho-p.t.getBoundingClientRect().height/p.z)/2}
function inkFix(p,e){if(Math.abs(e)>0.01)p.t.style.setProperty('padding',inkPad(p,e),'important')}
// many tiles at once: all reads, all writes, one layout for the heights, all corrections (each tile's height depends only on its own style)
function inkBatch(list){const ps=list.map(([t,H])=>inkPlan(t,H)).filter(Boolean);ps.forEach(inkSet);const es=ps.map(inkErr);ps.forEach((p,i)=>inkFix(p,es[i]));return ps.length}
function inkTile(t,H){const p=inkPlan(t,H);if(!p)return false;inkSet(p);inkFix(p,inkErr(p));return true}
// sim Finish tile: as tall as the projection figures beside it (the 2%), sitting level with them
function finFit(){document.querySelectorAll('.dso .rkb').forEach(k=>{if(!k.offsetParent)return;const v=k.closest('.dpc').nextElementSibling;const vs=v&&v.querySelector('span');if(!vs)return;
  const cs=getComputedStyle(vs),fm0=fm(cs),z=k.currentCSSZoom||1;if(!inkTile(k,Math.round(fm0.cap*2)/2))return;
  const g=document.createRange();g.selectNodeContents(vs);const rr=g.getBoundingClientRect(),zz=rr.height/(fm0.asc+fm0.desc),base=rr.top+fm0.asc*zz,mid=base-fm0.cap*zz/2;
  const kr=k.getBoundingClientRect(),d=(mid-(kr.top+kr.bottom)/2)/zz;k.style.setProperty('transform','translateY('+d.toFixed(2)+'px)','important')})}
// matchup points bar: pinned under the tabs while you scroll the lineups, and slimmed down once pinned.
// 2026-11-17 (job 2): pinned 16px under the sticky nav band .tnav (the Matchups games column's gap), using the band's real height --tnh
// (set here too, so it is current wherever a .ltot can pin; resize + visualViewport resize). --navh (nav.tabs, static since 2026-11-03, so 0) is left for Team Hub's .tqsk.
(function(){const nav=document.querySelector('nav.tabs');let h0=new WeakMap(),raf=0;const LG=16;
function bandh(){const b=document.querySelector('.tnav');const v=b?b.getBoundingClientRect().height:0;document.documentElement.style.setProperty('--tnh',v+'px');return v}
function navh(){const v=nav&&getComputedStyle(nav).position==='sticky'?Math.round(nav.getBoundingClientRect().height):0;document.documentElement.style.setProperty('--navh',v+'px');return v}
function upd(){raf=0;navh();const nh=bandh();document.querySelectorAll('.ltot').forEach(b=>{if(!b.offsetParent)return;const top=b.getBoundingClientRect().top;const pr=b.parentElement.getBoundingClientRect();
 const on=top<=nh+LG+0.5&&pr.top<nh+LG-6;if(on===b.classList.contains('stk'))return;
 if(on){const H=b.getBoundingClientRect().height;b.classList.add('stk');b.style.marginBottom=(parseFloat(getComputedStyle(b).marginBottom)||0)+(H-b.getBoundingClientRect().height)+'px'}
 else{b.classList.remove('stk');b.style.marginBottom=''}})}
const go=()=>{if(!raf)raf=requestAnimationFrame(upd)};addEventListener('scroll',go,{passive:true});addEventListener('resize',go);window.visualViewport&&visualViewport.addEventListener('resize',go);document.addEventListener('change',go);document.addEventListener('panebuilt',go);document.fonts&&document.fonts.ready.then(go);go()})();
// YILM title: one line, as large as fits the width (max 88px)
(function(){function f(){document.querySelectorAll('h1.yh').forEach(h=>{h.style.fontSize='';const m=parseFloat(getComputedStyle(h).fontSize);const w=h.clientWidth;if(!w)return;const R=document.createRange();R.selectNodeContents(h);let fs=Math.min(88,m*w/R.getBoundingClientRect().width);h.style.fontSize=fs.toFixed(2)+'px';let i=0;while(h.scrollWidth>h.clientWidth+0.5&&i++<20){fs-=0.5;h.style.fontSize=fs+'px'}})}
f();addEventListener('resize',f);if(document.fonts)document.fonts.ready.then(f)})();
let q=0;function sched(){if(q)return;q=requestAnimationFrame(()=>{q=0;fit();finFit();document.querySelectorAll('.tqt[data-h]:not([data-ok])').forEach(t=>{if(inkTile(t,+t.dataset.h))t.dataset.ok=1});document.querySelectorAll('.trc .tro2 b').forEach(el=>{if(!el.offsetParent)return;el.style.fontSize='';let f=parseFloat(getComputedStyle(el).fontSize);while((el.scrollWidth>el.clientWidth+0.5||el.scrollHeight>el.clientHeight+0.5)&&f>11){f-=0.5;el.style.fontSize=f+'px'}})})}
window.tileFit=fit;window.finFit=finFit;window.inkTile=inkTile;window.inkBatch=inkBatch;if(!FL())sched();addEventListener('resize',sched);document.addEventListener('change',()=>setTimeout(sched,0));document.addEventListener('click',()=>setTimeout(sched,0));
if(document.fonts){document.fonts.ready.then(()=>{for(const k in FM)delete FM[k];document.querySelectorAll('.tqt[data-ok]').forEach(t=>delete t.dataset.ok);sched()});document.fonts.addEventListener&&document.fonts.addEventListener('loadingdone',()=>{for(const k in FM)delete FM[k];sched()})}
})();
addEventListener('resize',()=>requestAnimationFrame(pfit));document.addEventListener('click',()=>requestAnimationFrame(pfit));
document.addEventListener('click',e=>{const l=e.target.closest('.ddm label');if(l)setTimeout(()=>{l.closest('details').open=false},0);const o=document.querySelectorAll('details.dd[open]');o.forEach(d=>{if(!d.contains(e.target))d.open=false})});
// FAAB tiles: the build's balances, then a fresh read from Sleeper (it allows any origin) so a balance spent since the last build shows at once
if(typeof FAABL!=='undefined'&&window.fetch)fetch('https://api.sleeper.app/v1/league/'+FAABL+'/rosters',{cache:'no-store'}).then(r=>r.ok?r.json():null).then(ro=>{if(!Array.isArray(ro))return;let ch=0;
  for(const x of ro){const t=FAABR[x.roster_id];if(!t||!(t in FAAB))continue;const v=FAABB-(+((x.settings||{}).waiver_budget_used)||0);if(v!==FAAB[t]){FAAB[t]=v;ch=1}}
  if(!ch)return;document.querySelectorAll('.board .r').forEach(r=>{const t=r.dataset.t,f=r.querySelector('.fab');if(f&&t in FAAB){f.querySelector('b').textContent='$'+FAAB[t];f.title=`FAAB left: $${FAAB[t]} of $${FAABB} (opens The Wire)`}});tnFit()}).catch(()=>{});

// Rosters: season totals sit beside GP and bye; a row whose line would reach the points drops them onto their own line
(function(){function rslFit(){document.querySelectorAll('.rr2').forEach(r=>{const s=r.querySelector('.rsl');if(!s||!r.offsetParent)return;r.classList.remove('rsw');
  const v=r.querySelector('.rv'),sm=s.parentElement;if(s.getBoundingClientRect().right>v.getBoundingClientRect().left-8||sm.scrollWidth>sm.clientWidth+0.5)r.classList.add('rsw')})}
 const go=()=>requestAnimationFrame(rslFit);go();addEventListener('resize',go);document.addEventListener('change',go);document.addEventListener('click',go);
 if(document.fonts){document.fonts.ready.then(go);document.fonts.addEventListener&&document.fonts.addEventListener('loadingdone',go)}})();
// Standings card, right column (rrFit): the streak tile is the record's cap height, centred on it; "Could have" starts level
// with the top of the first stat line at least 4px under the streak row, or under the Median breakdown line (.bkl) when shown (cap tops). Record and dots sizes are CSS (readability.css, +15%).
(function(){const C=document.createElement('canvas').getContext('2d');
function capOf(el,s){const cs=getComputedStyle(el);C.font=cs.fontStyle+' '+cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;return C.measureText(s||'0123456789').actualBoundingBoxAscent*(el.currentCSSZoom||1)}
function txt(el,last){const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let t=null,x;while(x=w.nextNode())if(x.textContent.trim()){t=x;if(!last)break}return t}
function rrFit(){
  // read all, then write (fitter memory rules, 2026-11-16): one pass of writes to reset, the streak tiles in one inkBatch, every
  // baseline marker inserted at once and read in one layout, then every margin written. Per row the result is as before.
  const rows=[...document.querySelectorAll('.board .r')].filter(r=>r.offsetParent&&r.querySelector('.side .rr b'));
  rows.forEach(r=>{const sb=r.querySelector('.side .subw');if(sb)sb.style.removeProperty('margin-top');const k=r.querySelector('.side .l5r .sk');if(k)k.style.removeProperty('transform')});
  if(window.inkBatch){const sz=matchMedia('(max-width:380px)').matches?' 22px ':' 26px ',L=[];
    rows.forEach(r=>{const k=r.querySelector('.side .l5r .sk'),b=r.querySelector('.side .rr b');if(!k)return;const cs=getComputedStyle(b);C.font=cs.fontStyle+' '+cs.fontWeight+sz+cs.fontFamily;L.push([k,Math.floor(C.measureText('0123456789').actualBoundingBoxAscent*4)/4])});
    window.inkBatch(L)}
  // reads: per row the Could have text, the floor (4px under the streak row) and the first text of each stat line
  const J=[];rows.forEach(r=>{const sb=r.querySelector('.side .subw');if(!sb||!sb.offsetParent)return;const lt=txt(sb,0);if(!lt)return;const z=sb.currentCSSZoom||1;
    const ab=r.querySelector('.side>.bkl')||r.querySelector('.side .l5r')||r.querySelector('.side .l5d'),side=r.querySelector('.side');
    const lines=[...r.querySelectorAll(':scope>.st, :scope>.sb')].filter(e=>e.offsetParent&&!side.contains(e)),c=[];
    for(const L of lines){for(const el of L.querySelectorAll('.lb,em,b,span')){if(!el.offsetParent)continue;const t=txt(el,0);if(!t)continue;c.push([t,capOf(t.parentElement,'HOPC')]);break}}
    J.push({sb,z,lt,lc:capOf(lt.parentElement,'HOPC'),floor:ab.getBoundingClientRect().bottom+4*z,m:parseFloat(getComputedStyle(sb).marginTop)||0,c})});
  // one write (markers), one layout (all baselines), one write (markers out)
  const mk=tn=>{const p=document.createElement('i');p.style.cssText='display:inline-block;width:0;height:0;padding:0;margin:0;border:0;vertical-align:baseline';tn.after(p);return p};
  J.forEach(j=>{j.lm=mk(j.lt);j.c.forEach(x=>x.push(mk(x[0])))});
  J.forEach(j=>{j.me=j.lm.getBoundingClientRect().bottom-j.lc;j.tops=j.c.map(x=>x[2].getBoundingClientRect().bottom-x[1])});
  J.forEach(j=>{j.lm.remove();j.c.forEach(x=>x[2].remove())});
  // writes: Could have / Breakdown cap top level with the first stat line that starts at or below the floor
  J.forEach(j=>{let tgt=null;for(const top of j.tops)if(top>=j.floor-0.5&&(tgt===null||top<tgt))tgt=top;if(tgt===null)return;
    j.sb.style.setProperty('margin-top',(j.m+(tgt-j.me)/j.z).toFixed(2)+'px','important')});
  if(typeof tnFit==='function')tnFit()}
window.rrFit=rrFit;const go=()=>requestAnimationFrame(()=>requestAnimationFrame(rrFit));go();addEventListener('resize',go);document.addEventListener('change',go);document.addEventListener('click',go);
if(document.fonts){document.fonts.ready.then(go);document.fonts.addEventListener&&document.fonts.addEventListener('loadingdone',go)}})();
// desktop (>=1100px): stack the Nerd blocks of each standings row in its right-hand column (all share one grid cell)
(function(){const mq=matchMedia('(min-width:1100px)');
function nrdFit(){document.querySelectorAll('#list .r').forEach(r=>{const els=[...r.querySelectorAll(':scope>.s-lu,:scope>.s-sk,:scope>.szw')];
  els.forEach(e=>e.style.removeProperty('margin-top'));if(!mq.matches)return;let y=0;
  els.forEach(e=>{if(!e.offsetParent)return;e.style.setProperty('margin-top',y+'px','important');y+=e.getBoundingClientRect().height/(e.currentCSSZoom||1)+(e.classList.contains('s-lu')?12:16)})})}
window.nrdFit=nrdFit;const go=()=>requestAnimationFrame(()=>requestAnimationFrame(nrdFit));go();addEventListener('resize',go);document.addEventListener('change',go);document.addEventListener('click',go);
if(document.fonts){document.fonts.ready.then(go);document.fonts.addEventListener&&document.fonts.addEventListener('loadingdone',go)}})();
// dsFit (2026-11-16, brief DS, V3): desktop (>=1100px) Standings rows. The left side (rank, logo / face, name block, Opp / All-play /
// Luck, PF, PA, record column) scales by one factor s = min(fit, 1.25) and the second grid track gives up R row px, so the stat lines'
// rightmost ink sits 16px (screen) before the record column's leftmost ink. fit = largest s with that gap and the Nerd right column no
// narrower than at 1100px today (325.8px). G (stat ink -> record ink, row px, at R = 0) is measured here on every pass, all rows, with
// every stat line laid out (.sbm), rounded to 0.5px so a pass at another scale lands on the same value. The right column is counter-zoomed (1/s): its size
// does not change. Writes only per row (--dss s, --dsz 1.1s, --dsi 1/s, --dsr R; class .dsc; CSS: "2026-11-16 DESKTOP STANDINGS SCALE"
// block at the end of readability.css); when s or R changes it re-runs the Standings fitters in set()'s order.
// dsK(e): the scale of the row holding e (1 elsewhere). Fitters that write a screen-px read back as CSS px divide by it, so at s = 1
// they compute exactly what they did before (the x1.1 they inherit from the row zoom is an open item, DESIGN.md §8).
function dsK(e){const r=e&&e.closest&&e.closest('#list .r.dsc');return r&&!e.closest('.s-lu,.s-sk,.szw,.strip')&&r.__dss||1}  // the right column and the strip are counter-zoomed: 1
(function(){const mq=matchMedia('(min-width:1100px)'),rg=document.createRange(),CAP=1.25,PAD=16,M=47.3,RCMIN=325.8,T=111+270+84+78+3*9,GAP=16;
const rr=e=>{rg.selectNodeContents(e);return rg.getBoundingClientRect()};
function clear(R){R.forEach(r=>{if(!r.classList.contains('dsc'))return;r.classList.remove('dsc');['--dss','--dsz','--dsi','--dsr'].forEach(p=>r.style.removeProperty(p));delete r.__dss;delete r.__dsr})}
// dsFit iterates to a fixed point (at most 4 passes): in Chromium the content scales uniformly, so the second pass reads the same G and
// stops; WebKit draws zoomed text a little narrower than the scale predicts (Range gap at zoom 1.1: 6px wider than its pixels), so G read
// at one scale moves at the next (1100px: 108.5 -> 117.5 -> 120.5 -> 122 -> 122). Iterating makes the result independent of the scale
// the pass starts from (load, Dumb / Nerd, H2H / Median, resize all land on the same s and R).
function dsFit(){for(let i=0;i<4;i++)if(!dsPass())break}
function dsPass(){const R=[...document.querySelectorAll('#list>.tcard>.r')];if(!mq.matches){const had=R.some(r=>r.classList.contains('dsc'));clear(R);if(had)refit();return false}
  const V=R.filter(r=>r.offsetParent&&r.querySelector('.side .rr b'));if(!V.length)return false;
  // reads only (with every row's stat lines laid out, .sbm as in sbFit, so the lines a mode hides count too: Dumb / Nerd and H2H /
  // Median never change G)
  const SB=document.querySelectorAll('#list .r>.sb');SB.forEach(e=>e.classList.add('sbm'));
  let st=-1e9,rc=1e9;const s0=V[0].__dss||1,R0=V[0].__dsr||0,Z0=1.1*s0,W=document.querySelector('#list').clientWidth;  // row width = the board's inner width (the rows' own box moves with the zoom's rounding; WebKit's rect includes 4px more)
  for(const r of V){const L=r.getBoundingClientRect().left;
    for(const e of r.querySelectorAll(':scope>.st.s2,:scope>.sb.s-pf>.stx,:scope>.sb.s-pa>.stx')){if(e.offsetParent)st=Math.max(st,rr(e).right-L)}
    for(const d of r.querySelectorAll(':scope>.sb.s-pf .seg10 i:last-child,:scope>.sb.s-pa .seg10 i:last-child'))st=Math.max(st,d.getBoundingClientRect().right-L);
    const sd=r.querySelector('.side'),b=sd.querySelector('.rr b'),k=sd.querySelector('.l5r .sk'),l5=sd.querySelector('.l5d i');
    rc=Math.min(rc,rr(b).left-L);if(k&&k.offsetParent)rc=Math.min(rc,k.getBoundingClientRect().left-L);if(l5&&l5.offsetParent)rc=Math.min(rc,l5.getBoundingClientRect().left-L);
    for(const x of sd.querySelectorAll('.subw .chl,.subw .cw,.side>.bkl'))if(x.offsetParent)rc=Math.min(rc,rr(x).left-L)}
  SB.forEach(e=>e.classList.remove('sbm'));
  if(!(rc<1e9&&st>-1e9))return false;
  const G=Math.round(((rc-st)/Z0+R0)*2)/2,fit=((W-PAD-M-RCMIN)-GAP)/(T-G)/1.1;
  let s=Math.max(1,Math.min(CAP,fit));s=Math.round(s*1e4)/1e4;
  // the right column's effective zoom (1.1s x 1/s, computed in single precision) must come out exactly as today's 1.1: otherwise its font
  // sizes differ from 1.1's by one float step and Chromium's font cache keeps whichever size it met first (Season sim cells 0.05px off a
  // fresh load after a resize). Step s down by 0.0001 until it does (at most a few steps).
  const f=Math.fround,d=f(devicePixelRatio||1),ok=x=>f(f(f(d*f(1.1*x)))*f(1/x))===f(d*f(1.1))&&f(f(1.1*x)*f(1/x))===f(1.1);
  for(let i=0;i<200&&s>1&&!ok(s);i++)s=Math.round((s-1e-4)*1e4)/1e4;
  const Z=1.1*s;let Rr=Math.max(0,Math.round((G-GAP/Z)*100)/100);
  window.__ds={s,R:Rr,G,fit};
  if(V.every(r=>r.classList.contains('dsc')&&r.__dss===s&&r.__dsr===Rr)&&R.every(r=>r.classList.contains('dsc')))return false;
  // writes (per row, no reads in between). A change from one scale to another first goes back through the unscaled layout (one forced
  // layout, only when s changes): Chromium keeps the counter-zoomed right column's intrinsic sizes from the old scale otherwise (Season
  // sim cells up to 0.06px off a fresh load after a resize).
  if(V.some(r=>r.classList.contains('dsc')&&r.__dss!==s)){clear(R);void document.querySelector('#list').offsetHeight}
  R.forEach(r=>{r.classList.add('dsc');r.style.setProperty('--dss',s);r.style.setProperty('--dsz',String(Z));r.style.setProperty('--dsi',String(1/s));r.style.setProperty('--dsr',Rr+'px');r.__dss=s;r.__dsr=Rr});
  refit();return true}
// the scale invalidates every Standings card fit: run them again in set()'s order (chips, names, Opp line, stat lines, streak tile + Could
// have, Nerd stack, rank-art pixel snap)
function refit(){if(window.tileFit)tileFit();if(typeof tnFit==='function')tnFit();if(typeof s2Fit==='function')s2Fit();if(typeof sbFit==='function')sbFit();
  if(window.rrFit)rrFit();if(window.nrdFit)nrdFit();if(typeof rniSnap==='function')rniSnap()}
window.dsFit=dsFit;const go=()=>requestAnimationFrame(()=>requestAnimationFrame(dsFit));go();addEventListener('resize',go);document.addEventListener('change',go);document.addEventListener('click',go);
if(document.fonts){document.fonts.ready.then(go);document.fonts.addEventListener&&document.fonts.addEventListener('loadingdone',go)}})();

/* pcnFit: matrix row labels on phones (face + manager name): shrink a long manager name until it fits its label (floor 10px) */
(function(){function pcnFit(){document.querySelectorAll('.sxm .mxn .pcn').forEach(function(n){if(!n.offsetParent)return;n.style.fontSize='';var p=n.parentElement,s=parseFloat(getComputedStyle(n).fontSize);
 while((p.scrollWidth>p.clientWidth+.5||n.getBoundingClientRect().right>p.getBoundingClientRect().right+.5)&&s>11){s-=.5;n.style.fontSize=s+'px'}})}
 if(!FL())pcnFit();addEventListener('resize',function(){requestAnimationFrame(pcnFit)});document.addEventListener('change',function(){requestAnimationFrame(pcnFit)});document.fonts&&document.fonts.ready.then(pcnFit)})();

/* dtPanels (desktop table, standings order): each tier becomes its own raised panel. The table is first laid out whole so
   every column gets one natural width; those widths (visible header cells, CSS zoom removed) become a fixed colgroup on
   every panel's table, so columns line up across panels. Each panel: tier band across the non-sim columns, the sim
   columns' cell beside it (the first panel's carries the "20k simulations" label; the others stay plain), then rows; the
   first panel also carries the column headers under its band. The band's "Line" figure is dropped here. */
function dtPanels(box){
  const t=box.querySelector('table.dtt');if(!t)return;
  const hr=t.querySelector('thead tr:last-child'),hs=[...hr.children].filter(c=>c.offsetParent);if(!hs.length)return;
  const z=box.currentCSSZoom||1,TW=Math.floor(t.getBoundingClientRect().width/z),W=hs.map(c=>Math.floor(c.getBoundingClientRect().width/z)),NS=hs.length-3;W[1]+=TW-W.reduce((a,b)=>a+b,0);  // whole pixels; the team column takes the remainder, so every panel lays out identically
  const cg=()=>'<colgroup>'+W.map(w=>`<col style="width:${w}px">`).join('')+'</colgroup>';
  const hdr=hr.outerHTML,groups=[];
  for(const tr of t.tBodies[0].rows){if(tr.classList.contains('dtb'))groups.push({band:tr,rows:[]});else if(groups.length)groups[groups.length-1].rows.push(tr)}
  if(!groups.length)return;
  box.innerHTML=groups.map((g,i)=>{const b=g.band,bh=b.querySelector('.dtbh'),em=bh&&bh.querySelector('em');if(em)em.remove();
    const band=`<tr class="${b.className}"><td class="dtbb" colspan="${NS}">${bh?bh.outerHTML:''}</td><td class="dsc" colspan="3">${i?'':'<span>20k simulations</span>'}</td></tr>`;
    return `<div class="dtp"><table class="dtt dtf" style="width:${TW}px">${cg()}${i?'<tbody>'+band:'<thead>'+band+hdr+'</thead><tbody>'}${g.rows.map(r=>r.outerHTML).join('')}</tbody></table></div>`}).join('')}
addEventListener('resize',()=>{clearTimeout(window._dtR);window._dtR=setTimeout(()=>{const b=document.getElementById('bm');if(window.innerWidth>=1100&&typeof dtab==='function'&&MODE!=='s')dtab(!!b&&b.getAttribute('aria-pressed')==='true')},120)});
document.fonts&&document.fonts.ready.then(()=>{const b=document.getElementById('bm');if(typeof dtab==='function'&&MODE!=='s')dtab(!!b&&b.getAttribute('aria-pressed')==='true')});
// Desktop table: equal space either side of the simulations divider (Nicklaus, 2026-11-03). Proj finish gets 16px
// padding; the column before the divider (Tot eff) gets the padding-right that puts its glyph ink exactly as far from the
// divider as Proj finish's content is on the other side (judged by ink: canvas bearings on the last/first glyph).
const _sgc=document.createElement('canvas').getContext('2d');
function _sgBear(e,txt,side){const s=getComputedStyle(e);_sgc.font=s.fontStyle+' '+s.fontWeight+' '+s.fontSize+' '+s.fontFamily;
  if(s.letterSpacing&&s.letterSpacing!=='normal')try{_sgc.letterSpacing=s.letterSpacing}catch(_){}
  let ch=side==='r'?txt.slice(-1):txt[0];if(s.textTransform==='uppercase')ch=ch.toUpperCase();const m=_sgc.measureText(ch);
  return side==='r'?(m.width-m.actualBoundingBoxRight):(-m.actualBoundingBoxLeft)}  // blank space inside the text box on that side
function _sgEdge(cell,side){let v=side==='r'?-1e9:1e9;const w=document.createTreeWalker(cell,NodeFilter.SHOW_TEXT);let n;
  while(n=w.nextNode()){const t=n.textContent.replace(/\s+$/,'').replace(/^\s+/,'');if(!t)continue;const e=n.parentElement;if(!e.getClientRects().length)continue;
    const rg=document.createRange();rg.selectNodeContents(n);for(const r of rg.getClientRects()){if(!r.width)continue;
      if(side==='r')v=Math.max(v,r.right-_sgBear(e,t,'r'));else v=Math.min(v,r.left+_sgBear(e,t,'l'))}}
  if(side==='l')cell.querySelectorAll('*').forEach(e=>{const b=getComputedStyle(e).backgroundColor;if(b!=='rgba(0, 0, 0, 0)'&&!/, 0\)$/.test(b)){const r=e.getBoundingClientRect();if(r.width)v=Math.min(v,r.left)}});
  return v}
function simGap(tt){if(innerWidth<1100)return;const G=!!(tt&&tt.nodeType===1),t=G?tt:document.querySelector('.dtp .dtt');if(!t||!t.offsetParent)return;if(!SIM&&!G){FIN||SEED?finW(t):simIn(t);return}const pre=[],fin=[];
  t.querySelectorAll('tr').forEach(tr=>{const f=tr.querySelector('td.dfin,th[data-k="fin"]');if(!f||!f.offsetParent)return;let p=f.previousElementSibling;while(p&&!p.offsetParent)p=p.previousElementSibling;if(p){pre.push(p);fin.push(f)}});
  if(!pre.length)return;pre.forEach(p=>p.style.removeProperty('padding-right'));fin.forEach(f=>f.style.removeProperty('padding-left'));
  // the width the wider Tot eff column needs comes from TEAM only: pin every other column at its natural width first
  const hr=[...t.querySelectorAll('thead tr')].pop(),hs=hr?[...hr.children].filter(c=>c.offsetParent):[];hs.forEach(h=>h.style.removeProperty('width'));t.classList.remove('dte');
  const keep=hs.filter(h=>!['team','fin'].includes(h.dataset.k)&&h!==pre[pre.length-1]&&!pre.includes(h)).map(h=>[h,h.getBoundingClientRect().width]);
  // 2026-11-14 outer inset (brief 4a item 8): the seed and Playoffs columns are measured without the 16px edge padding (.dte),
  // then pinned at that width plus the padding they gain, so the room comes from TEAM (and Tot eff / Finish, which simGap sizes next)
  const e0=hs[0],e1=hs[hs.length-1],p0=e0?parseFloat(getComputedStyle(e0).paddingLeft):0,p1=e1?parseFloat(getComputedStyle(e1).paddingRight):0;t.classList.add('dte');
  const d0=e0?parseFloat(getComputedStyle(e0).paddingLeft)-p0:0,d1=e1?parseFloat(getComputedStyle(e1).paddingRight)-p1:0;
  keep.forEach(([h,wd])=>{h.style.boxSizing='border-box';h.style.width=(wd+(h===e0?d0:0)+(h===e1?d1:0))+'px'});
  fin.forEach(f=>f.style.setProperty('padding-left','16px','important'));  // 16px from the divider to Proj finish
  let R=1e9,L=1e9;fin.forEach((f,i)=>{const fb=f.getBoundingClientRect(),dl=fb.left,dr=dl+parseFloat(getComputedStyle(f).borderLeftWidth);
    R=Math.min(R,_sgEdge(f,'l')-dr);L=Math.min(L,dl-_sgEdge(pre[i],'r'))});
  if(!isFinite(R)||!isFinite(L))return;const np=parseFloat(getComputedStyle(pre[0]).paddingRight)+(R-L);
  pre.forEach(p=>p.style.setProperty('padding-right',Math.max(0,np).toFixed(2)+'px','important'));
  // one correction pass: a wider column can re-centre Proj finish
  let R2=1e9,L2=1e9;fin.forEach((f,i)=>{const fb=f.getBoundingClientRect(),dl=fb.left,dr=dl+parseFloat(getComputedStyle(f).borderLeftWidth);R2=Math.min(R2,_sgEdge(f,'l')-dr);L2=Math.min(L2,dl-_sgEdge(pre[i],'r'))});
  if(Math.abs(R2-L2)>.25)pre.forEach(p=>p.style.setProperty('padding-right',Math.max(0,np+(R2-L2)).toFixed(2)+'px','important'))}
// SIM-1: no sim columns: no divider to balance; pin every column but TEAM at its natural width, then add the outer inset (.dte),
// so the seed tile's left inset and the last column's (Tot eff) right inset are main's and TEAM takes the freed width
function simIn(t){const hr=[...t.querySelectorAll('thead tr')].pop(),hs=hr?[...hr.children].filter(c=>c.offsetParent):[];hs.forEach(h=>h.style.removeProperty('width'));t.classList.remove('dte');
  const keep=hs.filter(h=>h.dataset.k!=='team').map(h=>[h,h.getBoundingClientRect().width]);
  const e0=hs[0],e1=hs[hs.length-1],p0=e0?parseFloat(getComputedStyle(e0).paddingLeft):0,p1=e1?parseFloat(getComputedStyle(e1).paddingRight):0;t.classList.add('dte');
  const d0=e0?parseFloat(getComputedStyle(e0).paddingLeft)-p0:0,d1=e1?parseFloat(getComputedStyle(e1).paddingRight)-p1:0;
  keep.forEach(([h,wd])=>{h.style.boxSizing='border-box';h.style.width=(wd+(h===e0?d0:0)+(h===e1?d1:0))+'px'})}
// SIM-1b width rule (final season, Finish + Playoffs columns; SIM-2b: also the seeded table, no extra columns, K=0): the seed column and the gap after the longest name are main's at
// this width. They are read from a hidden copy of the table carrying main's settled simulation columns (all values follow from
// the seeds), fitted by main's own simGap; then TEAM = its max-content + that gap, the last column keeps the outer inset (.dte),
// and every other column (W-L .. Playoffs) gets its max-content + an equal share of the rest.
function finEdge(t){let r=-1e9,l=1e9;t.querySelectorAll('tr.dtr').forEach(tr=>{const m=tr.querySelector('td.dtm'),w=tr.querySelector('td.dwl');if(m)r=Math.max(r,_sgEdge(m,'r'));if(w)l=Math.min(l,_sgEdge(w,'l'))});return l-r}
function finW(t){const dp=t.closest('.dtp'),box=dp.parentNode,med=(document.getElementById('bm')||{getAttribute:()=>null}).getAttribute('aria-pressed')==='true',o=med?M:H,
    PN=typeof PO!=='undefined'?PO:6,BY=typeof BYN!=='undefined'?BYN:2,NS=3;
  const g=t.cloneNode(true);g.removeAttribute('style');g.querySelectorAll('[style]').forEach(e=>e.removeAttribute('style'));g.classList.remove('dte');
  const gh=[...g.querySelectorAll('thead tr')].pop();const K=FIN?2:0;for(let j=0;j<K;j++)gh.lastElementChild.remove();gh.insertAdjacentHTML('beforeend','<th data-k="fin" class="srt">Finish</th><th data-k="top" class="srt">#1</th><th data-k="po" class="srt">Playoffs</th>');
  const n=gh.children.length;g.querySelector('thead').insertAdjacentHTML('afterbegin','<tr class="dtg">'+'<th></th>'.repeat(n-NS)+'<th colspan="'+NS+'" class="dsim"><span>20k simulations</span></th></tr>');
  g.querySelectorAll('tr.dtr').forEach(tr=>{for(let j=0;j<K;j++)tr.lastElementChild.remove();const i=o.indexOf(tr.dataset.t);tr.insertAdjacentHTML('beforeend',`<td class="dfin">${rkt(i+1,1)}</td><td class="c1">${i<1?"100%":"0%"}</td><td class="c3">${i<PN?"100%":"0%"}</td>`)});
  g.querySelectorAll('tr.dtl td').forEach(td=>td.colSpan=n);
  const w=document.createElement('div');w.className=dp.className;w.setAttribute('aria-hidden','true');w.style.cssText='position:absolute;visibility:hidden;pointer-events:none;left:0;top:0;width:'+getComputedStyle(dp).width;
  w.appendChild(g);box.appendChild(w);if(typeof tileFit==='function')tileFit();simGap(g);
  const gs=[...[...g.querySelectorAll('thead tr')].pop().children].find(c=>c.offsetParent),gSeed=gs.getBoundingClientRect().width,gGap=finEdge(g);w.remove();
  const hs=[...[...t.querySelectorAll('thead tr')].pop().children].filter(c=>c.offsetParent);hs.forEach(h=>{h.style.removeProperty('width');h.style.boxSizing='border-box'});t.classList.add('dte');
  const W=t.getBoundingClientRect().width;t.style.width='auto';const nat=hs.map(h=>h.getBoundingClientRect().width);t.style.removeProperty('width');
  // adj > 0: TEAM grows past its max-content; adj < 0 (main's gap is smaller than W-L's share leaves): TEAM stays at its
  // max-content and W-L (right-aligned, so its share sits after the name) gives up -adj to the other columns
  const ti=hs.findIndex(h=>h.dataset.k==='team'),wi=ti+1,fi=hs.map((h,i)=>i>ti);const nF=fi.filter(Boolean).length;let adj=0;
  const put=()=>{const tw=nat[ti]+Math.max(0,adj),cut=Math.max(0,-adj),ex=(W-gSeed-tw-nat.reduce((a,v,i)=>a+(fi[i]?v:0),0))/nF;
    hs.forEach((h,i)=>h.style.width=(i===0?gSeed:i===ti?tw:i===wi?nat[i]+ex-cut:nat[i]+ex+cut/(nF-1))+'px')};
  put();for(let k=0;k<3;k++){const d=gGap-finEdge(t);if(Math.abs(d)<.05)break;adj+=d;put()}
  window.__finW={gSeed,gGap,adj,W}}
// every dtab render (load, fonts, resize, sort, H2H/Median): fit the new rank chips first, then simGap, so the pinned column widths
// are always measured on fitted chips (2026-11-04: a resize re-draw left the chips unfitted, 1-2px drift)
if(typeof dtab==='function'){const _dt0=dtab;dtab=function(){const r=_dt0.apply(this,arguments);requestAnimationFrame(()=>{if(typeof tileFit==='function')tileFit();simGap()});return r}}
(()=>{let q=0;new MutationObserver(ms=>{if(q||innerWidth<1100)return;if(!ms.some(m=>m.target.closest&&m.target.closest('.dtp')))return;q=requestAnimationFrame(()=>{q=0;simGap()})}).observe(document.body,{childList:true,subtree:true})})();
document.fonts&&document.fonts.ready.then(()=>requestAnimationFrame(simGap));addEventListener('resize',()=>setTimeout(simGap,200));
// Navigation groups (Nicklaus, 2026-11-03). Group follows the selected tab (labels, the FAAB tile, code, #hash);
// picking a group opens its first tab (Game Day opens Playoffs once Week 14 is done, current season only).
// Defaults: Game Day > Standings (Playoffs in the playoffs); a #hash deep link wins. The current tab is kept in the URL hash
// (2026-11-08, Nicklaus): every tab change after load writes its hash with replaceState (Back never steps through tabs), so a
// refresh reopens it; a plain URL opens the defaults. A year button carries the tab's hash when the URL has one.
(function(){const nav=document.querySelector('.tnav');if(!nav)return;
 const GR={gd:['tab-st','tab-mu','tab-po'],lab:['tab-sx','tab-lb','tab-cm','tab-th'],fo:['tab-ro','tab-pl','tab-wr','tab-df','tab-pt']};
 const has=id=>!!document.getElementById(id),grpOf=id=>Object.keys(GR).find(g=>GR[g].includes(id)),PO=nav.dataset.po==='1';
 const first=g=>(g==='gd'&&PO&&has('tab-po'))?'tab-po':GR[g].find(has);
 const SLUG={standings:'tab-st',matchups:'tab-mu',playoffs:'tab-po',stats:'tab-sx',leaderboards:'tab-lb',compare:'tab-cm','team-hub':'tab-th',teamhub:'tab-th',hub:'tab-th',rosters:'tab-ro',players:'tab-pl','the-wire':'tab-wr',wire:'tab-wr',drafts:'tab-df','paper-trail':'tab-pt',papertrail:'tab-pt'};
 const CANON={'tab-st':'standings','tab-mu':'matchups','tab-po':'playoffs','tab-sx':'stats','tab-lb':'leaderboards','tab-cm':'compare','tab-th':'team-hub','tab-ro':'rosters','tab-pl':'players','tab-wr':'the-wire','tab-df':'drafts','tab-pt':'paper-trail'};
 let live=false;
 function hBase(){let h='';try{h=decodeURIComponent(location.hash.slice(1)).trim().toLowerCase()}catch(_){}return h.split('/')[0]}
 // keep(): the tab's canonical hash, unless the URL already names this tab (an alias such as #wire, or a #paper-trail/... sheet)
 function keep(id){if(!live||!CANON[id])return;const h=hBase();if(h&&(SLUG[h]===id||h===id))return;
   try{history.replaceState(history.state,'',location.pathname+location.search+'#'+CANON[id])}catch(_){}}
 document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('.yrs a.yb[href]');if(!a||!location.hash)return;
   const t=document.querySelector('input[name=tab]:checked');if(t&&CANON[t.id])a.setAttribute('href',a.getAttribute('href').split('#')[0]+'#'+CANON[t.id])},true);
 function fromHash(){let h='';try{h=decodeURIComponent(location.hash.slice(1)).trim().toLowerCase()}catch(_){}if(!h)return null;h=h.split('/')[0];
   const id=SLUG[h]||(/^tab-[a-z]{2}$/.test(h)?h:null);return id&&has(id)&&grpOf(id)?id:null}
 const tabs=()=>[...nav.querySelectorAll('[role=tab]')];
 document.querySelectorAll('input.tabr,input.tgr').forEach(i=>{i.tabIndex=-1;i.setAttribute('aria-hidden','true')});
 function aria(){const rows=[nav.querySelector('nav.tabs'),nav.querySelector('.tsub')];
   rows.forEach(row=>{if(!row)return;const L=[...row.querySelectorAll('label')];L.forEach(l=>{const on=!!document.getElementById(l.htmlFor)?.checked;l.setAttribute('aria-selected',on);l.tabIndex=on?0:-1})})}
 function subFit(){const row=nav.querySelector('.tsub');if(!row)return;['--tsp','--tsl','--tsg','--tsv'].forEach(k=>row.style.removeProperty(k));row.classList.remove('tfl');
   // level 2 tabs = the H2H/Median toggle across the content width (2026-11-05): equal segments when the widest label plus its
   // padding fits an equal share; otherwise each segment follows its label (.tfl) and the row is still filled
   const L=[...row.querySelectorAll('label')].filter(l=>l.offsetParent);if(!L.length)return;
   {const g=nav.querySelector('nav.tabs label');if(g){const gh=g.getBoundingClientRect().height,rh=row.getBoundingClientRect().height,pv=parseFloat(getComputedStyle(L[0]).paddingTop);if(Math.abs(gh-rh)>.001){let v=Math.max(0,pv+(gh-rh)/2);row.style.setProperty('--tsv',v+'px');for(let i=0;i<6&&row.getBoundingClientRect().height>gh+.001;i++){v-=1/128;row.style.setProperty('--tsv',v+'px')}}}}
       const rs=getComputedStyle(row),inner=row.clientWidth-parseFloat(rs.paddingLeft)-parseFloat(rs.paddingRight),gap=parseFloat(rs.columnGap)||0,
     p0=parseFloat(getComputedStyle(L[0]).paddingLeft),R=document.createRange(),tw=L.map(l=>{R.selectNodeContents(l);return R.getBoundingClientRect().width});
   if(Math.max(...tw)+2*p0>(inner-gap*(L.length-1))/L.length)row.classList.add('tfl');
   // then the one-line fit rule (DESIGN.md §5), only if still needed: padding to 6px, the gap to 5px, padding to 4px
   const over=()=>row.scrollWidth>row.clientWidth+.5;let p=p0;
   while(over()&&p>6){p-=1;row.style.setProperty('--tsp',p+'px')}
   let g=gap;while(over()&&g>5){g-=1;row.style.setProperty('--tsg',g+'px')}
   while(over()&&p>4){p-=1;row.style.setProperty('--tsp',p+'px')}}
 function sync(){const t=document.querySelector('input[name=tab]:checked'),g=(t&&grpOf(t.id))||'gd',r=document.getElementById('grp-'+g);
   if(r&&!r.checked)r.checked=true;aria();subFit();rp();if(t)keep(t.id)}
 // rp (2026-11-06): repaint the whole level-2 row after a tab/group change. iOS Safari left the old pill's bottom pixel row
 // (Standings, after a refresh) unpainted beside the new, narrower pill until a scroll; a one-frame layer forces a full repaint.
 function rp(){const s=document.querySelector('.tnav .tsub');if(!s)return;s.style.transform='translateZ(0)';requestAnimationFrame(()=>requestAnimationFrame(()=>{s.style.transform=''}))}
 function pick(id){const t=id&&document.getElementById(id);if(!t)return;if(!t.checked){t.checked=true;t.dispatchEvent(new Event('change',{bubbles:true}))}sync()}
 document.addEventListener('change',e=>{const t=e.target;if(!t||t.type!=='radio')return;
   if(t.name==='tgrp'){const g=t.id.slice(4),cur=document.querySelector('input[name=tab]:checked');if(!cur||grpOf(cur.id)!==g)pick(first(g));else sync()}
   else if(t.name==='tab')sync()});
 nav.addEventListener('keydown',e=>{const l=e.target.closest&&e.target.closest('[role=tab]');if(!l)return;const row=[...l.parentElement.querySelectorAll('[role=tab]')].filter(x=>x.offsetParent);
   let i=row.indexOf(l),j=i;if(e.key==='ArrowRight')j=(i+1)%row.length;else if(e.key==='ArrowLeft')j=(i-1+row.length)%row.length;else if(e.key==='Home')j=0;else if(e.key==='End')j=row.length-1;
   else if(e.key==='Enter'||e.key===' '){e.preventDefault();l.click();requestAnimationFrame(()=>{const n=nav.querySelector('label[for="'+l.htmlFor+'"]');n&&n.focus()});return}else return;
   e.preventDefault();row[j].click();requestAnimationFrame(()=>{const sel=[...row[j].parentElement.querySelectorAll('[role=tab][aria-selected=true]')][0]||row[j];sel.focus()})});
 addEventListener('hashchange',()=>{const id=fromHash();if(id)pick(id)});
 addEventListener('resize',()=>requestAnimationFrame(subFit));document.fonts&&document.fonts.ready.then(subFit);
 try{history.scrollRestoration='manual'}catch(_){}
 pick(fromHash()||first('gd'));sync();live=true})();
// 2026-11-06 (Nicklaus) lineup fit, Matchups + Playoffs lineups: never "…". Per lineup (.lus-a / .lus-o): one name size (--lnf, floor 12px)
// and one game-line size (--lgf, floor 11px), set on the lineup container. A game line that does not fit at 11px writes its time short
// ("9:30a", "Sat 8:20p"). A name that does not fit at 12px gets 11px on its own row, then letter-spacing down to -.02em, then its injury tag
// and then its team logo move to the end of the game line (kept only if the game line still fits), then a fixed approved abbreviation (LUA).
// A name with no approved form stays at 11px / -.02em and is reported (window.__luReport, needsForm). BN is a line in the position tile.
const LUA={'Croskey-Merritt':'Croskey-M','Smith-Njigba':'Smith-N.','McCaffrey':'McCaff.','Rodriguez':'Rodrig.','Monangai':'Monang.','Henderson':'Henders.','Montgomery':'Montgom.','Hockenson':'Hocken.'};  // approved by Nicklaus, 2026-11-06 (Montgom., Hocken., Croskey-M without the period: 2026-11-14)
const LUR=[];  // what the last pass did, for QA (window.__luReport)
const luOver=e=>e.scrollWidth>e.clientWidth+.5;
function luShort(g){const w=g.querySelector('.gwhen');if(!w||w.dataset.full)return false;const f=w.textContent,ab=f.replace(/(\d)(?::(\d\d))?\s?([AP])M/,(x,h,mm,ap)=>h+(mm?':'+mm:'')+ap.toLowerCase());
  if(ab===f)return false;w.dataset.full=f;w.dataset.ab=ab;w.textContent=ab;return true}
// 2026-11-14 (Nicklaus): a short time that still does not fit drops the day to two letters ("Thu 4:30p" -> "Th 4:30p")
function luDay(g){const w=g.querySelector('.gwhen');if(!w||!w.dataset.full)return false;const d=w.textContent.replace(/^(Mon|Tue|Wed|Thu|Fri|Sat|Sun) /,x=>x.slice(0,2)+' ');
  if(d===w.textContent)return false;w.dataset.ab=d;w.textContent=d;return true}
function luShared(C,prop,els,base,floor){  // largest size (0.25px steps) at which every element fits, floor..base; returns it
  const est=Math.min(base,...els.map(e=>luOver(e)?base*e.clientWidth/e.scrollWidth:base));let k=Math.min(base,Math.max(floor,Math.floor(est*4)/4));
  if(k<base)C.style.setProperty(prop,k+'px');
  while(k>floor&&els.some(luOver)){k=Math.max(floor,k-.25);C.style.setProperty(prop,k+'px')}
  return k}
// IR / Taxi bands (brief Q2, 2026-11-14): rows marked data-xb are fitted as their own group, so the starters and Bench keep
// exactly the sizes they had before the bands existed; the band rows get their own shared name / game-line size (same steps,
// floors and fallbacks), set on the rows themselves (luT: '--lnf: initial' = back to the CSS fallback, i.e. full size)
function luT(R){return {style:{setProperty:(p,v)=>R.forEach(r=>r.style.setProperty(p,v)),removeProperty:p=>R.forEach(r=>r.style.setProperty(p,'initial')),
  getPropertyValue:p=>{const v=R[0].style.getPropertyValue(p);return v==='initial'?'':v}}}}
function luGrp(C,cells,lu){if(!cells.length)return;
  C.style.removeProperty('--lnf');C.style.removeProperty('--lgf');
  for(const c of cells){const s=c.querySelector('b>span'),b=c.querySelector('b'),sm=c.querySelector('small');
    if(s.dataset.full){s.textContent=s.dataset.full;delete s.dataset.full}
    s.style.removeProperty('font-size');s.style.removeProperty('letter-spacing');
    if(sm)[...sm.querySelectorAll(':scope>.lmv')].sort((x,y)=>(x.classList.contains('inj')?0:1)-(y.classList.contains('inj')?0:1)).forEach(x=>{x.classList.remove('lmv');if(x.classList.contains('inj'))b.appendChild(x);else b.insertBefore(x,b.querySelector(':scope>.inj'))});
    const w=c.querySelector('.gwhen');if(w&&w.dataset.full){if(w.textContent===w.dataset.ab)w.textContent=w.dataset.full;delete w.dataset.full;delete w.dataset.ab}}
  const S=cells.map(c=>c.querySelector('b>span')),G=cells.map(c=>c.querySelector('.gp')).filter(g=>g&&g.offsetParent);
  // A. names: one shared size (12px floor)
  const nb=parseFloat(getComputedStyle(cells[0].querySelector('b')).fontSize),k=luShared(C,'--lnf',S,nb,12);
  // B. game lines: one shared size (11px floor), then short times
  const gb=parseFloat(getComputedStyle(cells[0].querySelector('small')).fontSize),gk=G.length?luShared(C,'--lgf',G,gb,11):gb;
  for(const g of G){if(!luOver(g))continue;const r={lu:lu,game:g.textContent.trim(),short:null};if(luShort(g))r.short=g.querySelector('.gwhen').textContent;if(luOver(g)&&luDay(g))r.short=g.querySelector('.gwhen').textContent;r.over=luOver(g);LUR.push(r)}
  // C. names that do not fit at the shared size: 11px, letter-spacing, move tags (only if the game line still fits), abbreviate
  for(const s of S.filter(luOver)){const c=s.closest('.cnm'),sm=c.querySelector('small'),g=c.querySelector('.gp'),r={lu:lu,name:s.textContent.trim(),size:11,ls:0,moved:[],abbr:null,needsForm:false};
    s.style.fontSize='11px';
    const ls=()=>{s.style.removeProperty('letter-spacing');r.ls=0;if(!luOver(s))return;const d=(s.clientWidth-s.scrollWidth)/s.textContent.length;s.style.letterSpacing=Math.max(-0.22,Math.floor(d*100)/100)+'px';r.ls=parseFloat(s.style.letterSpacing)};
    ls();
    for(const [sel,lab] of [['b>.inj','injury'],['b>.nfl.tm','logo']]){if(!luOver(s))break;const t=c.querySelector(sel);if(!t||!sm)continue;
      t.classList.add('lmv');sm.appendChild(t);let sh=false;if(g&&luOver(g))sh=luShort(g);
      if(g&&luOver(g)){t.classList.remove('lmv');const b=c.querySelector('b');if(lab==='injury')b.appendChild(t);else b.insertBefore(t,b.querySelector(':scope>.inj'));if(sh){const w=g.querySelector('.gwhen');w.textContent=w.dataset.full;delete w.dataset.full;delete w.dataset.ab}r.tried=(r.tried||[]).concat(lab)}
      else r.moved.push(lab);ls()}
    if(luOver(s)){const full=s.textContent.trim(),t=LUA[full];if(t){s.dataset.full=full;s.textContent=t;r.abbr=t;ls()}else r.needsForm=true}
    r.over=luOver(s);LUR.push(r)}
  LUR.push({lu:lu,nameSize:parseFloat(C.style.getPropertyValue('--lnf'))||nb,base:nb,gameSize:parseFloat(C.style.getPropertyValue('--lgf'))||gb,gbase:gb,rows:cells.length,
    gameOver:G.filter(luOver).map(g=>g.textContent.trim())})}
function luFit(){LUR.length=0;if(window.injReset)injReset();   // IJ-1: names are fitted against the tags' stylesheet boxes (as before IJ-1), then injFit sizes the tags
  document.querySelectorAll('.lus-a,.lus-o').forEach(L=>{if(!L.offsetParent)return;
  const cells=[...L.querySelectorAll('.cr.lu:not(.psr) .cnm')].filter(c=>c.offsetParent&&c.querySelector('b>span')&&!c.closest('.emp'));   // an empty slot (brief ES-1): "Empty" never sets the shared sizes and is never abbreviated; it still takes --lnf
  luGrp(L,cells.filter(c=>!c.closest('[data-xb]')),L.className);
  const X=[...L.querySelectorAll('.cr.lu[data-xb]')];if(X.length)luGrp(luT(X),cells.filter(c=>c.closest('[data-xb]')),L.className+' xb')})
  window.__luReport=LUR.slice();if(window.injFit)injFit()}
window.luFit=luFit;
if(!FL())luFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(luFit);addEventListener('resize',()=>requestAnimationFrame(luFit));document.addEventListener('change',()=>requestAnimationFrame(luFit));document.addEventListener('panebuilt',()=>requestAnimationFrame(luFit));
// Remaining schedule (Stats matrix and Team Hub, 2026-11-10): the opponents' points-for rank chips are sized by the rank-tile
// sizer at 16px (digits ink-centred, 3.5px from the frame, one width for one or two digits) where they sit beside the picture with
// the average under them. In the one-line desktop cell (Stats, >=1100px) the chip sits beside the average, so its height is that
// figure's cap height (Barlow Condensed .7em), like the Standings stat-line tiles.
(function(){function sosFit(){if(!window.inkBatch)return;const c=[...document.querySelectorAll('.sosm .sox .ch')].filter(t=>t.offsetParent);if(!c.length)return;
  const one=innerWidth>=1100,H=new Map();c.forEach(t=>{let h=16;if(one&&t.closest('.sos1:not(.tqgrid)')){const a=t.parentNode.querySelector('.soa');if(a)h=Math.round(parseFloat(getComputedStyle(a).fontSize)*70)/100}H.set(t,h)});
  inkBatch(c.map(t=>[t,H.get(t)]))}
let q=0;function sch(){if(q)return;q=requestAnimationFrame(()=>{q=0;sosFit()})}
if(!FL())sosFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(sosFit);addEventListener('resize',sch);document.addEventListener('change',sch);document.addEventListener('panebuilt',sch);window.sosFit=sosFit})();
// Matchups desktop games column (2026-11-13): sticks 16px under the nav band, measured here (--tnh), and only when band + 16px + the whole column
// fit the viewport; otherwise it scrolls with the page (.nst), so every card stays reachable. Height-only resizes come through visualViewport
// (the page's resize dispatcher passes width changes only).
(function(){let q=0;function mpk(){q=0;const b=document.querySelector('.tnav');if(!b)return;const h=b.getBoundingClientRect().height;
 document.documentElement.style.setProperty('--tnh',h+'px');document.querySelectorAll('.mwx>.mpk').forEach(m=>{if(!m.offsetParent)return;m.classList.toggle('nst',h+16+m.scrollHeight>innerHeight)})}
 const go=()=>{if(!q)q=requestAnimationFrame(mpk)};go();addEventListener('resize',go);window.visualViewport&&visualViewport.addEventListener('resize',go);
 document.addEventListener('change',go);document.addEventListener('panebuilt',go);document.fonts&&document.fonts.ready.then(go)})();
// 2026-11-18 COMPARE PLAYERS: LOGOS, IR / TAXI BANDS: Compare name line fit (cnFit). The NFL logo sits after the name, as in Matchups lineup rows; when the
// name line (name + logo + age) does not fit its column, the steps are Matchups' luFit order: the logo moves to the end of the
// GP line, then the age, then the name shrinks in 0.5px steps to 12px. Read all rows, then write all (memory rule 2), per step.
(function(){const rg=document.createRange();
function ov(b){const nm=b.querySelector(':scope>span');if(!nm)return false;rg.selectNodeContents(nm);const tr=rg.getBoundingClientRect(),c=b.closest('.cnm').getBoundingClientRect();
  const ks=[...b.children].filter(k=>k!==nm).map(k=>k.getBoundingClientRect());const all=[tr,...ks];
  const nr=nm.getBoundingClientRect();return tr.right>nr.right+.05||tr.left<nr.left-.05||Math.max(...all.map(r=>r.right))>c.right+.05||Math.min(...all.map(r=>r.left))<c.left-.05||ks.some(k=>k.left<tr.right-.05&&k.right>tr.left+.05)}
function cnFit(){const B=[...document.querySelectorAll('.cpn .cnm>b')].filter(b=>b.offsetParent);if(!B.length)return;
  B.forEach(b=>{const s=b.parentElement.querySelector('small');s&&s.querySelectorAll(':scope>.nfl.tm,:scope>.pag').forEach(x=>{x.classList.remove('opp');b.appendChild(x)});
    const nm=b.querySelector(':scope>span'),lg=b.querySelector(':scope>.nfl.tm'),ag=b.querySelector(':scope>.pag');if(lg)nm.after(lg);if(ag)b.appendChild(ag);if(nm)nm.style.fontSize='';b.style.minHeight='';b.classList.remove('cnf1','cnf2')});
  // below 760px (every phone in portrait; Compare's wide form starts at 760px, DESIGN.md §7) the logo is always on the GP line,
  // every row, every list, both modes; from 760px it sits after the name and moves only by the per-list step below (safety net)
  const NW=!matchMedia('(min-width:760px)').matches;
  if(NW)B.forEach(b=>{const x=b.querySelector(':scope>.nfl.tm'),s=b.parentElement.querySelector('small');if(x&&s){x.classList.add('opp');s.appendChild(x);b.classList.add('cnf1')}});
  let bad=B.filter(ov);
  // one decision per list (as the Standings stat lines, brief Q1): if any row of a list (one mode's Players list, or Best player) needs a
  // step, every row of that list takes it, so logos never sit on the name line in some rows and on the GP line in others
  const grp=b=>b.closest('.cpl .cbpw,.cpl')||b.closest('.cpn');const grow=L=>{const G=new Set(L.map(grp));return B.filter(b=>G.has(grp(b)))};
  // a moved logo / age is kept only if the GP line still fits (DESIGN.md §6 luFit: "kept only if the game line still fits");
  // GP line too long = a Range over its GP text past the text's box (ellipsis) or any item past the cell. Logo: per list (a list whose
  // GP line fails anywhere keeps every logo on the name line); age: per row. Write all, read all, write the reverts.
  const og=b=>{const s=b.parentElement.querySelector('small');if(!s)return false;const c=b.closest('.cnm').getBoundingClientRect();
    return [...s.children].some(k=>{const kb=k.getBoundingClientRect();if(k.matches('.gp')){rg.selectNodeContents(k);const r=rg.getBoundingClientRect();if(r.right>kb.right+.05||r.left<kb.left-.05)return true}return kb.right>c.right+.05||kb.left<c.left-.05})};
  const back=(b,sel,cls)=>{const s=b.parentElement.querySelector('small'),x=s&&s.querySelector(':scope>'+sel);if(!x)return;x.classList.remove('opp');if(x.classList.contains('nfl'))b.querySelector(':scope>span').after(x);else b.appendChild(x);b.classList.remove(cls)};
  const mv=(sel,cls,all)=>{const M=[];(all?grow(bad.filter(b=>b.querySelector(':scope>'+sel))):bad).forEach(b=>{const x=b.querySelector(':scope>'+sel),s=b.parentElement.querySelector('small');if(x&&s){if(x.classList.contains('nfl'))x.classList.add('opp');s.appendChild(x);b.classList.add(cls);M.push(b)}});
    const F=M.filter(og);(all?M.filter(b=>new Set(F.map(grp)).has(grp(b))):F).forEach(b=>back(b,sel,cls));bad=bad.filter(ov)};
  // a logo moved to the GP line gets .opp: that line's logo rule (rebuild.py .cnm small .nfl.opp.n-X), as Matchups' opponent logo
  if(!NW)mv('.nfl.tm','cnf1',1);mv('.pag','cnf2',0);   // logo: per list (only rows that have one decide); age: per row
  // a shrunk name keeps its row's height (name line held at its full-size height, read before any shrink; was 54.39 vs 54.94 at 360P)
  const H0=new Map(bad.map(b=>[b,b.getBoundingClientRect().height]));
  let f=14.5;while(bad.length&&f>12){f-=.5;bad.forEach(b=>b.querySelector(':scope>span').style.fontSize=f+'px');bad=bad.filter(ov)}
  H0.forEach((h,b)=>{if(b.querySelector(':scope>span').style.fontSize)b.style.minHeight=h+'px'});
  window.__cnFit={rows:B.length,logo:B.filter(b=>b.classList.contains('cnf1')).length,age:B.filter(b=>b.classList.contains('cnf2')).length,still:bad.map(b=>b.textContent)}}
let q=0;const go=()=>{if(!q)q=requestAnimationFrame(()=>{q=0;cnFit()})};
addEventListener('resize',go);document.addEventListener('change',go);document.addEventListener('panebuilt',go);document.fonts&&document.fonts.ready.then(go);window.cnFit=cnFit})();
// FL-1b (2026-12-06): slate strip chip time (.stl > .stc > i), one form per strip; strips of one lineup (.lus) that show the
// same slates (Actual and Optimal usually do; an Optimal lineup with other starters can have other slates) share it. Full time
// ("8:20 PM", data-f) unless any chip's time ink, in the full form, would come within 3px of its chip's inner edge (inside the
// 1px ring); then every chip of those strips takes the short form (data-s, "8:20p": the lineup game line's luShort string). Ink = the text's Range box less the first / last glyph's side bearings (canvas, 100px;
// an engine whose canvas has no ink bounds gives 0 bearings, i.e. the advance box: never a looser decision). Read all, then write;
// a chip whose form changes gets a fresh <i> (same attributes) so the retro theme's ink-centring (theme.js item 4, --ix) runs on it.
// Runs on fonts ready, resize, change (Position / Slate, Actual / Optimal, week menu, bracket game) and panebuilt. window.__stFit = QA.
(function(){
  const GAP=3,RING=1;
  function stFit(){
    const G=new Map();
    document.querySelectorAll('.stl').forEach(s=>{const u=s.closest('.lus')||s,k=[...s.children].map(c=>c.firstChild.textContent+' '+(c.children[1].dataset.f||c.children[1].textContent)).join('|');
      if(!G.has(u))G.set(u,new Map());const m=G.get(u);if(!m.has(k))m.set(k,[]);m.get(k).push(s)});
    const GG=[];G.forEach(m=>m.forEach(ss=>GG.push(ss)));
    const J=[];GG.forEach(ss=>{if(ss.some(s=>s.offsetParent&&s.getClientRects().length))J.push(ss)});
    const rep=[];window.__stFit=rep;if(!J.length)return;
    const T=[];   // [i, its text before this pass, group index, visible]
    J.forEach((ss,g)=>ss.forEach(s=>{const v=!!(s.offsetParent&&s.getClientRects().length);
      s.querySelectorAll('.stc>i[data-s]').forEach(i=>T.push([i,i.textContent,g,v]))}));
    T.forEach(t=>{if(t[0].textContent!==t[0].dataset.f)t[0].textContent=t[0].dataset.f});   // write: full form, for the read
    const R=document.createRange(),M=J.map(()=>99),B={};
    const bear=(cs,ch)=>{const k=cs.fontStyle+cs.fontWeight+cs.fontFamily+ch;if(B[k])return B[k];_cv.font=`${cs.fontStyle} ${cs.fontWeight} 100px ${cs.fontFamily}`;
      const m=_cv.measureText(ch),l=-(m.actualBoundingBoxLeft||0),r=m.width-(m.actualBoundingBoxRight||m.width);return B[k]=[Math.max(0,l)/100,Math.max(0,r)/100]};
    T.forEach(([i,,g,v])=>{if(!v)return;const c=i.parentElement.getBoundingClientRect(),cs=getComputedStyle(i),fs=parseFloat(cs.fontSize),t=i.textContent.trim();
      R.selectNodeContents(i);const b=R.getBoundingClientRect();if(!t||!b.width)return;
      const L=b.left+bear(cs,t.charAt(0))[0]*fs-(c.left+RING),Rr=(c.right-RING)-(b.right-bear(cs,t.charAt(t.length-1))[1]*fs);
      M[g]=Math.min(M[g],L,Rr)});
    const S=M.map(m=>m<GAP);
    T.forEach(([i,was,g])=>{const want=S[g]?i.dataset.s:i.dataset.f;
      if(was===want){if(i.textContent!==want)i.textContent=want}
      else{const n=i.cloneNode(false);n.textContent=want;i.replaceWith(n)}});   // a new element: the retro theme re-centres it
    J.forEach((ss,g)=>rep.push({strips:ss.length,chips:ss[0].querySelectorAll('.stc').length,form:S[g]?'short':'full',fullClear:+M[g].toFixed(2)}));
  }
  let q=0;const go=()=>{if(!q)q=requestAnimationFrame(()=>{q=0;stFit()})};
  if(!FL())stFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(go);
  addEventListener('resize',go);document.addEventListener('change',go);document.addEventListener('panebuilt',go);window.stFit=stFit;
})();
// FR-2c (2026-12-17): card foot fitter mfFit, every visible game card (.mcard: Matchups, Playoffs). Nothing in the foot wraps.
// History lines (.mft>.mprev; Compare's Last meeting tile foot .mtf>.mprev "Also Week n" too), one step per card: full -> the team name's approved short form (b[data-ab]: _BAB, then PSN)
// -> "Wk" for "Week" -> shrink 0.5px a step to 11px. Bye names (.mbys .mbr>span), one form and size per card: full (data-f) ->
// first initial + surname (data-s; DEF the team nickname) -> LUA surname form -> shrink to 11px; still over = the two lists stack
// (.mbys1: left list, then right list under it, right-aligned) and the same steps run again. Read all, then write, per step.
(function(){
  const R=document.createRange();
  const nl=e=>{R.selectNodeContents(e);const t=[...R.getClientRects()].filter(x=>x.width>.5).map(x=>x.top).sort((a,b)=>a-b);let n=t.length?1:0;for(let i=1;i<t.length;i++)if(t[i]-t[i-1]>4)n++;return n};
  const ovs=s=>{if(nl(s)>1)return true;R.selectNodeContents(s);const a=R.getBoundingClientRect(),b=s.parentElement.getBoundingClientRect();return a.right>b.right+.05||a.left<b.left-.05};
  const lua=v=>typeof LUA==='undefined'?v:v.split(' ').map(w=>LUA[w]||w).join(' ');
  const HL=['full','short','Wk'],BL=['full','initial','LUA'];
  function hset(C,k){C.H.forEach(m=>{const t=m.firstChild;if(t&&t.nodeType===3){if(m.dataset.w0===undefined)m.dataset.w0=t.textContent;t.textContent=k>=2?m.dataset.w0.replace(/\bWeek /,'Wk '):m.dataset.w0}
    const b=m.querySelector('b[data-ab]');if(b)b.textContent=k>=1?b.dataset.ab:b.dataset.f;m.style.fontSize=k>2?Math.max(11,C.hz-.5*(k-2))+'px':''})}
  function bset(C,k){const n=BL.length,st=k>=C.bn;C.M.classList.toggle('mbys1',st);const j=st?k-C.bn:k;
    C.B.forEach(s=>{const f=s.dataset.f||s.textContent,sh=s.dataset.s||f;s.textContent=j===0?f:j===1?sh:lua(sh);s.style.fontSize=j>=n?Math.max(11,C.bz-.5*(j-n+1))+'px':''})}
  function mfFit(){
    const C=[...document.querySelectorAll('.mcard,.cmx .mtg')].filter(c=>c.offsetParent).map(c=>{const M=c.querySelector(':scope>.mft>.mbys');
      return {c,H:[...c.querySelectorAll(':scope>:is(.mft,.mtf)>.mprev')],M,B:M?[...M.querySelectorAll('.mbr:not(.none)>span:last-child')]:[],hk:0,bk:0,hd:false,bd:false}}).filter(x=>x.H.length||x.B.length);
    C.forEach(x=>{hset(x,0);if(x.M)bset(x,0)});
    C.forEach(x=>{x.hz=x.H.length?parseFloat(getComputedStyle(x.H[0]).fontSize):11;x.bz=x.B.length?parseFloat(getComputedStyle(x.B[0]).fontSize):11;
      x.hmax=2+Math.max(0,Math.round((x.hz-11)/.5));x.bn=BL.length+Math.max(0,Math.round((x.bz-11)/.5));x.bmax=2*x.bn-1});
    for(let g=0;g<200;g++){let w=0;
      C.forEach(x=>{if(!x.hd){x.hd=!x.H.some(m=>nl(m)>1)||x.hk>=x.hmax}if(!x.bd){x.bd=!x.B.some(ovs)||x.bk>=x.bmax}});
      C.forEach(x=>{if(!x.hd){hset(x,++x.hk);w=1}if(!x.bd){bset(x,++x.bk);w=1}});if(!w)break}
    window.__mfFit=C.map(x=>({card:(x.c.querySelector('.mch,.mtl')||x.c).textContent.trim(),
      hist:x.H.length?[HL[Math.min(x.hk,2)],getComputedStyle(x.H[0]).fontSize,x.H.every(m=>nl(m)===1)?'one line':'STILL WRAPS']:null,
      bye:x.B.length?[BL[Math.min((x.bk>=x.bn?x.bk-x.bn:x.bk),2)],getComputedStyle(x.B[0]).fontSize,x.M.classList.contains('mbys1')?'stacked':'two columns',x.B.some(ovs)?'STILL OVER':'one line']:null}));
  }
  let q=0;const go=()=>{if(!q)q=requestAnimationFrame(()=>{q=0;mfFit()})};
  if(!FL())mfFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(go);
  addEventListener('resize',go);document.addEventListener('change',go);document.addEventListener('panebuilt',go);window.mfFit=mfFit;
})();
// FR-3 / FR-3b (2026-12-17): Compare head rhythm (cmp_build.py sets the 16px gaps). (1) The picker row's summaries start on a whole CSS px
// (--cmpk, the row's top padding) and the summaries, key grid, team tile and meeting row are each a whole CSS px tall (--cmh, a min-height;
// < 1px extra under the content), so every block below lands on a whole px and the gaps draw the same device pixels. (2) Keys: one whole
// CSS px column width (--cmcw = floor((grid - gutters) / columns)), the spare < 1px per column spread over the gutters (space-between): every
// key the same device px wide (equal fractions on both edges snap alike). (3) Players' rows (excluded from FR-2 / FR-3) keep main's sub-pixel phase: --cmph = the fraction main's Pts / Gm switch had
// (main: pickers + 12px + key grid of 7px row gaps and 8 / 8px padded keys + 2px + team tile + 12px), added above the Players list.
// Called first by gcFit (Classic) and theme.js item 8 (retro), before their --gcsn pass. Read, then write. window.__cmHdR for QA.
window.__cmHd=function(){
  const v=e=>e&&e.offsetParent,X=document.querySelector('.cmx');if(!v(X))return;
  const P=[...X.querySelectorAll('.cpk')].filter(v),K=[...X.querySelectorAll('.lbc.csub')].filter(v);
  const H=[...X.querySelectorAll('.cpk>details.dd>summary,.lbc.csub,.cpn>.mcard.chead,.cs-ov>.mtgs')].filter(v);
  P.forEach(e=>e.style.setProperty('--cmpk','0px'));H.forEach(e=>e.style.setProperty('--cmh','0px'));X.style.setProperty('--cmph','0px');
  // reads (layout as main had it above the key grid)
  const h=H.map(e=>e.getBoundingClientRect().height),y=P.map(e=>e.getBoundingClientRect().top+scrollY);
  let ph=0;const pk=P[0],cv=[...X.querySelectorAll('.cpn>.mcard.chead')].find(v),lb=K[0]&&K[0].querySelector('label');
  if(pk&&cv&&lb){const n=K[0].children.length,c=matchMedia('(min-width:760px)').matches?8:4,r=Math.ceil(n/c),fs=parseFloat(getComputedStyle(lb).fontSize);
    const m=y[0]+pk.getBoundingClientRect().height+parseFloat(getComputedStyle(pk).marginBottom)+r*(fs*1.4+18)+(r-1)*7+2+cv.getBoundingClientRect().height+12;ph=m-Math.floor(m)}
  // writes
  const hs=Math.max(0,...H.map((e,i)=>e.matches('summary')?h[i]:0));   // both pickers one height (a fitted name can make one 1px shorter)
  H.forEach((e,i)=>e.style.setProperty('--cmh',Math.ceil((e.matches('summary')?hs:h[i])-1e-3)+'px'));
  const q=x=>(Math.round(x*64)/64).toFixed(6)+'px';   // layout works in 1/64 px: write exact multiples (a 4-decimal value floors 1/64 short)
  P.forEach((e,i)=>e.style.setProperty('--cmpk',q(Math.ceil(y[i]-1e-3)-y[i])));
  X.style.setProperty('--cmph',q(ph));
  window.__cmHdR={pickerTop:y,heights:h,phase:ph}};
// FR-2e (2026-12-17): gcFit = retro theme.js item 8 for the CLASSIC look (inert on html.retro, where theme.js does it): (1) one 16px ink edge
// in the game cards, Compare lists and Results strips: --fx = minus the first glyph's left side bearing (left-aligned) or the last glyph's
// right side bearing plus the trailing letter-spacing (right-aligned); tabular digits and signs from the Barlow Condensed 600 / 700 tnum
// table (the slate figures' table, mu_build.py), everything else from the canvas (_cv); (2) VS on the first name's cap centre (--fvs);
// (3) every card list / Compare block / Results strip on a whole CSS px (--gcsn), a caption row's list too (--gccp), in document order;
// (4) the rail's left edge on the device-pixel grid (--gcrs). Read, then write. window.__gcFit = elements written.
(function(){
  const TN={600:{l:{0:.045,1:.067,2:.046,3:.044,4:.019,5:.053,6:.052,7:.045,8:.05,9:.039,'-':.024,'–':.024,'+':.024,'−':.024},r:{0:.046,1:.129,2:.038,3:.054,4:.019,5:.043,6:.043,7:.043,8:.051,9:.055,'-':.024,'–':.023,'+':.023,'−':.023}},
            700:{l:{0:.046,1:.066,2:.048,3:.044,4:.023,5:.057,6:.056,7:.046,8:.052,9:.039,'-':.027,'–':.027,'+':.027,'−':.027},r:{0:.046,1:.132,2:.038,3:.057,4:.022,5:.044,6:.044,7:.043,8:.052,9:.058,'-':.027,'–':.026,'+':.026,'−':.026}}};
  const SEL='.mcard .mus>:is(b,.mrec,.hsc),.mcard>.mch>span,.msch>.msh>span,.mcard>.mcmp>.mcr:not(.mss):not(.xgtm)>span,.cmx .mcmp:not(:has(>:is(.cpk2,.csr,.ctg)))>.mcr>span,.cmx .mcmp:has(>.cpk2)>.mcr:not(.cpk2)>span';
  const wt=cs=>{const w=+cs.fontWeight;return w>=650?700:600};
  function sb(cs,ch,last){   // side bearing of ch in px at the element's font (positive = ink inside the advance)
    const fs=parseFloat(cs.fontSize)||0,w=wt(cs),T=TN[w];
    if(/Barlow/.test(cs.fontFamily)&&/tabular/.test(cs.fontVariantNumeric)&&T&&T.l[ch]!=null)return (last?T.r[ch]:T.l[ch])*fs;   // the canvas draws proportional figures only
    _cv.font=cs.fontStyle+' '+cs.fontWeight+' '+(fs*50)+'px '+cs.fontFamily;const m=_cv.measureText(ch);   // at 50x: the canvas rounds bounding boxes to whole px
    return (last?m.width-m.actualBoundingBoxRight:-m.actualBoundingBoxLeft)/50}
  const mk=()=>{const m=document.createElement('i');m.style.cssText='display:inline-block;width:0;height:0;padding:0;margin:0;border:0;vertical-align:baseline';return m};
  const cap=cs=>{_cv.font=cs.fontWeight+' '+(parseFloat(cs.fontSize)*50)+'px '+cs.fontFamily;return _cv.measureText('H').actualBoundingBoxAscent/50};
  function gcFit(){
    if(document.documentElement.classList.contains('retro'))return;
    window.__cmHd();
    const E=[...document.querySelectorAll(SEL)].filter(e=>e.offsetParent);
    const W=E.map(e=>{const cs=getComputedStyle(e);let t=(e.textContent||'').replace(/\s+/g,' ').trim();if(cs.textTransform==='uppercase')t=t.toUpperCase();if(!t)return [e,0];
      const ls=parseFloat(cs.letterSpacing)||0,right=!!(e.closest('.msr')||(e.parentElement.matches('.mcr')&&e===e.parentElement.lastElementChild));
      return [e,right?sb(cs,t.charAt(t.length-1),1)+ls:-sb(cs,t.charAt(0),0)]});
    W.forEach(x=>x[0].style.setProperty('--fx',x[1].toFixed(3)+'px'));
    const SN=[...document.querySelectorAll('.mcard>.mcmp,.cmx .msh,.msch>.msh')].filter(e=>e.offsetParent&&(!e.matches('.cmx .msh,.msch>.msh')||getComputedStyle(e).borderTopWidth==='2px'));
    const CP=[...document.querySelectorAll('.cmx .msh>small')].filter(e=>e.offsetParent&&e.parentElement.nextElementSibling&&getComputedStyle(e.parentElement).display==='grid');
    const A=SN.map(e=>[e,'--gcsn',e]).concat(CP.map(e=>[e,'--gccp',e.parentElement.nextElementSibling]));
    A.sort((a,b)=>a[2].compareDocumentPosition(b[2])&4?-1:1);A.forEach(a=>a[0].style.setProperty(a[1],'0px'));
    A.forEach(a=>{const y=a[2].getBoundingClientRect().top+scrollY;a[0].style.setProperty(a[1],(Math.ceil(y-1e-3)-y).toFixed(4)+'px')});
    const dp=window.devicePixelRatio||1,RL=[...document.querySelectorAll('.mcard>.mcmp,.cmx .mcmp')].filter(l=>l.offsetParent&&l.querySelector(':scope>.mcr>em,:scope>.ctr>.mcr.ctg>em'));
    RL.forEach(l=>l.style.setProperty('--gcrs','0px'));
    const RS=RL.map(l=>{const x=l.querySelector(':scope>.mcr>em,:scope>.ctr>.mcr.ctg>em').getBoundingClientRect().left*dp;return (Math.round(x)-x)/dp});
    RL.forEach((l,i)=>l.style.setProperty('--gcrs',RS[i].toFixed(4)+'px'));
    const V=[...document.querySelectorAll('.mcard .mvs>.mv2')].filter(v=>v.offsetParent);V.forEach(v=>v.style.removeProperty('--fvs'));
    const M=V.map(v=>{const b=v.parentElement.querySelector('.mus>b');if(!b)return null;const a=mk(),c=mk();b.insertBefore(a,b.firstChild);v.insertBefore(c,v.firstChild);return [v,b,a,c]});
    const R=M.map(m=>m&&((m[2].getBoundingClientRect().bottom-cap(getComputedStyle(m[1]))/2)-(m[3].getBoundingClientRect().bottom-cap(getComputedStyle(m[0]))/2)));
    M.forEach((m,i)=>{if(!m)return;m[2].remove();m[3].remove();m[0].style.setProperty('--fvs',R[i].toFixed(3)+'px')});
    window.__gcFit=E.length}
  const later=()=>requestAnimationFrame(()=>requestAnimationFrame(gcFit));
  later();['change','panebuilt','click'].forEach(n=>document.addEventListener(n,later));addEventListener('resize',later);
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(()=>{later();setTimeout(gcFit,300)});setTimeout(gcFit,1200);
})();
// FR-2g (2026-12-17): the meeting tiles' text-only bottom line (.mtg>.mtw): full text at the tile's size -> 0.5px steps to the 11px floor -> its short
// form (data-s, "Regular season over") from the tile's size again; its ink stays 16px inside the tile's frame. Read, then write, per step.
(function(){
  const R=document.createRange();
  const over=e=>{const t=e.closest('.mtg').getBoundingClientRect(),bw=parseFloat(getComputedStyle(e.closest('.mtg')).borderLeftWidth)||0;R.selectNodeContents(e);const q=[...R.getClientRects()].filter(x=>x.width>.5);
    if(!q.length)return false;const T=document.createRange(),tx=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).flatMap(n=>{T.selectNodeContents(n);return [...T.getClientRects()]});
    const tops=new Set(tx.map(x=>Math.round(x.top)));return tops.size>1||Math.min(...q.map(x=>x.left))<t.left+bw+16-.05||Math.max(...q.map(x=>x.right))>t.right-bw-16+.05};
  function mtFit(){
    const E=[...document.querySelectorAll('.cmx .mtg>.mtw')].filter(e=>e.offsetParent);   // every bottom line (FR-3b: the winner line with its picture too: full -> steps -> its card short form data-s -> steps)
    const lt=e=>[...e.childNodes].reverse().find(n=>n.nodeType===3&&n.textContent.trim());
    E.forEach(e=>{if(e.dataset.f){const t=lt(e);if(t)t.textContent=e.dataset.f;e.removeAttribute('title')}e.style.fontSize='';e.style.whiteSpace='nowrap'});
    let W=E.filter(over);const Z=W.map(e=>parseFloat(getComputedStyle(e).fontSize));
    for(let k=0;k<40&&W.length;k++){const n=[];W.forEach((e,i)=>{if(Z[i]>11){Z[i]=Math.max(11,Z[i]-.5);e.style.fontSize=Z[i]+'px';n.push(e)}});W=n.filter(over)}
    W=E.filter(e=>e.dataset.s&&over(e));W.forEach(e=>{const t=lt(e);if(!t)return;if(!e.dataset.f)e.dataset.f=t.textContent;t.textContent=e.dataset.s;e.title=e.dataset.f;e.style.fontSize=''});
    W=W.filter(over);   // FR-3b: the short form is tried at the tile's size first (it used to take one 0.5px step before any check)
    const S=W.map(e=>parseFloat(getComputedStyle(e).fontSize));
    for(let k=0;k<40&&W.length;k++){const n=[];W.forEach((e,i)=>{if(S[i]>11){S[i]=Math.max(11,S[i]-.5);e.style.fontSize=S[i]+'px';n.push(e)}});W=n.filter(over)}
    window.__mtFit=E.map(e=>[e.textContent.trim(),getComputedStyle(e).fontSize,over(e)?'STILL OVER':'ok'])}
  const go=()=>requestAnimationFrame(mtFit);
  if(!FL())mtFit();(document.fonts&&document.fonts.ready||Promise.resolve()).then(go);
  addEventListener('resize',go);document.addEventListener('change',go);document.addEventListener('panebuilt',go);
})();
// FR-4 / KI-1 (2026-12-19): raised keys measured-ink & whole-CSS-px fitter for all 6 raised-key rows (Compare views, Leaderboards stats,
// Stats section strip, Players positions, Team Hub › Trends weeks, The Wire filter). (1) Classic only (skipped on html.retro, where
// theme.js item 4 owns --ix): Barlow Condensed 700 glyph side-bearing compensation + trailing letter-spacing (--kix, fontTools outlines;
// never canvas measureText). (2) Grid rows (Compare, Players, Team Hub weeks, Wire): centre-out whole-CSS-px column tracks, justify-content:
// start, and exact 1/64px --ksx so every key edge lands on a whole CSS px (keeps window.__wpfR for Wire QA). (3) Auto-width scrolling rows
// (Leaderboards, Stats): whole-CSS-px label widths (ceil natural width, text-align:center) + exact 1/64px --ksx. (4) Vertical snap: exact
// 1/64px --ksy for the 5 non-Compare rows (Compare's y is owned by __cmHd); closes WF-1d(d) resize round-trip drift. Read all, then write.
// Triggers: load, fonts.ready, resize, change, panebuilt, hashchange, click (rAF-guarded). window.__ksR for QA.
(()=>{
  const GR='.cmx .lbc.csub,.pane-lb .lbc.lbc-p,.plx .lbc.plc,.thx2 .tqwk,.wrx .wpf,.pane-sx .sxg-k',SC='.lbc.sxnav',FX='.pane-lb .lbc.lbc-t',ALL=GR+','+SC+','+FX;
  const KSEL=':is(.cmx .lbc.csub,.pane-lb .lbc,.lbc.sxnav,.pane-sx .sxg-k,.plx .lbc.plc,.thx2 .tqwk) label,.wrx .wpf>.wpb';
  const BC7C="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/-+.&#%()'";
  const BC7B=[13,13,44,24,34,31,44,38,44,27,44,11,34,34,44,44,44,45,14,44,44,15,44,14,41,41,44,44,34,34,43,20,34,34,44,20,27,24,24,24,41,41,22,22,20,21,25,25,24,24,20,24,30,30,9,36,24,17,23,32,14,14,31,23,31,23,13,10,30,30,18,32,17,37,24,24,24,23,33,32,27,33,34,34,44,44,1,59,59,1,15,15];
  const q=x=>(Math.round(x*64)/64).toFixed(6)+'px';
  const put=(x,k,d)=>{const v=Math.abs(d)<1/128?'':q(d);if(x.style.getPropertyValue(k)!==v){if(v)x.style.setProperty(k,v);else x.style.removeProperty(k)}};
  function keySnap(){
    const retro=document.documentElement.classList.contains('retro');
    const R=[...document.querySelectorAll(ALL)].filter(e=>e.offsetParent);
    if(!R.length){window.__ksR=[];return}
    if(!retro){
      const K=[...document.querySelectorAll(KSEL)].filter(e=>e.offsetParent);
      const KW=K.map(e=>{
        const cs=getComputedStyle(e);let t=(e.textContent||'').trim();
        if(cs.textTransform==='uppercase')t=t.toUpperCase();
        const fs=parseFloat(cs.fontSize)||0,ls=parseFloat(cs.letterSpacing)||0;
        const a=t?BC7C.indexOf(t[0]):-1,b=t?BC7C.indexOf(t[t.length-1]):-1;
        const kix=(a>=0&&b>=0?(BC7B[2*b+1]-BC7B[2*a])/1000*fs:0)+ls;
        return [e,Math.abs(kix)<1e-4?'':kix.toFixed(4)+'px']});
      KW.forEach(([e,v])=>{if(e.style.getPropertyValue('--kix')!==v){if(v)e.style.setProperty('--kix',v);else e.style.removeProperty('--kix')}});
    }
    const G=R.filter(e=>e.matches(GR)),S=R.filter(e=>e.matches(SC));
    S.forEach(e=>e.querySelectorAll('label').forEach(l=>{if(l.style.width)l.style.width='';l.style.removeProperty('--kp')}));
    G.forEach(e=>{if(e.style.gridTemplateColumns)e.style.gridTemplateColumns='';if(e.style.justifyContent)e.style.justifyContent=''});
    const sx=window.scrollX||0,sy=window.scrollY||0;
    const GM=G.map(e=>{
      const cs=getComputedStyle(e),r=e.getBoundingClientRect();
      const bl=parseFloat(cs.borderLeftWidth)||0,br=parseFloat(cs.borderRightWidth)||0,pl=parseFloat(cs.paddingLeft)||0,pr=parseFloat(cs.paddingRight)||0;
      const g=parseFloat(cs.columnGap)||(e.matches('.thx2 .tqwk')?parseFloat(cs.getPropertyValue('--wkgx'))||0:0);
      let K=0;
      if(e.matches('.cmx .lbc.csub'))K=parseInt(cs.getPropertyValue('--cmn'),10)||(matchMedia('(min-width:760px)').matches?(parseInt(cs.getPropertyValue('--cmk'),10)||e.children.length):4);
      else if(e.matches('.thx2 .tqwk'))K=parseInt(cs.getPropertyValue('--wkc'),10)||e.querySelectorAll('label').length;
      else if(e.matches('.plx .lbc.plc,.pane-sx .sxg-k'))K=cs.gridTemplateColumns.trim().split(/\s+/).length||e.children.length;
      else K=e.children.length;
      const minW=e.matches('.thx2 .tqwk')?(parseFloat(cs.getPropertyValue('--wkk'))||0):0;
      return {e,W:r.width-bl-br-pl-pr,x0:r.left+sx+bl+pl,g,K,minW}});
    const SM=S.map(e=>{
      const cs=getComputedStyle(e),r=e.getBoundingClientRect();
      const bl=parseFloat(cs.borderLeftWidth)||0,pl=parseFloat(cs.paddingLeft)||0;
      const labs=[...e.querySelectorAll('label')];
      return {e,x0:r.left+sx+bl+pl,labs:labs.map(l=>[l,Math.round(l.getBoundingClientRect().width)])}});
    const top=x=>x.getBoundingClientRect().top+sy-(parseFloat(x.style.getPropertyValue('--ksy'))||0);
    const YM=R.map(e=>{
      if(e.matches('.cmx .lbc.csub'))return null;
      if(e.matches('.thx2 .tqwk')){const f=parseFloat(getComputedStyle(e).getPropertyValue('--wkph'))||0;
        return [...e.querySelectorAll('label')].map(l=>{const t=top(l);return [l,Math.round(t-f)+f-t]})}
      const l=e.querySelector('label,.wpb');return l?l.getBoundingClientRect().top+sy-(parseFloat(e.style.getPropertyValue('--ksy'))||0):null});
    GM.forEach(({e,W,x0,g,K,minW})=>{
      if(!K||W<=0)return;
      let base=Math.floor((W-(K-1)*g)/K+1e-6),rem=Math.max(0,Math.min(K-1,Math.floor(W-(K-1)*g-K*base+1e-6)));
      if(minW&&base<minW){base=minW;rem=0}
      const w=Array(K).fill(base),ord=[];
      if(K%2){const m=(K-1)/2;ord.push(m);for(let i=1;ord.length<K;i++){ord.push(m+i);ord.push(m-i)}}
      else{const m=K/2;for(let i=0;ord.length<K;i++){ord.push(m+i);ord.push(m-1-i)}}
      for(let i=0;i<rem;i++)w[ord[i]]++;
      const t=w.map(v=>v+'px').join(' ');
      if(e.style.gridTemplateColumns!==t)e.style.gridTemplateColumns=t;
      if(e.style.justifyContent!=='start')e.style.justifyContent='start';
      const d=Math.round(x0)-x0;
      put(e,'--ksx',d);
      if(e.matches('.wrx .wpf'))window.__wpfR={W,g,base,R:rem,w,x0,dx:Math.abs(d)<1/128?'':q(d)};
    });
    SM.forEach(({e,x0,labs})=>{
      labs.forEach(([l,w])=>{const v=w+'px';if(l.style.width!==v)l.style.width=v;if(l.style.getPropertyValue('--kp')!=='11px')l.style.setProperty('--kp','11px')});
      put(e,'--ksx',Math.round(x0)-x0);
    });
    R.forEach((e,i)=>{const y=YM[i];if(y==null)return;
      if(Array.isArray(y))y.forEach(([l,d])=>put(l,'--ksy',d));else put(e,'--ksy',Math.round(y)-y)});
    window.__ksR=R.map((e,i)=>[e.className,Array.isArray(YM[i])?YM[i].map(a=>a[1]):YM[i]]);
  }
  let qid=0;const go=()=>{if(qid)return;qid=requestAnimationFrame(()=>requestAnimationFrame(()=>{qid=0;keySnap()}))};
  window.keySnap=keySnap;
  if(!FL())keySnap();(document.fonts&&document.fonts.ready||Promise.resolve()).then(go);
  addEventListener('load',go);addEventListener('resize',go);addEventListener('hashchange',go);
  document.addEventListener('change',go);document.addEventListener('panebuilt',go);document.addEventListener('click',go);
})();

// IJ-1 / IJ-1b / IJ-1c (2026-12-18): lineup injury tags (.cr.lu .cnm .inj: Q / D / O / IR) beside the line they sit on (the name, or the
// game line when luFit has moved the tag there). Tile height H = halfway between the line's cap height C (font "H" at its fitted size)
// and the team logo's box height L in that lineup (Nicklaus 2026-12-18), never taller than L, centred on the cap centre (baseline from
// a zero-size marker inside the text): top and bottom on whole device px with equal overhang above the cap top and below the baseline
// (an odd leftover device px shrinks H by one, the tile never shifts). Letter: one size per lineup, its cap leaving 22% of H (min 2px)
// above and below, between 11px and the stylesheet's size; cap centred (Q / O / D share a baseline), ink centred across (bearings).
// Width per lineup: widest Q / O / D ink + the cap clearance each side; IR its own with the same sides. Corner = min(look radius, 25% H).
// Vertical place = relative top, reset before every read, so a re-run never stacks. Read all, then write.
const IJP=['padding','height','width','min-width','font-size','line-height','text-box','box-sizing','top','position','display','align-self','margin-top','margin-bottom','vertical-align','transform','letter-spacing','text-align','text-indent','border-radius'];
function injReset(){document.querySelectorAll('.cr.lu .cnm .inj[style]').forEach(t=>IJP.forEach(k=>t.style.removeProperty(k)))}
function injFit(){const T=[...document.querySelectorAll('.cr.lu .cnm .inj')].filter(t=>t.offsetParent);if(!T.length)return;
  const F=11,vv=window.visualViewport,U=1/((window.devicePixelRatio||1)*(vv?vv.scale:1));   // U = one device px in CSS px
  injReset();
  const host=t=>{const c=t.closest('.cnm');return t.parentElement.matches('small')?c.querySelector('small .gp .gwhen'):c.querySelector(':scope>b>span')};   // a tag luFit moved to the game line: its kickoff text (none: the tag keeps the CSS place)
  const T2=T.filter(t=>host(t));if(!T2.length)return;
  const met=(f,x,fs)=>{_cv.font=f;const m=_cv.measureText(x),k=fs/100;return {u:m.actualBoundingBoxAscent*k,d:m.actualBoundingBoxDescent*k,l:m.actualBoundingBoxLeft*k,r:m.actualBoundingBoxRight*k,w:m.width*k}};   // at 100px: the canvas rounds small sizes
  const lus=new Map();   // per lineup: the team logo's box height (one value)
  const J=T2.map(t=>{const h=host(t),cs=getComputedStyle(h),ts=getComputedStyle(t),lu=t.closest('.lus-a,.lus-o,.lus')||document.body;
    _cv.font=cs.fontStyle+' '+cs.fontWeight+' 100px '+cs.fontFamily;const cap=_cv.measureText('H').actualBoundingBoxAscent/100*parseFloat(cs.fontSize);
    if(!lus.has(lu)){const g=[...lu.querySelectorAll('.cr.lu .cnm>b>.nfl.tm:not(.n-FA)')].find(e=>e.offsetParent);lus.set(lu,g?g.getBoundingClientRect().height/(g.currentCSSZoom||1):0)}
    return {t,h,cap,lu,L:lus.get(lu),f:ts.fontWeight+' 100px '+ts.fontFamily,fs0:parseFloat(ts.fontSize),tx:t.textContent.trim(),rad:parseFloat(ts.borderTopLeftRadius)||0,z:t.currentCSSZoom||1}});
  // one plan per lineup and line size: H, letter size, one-letter width
  const plan=new Map();
  J.forEach(j=>{const k=j.lu,m=plan.get(k)||{};plan.set(k,m);const key=(j.h.matches('.gwhen')?'g':'n')+j.cap.toFixed(3);if(m[key])return j.p=m[key];
    const L=j.L||j.cap*2,H=Math.min((j.cap+L)/2,L),cr=met(j.f,'H',100).u/100,clr=Math.max(.22*H,2);
    const fs=Math.max(F,Math.min(j.fs0,Math.floor((H-2*clr)/cr*4)/4)),cL=cr*fs,side=(H-cL)/2;
    const W1=Math.ceil((Math.max(...['Q','D','O'].map(x=>{const q=met(j.f,x,fs);return q.l+q.r}))+2*side)/U)*U;
    j.p=m[key]={H,L,fs,cL,side,W1}});
  J.forEach(j=>{const s=j.t.style,set=(k,v)=>s.setProperty(k,v,'important'),p=j.p,q=met(j.f,j.tx,p.fs);
    const W=j.tx.length===1?p.W1:Math.ceil((q.l+q.r+2*p.side)/U)*U;
    set('display','inline-block');set('box-sizing','border-box');set('line-height','1');set('text-box','trim-both cap alphabetic');set('font-size',p.fs+'px');set('letter-spacing','0');
    set('height',p.H+'px');set('width',W+'px');set('min-width','0');set('padding','0');set('text-align','center');set('align-self','flex-start');
    set('margin-top','0');set('margin-bottom','0');set('vertical-align','baseline');set('transform','none');set('position','relative');set('top','0');
    set('border-radius',Math.min(j.rad,.25*p.H).toFixed(3)+'px');
    set('text-indent',(q.w-q.r+q.l).toFixed(3)+'px');   // a centred line moves by half its indent: advance centre -> ink centre
    const mk=document.createElement('i');mk.style.cssText='display:inline-block;width:0;height:0;padding:0;margin:0;border:0;vertical-align:baseline';j.h.appendChild(mk);j.mk=mk;const tm=mk.cloneNode();j.t.appendChild(tm);j.tm=tm});
  J.forEach(j=>{j.base=j.mk.getBoundingClientRect().bottom;j.tr=j.t.getBoundingClientRect();j.tb=j.tm.getBoundingClientRect().bottom});   // reads
  const sy=scrollY;
  J.forEach(j=>{j.mk.remove();j.tm.remove();const zc=j.z,p=j.p,c=(j.base+sy-j.cap*zc/2)/(U*zc);   // the cap centre in device px (document)
    let n0=Math.floor(p.H/U+1e-6),best=null;
    for(const n of [n0,n0-1]){const t=Math.round(c-n/2),e=Math.abs(t+n/2-c);if(!best||e<best.e-1e-9)best={n,t,e}}   // equal overhang: an odd leftover shrinks H by one device px
    const H=best.n*U,top=best.t*U*zc-sy,d=(top-j.tr.top)/zc;j.H=H;
    j.t.style.setProperty('height',H+'px','important');j.t.style.setProperty('top',d.toFixed(3)+'px','important');
    const bl=(j.tb-j.tr.top)/zc,goal=(H+p.cL)/2;j.t.style.setProperty('padding',(goal-bl).toFixed(3)+'px 0 0','important')})}   // the letter's cap centred: baseline (H + cap) / 2 from the top, read from layout
window.injFit=injFit;window.injReset=injReset;

/* TG-1: Sliding thumb for segmented toggles (.pseg, .tg, .msw).
   Strictly excludes .tnav .lbc.tsub and .pseg.psrz / [aria-hidden="true"].
   Batches all reads before writes (sub-pixel getBoundingClientRect relative to track padding box).
   Enables .tg-anim only AFTER initial paint (double rAF) whenever a toggle becomes visible,
   so load / tab-switch / sheet-open snap cleanly with zero slide-in flash. */
(function(){
  var SEL='.pseg:not(.psrz):not([aria-hidden="true"]),.tg,.msw';
  var raf=0,animQ=window.Set?new Set():null,animRaf=0;
  function activeOf(el){
    if(el.classList.contains('tg')){
      var b=el.querySelector('button[aria-pressed="true"]');
      if(b)return b;
    }
    var ls=el.querySelectorAll('label[for]'),i,r;
    for(i=0;i<ls.length;i++){
      r=document.getElementById(ls[i].getAttribute('for'));
      if(r&&r.checked)return ls[i];
    }
    return null;
  }
  function queueAnim(el){
    if(!animQ){el.classList.add('tg-anim');return}
    animQ.add(el);
    if(animRaf)return;
    animRaf=requestAnimationFrame(function(){
      animRaf=requestAnimationFrame(function(){
        animRaf=0;
        var arr=[];animQ.forEach(function(x){arr.push(x)});animQ.clear();
        for(var i=0;i<arr.length;i++){
          if(arr[i].isConnected&&arr[i].classList.contains('tg-rdy'))arr[i].classList.add('tg-anim');
        }
      });
    });
  }
  function sync(root){
    var nodes=(root&&root.querySelectorAll)?root.querySelectorAll(SEL):document.querySelectorAll(SEL);
    if(!nodes.length)return;
    var i,el,act,er,ar,z,x,y,w,h,R=[],H=[];
    for(i=0;i<nodes.length;i++){
      el=nodes[i];
      if(el.closest('.tsub'))continue;
      if(!el.offsetWidth||!el.offsetHeight){
        if(el.classList.contains('tg-anim'))H.push(el);
        continue;
      }
      act=activeOf(el);
      if(!act)continue;
      er=el.getBoundingClientRect();ar=act.getBoundingClientRect();
      if(!ar.width||!ar.height){if(el.classList.contains('tg-anim'))H.push(el);continue}
      z=el.currentCSSZoom||1;
      x=(ar.left-er.left)/z-el.clientLeft;
      y=(ar.top-er.top)/z-el.clientTop;
      w=ar.width/z;h=ar.height/z;
      R.push([el,x,y,w,h,el.classList.contains('tg-rdy')]);
    }
    for(i=0;i<H.length;i++)H[i].classList.remove('tg-anim');
    for(i=0;i<R.length;i++){
      var q=R[i];el=q[0];
      el.style.setProperty('--tg-x',q[1].toFixed(2)+'px');
      el.style.setProperty('--tg-y',q[2].toFixed(2)+'px');
      el.style.setProperty('--tg-w',q[3].toFixed(2)+'px');
      el.style.setProperty('--tg-h',q[4].toFixed(2)+'px');
      if(!q[5]){el.classList.add('tg-rdy');queueAnim(el);}
      else if(!el.classList.contains('tg-anim'))queueAnim(el);
    }
  }
  function sched(){if(raf)return;raf=requestAnimationFrame(function(){raf=0;sync()})}
  function onEvt(){sync();sched()}
  window.__tgSync=sync;
  document.addEventListener('change',onEvt);
  document.addEventListener('click',function(e){
    var t=e.target;
    if(t&&t.closest&&t.closest('.tg,[data-ps],label[for],nav.tabs'))sched();
  },true);
  addEventListener('resize',sched);
  document.addEventListener('panebuilt',onEvt);
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){onEvt();setTimeout(sync,300)});
  setTimeout(sync,1200);
  if(window.MutationObserver){
    var mo=new MutationObserver(function(ms){
      var hit=false;
      for(var i=0;i<ms.length;i++){
        var m=ms[i];
        if(m.type==='attributes'){
          var el=m.target;
          if(el.matches&&(el.matches('.tg button')||el.matches('.pts,.pts .psc'))){hit=true;break}
        }else if(m.addedNodes&&m.addedNodes.length){
          for(var j=0;j<m.addedNodes.length;j++){
            var n=m.addedNodes[j];
            if(n.nodeType===1&&(n.matches&&n.matches(SEL)||n.querySelector&&n.querySelector(SEL))){hit=true;break}
          }
          if(hit)break;
        }
      }
      if(hit){sync();sched();}
    });
    var tg=document.querySelector('.tg');
    if(tg)mo.observe(tg,{subtree:true,attributes:true,attributeFilter:['aria-pressed']});
    var pts=document.querySelector('.pts');
    if(pts)mo.observe(pts,{subtree:true,attributes:true,attributeFilter:['hidden','class']});
    if(document.body)mo.observe(document.body,{childList:true,subtree:true});
  }
  sync();
})();
</script>
