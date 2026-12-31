"""Build pipeline/game_lineups.json for the Game Box-Score Sheet (RC-1).
Local data only (0 network calls). Identical file in both BBP and YILM repos.
Includes:
  - All current-season regular-season games in hist.json (weeks 1..min(G, REGW))
  - All past-season games referenced by sx_data.records() (week.hi, week.lo, byteam[*].wkhi/wklo)
"""
import glob, gzip, json, os, re, sys

P = os.path.dirname(os.path.abspath(__file__)) + '/'
if P not in sys.path:
    sys.path.insert(0, P)

import sx_data as D
from nfl_colors import NFLC

POS_ORD = {'QB': 0, 'RB': 1, 'WR': 2, 'TE': 3, 'K': 4, 'DEF': 5}
SLOT_TAG = {'FLEX': 'FLEX', 'SUPER_FLEX': 'SFLX', 'WRRB_FLEX': 'W/R', 'REC_FLEX': 'W/T'}
BBP_SLOTS = ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'K', 'DEF']
YILM_SLOTS = ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'TE', 'FLEX', 'SUPER_FLEX']
MFL_NFL = {
    'GBP': 'GB', 'JAC': 'JAX', 'KCC': 'KC', 'LVR': 'LV',
    'NEP': 'NE', 'NOS': 'NO', 'SFO': 'SF', 'TBB': 'TB',
    'FA': '', 'FA*': '',
}
VALID_NFL = set(NFLC.keys())


def _warn(msg):
    print('WARNING glineup: ' + msg, file=sys.stderr)


def _norm_pos(pos):
    if not pos:
        return ''
    p = str(pos).strip()
    if p == 'PK':
        return 'K'
    if p.upper() == 'DEF':
        return 'DEF'
    return p.upper()


def _norm_nfl(code):
    if not code:
        return ''
    c = str(code).strip().upper()
    c = MFL_NFL.get(c, c)
    return c if c in VALID_NFL else ''


def _norm_mfl_name(nm):
    s = str(nm or '').strip()
    if ',' in s:
        last, first = s.split(',', 1)
        s = f'{first.strip()} {last.strip()}'
    return s.replace('FootballTeam', 'Football Team')


def _fnum(v):
    if v is None or v == '' or v == 'None':
        return 0.0
    try:
        return round(float(v), 2)
    except Exception:
        return 0.0


def _gkey(y, w, a, b):
    t1, t2 = (a, b) if a <= b else (b, a)
    return f'{y}|{w}|{t1}|{t2}'


def _sort_bench(rows):
    return sorted(rows, key=lambda r: (-r[3], POS_ORD.get(r[1], 9), r[0]))


def _order_mfl_starters(rows):
    """Order MFL starters into BBP's exact slot sequence: QB, RB, RB, WR, WR, TE, FLEX, K, DEF."""
    by = {}
    for r in rows:
        by.setdefault(r[1], []).append(r)
    for p in by:
        by[p].sort(key=lambda r: (-r[3], r[0]))
    used = set()

    def take(pos, n):
        picked = []
        for r in by.get(pos, []):
            if len(picked) >= n:
                break
            if id(r) not in used:
                used.add(id(r))
                picked.append(r)
        return picked

    out = take('QB', 1) + take('RB', 2) + take('WR', 2) + take('TE', 1)
    rem_skill = sorted(
        [r for p in ('RB', 'WR', 'TE') for r in by.get(p, []) if id(r) not in used],
        key=lambda r: (-r[3], POS_ORD.get(r[1], 9), r[0]),
    )
    for r in rem_skill:
        used.add(id(r))
        out.append(r + ['FLEX'])
    rem_other = sorted(
        [r for r in rows if id(r) not in used and r[1] not in ('K', 'DEF')],
        key=lambda r: (POS_ORD.get(r[1], 9), -r[3], r[0]),
    )
    for r in rem_other:
        used.add(id(r))
        out.append(r)
    out += take('K', 1) + take('DEF', 1)
    for r in rows:
        if id(r) not in used:
            used.add(id(r))
            out.append(r)
    return out


