# Playoff bracket in columns, left to right: Wild Card (Week 15) with the two bye teams, Semi Finals (Week 16), Final
# (Week 17), all three on one screen. Each team row: logo with the seed on it and the points scored; win chance and the
# projection (live once the week starts); the (short) team name. Elbow lines join each game to the next round; the winners' path is lit.
# Same call as po_radial.build, plus av (team -> logo class or '') and live (team, week) -> (points, projection, started).
def _r2(x):   # SC-1: the live projection to two decimals as the opened panel's band prints it (mu_build._r2, one rule)
    import mu_build;return mu_build._r2(x)
def build(S,GAMES,win,winp,PT,SHORT,seed,e,tone,final=None,av=lambda t:'',live=None,done=lambda a,b,w:False,AB=None,line=None,known=None,chipfit=False,nowp=None):
    # PD-2: known(k, t) = False while team t's place in game k still depends on an unplayed game (drawn as a non-winner row: name
    # in the row's normal ink, not the winner's); chipfit = the bracket is in progress (a result exists, the Final unplayed): see the fitter
    known=known or (lambda k,t:True)
    nowp=nowp or (lambda k:False)        # OC-1: nowp(k) = game k is live (either team started, its panel the live lineups): no win % chips
    AB=AB or {}                          # team -> approved short form (data-ab), taken only when the full name does not fit
    # line = the site's --bk-line value (BK-1, 2026-12-03): an unlit connector's colour, the site's --line-strong lightened in HSL
    # to the first value at or above 3.2:1 on the bracket's ground --pg (the --swap-fill method, DESIGN.md §4); po_build.py passes it
    G={k:(w,pair) for k,w,pair,_ in GAMES}
    CG=10                                # gap between columns (px); column width --cw = a third of the width less the gaps
    LW=2                                 # connector line width (BK-1b: was 2.5; Chromium paints a 2.5px border as 2px, WebKit as 7 device px
                                         # at 3x: 2px is the value every engine paints; the key's swatch is the same 2px)
    HD,TB,GAP,HALF=62,70,24,30           # header height, team row height, gap inside a half, gap between the halves
    MH=2*TB+1
    y=[HD,HD+MH+GAP,HD+2*MH+GAP+HALF,HD+3*MH+2*GAP+HALF]
    c=[v+MH/2 for v in y]
    sfc=[(c[0]+c[1])/2,(c[2]+c[3])/2];fc=(sfc[0]+sfc[1])/2
    H=round(y[3]+MH)
    X=['0px',f'calc(var(--cw) + {CG}px)',f'calc(2*var(--cw) + {2*CG}px)'];CW='var(--cw)'
    box=[];ln=[]
    def team(t,w,won,pct=None,bye=False,played=True,fin=None):
        fin=final if fin is None else fin   # PD-2: a played game is drawn as in the final state (no projection, no %)
        a=av(t);lg=f'<i class="av pba {a}" aria-hidden="true"></i>' if a else ''
        pts,prj,started=live(t,w) if live else (PT[(t,w)],None,True)
        if bye and fin and not started:sc,pj='',''
        else:
            sc=f'<b class="pbs{"" if (started or fin) else " pbz"}">{pts:.2f}</b>'
            pj=('' if fin else f'<span class="pbp" title="{"Live projection" if started else "Projected"}">{_r2(prj):.2f}</span>') if prj is not None else ''
        wp=f'<span class="pbwp {"w" if pct>50 else "l" if pct<50 else ""}">{pct}%</span>' if pct is not None else ''
        sd=f'<i class="ch pbsd {tone(seed(t))}"><span class="ct">{seed(t)}</span></i>'
        return (f'<span class="pbt{" pbw" if won else ""}{" pbl" if (played and not won and not bye) else ""}">'
                f'<span class="pbr pbr1"><span class="pbav{" nl" if not lg else ""}">{lg}{sd}</span><span class="pbsp"></span>'
                f'<span class="pbsc">{sc}{pj}</span></span>'
                f'<span class="pbr pbnr"><span class="bn"{f' data-f="{e(SHORT[t])}" data-ab="{e(AB[t])}"' if AB.get(t) else ""}>{e(SHORT[t])}</span>{wp}</span></span>')
    def match(k,col,top):
        w,(a,b)=G[k];wn=win(a,b,w)
        dec=bool(final) or done(a,b,w)   # only a finished game marks a loser; until then both teams stay full strength
        pa=None if dec or nowp(k) else winp(a,b,w)  # PD-2: a played game shows no win % (was: only once the whole bracket was final); OC-1: nor a live one
        box.append(f'<label for="bk-{k}" class="pbm" style="left:{X[col]};top:{top:.1f}px;width:{CW};height:{MH}px">'
                   f'{team(a,w,(a==wn or not dec) and known(k,a),pa,played=dec,fin=dec)}<i class="pbd"></i>{team(b,w,(b==wn or not dec) and known(k,b),None if pa is None else 100-pa,played=dec,fin=dec)}</label>')
        return wn
    def bye(t,top):
        bfin=bool(final) or done(t,t,15)
        box.append(f'<div class="pby" style="left:{X[0]};top:{top:.1f}px;width:{CW};height:{MH}px">'
                   f'<div class="pbyt">{team(t,15,True,bye=True,fin=bfin)}</div><span class="pbt pbe">Bye</span></div>')
    def elbow(col,ya,yb,on_a,on_b,yn):
        """Sleeper-style: from the right edge of each feeder game across to the middle of the next column, then
        down (or up) into the top (or bottom) of the next game; the winner's line is lit"""
        x0=f'calc({X[col]} + var(--cw))';xc=f'calc({X[col+1][5:-1] if X[col+1].startswith("calc(") else X[col+1]} + var(--cw)/2)'
        ntop,nbot=yn-MH/2,yn+MH/2
        for yy,on,up in ((ya,on_a,True),(yb,on_b,False)):
            t,h=(yy-LW/2,ntop-yy+LW/2) if up else (nbot,yy-nbot+LW/2)
            if ntop-LW/2<yy<nbot+LW/2:   # exit row level with the next card (a wild card's top row vs its semi final): an elbow would
                # run through that card, so the line goes straight across the column gap into the card's side, at the exit row's height
                ln.append(f'<i class="pbc{" on" if on else ""} hz" style="left:{x0};width:calc({X[col+1][5:-1] if X[col+1].startswith("calc(") else X[col+1]} - ({x0[5:-1]}));top:{yy-LW/2:.1f}px;height:{LW}px"></i>');continue
            ln.append(f'<i class="pbc{" on" if on else ""} {"up" if up else "dn"}" style="left:{x0};width:calc(({xc[5:-1]}) - ({x0[5:-1]}) + {LW/2}px);top:{t:.1f}px;height:{h:.1f}px"></i>')
    bye(S[0],y[0]);q2=match('qf2',0,y[1]);bye(S[1],y[2]);q1=match('qf1',0,y[3])
    s1=match('sf1',1,sfc[0]-MH/2);s2=match('sf2',1,sfc[1]-MH/2)
    fw=match('fin',2,fc-MH/2)
    # every line leaves from a team row's centre (FR-3ac, Nicklaus 2026-12-02): a bye box from its team row, a two-team card from
    # the centre of its BOTTOM team row, no longer from the divider between the two teams. The card is border-box with a BW frame
    # (.pbm border below), so each row is (MH - 2*BW - 1)/2 = 69px, not TB: bottom row centre = card bottom - BW - row/2 (top + 105.5)
    BW=1;RW=(MH-2*BW-1)/2
    bot=lambda mid:mid+MH/2-BW-RW/2
    # BK-1b (2026-12-03): a game card's line leaves from the row of the team that ADVANCES (decided: the winner; undecided: the projected
    # winner, win(), the call that lights the path): top row centre = card top + BW + RW/2, bottom row = bot(). Replaces FR-3ac's "always
    # the bottom row". Lit = the champion's (projected champion's) path only: a line is lit when the team it carries is fw.
    top=lambda mid:mid-MH/2+BW+RW/2
    ex=lambda k,mid:top(mid) if win(G[k][1][0],G[k][1][1],G[k][0])==G[k][1][0] else bot(mid)
    elbow(0,y[0]+(TB+2)/2,ex('qf2',c[1]),S[0]==fw,q2==fw,sfc[0]);elbow(0,y[2]+(TB+2)/2,ex('qf1',c[3]),S[1]==fw,q1==fw,sfc[1]);elbow(1,ex('sf1',sfc[0]),ex('sf2',sfc[1]),fw==s1,fw==s2,fc)
    hd=''.join(f'<span class="pbh" style="left:{X[i]};width:{CW}"><b>{r}</b>Week {wk}</span>' for i,(r,wk) in enumerate((('Wild Card',15),('Semi Finals',16),('Final',17))))
    html=(f'<div class="prd pbx"><div class="pbk" style="height:{H}px">{hd}{"".join(ln)}{"".join(box)}</div></div>'
          # name fit (BK-1): one form and one size per TEAM across the bracket. Read all, then write: every visible name back to its
          # full form; if ANY card's instance of a team does not fit, every instance takes the team's data-ab; then each name steps down
          # 0.5px to 11px (line box held at the 14.5px line), and every instance of a team takes the group's smallest size. Re-runs only
          # when a visible name's width changed (dataset.fw); fonts ready clears the cache. Never a cut word; the CSS ellipsis is the last resort.
          '<script>(function(){function fit(){var L=[].filter.call(document.querySelectorAll(".pbt .bn"),function(el){return el.clientWidth>0});'
          'if(!L.length||L.every(function(el){return el.dataset.fw==el.clientWidth}))return;'
          'L.forEach(function(el){el.style.fontSize="";el.style.lineHeight="";if(el.dataset.f)el.textContent=el.dataset.f});'
          # PD-2 (chipfit: a bracket in progress): an unplayed card where a team's name cannot be drawn at 11px in its approved form (full,
          # else data-ab) beside the win % chip shows no win % chips (.pbnc, both rows); then the per-team fit below runs as before.
          # Read all, then write: every name at 11px (full form), read; those over try data-ab, read; mark the cards; reset.
          +('[].forEach.call(document.querySelectorAll(".pbm.pbnc"),function(c){c.classList.remove("pbnc")});'
            'var r0=document.createRange(),o0=function(el){r0.selectNodeContents(el);return r0.getBoundingClientRect().width>el.clientWidth-0.5};'
            'L.forEach(function(el){el.style.fontSize="11px"});var X=L.filter(o0);X.forEach(function(el){if(el.dataset.ab)el.textContent=el.dataset.ab});'
            'X=X.filter(o0);var C=[];X.forEach(function(el){var c=el.closest(".pbm");if(c&&c.querySelector(".pbwp")&&C.indexOf(c)<0)C.push(c)});'
            'L.forEach(function(el){el.style.fontSize="";if(el.dataset.f)el.textContent=el.dataset.f});C.forEach(function(c){c.classList.add("pbnc")});'
            'window.__pbnc=C.map(function(c){return c.getAttribute("for")});' if chipfit else '')+
          'var r=document.createRange(),k=function(el){return el.dataset.f||el.textContent},ov=function(el){r.selectNodeContents(el);return r.getBoundingClientRect().width>el.clientWidth-0.5},'
          'S=L.map(function(el){var cs=getComputedStyle(el);return {el:el,t:k(el),f:parseFloat(cs.fontSize),lh:cs.lineHeight,o:ov(el)}}),AB={},F={};'
          'S.forEach(function(s){if(s.o&&s.el.dataset.ab)AB[s.t]=1});'
          'S.forEach(function(s){s.el.dataset.fw=s.el.clientWidth;s.el.style.lineHeight=s.lh;if(AB[s.t])s.el.textContent=s.el.dataset.ab});'
          'for(var go=1;go;){go=0;var D=S.filter(function(s){return s.f>11&&ov(s.el)});D.forEach(function(s){s.f-=0.5;s.el.style.fontSize=s.f+"px";go=1})}'
          'S.forEach(function(s){F[s.t]=Math.min(F[s.t]||99,s.f)});'
          'S.forEach(function(s){if(F[s.t]<s.f)s.el.style.fontSize=F[s.t]+"px"})}'
          'fit();document.addEventListener("change",function(){requestAnimationFrame(fit)});window.addEventListener("resize",function(){requestAnimationFrame(fit)});'
          'if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){document.querySelectorAll(".pbt .bn").forEach(function(el){el.dataset.fw=""});fit()})})()</script>'
          f'<div class="rkey"><span><i class="rk-l"></i>{"winning" if final else "projected"} path</span>'
          f'<span>tap a game for lineups</span></div>')
    css=(f'.pbx{{width:100%;margin:6px 0 0;--bk-line:{line or "var(--line-strong)"}}}'
         '.pbx::-webkit-scrollbar{display:none}'
         '.pbk{position:relative;width:100%;--cw:calc((100% - 20px)/3)}'
         '.pbh{position:absolute;top:0;display:flex;flex-direction:column;align-items:center;font-size:11.5px;color:var(--text-dim);line-height:1.2;scroll-snap-align:start}'
         '.pbh b{font-family:var(--display);font-weight:700;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--label)}'
         '.pbm{position:absolute;box-sizing:border-box;display:flex;flex-direction:column;border-radius:10px;background:var(--deck-2);'
         'border:1px solid var(--line-strong);overflow:hidden;cursor:pointer;-webkit-tap-highlight-color:transparent}'
         '.pby{position:absolute;box-sizing:border-box;display:flex;flex-direction:column;gap:4px}'
         '.pbyt{box-sizing:border-box;flex:none;border-radius:10px;background:var(--deck-2);border:1px solid var(--line-strong);overflow:hidden}'
         '.pby .pbe{flex:1;height:auto;background:none}'
         '.pbd{display:block;height:1px;background:var(--line);flex:none}'
         '.pbt{display:flex;flex-direction:column;justify-content:center;gap:7px;height:70px;padding:0 7px;box-sizing:border-box;min-width:0}'
         '.pbr,.pbr2{display:flex;align-items:center;gap:6px;line-height:1;min-width:0}.pbsp{flex:1}'
         '.pbav{display:inline-flex;align-items:flex-end;gap:5px;flex:none;height:28px}.pbav .pbsd{position:static;margin:0;transform:none;height:18px;min-width:20px;padding:0 5px;font-size:12px;font-weight:600;line-height:18px;text-align:center;font-style:normal}'
         '.pbx .ch.gold{background:rgba(244,196,81,.12)!important;color:#f4c451;box-shadow:inset 0 0 0 1px rgba(244,196,81,.45)}'
         '.pbx .ch.pbsd:not(.g):not(.gold):not(.b){color:var(--label)}.pbx .ch.pbsd.g{background:color-mix(in srgb,var(--win) 6%,transparent)}.pbx .ch.pbsd.b{background:color-mix(in srgb,var(--loss) 6%,transparent);color:var(--loss-txt,var(--loss))}'
         '.pbav .pba{display:inline-block;width:28px;height:28px;flex:none;border-radius:50%;background-color:var(--deck-2);background-position:center;background-size:cover;background-repeat:no-repeat;box-shadow:0 0 0 1px var(--line)}'
         '.pbs{font-family:var(--display);font-weight:700;font-size:16px;font-variant-numeric:tabular-nums;color:var(--steel)}'
         '.pbwp{font-family:var(--display);font-weight:700;font-size:11.5px;letter-spacing:.03em;color:var(--steel)}.pbwp.w{color:var(--win)}.pbwp.l{color:var(--steel)}'
         '.pbsc{display:flex;flex-direction:column;align-items:flex-end;gap:3px;flex:none;line-height:1}'
         '.pbr.pbr1{gap:0}.pbr1 .pbsp{min-width:4px}.pbnr{gap:5px}.pbnr .pbwp{flex:none;margin-left:auto;font-size:11px}'
         ''+('.pbm.pbnc .pbwp{display:none}' if chipfit else '')+'.pbt .bn{display:block;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14.5px;font-weight:500;line-height:1.15;color:var(--steel)}'
         '.pbp{flex:none;font-size:11.5px;font-weight:500;color:var(--text-dim);font-variant-numeric:tabular-nums}'
         '.pbw .bn{color:var(--chalk);font-weight:600}.pbw .pbs{color:var(--chalk)}.pbl .pbav>.pba{opacity:.62}'
         '.pbe{align-items:center;font-family:var(--display);font-weight:700;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--text-dim)}'
         '@media (max-width:374px){.pbav{height:24px;gap:4px}.pbav .pba{width:24px;height:24px}.pbt{padding:0 5px}.pbnr{gap:4px}.pbnr .pbwp{font-size:10.5px}}'
         '.pbc{position:absolute;box-sizing:border-box;border:0 solid var(--line-strong);pointer-events:none}'
         '.pbc.up{border-top-width:2px;border-right-width:2px;border-top-right-radius:10px}.pbc.hz{border-top-width:2px}'
         '.pbc.dn{border-bottom-width:2px;border-right-width:2px;border-bottom-right-radius:10px}'
         '.rkey{display:flex;justify-content:center;flex-wrap:wrap;gap:4px 14px;margin-top:10px;font-size:11.5px;color:var(--steel)}.rkey span{display:inline-flex;align-items:center;white-space:nowrap}.rk-l{display:inline-block;width:16px;height:2px;border-radius:1px;background:var(--chalk);margin-right:6px}'
         '.pbc.on{border-color:var(--chalk)}:is(.pbm,.pbyt) .pbs.pbz{color:var(--text-dim);font-weight:600}'
         # BK-1 (2026-12-03): readability.css's 2026-11-03 border cleanup (body *:not(.ch)...{border-color:var(--frame)!important},
         # specificity 0,7,1) painted every connector --frame (1.12:1 on YILM's ground) and never lit the path. The elbows are data
         # graphics drawn with borders, not borders (DESIGN.md §2.15 broken on purpose): unlit --bk-line, lit --chalk (the key's line).
         # :not(#z) = ID weight to beat the cleanup; it stays under the retro theme's html.retro .pbc:not(#_) rules (1,2,1 / 1,3,1).
         '.pbx:not(#z) .pbc{border-color:var(--bk-line)!important}.pbx:not(#z) .pbc.on{border-color:var(--chalk)!important}'
         # bye card = the game card's corner (readability.css l.990 set .pbyt to 0!important; the retro theme's 4px rule, 0,3,1, still wins)
         '.pbx .pby .pbyt{border-radius:10px!important}')
    return html,css,H
