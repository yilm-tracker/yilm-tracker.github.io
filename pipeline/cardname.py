"""Card team names (FR-2d, 2026-12-17: moved out of mu_build.py, unchanged, so Compare's header card reads the same forms and fitter):
mu_build, po_build (through mu_build) and cmp_build import them."""
import os as _dt_os;__DTP__=_dt_os.path.dirname(_dt_os.path.abspath(__file__)).removesuffix('/pos')+'/'
import re,html
P=__DTP__+''
e=html.escape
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
def fcfit(sel,nm,els=".mcard .mus>b"):
    """the card-name fitter for the cards under sel (po_build's FCFIT, OC-1; MU-15b / MU-15c): full name -> the approved short form
    (data-ab) -> 0.5px steps down to 11px -> the card form (data-cf) at full size -> its own 0.5px steps to 11px, each name on its own,
    until it takes one line and its ink ends inside its box (MU-15c: a one-word name such as Mandingoes / TonyNoDimes ran 13-22px past
    its 85px column at 956L on one line); reads, then writes, per step. window[nm] re-runs it (the matchup builder calls it after drawing a card);
    window[nm+"R"] = [[full, form, px, still not fitting]]. FR-2g: then one form and one size per card. els (FR-2d): the names it fits under sel (default: the cards' team names)"""
    return ('<script>(function(){var r=document.createRange();function ml(b){r.selectNodeContents(b);var t={};[].forEach.call(r.getClientRects(),function(x){t[Math.round(x.top)]=1});return Object.keys(t).length>1||r.getBoundingClientRect().right>b.getBoundingClientRect().right+.05}'
       'function sh(W){var Z=W.map(function(b){return parseFloat(getComputedStyle(b).fontSize)});'
       'while(W.length){var n=[],m=[];W.forEach(function(b,i){if(Z[i]>11){Z[i]=Math.max(11,Z[i]-.5);b.style.fontSize=Z[i]+"px";n.push(b);m.push(Z[i])}});if(!n.length)break;'
       'var k=n.map(ml);W=n.filter(function(b,i){return k[i]});Z=m.filter(function(z,i){return k[i]})}return W}'
       'function f(){var B=[].filter.call(document.querySelectorAll("'+sel+' '+els+'"),function(b){return b.offsetParent});'
       'B.forEach(function(b){if(b.dataset.f){b.textContent=b.dataset.f;b.removeAttribute("title")}b.style.fontSize=""});'
       'var W=B.filter(ml);W.forEach(function(b){if(b.dataset.ab){b.textContent=b.dataset.ab;b.title=b.dataset.f}});W=sh(W.filter(ml));'
       'W=W.filter(function(b){return b.dataset.cf});W.forEach(function(b){b.textContent=b.dataset.cf;b.title=b.dataset.f;b.style.fontSize=""});sh(W.filter(ml));'
       # FR-2g: ONE form and ONE size per card: the most shortened form any of its names needed (full < ab < cf) and the smallest size,
       # so both names (and the record / dot rows under them) sit on shared baselines; names outside a card are fitted on their own
       'var G=new Map();B.forEach(function(b){var k=b.closest(".mcard")||b;if(!G.has(k))G.set(k,[]);G.get(k).push(b)});'
       'G.forEach(function(L){if(L.length<2)return;var F=0,Z=1e9;L.forEach(function(b){var t=b.textContent,k=(!b.dataset.f||t===b.dataset.f)?0:t===b.dataset.cf?2:1;if(k>F)F=k;var z=parseFloat(getComputedStyle(b).fontSize);if(z<Z)Z=z});'
       'L.forEach(function(b){if(b.dataset.f){var t=b.dataset.f;if(F==2)t=b.dataset.cf||b.dataset.ab||t;else if(F==1)t=b.dataset.ab||t;b.textContent=t;if(t!==b.dataset.f)b.title=b.dataset.f;else b.removeAttribute("title")}'
       'if(Math.abs(parseFloat(getComputedStyle(b).fontSize)-Z)>.01)b.style.fontSize=Z+"px"})});'
       'window.'+nm+'R=B.map(function(b){return [b.dataset.f||b.textContent,!b.dataset.f||b.textContent===b.dataset.f?"full":b.textContent===b.dataset.cf?"card":"ab",b.style.fontSize||"",ml(b)]})}window.'+nm+'=f;'
       'f();["change","panebuilt"].forEach(function(n){document.addEventListener(n,function(){requestAnimationFrame(f)})});'
       'window.addEventListener("resize",function(){requestAnimationFrame(f)});if(document.fonts&&document.fonts.ready)document.fonts.ready.then(f)})()</script>')
