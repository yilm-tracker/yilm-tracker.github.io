// In-page live scores for the Matchups tab (live site only; the download file has no script).
// While the current week has games on, the page asks Sleeper directly (it allows any origin) and patches the
// lineup rows in place: player points, final / live tile (pre-game projection small under the points), game status, stat line, each team's points total, its live
// projection (the small figure under it) and the "Needs over proj" line, slate by slate (2026-11-13).
// Polling: every 60 s while a game is in progress and the page is visible; every 10 min otherwise.
// The site rebuild still recomputes everything else (slate status, slate and running totals, optimal lineups, odds).
// On-demand tabs (2026-11-04): the current week's lineups are on the page only while Matchups is open on that week
// (lazy.js builds it from its chunk and drops it after leaving). Polling runs while they are on the page; each time the
// week is built again the last scores are put back at once, and a fresh poll follows if they are over 55 s old.
(function(){
  if(!window.fetch)return;
  var box,cells,W=0,L='1335450123487961088',Y='2026',A='https://api.sleeper.app/v1',S='https://api.sleeper.com';
  var last=0,lastStats=0,stats={},timer=null,on=false,data=null,shown=null;
  function setup(){box=document.getElementById('mlive');if(!box){rel();return false}W=+box.dataset.w;cells=document.querySelectorAll('.cv[data-p]');if(!cells.length){rel();return false}return true}
  // drop the references after each use: a Matchups week left on the page by nothing but these variables stayed in memory after
  // the tab was dropped (2026-11-05 heap snapshot); setup() finds them again on the next poll
  function rel(){box=null;cells=null}
  function get(u){return fetch(u,{cache:'no-store'}).then(function(r){if(!r.ok)throw r.status;return r.json()})}
  function f2(x){return r2(x).toFixed(2)}
  function grp(lab,nums){return '<span class="sit"><u>'+lab+'</u> '+nums.map(function(n){return typeof n==='number'&&n<0?'(−'+(-n)+')':String(n)}).join('-')+'</span>'}
  function statline(pos,s){  // same compact format as the build (statline.py)
    if(!s)return '';var g=function(k){return Math.round(s[k]||0)},o=[],td=function(c,y,t){return t?[c,y,t]:[c,y]};
    if(pos==='QB'){var pa=[g('pass_yd')];if(g('pass_int'))pa.push(g('pass_td'),g('pass_int'));else if(g('pass_td'))pa.push(g('pass_td'));o.push(grp('PA',pa));if(g('rush_att'))o.push(grp('RU',td(g('rush_att'),g('rush_yd'),g('rush_td'))))}
    else if(pos==='RB'){if(g('rush_att'))o.push(grp('RU',td(g('rush_att'),g('rush_yd'),g('rush_td'))));if(g('rec'))o.push(grp('REC',td(g('rec'),g('rec_yd'),g('rec_td'))));if(!o.length)o.push(grp('RU',[0,0]))}
    else if(pos==='WR'||pos==='TE'){if(g('rec')||g('rec_tgt'))o.push(grp('REC',td(g('rec'),g('rec_yd'),g('rec_td'))));if(g('rush_att'))o.push(grp('RU',td(g('rush_att'),g('rush_yd'),g('rush_td'))));if(!o.length)o.push(grp('REC',[0,0]))}
    else if(pos==='K'){o.push(grp('FG',[g('fgm')+'/'+g('fga')]),grp('XP',[g('xpm')+'/'+g('xpa')]))}
    else if(pos==='DEF'){o.push(grp('SK',[g('sack')]),grp('TO',[g('int')+g('fum_rec')]));if(g('def_td'))o.push(grp('TD',[g('def_td')]));o.push(grp('PA',[g('pts_allow')]))}
    return o.join('<i class="sdt">•</i>');
  }
  // 2026-11-13: each lineup's live projection (the Points band's small figure .llv) and "Needs over proj" (slate by slate,
  // as mu_build sview: finished = frozen gap, current = gap between the two .llv, later = empty), by the build's formula (mu_build _lx):
  // finished = points, in progress = points + projection x share of the game left (game clock, as sleeper.mjs pullLive),
  // not started = projection; no game, or a team the feed does not list = the build's own value (data-x)
  function lx(el,st,pp,lf){
    var x=+el.dataset.x||0,pid=el.dataset.p,cn=el.previousElementSibling;
    while(cn&&!cn.classList.contains('cn'))cn=cn.previousElementSibling;
    var g=pid&&cn&&cn.querySelector('.gp[data-t]'),t=g?g.dataset.t:null,s=t&&st[t],j=+el.dataset.j;
    if(!pid)return [x,false,false];                              // no game this week: never finished, nothing left to play
    if(s==='post')return [pp[pid]||0,true,false];
    if(s==='in')return [(pp[pid]||0)+j*(lf[t]!==undefined?lf[t]:0.5),false,true];
    if(s==='pre')return [j,false,true];
    var fs=el.querySelector('.fs'),f=!!fs&&(fs.classList.contains('up')||fs.classList.contains('dn'));return [x,f,!f];   // finished = the cell's class (LV-1: the word FINAL is gone)
  }
  function r2(x){var v=Math.round(Math.abs(x)*1e5),q=Math.floor(v/1000),r=v-q*1000;if(r>500||(r===500&&q%2))q++;return (x<0?-q:q)/100}   // two decimals: noise removed, nearest, exact ties to even (mu_build _r2)
  function proj(st,pp,lf){
    document.querySelectorAll('.lus').forEach(function(lu){
      var band=lu.querySelector('.ltot.lsb');if(!band||band.querySelectorAll('[data-r]').length!==2)return;  // current week only
      ['.lus-a','.lus-o'].forEach(function(sel){
        var bk=lu.querySelector(sel),lp=bk&&bk.querySelector(':scope>.lpv');if(!lp)return;
        var S={a:[0,true,false],b:[0,true,false]},n=0;
        lp.querySelectorAll('.cv').forEach(function(el){if(el.dataset.x===undefined)return;n++;
          var sd=el.classList.contains('a')?'a':'b',r=lx(el,st,pp,lf);S[sd][0]+=r[0];S[sd][1]=S[sd][1]&&r[1];S[sd][2]=S[sd][2]||r[2]});
        if(!n)return;
        if(sel==='.lus-a')band.querySelectorAll('[data-r]').forEach(function(sp,i){var v=sp.querySelector('.llv'),q=S[i?'b':'a'];if(!v)return;
          if(q[1]){v.className='llv fz';v.removeAttribute('title');v.textContent='Final'}else{v.className='llv';v.title='Live projection';v.textContent=f2(q[0])}});
        // slate by slate (SO-2): entering-slate gap |G_A - G_B| (actuals in slates < k + pre-game projection data-j from k
        // onward) for k <= cur (or all non-Bye slates if cur === -1), plus net-over-projection pill for finished players in k
        // ('Proj need · net', or 'Net vs proj' alone when tied entering or trailing has no starters left); later & Bye hidden
        var X=[];
        bk.querySelectorAll(':scope>.lsv>.slx').forEach(function(sx){
          var q={el:sx,bye:sx.classList.contains('sx-bye'),fin:true,n:0,act:[0,0],pj:[0,0],gm:[false,false],finAct:[0,0],finPj:[0,0],finAny:[false,false]};   // gm: a starter with a game in this slate
          sx.querySelectorAll('.cv').forEach(function(el){if(el.dataset.x===undefined)return;q.n++;
            var i=el.classList.contains('a')?0:1,r=lx(el,st,pp,lf);if(el.dataset.p)q.fin=q.fin&&r[1];if(r[1]||!el.dataset.p)q.act[i]+=r[0];   // a starter without a game line (no data-p) never holds a slate open
            var pj=el.dataset.j!==undefined?+el.dataset.j:+el.dataset.x;q.pj[i]+=pj;if(el.dataset.p)q.gm[i]=true;
            if(r[1]&&el.dataset.p){q.finAct[i]+=r[0];q.finPj[i]+=pj;q.finAny[i]=true}});
          X.push(q)});
        var cur=-1;for(var k=0;k<X.length;k++)if(!X[k].bye&&!(X[k].n&&X[k].fin)){cur=k;break}
        X.forEach(function(q,k){
          var c=q.el.querySelector('.sltw');
          if(c){var sp=c.querySelectorAll(':scope>span');if(sp.length===2){
            var d=null,lt=[false,false],hid=q.bye||(cur>=0&&k>cur),hf=q.finAny[0]||q.finAny[1];
            c.hidden=hid;
            if(!hid){
              var g=[0,0];X.forEach(function(p,m){for(var i=0;i<2;i++){g[i]+=(!p.bye&&m<k)?p.act[i]:p.pj[i];
                    if(!p.bye&&m>=k&&p.gm[i])lt[i]=true}});
              d=r2(r2(g[0])-r2(g[1]))}                                              // entering-slate gap for k<=cur (or all if cur===-1)
            var tr=d===null?-1:d<=-0.005?0:d>=0.005?1:-1,noNeed=(tr===-1||!lt[tr]);
            if(!hid){var em=c.querySelector('em');if(em)em.textContent=hf?(noNeed?'Net vs proj':'Proj need \u00b7 net'):'Needs over proj'}
            var na=r2((q.finAny[0]?q.finAct[0]-q.finPj[0]:0)-(q.finAny[1]?q.finAct[1]-q.finPj[1]:0)),nb=r2(-na);
            function pill(pv){var ac=pv>=0.005?'up':pv<=-0.005?'dn':'ev',ps=(pv>=0.005?'+':pv<=-0.005?'\u2212':'\u00b1')+Math.abs(pv).toFixed(2);return '<i class="slp '+ac+'">'+ps+'</i>'}
            for(var i=0;i<2;i++){var h='';
              if(!hid){
                if(i===tr){var v=Math.abs(d).toFixed(2),tg=lt[i]?'<i class="dlt dn" data-l="'+v[0]+'" data-r="'+v.slice(-1)+'">'+v+'</i>':'\u2013';h=hf?(lt[i]?tg+pill(i===0?na:nb):pill(i===0?na:nb)):tg}
                else if(tr===-1&&hf){if(i===0&&na>=0.005)h=pill(na);else if(i===1&&nb>=0.005)h=pill(nb);else if(i===0&&Math.abs(na)<0.005)h=pill(0)}
              }
              if(sp[i].innerHTML!==h)sp[i].innerHTML=h}
          }}
        });
      });
    });
  }
  // WP-3 (2026-12-11): once any starter of either team is in progress or finished, that game's pre-game sim figures (the card's
  // Sim pts / Sim win or, in a playoff week, Best lineup / Win chance: every .msim) leave for the rest of the page load: class mstd
  // on the game's card and picker label (the build sets the same class when it already knows, mu_build _gst). SM-1: the picker tile
  // has no Sim chip; its bracket figure (.g4o) shows once the label has mstd.
  // Keys only ("week:game"), never element references; never throws
  var SD={};
  function tm(el){var cn=el.previousElementSibling;while(cn&&!cn.classList.contains('cn'))cn=cn.previousElementSibling;var g=cn&&cn.querySelector('.gp[data-t]');return g?g.dataset.t:null}
  function sim(st){try{
    var wx=document.querySelector('.mwx-'+W);if(!wx)return;
    wx.querySelectorAll(':scope>.mup').forEach(function(mp){
      var m=/(?:^|\s)mup-(\d+)(?:\s|$)/.exec(mp.className);if(!m)return;var k=W+':'+m[1];
      if(!SD[k]){var on=false;mp.querySelectorAll('.lus-a>.lpv .cv[data-x]').forEach(function(el){if(on)return;var t=tm(el),s=t&&st[t];
        if(s==='in'||s==='post'||el.querySelector('.fs.up,.fs.dn,.fs.lv'))on=true});if(on)SD[k]=1}
      if(SD[k]){var c=mp.querySelector(':scope>.mcard'),l=wx.querySelector('label[for="mu-'+m[1]+'"]');if(c)c.classList.add('mstd');if(l)l.classList.add('mstd');
        // WP-3c: the card carries data-lv = its header: "· Live" while started and not final (Nicklaus 2026-12-11)
        if(c&&c.dataset.lv!==undefined){var fin=true,any=false;mp.querySelectorAll('.lus-a>.lpv .cv[data-p]').forEach(function(el){any=true;var t=tm(el),s=t&&st[t];
          if(!(s==='post'||el.querySelector('.fs.up,.fs.dn')))fin=false});var h=c.querySelector('.mch>span'),v=c.dataset.lv+(fin&&any?'':' \u00b7 Live');if(h&&h.textContent!==v)h.textContent=v}}
    })}catch(e){}}
  function apply(st,mt,lf){
    var pp={},tot={},live=0,done=0;
    mt.forEach(function(m){tot[m.roster_id]=m.points;for(var k in (m.players_points||{}))pp[k]=m.players_points[k]});
    cells.forEach(function(el){
      var pid=el.dataset.p,row=el.closest('.cr'),gp=row&&row.querySelector('.gp[data-t]');
      var cn=el.previousElementSibling; while(cn&&!cn.classList.contains('cn'))cn=cn.previousElementSibling;
      var t=cn&&cn.querySelector('.gp[data-t]');t=t?t.dataset.t:null;var s=t&&st[t];if(!s||s==='pre')return;
      var v=pp[pid]||0,j=+el.dataset.j,fin=s==='post';
      if(fin&&!v&&!j&&row&&row.hasAttribute('data-xb')){el.classList.remove('act');el.classList.add('pjc');var nb='<span class="fs pj"><em class="fdf"></em><b class="fsv">\u00a0</b><small><b class="fpj">\u2013</b></small></span>';if(el.innerHTML!==nb)el.innerHTML=nb}   // FL-1: band row, no projection, 0 points, game over: the not-started cell (mu_build _nbx), no "+0.0" box
      else{el.classList.remove('pjc');el.classList.add('act');
      var df=r2(v-j);el.innerHTML='<span class="fs '+(fin?(v>=j?'up':'dn'):'lv')+'" title="Projected '+f2(j)+'">'+'<em class="fdf">'+(fin?(df>=0?'+':'\u2212')+Math.abs(df).toFixed(2):'')+'</em><b class="fsv">'+f2(v)+'</b><small><b class="fpj">'+(row&&row.hasAttribute('data-xb')&&!j?'\u2013':f2(j))+'</b></small></span>';   // LV-1: bottom line = pre-game projection (data-j), no LIVE / FINAL word; band row without one: '–'
      }
      var gl=cn.querySelector('.gp[data-t]');
      if(gl){var w=gl.querySelector('.gwhen'),sp=gl.querySelector('.gsep');
        if(fin){if(w)w.remove();if(sp)sp.remove();gl.classList.add('fin')}else if(w)w.textContent='Live'}
      var z=row.querySelector('[data-sp="'+pid+'"]');
      if(z&&stats[pid]!==undefined){var h=statline(z.dataset.pos,stats[pid]);if(h){z.innerHTML=h;z.className='sln '+(z.className.indexOf('sla')>=0?'sla':'slb')}}
    });
    var L=[];cells.forEach(function(el){var p=el.closest('.lus');if(p&&L.indexOf(p)<0)L.push(p)});
    L.forEach(function(p){var c=p.querySelectorAll('.cr.lu .cv .fs .fsv'),six=false;for(var i=0;i<c.length&&!six;i++)six=c[i].textContent.trim().length>5;p.classList.toggle('fs6',six)});
    proj(st,pp,lf||{});
    sim(st);
    document.querySelectorAll('.muc2 .sc[data-r]').forEach(function(sp){var r=+sp.dataset.r;if(tot[r]!==undefined&&tot[r]>0)sp.textContent=f2(tot[r])});  // game picker
    if(window.luFit)requestAnimationFrame(window.luFit);  // 2026-11-06: game lines changed (Live / Final): refit the lineup sizes
    document.querySelectorAll('.ltot [data-r]').forEach(function(sp){var r=+sp.dataset.r,b=sp.querySelector('.lt-v');if(b&&tot[r]!==undefined&&tot[r]>0)b.textContent=f2(tot[r])});
    // SG-1 (2026-12-15): a side game (lineups blended from several rosters, not a Sleeper roster): each total (band .lt-v, picker .sc) =
    // the points of its starters (data-xg = their ids) from players_points; written only once one of them has points, as the rosters' totals
    document.querySelectorAll('[data-xg]').forEach(function(sp){var s=0,n=0;sp.dataset.xg.split(',').forEach(function(k){if(pp[k]!==undefined){s+=pp[k];n++}});
      var b=sp.querySelector('.lt-v')||sp;if(n&&s>0)b.textContent=f2(s)});
    document.querySelectorAll('.ltot').forEach(function(row){var s=row.querySelectorAll('[data-r]');if(s.length!==2)return;
      var a=+s[0].querySelector('.lt-v').textContent||0,b=+s[1].querySelector('.lt-v').textContent||0;s[0].classList.toggle('up',a>b);s[1].classList.toggle('up',b>a)});
    for(var k in st){if(st[k]==='in')live++;if(st[k]==='post')done++}
    return live;
  }
  function show(n,d){box.hidden=false;box.classList.toggle('on',n>0);
    box.textContent=(n>0?'Live · ':'Updated ')+d.toLocaleTimeString([],{hour:'numeric',minute:'2-digit'})}
  function tick(){
    if(!setup()){on=false;clearTimeout(timer);return}  // this week's lineups are not on the page: wait for 'panebuilt'
    if(document.visibilityState!=='visible'){rel();schedule(60000);return}
    get(S+'/scores/nfl/regular/'+Y+'/'+W).then(function(sc){
      var st={},lf={},soon=false,now=Date.now();
      sc.forEach(function(x){var m=x.metadata||{},k=x.status==='in_game'?'in':x.status==='complete'?'post':'pre';
        if(m.home_team)st[m.home_team]=k;if(m.away_team)st[m.away_team]=k;
        if(k==='in'){var q=+m.quarter_num||1,tr=String(m.time_remaining||'15:00').split(':').map(Number),  // share of the game left (sleeper.mjs pullLive)
          lr=q>4?0.02:Math.max(0,Math.min(1,((4-q)*900+(tr[0]||0)*60+(tr[1]||0))/3600));lr=Math.round(lr*1000)/1000;
          if(m.home_team)lf[m.home_team]=lr;if(m.away_team)lf[m.away_team]=lr}
        var d=Date.parse(m.date_time||'');if(k==='pre'&&d&&d-now<15*60000&&d-now>-6*3600000)soon=true});
      var anyIn=Object.keys(st).some(function(k){return st[k]==='in'});
      var chg=!data||JSON.stringify(st)!==JSON.stringify(data[0]);   // a game changed state (e.g. a slate just finished): apply once more
      if(!anyIn&&!soon&&last&&!chg){rel();schedule(600000);return}
      var needStats=anyIn&&now-lastStats>110000||!lastStats;
      return Promise.all([get(A+'/league/'+L+'/matchups/'+W),needStats?get(S+'/stats/nfl/'+Y+'/'+W+'?season_type=regular'):null]).then(function(r){
        if(r[1]){stats={};r[1].forEach(function(x){if(x.stats&&(x.stats.gp||x.stats.gms_active||x.player&&x.player.position==='DEF'))stats[x.player_id]=x.stats});lastStats=now}
        if(!setup()){on=false;return}
        var n=apply(st,r[0],lf);last=now;data=[st,r[0],soon,lf];
        var d=new Date();shown=d;show(n,d);rel();
        schedule(n>0||soon?60000:600000);
      });
    }).catch(function(){rel();schedule(120000)});
  }
  function schedule(ms){clearTimeout(timer);timer=setTimeout(tick,ms)}
  function start(){if(!setup())return;
    if(data){show(apply(data[0],data[1],data[3]),shown)}rel();  // the week was built again: last scores back at once
    if(!on){on=true;var age=Date.now()-last;schedule(!data||age>55000?0:Math.max(500,60000-age))}}
  document.addEventListener('visibilitychange',function(){if(on&&document.visibilityState==='visible'&&Date.now()-last>55000)schedule(500)});
  document.addEventListener('panebuilt',start);
  start();
})();