def _cur_slots(cy):
    try:
        import lg as _lg
        if getattr(_lg, 'SLOTS', None):
            return [s for s in _lg.SLOTS if s not in ('BN', 'IR', 'TAXI')]
    except Exception:
        pass
    cpath = D._ROOT + f'history/raw/{cy}/core.json.gz'
    if os.path.exists(cpath):
        try:
            c = json.load(gzip.open(cpath))
            lgo = next((v for k, v in c.items() if re.search(r'/league/\d+$', k)), None)
            if lgo and lgo.get('roster_positions'):
                return [s for s in lgo['roster_positions'] if s not in ('BN', 'IR', 'TAXI')]
        except Exception:
            pass
    return list(BBP_SLOTS)


def _tag_slot(row, idx, slots):
    if idx < len(slots):
        tg = SLOT_TAG.get(slots[idx])
        if tg:
            return row + [tg]
    return row


def _check_sum(key, side):
    st_sum = round(sum(r[3] for r in side['st']), 2)
    if abs(st_sum - side['s']) > 0.05:
        _warn(f'{key} {side["t"]}: starter sum {st_sum:.2f} != team score {side["s"]:.2f}')


def _make_entry(y, w, src, wh, sa_obj, sb_obj):
    # Always place higher-scoring side first ("a"); alphabetical on exact tie (never special-case any team)
    if (sb_obj['s'], sa_obj['t']) > (sa_obj['s'], sb_obj['t']) if sb_obj['s'] != sa_obj['s'] else sb_obj['t'] < sa_obj['t']:
        sa_obj, sb_obj = sb_obj, sa_obj
    k = _gkey(y, w, sa_obj['t'], sb_obj['t'])
    _check_sum(k, sa_obj)
    _check_sum(k, sb_obj)
    return k, {'y': y, 'w': w, 'src': src, 'wh': wh, 'a': sa_obj, 'b': sb_obj}


def _cur_rn():
    try:
        return {int(k): v for k, v in json.load(open(P + 'cmp_extra.json', encoding='utf-8'))['rn'].items()}
    except Exception:
        try:
            import lg as _lg
            return dict(_lg.RN)
        except Exception:
            return dict(D.RN)


def _build_current(cy, note21):
    out = {}
    hpath = P + 'hist.json'
    if not os.path.exists(hpath):
        _warn('hist.json missing')
        return out
    H = json.load(open(hpath, encoding='utf-8'))
    M = H.get('m') or {}
    RN = _cur_rn()
    slots = _cur_slots(cy)
    maxw = min(D.G, D.REGW)
    wh = 1 if cy in note21 else 0
    for ws in sorted(H.get('w') or {}, key=int):
        w = int(ws)
        if w > maxw:
            continue
        by_mid = {}
        for rid, rec in H['w'][ws].items():
            tn = RN.get(int(rid))
            if not tn:
                continue
            by_mid.setdefault(rec[0], []).append((tn, rec))
        for mid, pair in by_mid.items():
            if mid is None or len(pair) != 2:
                continue
            sides = []
            for tn, rec in pair:
                pts_tot = _fnum(rec[1])
                st = []
                for idx, tok in enumerate(t for t in (rec[2].split(',') if rec[2] else []) if t):
                    f = tok.split('|')
                    pid = f[0]
                    if pid in ('', '0'):
                        st.append(_tag_slot(['Empty slot', '', '', 0.0, ''], idx, slots))
                        continue
                    meta = M.get(pid) or ['', pid]
                    pos = _norm_pos(meta[0])
                    name = str(meta[1]).replace('FootballTeam', 'Football Team')
                    nfl = _norm_nfl(f[1] if len(f) > 1 else (pid if pos == 'DEF' else ''))
                    pt = _fnum(f[3] if len(f) > 3 else 0)
                    st.append(_tag_slot([name, pos, nfl, pt, pid], idx, slots))
                bn = []
                for tok in (rec[3].split(',') if len(rec) > 3 and rec[3] else []):
                    if not tok:
                        continue
                    f = tok.split('|')
                    pid = f[0]
                    if pid in ('', '0'):
                        continue
                    meta = M.get(pid) or ['', pid]
                    pos = _norm_pos(meta[0])
                    name = str(meta[1]).replace('FootballTeam', 'Football Team')
                    nfl = _norm_nfl(f[1] if len(f) > 1 else (pid if pos == 'DEF' else ''))
                    pt = _fnum(f[3] if len(f) > 3 else 0)
                    bn.append([name, pos, nfl, pt, pid])
                sides.append({'t': tn, 's': pts_tot, 'st': st, 'bn': _sort_bench(bn)})
            k, entry = _make_entry(cy, w, 'Regular season', wh, sides[0], sides[1])
            out[k] = entry
    return out


