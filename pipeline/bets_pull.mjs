// Bets tab (brief BT-1d, 2026-12-15): the players named in bets.json's player-v-player bets, after the regular season.
// pull_pts.json and nfl_wk.json.gz stop at Week 14 (the weekly pull caps D at 14), so a pvp bet over Weeks 1-17 would freeze
// there. This pull reads Sleeper's NFL stat lines of weeks 15 .. min(last complete NFL week, the latest last week of a pvp bet)
// for those players only, scores them with the league's own scoring settings through sleeper.mjs leagueScore (the scorer of
// pull_pts.json, so a week reads the same as weeks 1-14) and keeps the raw stat keys a bet's metric names (e.g. 'rec').
// Output bets_pts.json: {"done": last complete NFL week (capped at the latest last week), "w": {week: {pid: [pts, gp, {stat: v}]}}}
// (players with a stat line that week; plus "nfl" / "nfl_done" for division bets, see pullNflScores; keys sorted, no timestamp: an unchanged state writes identical bytes; temp file + rename).
// Usage: node bets_pull.mjs [D0]  (D0 = run.py's uncapped last complete week; read from Sleeper's schedule when absent).
// Never fatal: no bets.json (YILM) = nothing done, exit 0; any error = one "WARNING bets pull ..." on stderr, exit 0, the previous
// file kept. Run by run.py's weekly mode only (completed-week, daily and push runs; never live runs).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { LEAGUE, SEASON, leagueScore, lastCompleteWeek } from './sleeper.mjs';
const A = 'https://api.sleeper.app/v1', S = 'https://api.sleeper.com';
const FIRST = 15;   // weeks 1-14 come from pull_pts.json / nfl_wk.json.gz

// pure: (get, bets list, done) -> the file's object. done = last complete NFL week (uncapped).
export async function pullBets(get, bets, done) {
  const pv = (bets || []).filter(b => b && b.kind === 'pvp' && Array.isArray(b.sides));
  const ids = new Set(), keys = new Set();
  let last = 0;
  for (const b of pv) {
    const w1 = (b.weeks || [1, 17])[1] || 17;
    last = Math.max(last, w1);
    if (b.metric && b.metric !== 'pts') keys.add(b.metric);
    for (const s of b.sides) if (s && s.pick && s.pick.player != null) ids.add(String(s.pick.player));
  }
  const D = Math.min(done, last), out = { done: D, w: {} };
  if (!ids.size || D < FIRST) return out;
  const lg = await get(`${A}/league/${LEAGUE}`), ss = lg.scoring_settings || {};
  const weeks = [];
  for (let w = FIRST; w <= D; w++) weeks.push(w);
  const rows = await Promise.all(weeks.map(w => get(`${S}/stats/nfl/${SEASON}/${w}?season_type=regular`)));
  weeks.forEach((w, i) => {
    const m = {};
    for (const r of rows[i] || []) {
      const id = String(r.player_id);
      if (!ids.has(id)) continue;
      const st = r.stats || {}, gp = st.gp > 0 ? 1 : 0, x = {};
      for (const k of [...keys].sort()) if (typeof st[k] === 'number' && st[k] !== 0) x[k] = st[k];
      m[id] = [gp ? leagueScore(st, ss) : 0, gp, x];
    }
    out.w[w] = Object.fromEntries(Object.keys(m).sort().map(k => [k, m[k]]));
  });
  return out;
}

async function fetchGet(u, tries = 4) {
  for (let i = 1; ; i++) {
    try {
      const r = await fetch(u, { headers: { 'user-agent': 'dynasty-tracker (github.com/billsblockparty/dynasty-tracker)' } });
      if (!r.ok) throw new Error(`${r.status} ${u}`);
      return await r.json();
    } catch (e) { if (i >= tries) throw e; await new Promise(s => setTimeout(s, 1500 * i)); }
  }
}

// Division bets (brief BT-1f, 2026-12-15): NFL final scores from ESPN's public scoreboard (Sleeper's DEF pts_allow is not the
// final score: it leaves out points the defense was not on the field for, e.g. Week 3 WSH 33-31 SEA read as a loss).
// Weeks 1 .. min(D0, 18), only when bets.json has a 'div' bet. Per week the completed games only, [away, home, away score, home
// score] in the tracker's team codes (ESPN 'WSH' = 'WAS'; an unknown code = one WARNING, the game left out). nfl_done = the last
// week from Week 1 on whose games are all final (coverage, "Through Wk N").
const ESPN = w => `https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?seasontype=2&week=${w}&dates=${SEASON}`;
const TEAMS = new Set(['ARI', 'ATL', 'BAL', 'BUF', 'CAR', 'CHI', 'CIN', 'CLE', 'DAL', 'DEN', 'DET', 'GB', 'HOU', 'IND', 'JAX', 'KC', 'LV', 'LAC', 'LAR',
  'MIA', 'MIN', 'NE', 'NO', 'NYG', 'NYJ', 'PHI', 'PIT', 'SF', 'SEA', 'TB', 'TEN', 'WAS']);
