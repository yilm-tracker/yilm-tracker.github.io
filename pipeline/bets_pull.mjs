// Bets tab (brief BT-1d, 2026-12-15): the players named in bets.json's player-v-player bets, after the regular season.
// pull_pts.json and nfl_wk.json.gz stop at Week 14 (the weekly pull caps D at 14), so a pvp bet over Weeks 1-17 would freeze
// there. This pull reads Sleeper's NFL stat lines of weeks 15 .. min(last complete NFL week, the latest last week of a pvp bet)
// for those players only, scores them with the league's own scoring settings through sleeper.mjs leagueScore (the scorer of
// pull_pts.json, so a week reads the same as weeks 1-14) and keeps the raw stat keys a bet's metric names (e.g. 'rec').
// Output bets_pts.json: {"done": last complete NFL week (capped at the latest last week), "w": {week: {pid: [pts, gp, {stat: v}]}}}
// (players with a stat line that week; keys sorted, no timestamp: an unchanged state writes identical bytes; temp file + rename).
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

// CLI: writes bets_pts.json next to this file. get / dir are parameters so a test can run it on a stub.
export async function main(get = fetchGet, dir = path.dirname(fileURLToPath(import.meta.url)), D0 = null) {
  const src = path.join(dir, 'bets.json'), f = path.join(dir, 'bets_pts.json');
  if (!fs.existsSync(src)) return 0;   // no bets (YILM): nothing to do
  try {
    const bets = JSON.parse(fs.readFileSync(src, 'utf8')).bets || [];
    const done = D0 != null && !Number.isNaN(+D0) ? +D0 : (await lastCompleteWeek(get)).done;
    const x = await pullBets(get, bets, done), s = JSON.stringify(x);
    if (fs.existsSync(f) && fs.readFileSync(f, 'utf8') === s) { console.log('bets pull ok (unchanged): through week', x.done); return 0; }
    fs.writeFileSync(f + '.tmp', s); fs.renameSync(f + '.tmp', f);
    console.log('bets pull ok: through week', x.done, Object.entries(x.w).map(([w, m]) => `wk${w} ${Object.keys(m).length}`).join(', '));
  } catch (e) {
    try { fs.unlinkSync(f + '.tmp'); } catch (_) { }
    console.error('WARNING bets pull failed (previous bets_pts.json kept):', e && e.message || e);
  }
  return 0;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main(fetchGet, undefined, process.argv[2] ?? null);