def _needed_past_keys(cy):
    if os.environ.get('DT_PAST') == '1':
        return set(), []
    R = D.records()
    if not R:
        return set(), []
    need = set()
    for bucket in ('hi', 'lo'):
        for g in (R.get('week') or {}).get(bucket) or []:
            if g['year'] != cy:
                need.add(_gkey(g['year'], g['w'], g['team'], g['opp']))
    for t, b in (R.get('byteam') or {}).items():
        for k in ('wkhi', 'wklo'):
            r = b.get(k)
            if r and r['year'] != cy and r.get('opp'):
                need.add(_gkey(r['year'], r['w'], t, r['opp']))
    return need, list(R.get('note21') or [])


def _build_past_bbp(cy, need, note21, cur_pos=None):
    out = {}
    cur_pos = cur_pos or {}
    H = D._ROOT + 'history/'
    tpath = H + 'teams.json'
    if not os.path.exists(tpath):
        return out
    TM = json.load(open(tpath, encoding='utf-8'))

    # MFL 2021..2024
    for f in sorted(glob.glob(H + 'mfl_*.json')):
        y = int(re.search(r'(\d{4})', os.path.basename(f)).group(1))
        if cy and y >= cy:
            continue
        if not any(k.startswith(f'{y}|') for k in need):
            continue
        d = json.load(open(f, encoding='utf-8'))
        N = TM['mfl']
        PL = d.get('players') or {}
        LR = int(d.get('lastRegular') or 14)
        wh = 1 if y in note21 else 0
        for ws, ms in (d.get('weeks') or {}).items():
            w = int(ws)
            if w > LR:
                continue
            for m in ms:
                f0, f1 = m['f']
                ta, tb = N[f0['id']], N[f1['id']]
                gk = _gkey(y, w, ta, tb)
                if gk not in need:
                    continue
                sides = []
                for fx, tn in ((f0, ta), (f1, tb)):
                    st, bn = [], []
                    for tok in (fx.get('pl') or '').split(','):
                        if not tok:
                            continue
                        parts = tok.split(':')
                        pid = parts[0]
                        pts = _fnum(parts[1] if len(parts) > 1 else '')
                        flg = parts[2] if len(parts) > 2 else ''
                        meta = PL.get(pid)
                        if meta:
                            name = _norm_mfl_name(meta[0])
                            pos = _norm_pos(meta[1])
                            nfl = _norm_nfl(meta[2] if len(meta) > 2 else '')
                        else:
                            _warn(f'MFL {y} W{w} missing player {pid}')
                            name, pos, nfl = pid, '', ''
                        row = [name, pos, nfl, pts, '']
                        if flg.startswith('s'):
                            st.append(row)
                        else:
                            bn.append(row)
                    sides.append({
                        't': tn,
                        's': _fnum(fx.get('score')),
                        'st': _order_mfl_starters(st),
                        'bn': _sort_bench(bn),
                    })
                k, entry = _make_entry(y, w, 'MFL', wh, sides[0], sides[1])
                out[k] = entry

    # Sleeper 2025+ past seasons
    for f in sorted(glob.glob(H + 'sleeper_*.json')):
        y = int(re.search(r'(\d{4})', os.path.basename(f)).group(1))
        if cy and y >= cy:
            continue
        if not any(k.startswith(f'{y}|') for k in need):
            continue
        s = json.load(open(f, encoding='utf-8'))
        N = TM['sleeper_roster']
        PL = s.get('players') or {}
        PW = int(s.get('playoff_week_start') or 15)
        slots = [x for x in (s.get('roster_positions') or BBP_SLOTS) if x not in ('BN', 'IR', 'TAXI')]
        wh = 1 if y in note21 else 0
        for ws, ms in (s.get('weeks') or {}).items():
            w = int(ws)
            if w >= PW:
                continue
            by_mid = {}
            for m in ms:
                by_mid.setdefault(m.get('mid'), []).append(m)
            for mid, pr in by_mid.items():
                if mid is None or len(pr) != 2:
                    continue
                ta, tb = N[str(pr[0]['rid'])], N[str(pr[1]['rid'])]
                gk = _gkey(y, w, ta, tb)
                if gk not in need:
                    continue
                sides = []
                for m, tn in ((pr[0], ta), (pr[1], tb)):
                    pp = m.get('pp') or {}
                    st_ids = list(m.get('st') or [])
                    st_set = set(st_ids)
                    st = []
                    for idx, pid in enumerate(st_ids):
                        if pid in ('', '0', None):
                            st.append(_tag_slot(['Empty slot', '', '', 0.0, ''], idx, slots))
                            continue
                        meta = PL.get(pid)
                        if meta:
                            name = str(meta[0]).replace('FootballTeam', 'Football Team')
                            pos = _norm_pos(meta[1])
                            if pos not in POS_ORD and pid in cur_pos:
                                pos = cur_pos[pid]
                            nfl = _norm_nfl(meta[2] if len(meta) > 2 else (pid if pos == 'DEF' else ''))
                        else:
                            _warn(f'Sleeper {y} W{w} missing player {pid}')
                            name, pos, nfl = pid, '', ''
                        st.append(_tag_slot([name, pos, nfl, _fnum(pp.get(pid, 0)), ''], idx, slots))
                    bn = []
                    for pid, val in pp.items():
                        if pid in st_set or pid in ('', '0', None):
                            continue
                        meta = PL.get(pid)
                        if meta:
                            name = str(meta[0]).replace('FootballTeam', 'Football Team')
                            pos = _norm_pos(meta[1])
                            if pos not in POS_ORD and pid in cur_pos:
                                pos = cur_pos[pid]
                            nfl = _norm_nfl(meta[2] if len(meta) > 2 else (pid if pos == 'DEF' else ''))
                        else:
                            _warn(f'Sleeper {y} W{w} missing bench player {pid}')
                            name, pos, nfl = pid, '', ''
                        bn.append([name, pos, nfl, _fnum(val), ''])
                    sides.append({'t': tn, 's': _fnum(m.get('pts')), 'st': st, 'bn': _sort_bench(bn)})
                k, entry = _make_entry(y, w, 'Sleeper', wh, sides[0], sides[1])
                out[k] = entry

    return out