const ESPN_CODE = { WSH: 'WAS' };   // the one ESPN abbreviation that differs from the tracker's (Sleeper's) codes
export const code = a => { const c = ESPN_CODE[a] || a; return TEAMS.has(c) ? c : null; };
export async function pullNflScores(get, done) {
  const D = Math.min(done, 18), nfl = {}, warn = [];
  let cov = 0, open = true;
  for (let w = 1; w <= D; w++) {
    const ev = ((await get(ESPN(w))) || {}).events || [];
    const g = [];
    let all = ev.length > 0;
    for (const e of ev) {
      const c = (e.competitions || [])[0] || {}, st = (c.status || {}).type || {};
      if ((e.week || {}).number != null && +e.week.number !== w) continue;
      if (!(st.completed && st.name === 'STATUS_FINAL')) { all = false; continue; }
      const h = (c.competitors || []).find(x => x.homeAway === 'home'), a = (c.competitors || []).find(x => x.homeAway === 'away');
      const ha = h && code(h.team && h.team.abbreviation), aa = a && code(a.team && a.team.abbreviation);
      if (!ha || !aa) { warn.push(`week ${w}: unknown team ${a && a.team && a.team.abbreviation} @ ${h && h.team && h.team.abbreviation}`); all = false; continue; }
      g.push([aa, ha, +a.score, +h.score]);
    }
    g.sort((x, y) => (x[0] + x[1]).localeCompare(y[0] + y[1]));
    nfl[w] = g;
    if (open && all) cov = w; else open = false;
  }
  for (const m of warn) console.error('WARNING bets pull (ESPN):', m);
  return { nfl, nfl_done: cov };
}
// W-L-T of a team over weeks 1..cov (the CI log line; bets_build.py computes the same in Python)
export function record(nfl, cov, t) {
  const r = [0, 0, 0];
  for (let w = 1; w <= cov; w++) for (const [a, h, sa, sh] of nfl[w] || []) {
    if (a !== t && h !== t) continue;
    const me = a === t ? sa : sh, them = a === t ? sh : sa;
    r[me > them ? 0 : me < them ? 1 : 2]++;
  }
  return r;
}

// CLI: writes bets_pts.json next to this file. get / dir are parameters so a test can run it on a stub. The player pull and
// the ESPN pull fail on their own: a failed part keeps its part of the previous file.
export async function main(get = fetchGet, dir = path.dirname(fileURLToPath(import.meta.url)), D0 = null) {
  const src = path.join(dir, 'bets.json'), f = path.join(dir, 'bets_pts.json');
  if (!fs.existsSync(src)) return 0;   // no bets (YILM): nothing to do
  let old = {};
  try { old = JSON.parse(fs.readFileSync(f, 'utf8')); } catch (_) { }
  try {
    const bets = JSON.parse(fs.readFileSync(src, 'utf8')).bets || [];
    const done = D0 != null && !Number.isNaN(+D0) ? +D0 : (await lastCompleteWeek(get)).done;
    let x = { done: old.done || 0, w: old.w || {} };
    try { x = await pullBets(get, bets, done); }
    catch (e) { console.error('WARNING bets pull failed (players; previous data kept):', e && e.message || e); }
    const div = bets.filter(b => b && b.kind === 'div');
    if (div.length) {
      try {
        const n = await pullNflScores(get, done);
        x.nfl = n.nfl; x.nfl_done = n.nfl_done;
        for (const b of div) for (const s of b.sides || []) {
          const t = s.pick && s.pick.nfl; if (!t) continue;
          const [W, L, T] = record(n.nfl, n.nfl_done, t);
          console.log(`bets pull: ${t} ${W}-${L}${T ? '-' + T : ''} through week ${n.nfl_done} (${b.div || ''})`);
        }
      } catch (e) {
        if (old.nfl) { x.nfl = old.nfl; x.nfl_done = old.nfl_done || 0; }
        console.error('WARNING bets pull failed (ESPN scores; previous data kept):', e && e.message || e);
      }
    }
    const s = JSON.stringify(x);
    if (fs.existsSync(f) && fs.readFileSync(f, 'utf8') === s) { console.log('bets pull ok (unchanged): through week', x.done); return 0; }
    fs.writeFileSync(f + '.tmp', s); fs.renameSync(f + '.tmp', f);
    console.log('bets pull ok: through week', x.done, Object.entries(x.w).map(([w, m]) => `wk${w} ${Object.keys(m).length}`).join(', '), x.nfl ? `; NFL scores through week ${x.nfl_done}` : '');
  } catch (e) {
    try { fs.unlinkSync(f + '.tmp'); } catch (_) { }
    console.error('WARNING bets pull failed (previous bets_pts.json kept):', e && e.message || e);
  }
  return 0;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main(fetchGet, undefined, process.argv[2] ?? null);