def _load_past_nfl_teams(raw_dir):
    """Map week -> {pid: nfl} and season-wide last_team {pid: nfl} from raw/{y}/proj.json.gz + stats.json.gz.
    Only proj rows with stats.gp > 0 are trusted (Sleeper backfills gp=None projections with later-season teams)."""
    wk_team = {}
    last_team = {}
    for kind in ('proj', 'stats'):  # stats second so real game teams win
        fpath = raw_dir + kind + '.json.gz'
        if not os.path.exists(fpath):
            continue
        try:
            d = json.load(gzip.open(fpath))
        except Exception:
            continue
        urls = sorted(d.keys(), key=lambda u: int(m.group(1)) if (m := re.search(r'/(\d+)\?', u)) else 0)
        for u in urls:
            m = re.search(r'/(\d+)\?', u)
            if not m:
                continue
            w = int(m.group(1))
            wt = wk_team.setdefault(w, {})
            for r in d[u] or []:
                tm = _norm_nfl(r.get('team'))
                pid = r.get('player_id')
                if not tm or not pid:
                    continue
                gp = (r.get('stats') or {}).get('gp')
                if kind == 'proj' and not gp:
                    continue
                if kind == 'stats' or pid not in wt:
                    wt[pid] = tm
                if gp or pid not in last_team:
                    last_team[pid] = tm
    return wk_team, last_team


def _resize_avatar(data_uri):
    if not data_uri or not isinstance(data_uri, str) or not data_uri.startswith('data:image/'):
        return None
    try:
        import base64, io
        from PIL import Image
        raw = base64.b64decode(data_uri.split(',', 1)[1])
        im = Image.open(io.BytesIO(raw)).convert('RGB')
        w_, h_ = im.size
        m_ = min(w_, h_)
        im = im.crop(((w_ - m_) // 2, (h_ - m_) // 2, (w_ - m_) // 2 + m_, (h_ - m_) // 2 + m_)).resize((64, 64), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'WEBP', quality=78)
        return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode('ascii')
    except Exception:
        return None


def _build_past_yilm(cy, need, note21):
    out = {}
    past_av = {}
    RAW = D._ROOT + 'history/raw/'
    if not os.path.isdir(RAW):
        return out, past_av
    yrs = sorted(int(y) for y in os.listdir(RAW) if y.isdigit() and os.path.exists(RAW + y + '/core.json.gz'))
    if not yrs or not cy:
        return out, past_av

    def gk(c, suf):
        return next((v for k, v in c.items() if re.search(r'/league/\d+' + suf + '$', k)), None)

    RNc = _cur_rn()
    NOWN = {}
    c_cur_path = RAW + f'{cy}/core.json.gz'
    if os.path.exists(c_cur_path):
        c_cur = json.load(gzip.open(c_cur_path))
        for r in gk(c_cur, '/rosters') or []:
            NOWN[r['owner_id']] = RNc.get(r['roster_id'])

    for y in yrs:
        if y >= cy:
            continue
        if not any(k.startswith(f'{y}|') for k in need):
            continue
        ydir = RAW + f'{y}/'
        c = json.load(gzip.open(ydir + 'core.json.gz'))
        pmap = {}
        ppath = ydir + 'players.json.gz'
        if os.path.exists(ppath):
            raw_p = json.load(gzip.open(ppath))
            pmap = next(iter(raw_p.values())) if len(raw_p) == 1 and isinstance(next(iter(raw_p.values())), dict) else raw_p
        wk_team, last_team = _load_past_nfl_teams(ydir)
        U = {u['user_id']: u for u in gk(c, '/users') or []}
        lgo = gk(c, '') or {}
        PW = int((lgo.get('settings') or {}).get('playoff_week_start') or 15)
        slots = [x for x in (lgo.get('roster_positions') or YILM_SLOTS) if x not in ('BN', 'IR', 'TAXI')]
        nm = {}
        past_rid = {}
        for r in gk(c, '/rosters') or []:
            u = U.get(r['owner_id']) or {}
            md = u.get('metadata') or {}
            tname = NOWN.get(r['owner_id']) or md.get('team_name') or u.get('display_name') or f'Team {r["roster_id"]}'
            nm[r['roster_id']] = tname
            if not NOWN.get(r['owner_id']):
                past_rid[tname] = str(r['roster_id'])
        wh = 1 if y in note21 else 0

        def pmeta(pid, w):
            info = pmap.get(pid)
            if not info:
                return pid, '', _norm_nfl(wk_team.get(w, {}).get(pid) or last_team.get(pid) or '')
            fn = info.get('full_name') or f'{info.get("first_name") or ""} {info.get("last_name") or ""}'.strip() or pid
            fpos = info.get('fantasy_positions') or []
            pos = next((_norm_pos(x) for x in fpos if _norm_pos(x) in POS_ORD), _norm_pos(info.get('position') or ''))
            nfl = _norm_nfl(wk_team.get(w, {}).get(pid) or last_team.get(pid) or info.get('team') or (pid if pos == 'DEF' else ''))
            return fn.replace('FootballTeam', 'Football Team'), pos, nfl

        used_past = set()
        for w in range(1, PW):
            ms = gk(c, f'/matchups/{w}') or []
            by_mid = {}
            for m in ms:
                by_mid.setdefault(m.get('matchup_id'), []).append(m)
            for mid, pr in by_mid.items():
                if mid is None or len(pr) != 2:
                    continue
                ta, tb = nm[pr[0]['roster_id']], nm[pr[1]['roster_id']]
                k0 = _gkey(y, w, ta, tb)
                if k0 not in need:
                    continue
                for tn_ in (ta, tb):
                    if tn_ in past_rid:
                        used_past.add(tn_)
                sides = []
                for m, tn in ((pr[0], ta), (pr[1], tb)):
                    pp = m.get('players_points') or {}
                    st_ids = list(m.get('starters') or [])
                    st_set = set(st_ids)
                    all_ids = list(m.get('players') or []) or list(pp.keys())
                    st = []
                    for idx, pid in enumerate(st_ids):
                        if pid in ('', '0', None):
                            st.append(_tag_slot(['Empty slot', '', '', 0.0, ''], idx, slots))
                            continue
                        name, pos, nfl = pmeta(pid, w)
                        st.append(_tag_slot([name, pos, nfl, _fnum(pp.get(pid, 0)), ''], idx, slots))
                    bn = []
                    seen_bn = set()
                    for pid in all_ids:
                        if pid in st_set or pid in seen_bn or pid in ('', '0', None):
                            continue
                        seen_bn.add(pid)
                        name, pos, nfl = pmeta(pid, w)
                        bn.append([name, pos, nfl, _fnum(pp.get(pid, 0)), ''])
                    sides.append({'t': tn, 's': _fnum(m.get('points')), 'st': st, 'bn': _sort_bench(bn)})
                k, entry = _make_entry(y, w, 'Sleeper', wh, sides[0], sides[1])
                out[k] = entry

        if used_past and os.path.exists(ydir + 'avatars.json.gz'):
            try:
                avs = json.load(gzip.open(ydir + 'avatars.json.gz'))
                for tn_ in sorted(used_past):
                    u = _resize_avatar(avs.get(past_rid[tn_]))
                    if u:
                        past_av[tn_] = u
            except Exception:
                pass

    return out, past_av


def build():
    cy = D.CYEAR or int(os.environ.get('DT_SEASON', '2026'))
    need, note21 = _needed_past_keys(cy)
    G = {}
    past_av = {}
    G.update(_build_current(cy, note21))
    if need:
        if os.path.exists(D._ROOT + 'history/teams.json'):
            cur_pos = {}
            if os.path.exists(P + 'hist.json'):
                for _pid, _mv in (json.load(open(P + 'hist.json', encoding='utf-8')).get('m') or {}).items():
                    if _mv and _norm_pos(_mv[0]) in POS_ORD:
                        cur_pos[_pid] = _norm_pos(_mv[0])
            G.update(_build_past_bbp(cy, need, note21, cur_pos))
        else:
            yg, past_av = _build_past_yilm(cy, need, note21)
            G.update(yg)
        missing = sorted(need - set(G.keys()))
        for mk in missing:
            _warn(f'missing past game lineup for {mk}')
    data = {'v': 1, 'cy': cy, 'note21': note21, 'G': G}
    if past_av:
        data['av'] = past_av
    out_path = P + 'game_lineups.json'
    js = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
    open(out_path, 'w', encoding='utf-8').write(js)
    print(f'glineup: {len(G)} games, {len(js):,} bytes -> game_lineups.json')
    return data


if __name__ == '__main__':
    build()
