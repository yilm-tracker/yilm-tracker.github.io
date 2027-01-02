import html, json, os, sys

_SLAB = {'FLEX': 'FLEX', 'SUPER_FLEX': 'SFLX', 'WRRB_FLEX': 'W/R', 'REC_FLEX': 'W/T'}


def _fmt_slots(slots):
    counts = {}
    order = []
    for s in slots:
        lbl = _SLAB.get(s, s)
        if lbl not in counts:
            counts[lbl] = 0
            order.append(lbl)
        counts[lbl] += 1
    return ', '.join(f'{counts[k]} {k}' if counts[k] > 1 else k for k in order)


def _fmt_core(core, pos):
    items = []
    for p in pos:
        n = core.get(p, 0)
        if n > 0:
            items.append(f'{n} {p}' if n > 1 else p)
    if len(items) <= 1:
        return ''.join(items)
    return ', '.join(items[:-1]) + ' and ' + items[-1]


def _luck_ex(n):
    if n == 10:
        return '44-10 all-play is 81.5%, × 6 games = 4.89 expected wins; with 6 actual wins, luck is +1.11.'
    if n == 12:
        return '54-12 all-play is 81.8%, × 6 games = 4.91 expected wins; with 6 actual wins, luck is +1.09.'
    tot = 6 * (n - 1)
    w = max(1, round(tot * 0.818))
    l = tot - w
    pct = 100 * w / tot
    xw = round(6 * w / tot, 2)
    lk = round(6 - xw, 2)
    return f'{w}-{l} all-play is {pct:.1f}%, × 6 games = {xw:.2f} expected wins; with 6 actual wins, luck is +{lk:.2f}.'


def _cfg(P, past=False):
    P = os.path.abspath(P)
    if P not in sys.path:
        sys.path.insert(0, P)
    try:
        import lg
        N = lg.N
        POS = list(lg.POS)
        SLOTS = list(lg.SLOTS)
        PO = lg.PO
        BYE_N = lg.BYE_N
        DYN = bool(lg.DYN)
        TAXI = bool(lg.L.get('taxi_slots'))
        REC = lg.L.get('scoring', {}).get('rec', 0.5)
        CORE = dict(lg.CORE)
        TEAMS = list(lg.TEAMS)
        CODE = dict(lg.CODE)
    except ImportError:
        import sx_data as _D
        N = 10
        POS = ['QB', 'RB', 'WR', 'TE', 'K', 'DEF']
        SLOTS = ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'K', 'DEF']
        PO = 6
        BYE_N = 2
        DYN = True
        TAXI = True
        REC = 0.5
        CORE = {'QB': 1, 'RB': 2, 'WR': 3, 'TE': 1, 'K': 1, 'DEF': 1}
        TEAMS = list(_D.TEAMS)
        CODE = dict(_D.CODE)

    has_draft = False
    draft_path = os.path.join(P, 'history', 'drafts.json')
    if DYN and not past and os.path.exists(draft_path):
        try:
            with open(draft_path, encoding='utf-8') as f:
                drafts = json.load(f)
            has_draft = bool(drafts) and any(d.get('type') == 'startup' for d in drafts.values())
        except Exception:
            has_draft = False

    return dict(
        N=N, POS=POS, SLOTS=SLOTS, PO=PO, BYE_N=BYE_N, DYN=DYN,
        TAXI=TAXI, REC=REC, CORE=CORE, TEAMS=TEAMS, CODE=CODE,
        HAS_DRAFT=has_draft,
    )


def glossaries(P, sim_settled=False, seed_byes=True, finp=False, past=False, done=None):
    c = _cfg(P, past=past)
    N = c['N']
    POS = c['POS']
    SLOTS = c['SLOTS']
    PO = c['PO']
    BYE_N = c['BYE_N']
    DYN = c['DYN']
    TAXI = c['TAXI']
    CORE = c['CORE']
    TEAMS = c['TEAMS']
    CODE = c['CODE']
    HAS_DRAFT = c['HAS_DRAFT']

    if done is None:
        done = 14
        db_path = os.path.join(os.path.abspath(P), 'data_block.js')
        if os.path.exists(db_path):
            try:
                import re as _re
                with open(db_path, encoding='utf-8') as f:
                    m = _re.search(r'const G=(\d+);', f.read())
                if m:
                    done = int(m.group(1))
            except Exception:
                pass

    has_k = 'K' in POS
    has_def = 'DEF' in POS
    has_kdef = has_k or has_def
    has_sflex = 'SUPER_FLEX' in SLOTS

    dp_flex = '(same position, or through a flex spot)' if has_sflex else '(same position, or RB/WR/TE through the flex)'
    dp_kdef = ' K and DEF are left out (teams rarely roster a second one), so the four can add up to slightly less than the total.' if has_kdef else ''

    rank_chips = (
        f'<div><b>Rank chips</b> league rank for each stat (#1 gold, 2–3 green, {N-2}–{N} red with #{N} highlighted, T = tied). '
        'PF and PA #1 = most points. Opp rk #1 = hardest schedule. All-play #1 = most all-play wins. Luck #1 = luckiest.</div>'
    )
    opp_rk = (
        f'<div><b>Opp rk</b> average rank of your opponent\'s score within that week\'s {N} scores. '
        f'1 means you faced the week\'s top score; {N} means the lowest.</div>'
    )
    all_play = (
        f'<div><b>All-play</b> record if you played all {N-1} teams every week. '
        'It measures how well you scored, with your schedule taken out.</div>'
    )
    luck = (
        '<div><b>Luck</b> actual wins minus expected wins (shown as <b>xW</b>). '
        f'Expected wins = all-play win % × games played. Example: {_luck_ex(N)}</div>'
    )
    dropped = (
        '<div><b>Dropped pts per wk</b> the points dropped each week, split by position. '
        'Each time a bench player should have started, the gap between him and the starter he replaces '
        f'{dp_flex} is credited to the bench player\'s position.{dp_kdef} '
        'The tile under each figure is the league rank, 1 = fewest dropped.</div>'
    )
    tot_eff = (
        '<div><b>Tot Eff</b> total (whole-lineup) efficiency: actual points as a share of the best possible lineup '
        'each week (Max PF, using everyone on the roster including the bench). '
        '<b>/wk</b> is the average points per week dropped (left on the bench). '
        f'The bar has {N} segments, one per league rank: #1 (most efficient) fills all {N}.</div>'
    )

    gl_st = (
        '<div class="key">\n'
        '    <div><b>Tap a team</b> for weekly results and the remaining schedule.</div>\n'
        f'    <div><b>Mode: H2H / Median</b> standings by head-to-head record, or with the median win added (an extra win for the week\'s top-{N//2} scorers). '
        '<b>Detail: Dumb / Nerd</b> Dumb shows each team\'s seed, record, streak, Opp rk, All-play, Luck, PF, PA and Could have; '
        'Nerd adds Tot Eff, Dropped pts per wk, Season sim (or Final / Seeded) and the season chart.</div>\n'
        f'    <div><b>Season chart</b> one column per regular-season week. The bar is the team\'s score (green win, red loss) and the white tick is the opponent\'s score. '
        f'When the opponent had the week\'s highest score its tick is gold with a white frame, and for the week\'s lowest burgundy with a white frame, matching the #1 and #{N} tiles. '
        f'<b>RANK</b> is where the team\'s score finished that week out of {N} (#1 gold, 2–3 green, {N-2}–{N-1} red, #{N} red with an outline). '
        '<b>OPP</b> is where the opponent\'s score finished, in the same colours (so green there means your opponent scored well). '
        'Dashed columns are weeks still to play. <b>W / L chip</b> is the current streak.</div>\n'
        f'    <div><b>PF and PA bars</b> {N} segments, one per league rank: #1 fills all {N}, #{N} fills 1. '
        f'Green ranks 1–3, red {N-2}–{N}, grey otherwise (for PA, #1 is the most points against).</div>\n'
        f'    {rank_chips}\n'
        f'    {opp_rk}\n'
        f'    {all_play}\n'
        f'    {luck}\n'
        f'    {dropped}\n'
        f'    {tot_eff}\n'
        '    <div><b>Could have</b> <b>Won</b>: matches you could have won if you played your optimal lineup. <b>Lost</b>: matches you could have lost if your opponent played their optimal lineup.</div>\n'
        f'    <div><b>Median scoring</b> adds a win each week for a top-{N//2} score and a loss otherwise. Ties broken by PF.</div>\n'
        '    <div><b>Dimmed rows</b> mark teams outside the playoff spots (or eliminated once playoffs begin).</div>\n'
        '  </div>'
    )

    gl_lb = (
        '<div class="key">\n'
        f'    <div><b>Leaderboard</b> pick a stat to rank all {N} teams by it. Same rank colours as elsewhere.</div>\n'
        f'    {rank_chips}\n'
        f'    {opp_rk}\n'
        f'    {all_play}\n'
        f'    {luck}\n'
        f'    {dropped}\n'
        f'    {tot_eff}\n'
        '  </div>'
    )

    ro_sep = 'with injured reserve and taxi squad listed separately' if TAXI else 'with injured reserve listed separately'
    gl_ro = (
        '<div class="key">\n'
        f'    <div><b>Rosters</b> current Sleeper rosters. <b>By position</b> groups them, {ro_sep}; '
        '<b>By points</b> lists every player from most to fewest points so you can see where a team\'s strength sits. '
        '<b>No QBs</b> drops quarterbacks; <b>/ Gm</b> sorts by points per game played instead of season total, so a player who missed games isn\'t buried, '
        'and the tile switches to his rank by points per game (ranked against every NFL player at the position with 3+ games; players with fewer games are slotted into that list). '
        'The coloured tile is the player\'s rank among every NFL player at that position by season points in this league\'s scoring (RB5 = fifth-most RB points); tied players share a rank. '
        '<b>Pts</b> season total, <b>/g</b> per game played. Bye week in blue if it is this week, dimmed once it has passed. '
        'The small badge is the player\'s NFL team in its colours; a red cross marks a player in an IR slot. '
        'The number after the name is age in years (from date of birth), coloured green for under 27, amber for 27–30 and red for 31 and over; each position heading shows the group\'s average age in the same colours.</div>\n'
        '  </div>'
    )

    slots_str = _fmt_slots(SLOTS)
    mu_stat_kdef = '; defenses <b>SK</b> sacks, <b>TO</b> takeaways (INT + fumble recoveries), <b>PA</b> points allowed' if has_def else ''
    mu_det_k = 'Kickers: XP and field goals by distance (20s, 30s, 40s, 50+ made/attempted); ' if has_k else ''
    mu_det_def = 'defenses: plays made and points/yards allowed; ' if has_def else ''
    mu_det_fum = 'fumbles lost or kept; ' if has_kdef else 'Fumbles lost or kept; '
    gl_mu = (
        '<div class="key">\n'
        f'    <div><b>Matchups</b> one option per game this week. <b>Lineups</b> shows each team\'s Sleeper starters slot by slot ({slots_str}), then active bench players: '
        'a shaded box marks a final score (green = beat the projection, red = fell short), grey = Sleeper\'s projection in this league\'s scoring; vs = home game, at = away. '
        '<b>Projected</b> = points scored plus projections for players still to play. Q / D / O = questionable, doubtful, out. '
        f'Stat lines: <b>PA</b> pass yards-TD(-INT), <b>RU</b> carries-yards(-TD), <b>REC</b> catches-yards(-TD){mu_stat_kdef}. '
        'A small red <b>FL</b> flag under the position tile = lost fumble (2FL = two). <b>FK</b> (grey) = fumble the offense kept: no points lost. '
        '<b>Pts / Gm</b> switches the number on the position tile between the season points rank and the points-per-game rank (players with 3+ games). '
        '<b>Lean / Detailed</b>: Detailed adds a panel under each player who has played. Traditional lines are tied with dashes, e.g. '
        '<b>RUSH</b> 7CAR-73YD-1TD, <b>PASS</b> 23/29CMP-195YD-3TD-1INT, <b>REC</b> 5/6TGT-27YD (catches/targets); extras follow after a dot (sacks taken, average, longest). '
        f'{mu_det_k}{mu_det_def}{mu_det_fum}<b>PTS</b> = where the player\'s points came from in this league\'s scoring.</div>\n'
        '    <div><b>Slate</b> groups starters by kickoff window: slate points (projected) and the running total. '
        '<b>Needs over proj</b> = going into that slate, how many points the trailing team\'s starters from that slate on must score above their projections to catch up, '
        'assuming the leader\'s hit theirs (frozen before the slate starts; hidden on later slates until their turn). '
        'Once players in a slate finish, the row becomes <b>Proj need · net</b> with a tinted pill showing the net swing vs projection in that slate '
        '(or <b>Net vs proj</b> alone when tied entering or the trailing team has no starters left).</div>\n'
        '    <div><b>Home</b> / <b>Road</b> strips on the inner edge of each lineup row mark a home or road game; <b>Home · Road</b> in the matchup box counts each team\'s starters at home and on the road this week (starters on bye are left out).</div>\n'
        f'    {all_play}\n'
        f'    {luck}\n'
        '  </div>'
    )

    th_views = 'three views' if HAS_DRAFT else 'two views'
    if not sim_settled:
        th_gw = 'odds, '
    elif finp:
        th_gw = 'final place and playoff round, '
    elif past:
        th_gw = ''
    else:
        th_gw = 'final seed and current playoff round, '
    th_bye_sec = ', and bye exposure' if done < 14 else ''
    th_trends_ref = (
        'Dashed lines marked BYE and PLAYOFFS are the last bye seed and the last playoff seed.'
        if BYE_N > 0 else
        'The dashed line marked PLAYOFFS is the last playoff seed.'
    )
    th_draft_entry = (
        '    <div><b>Draft</b> every startup and rookie pick the team made, by year and round, with a dot marking players still on the roster.</div>\n'
        if HAS_DRAFT else ''
    )
    th_odds = (
        'three nested bands from the season simulation as of each week (named in the legend): the lowest band is the chance of the #1 seed, the middle band a bye, the top band the playoffs'
        if BYE_N > 0 else
        'two nested bands from the season simulation as of each week (named in the legend): the lower band is the chance of the #1 seed, the upper band the playoffs'
    )
    th_odds_tail = '' if sim_settled else '; the latest week matches Stats &gt; Odds'
    gl_th = (
        '<div class="key">\n'
        f'    <div><b>Team Hub</b> one team at a time, in {th_views}. <b>Data</b>: the team\'s row from every league table: {th_gw}'
        'season numbers with league rank (1st = best; for Left on bench, 1st = fewest), current form, points per start by position (bar = share of the league best), '
        'weekly score rank, every-week head to head, record with each team\'s schedule, star dependence, TD reliance, production by age, dropped points, '
        f'perfect-lineup record, margins, prime-time sweat, home / road, season highs faced, median splits and franchise records{th_bye_sec}. Same figures as the Stats tab.</div>\n'
        f'    <div><b>Trends</b> one chart per measure, week by week. Tap a week number, or tap / drag along any chart, to move every chart to that week; the figure at the top right of each chart is that week\'s value. {th_trends_ref}</div>\n'
        f'{th_draft_entry}'
        '    <div><b>Week card</b> the selected week\'s result: W or L, the team\'s score against the opponent\'s, and the opponent.</div>\n'
        '    <div><b>Points scored</b> the team\'s score each week. Dot colour is the result (green win, red loss); the dashed line is the league median score that week, so dots above it beat half the league.</div>\n'
        '    <div><b>Weekly score rank</b> where the team\'s score finished among all teams that week (1st = the week\'s highest score).</div>\n'
        '    <div><b>Standings</b> the team\'s seed after each week (wins, then points for), 1st at the top.</div>\n'
        '    <div><b>Power rank vs seed</b> two lines. <b>Power</b> ranks teams on how often they would have won if they played everyone every week: 60% from the season so far, 40% from the last three weeks. <b>Seed</b> is the actual standings. Power above seed means the team has played better than its record; below means the record flatters it.</div>\n'
        '    <div><b>Points-for and against rank</b> two lines. <b>PF</b> is the rank of the team\'s total points scored to date (1st = most). <b>PA</b> is the rank of total points scored against it (1st = most against, the toughest luck of the schedule).</div>\n'
        '    <div><b>All-play win %</b> the share of games the team would have won to date if it played every other team every week.</div>\n'
        '    <div><b>Luck · wins minus expected</b> actual wins minus expected wins (each week\'s expected win = the share of the league the team outscored that week). Above zero (green) the schedule has helped; below zero (red) it has hurt.</div>\n'
        '    <div><b>Projected vs actual</b> two lines: <b>Actual</b> points and the <b>Projected</b> total of the starting lineup before kickoff (Sleeper). The readout shows the difference.</div>\n'
        '    <div><b>Lineup efficiency</b> points from the players started as a share of the best possible lineup from the same roster that week. 100% = the best lineup was started; the dashed line is the league average.</div>\n'
        '    <div><b>Position strength</b> one line per position: the team\'s points from starters at that position minus the league average for that position that week. Above zero = an edge at that position.</div>\n'
        f'    <div><b>Playoff odds</b> {th_odds}; the blank space above is the chance of missing them. Past weeks re-run the simulation with only the scores known then (early-season averages pulled toward the league average){th_odds_tail}.</div>\n'
        '    <div><b>Projected finish</b> the average finishing seed across the simulations as of each week, 1st at the top.</div>\n'
        '  </div>'
    )

    if BYE_N == 2:
        po_fmt = 'seeds 1 and 2 get byes. Week 15: 3 v 6 and 4 v 5. Week 16: 1 plays the 4/5 winner, 2 plays the 3/6 winner (a fixed bracket, Sleeper\'s default). Week 17 is the final.'
    elif BYE_N == 0:
        po_fmt = 'no first-round byes; Weeks 15–17 single elimination.'
    else:
        po_fmt = f'seeds 1–{BYE_N} get byes.'
    po_leave = 'leaving out IR and taxi' if TAXI else 'leaving out IR'
    gl_po = (
        '<div class="key">\n'
        '    <div><b>Home</b> / <b>Road</b> strips on the inner edge of each playoff lineup row mark a home or road game; <b>Home · Road</b> in the matchup box counts each team\'s set-lineup starters at home and on the road.</div>\n'
        f'    <div><b>Playoffs</b> the top {PO} by record (then points for) make it; {po_fmt} Later rounds use the projected winner of each game, marked <b>proj.</b>; tap any game to open it.</div>\n'
        f'    <div><b>Projections</b> each team\'s best legal lineup ({slots_str}) from its current roster, {po_leave}. Player projections are Sleeper\'s for that week, scored with league settings. <b>Win chance</b> compares the two projected totals with a spread scaled to their size, the same way as the in-season odds.</div>\n'
        '    <div><b>Custom</b> pick team A, team B and a playoff week to see that game.</div>\n'
        '  </div>'
    )

    pos_top12 = ', '.join(p for p in ('QB', 'TE', 'K', 'DEF') if p in POS)
    cm_bands = (
        'IR and taxi squad are shown in separate bands and excluded from totals and counts; a red cross marks IR;'
        if TAXI else
        'IR is shown in a separate band and excluded from totals and counts; a red cross marks IR;'
    )
    cm_dyn = (
        ' <b>Dynasty</b>: average age of QB, RB, WR and TE (plain and weighted by points) and rookie picks owned for 2027–2029 (number = round; blue outline = acquired from another team).'
        if DYN else ''
    )
    gl_cm = (
        '<div class="key">\n'
        '    <div><b>Compare</b> pick team <b>A</b> and team <b>B</b> from the two menus, then a topic. Throughout, the better value is in white and team A is on the left. '
        '<b>Overview</b>: season stats and any meeting this season. '
        '<b>Scoring</b>: both teams\' weekly scores on one chart, consistency (Swing = standard deviation of weekly scores; lower is steadier), and '
        '<b>Schedule swap</b>: each team\'s record if its weekly scores had faced the other team\'s opponents. '
        f'<b>Positions</b>: points per start, each team\'s best-ranked player, and how many startable players (top 12 {pos_top12}; top 24 RB, WR). '
        '<b>Players</b>: players paired off from best to worst at each position, points down the middle; '
        '<b>Pts / Gm</b> switches season total and points per game; with / Gm the rank tiles show points-per-game ranks (against NFL players at the position with 3+ games). '
        f'{cm_bands} the number after each name is the player\'s age (shaded by band: under 27, 27–30, 31+). '
        '<b>Depth</b>: bench points per week (rostered players not started), roster totals and how many players average 10+ per game. '
        f'<b>Schedule</b>: remaining opponents\' average seed and PF, games against the top 3, and players lost to NFL byes, then week by week.{cm_dyn} '
        '<b>Trades</b>: trades each team has made and any trades between the two, with points the players have scored since.</div>\n'
        '  </div>'
    )

    sx_odds = (
        '' if sim_settled else
        '    <div><b>Odds</b> each remaining regular-season game is simulated 20,000 times. A team\'s weekly score is drawn from its season average blended 65/35 with the league average, with a spread from its own and the league\'s week-to-week swing. Seeds go by wins, then points for. '
        f'The {N} small bars under each name are its chance of finishing in seeds 1 to {N} (brighter = more likely; blue = playoff seeds). <b>Proj W</b> is average final wins.</div>\n'
    )
    cols_list = '; '.join(f'{html.escape(CODE[t])} {html.escape(t)}' for t in TEAMS)
    proj_kdef = '; K and DEF excluded' if has_kdef else ''
    age_def = '; DEF has no age' if has_def else ''
    pos_gp = ' <b>GP</b> = total starts at that position.' if len(POS) <= 4 else ''
    if has_sflex and not has_kdef:
        bye_core_str = f'top {CORE.get("QB", 2)} QB incl. SFLX, {CORE.get("RB", 2)} RB, {CORE.get("WR", 3)} WR and TE'
    elif not has_sflex and CORE.get('QB', 1) == 1 and CORE.get('RB', 2) == 2 and CORE.get('WR', 3) == 3 and CORE.get('TE', 1) == 1 and has_k and has_def:
        bye_core_str = 'top QB, 2 RB, 2 WR, flex WR, TE, K and DEF'
    else:
        bye_core_str = f'top {_fmt_core(CORE, POS)}'
    sx_byes = (
        f'    <div><b>Byes</b> number of core starters ({bye_core_str} by season points on the current roster) on bye in each remaining regular-season week.</div>\n'
        if done < 14 else ''
    )
    gl_sx = (
        '<div class="key">\n'
        '    <div><b>Home / Road</b> starters playing at home or on the road, weeks so far (starters on bye left out). <b>Record by lineup lean</b> = results in games where more of a team\'s starters were at home, or more on the road. <b>Points per start</b> and <b>Against projection</b> compare the same starts at home and on the road; the small figures are the number of home · road starts. Brighter figure = the higher of the two; <b>Diff</b> = home minus road.</div>\n'
        f'    <div><b>Points by position</b> average points per player started at each position (season total ÷ number of starts), so using the flex on an RB or WR doesn\'t inflate that position. Starts with no game (a player started on his bye week, or inactive) are left out of Per start, since they say nothing about the player; they still count in Per week and Total. <b>Per week</b> is the season total ÷ games played and <b>Total</b> is the season total; both include flex starts. League rank underneath: #1 gold/yellow, 2–3 green, {N-2}–{N} red (#{N} highlighted), T = tied.{pos_gp}</div>\n'
        f'{sx_odds}'
        '    <div><b>Form</b> points over the last four completed weeks (highest first) with the per-week average, form rank vs. current seed, and <b>Diff</b> (seed minus form rank; positive = playing better than the standings say).</div>\n'
        f'    <div><b>Schedules</b> each row is a team\'s real weekly scores played against the column team\'s schedule (if that schedule meets the row team, it faces the column team\'s score instead). The white square is the actual record; green = more wins with that schedule, red = fewer. Columns: {cols_list}. <b>Luck</b> = actual wins minus the average across all {N} schedules. <b>Season highs faced</b> lists games against an opponent\'s season-high score; <b>Median splits</b> shows weeks above or below the league median and games won below or lost above it.</div>\n'
        '    <div><b>Every week</b> head-to-head matrix showing each team\'s record if it had played every opponent every week of the season, plus the most lopsided pairings.</div>\n'
        '    <div><b>Trades</b> total points scored by the players each side received, from the first Sunday after the trade through the latest completed week, whether or not they were started. Picks and FAAB are listed but not scored. Brighter side = more points so far.</div>\n'
        f'    <div><b>Lineups</b> the biggest single cases of a bench player outscoring the starter he could have replaced {dp_flex}. <b>Cost the win</b> = that swap alone would have flipped a loss. <b>Winnable</b> = losses where the best possible lineup from the roster would have beaten the opponent\'s actual score.</div>\n'
        f'    <div><b>Projections</b> starters\' points minus Sleeper\'s projections. <b>Beat</b> = weeks the lineup beat its projection. Players need 3+ starts{proj_kdef}.</div>\n'
        '    <div><b>Margins</b> record in games decided by 10 points or less (close) and by 30 or more (blowout); <b>Avg</b> = average margin of victory or defeat.</div>\n'
        '    <div><b>Prime time</b> games still in reach when the final prime-time NFL game kicked off (or turned around after it), with comebacks, collapses and live sweats.</div>\n'
        '    <div><b>Consistency</b> how much a team\'s weekly score moves around, steadiest first. <b>±</b> = spread: the standard deviation of its weekly scores (about two weeks in three land within avg ± spread). <b>%</b> = swing: spread ÷ average, so high- and low-scoring teams compare fairly; green = 3 steadiest, red = 3 swingiest. In the strip, left to right is weekly points on the scale shown above it. Each <b>dot</b> is one week (green = won, red = lost); the <b>white line</b> is the average; the <b>shaded box</b> runs from avg − spread to avg + spread; dots outside the box are unusual weeks. <b>Avg / Low / High</b> = average, lowest and highest weekly score, each with its league rank (#1 gold, top 3 green, bottom 3 red; for Low, #1 = the highest floor). <b>Top-3 / Bot-3</b> = weeks the score ranked among the league\'s three highest / three lowest.</div>\n'
        '    <div><b>Stars</b> share of the team\'s season points (scored by starters) that came from its single top scorer (white) and its next two (grey). <b>TD reliance</b> shows the share of starters\' points from touchdowns vs. other scoring.</div>\n'
        f'    <div><b>Age</b> share of starters\' season points by each player\'s current age: 25 and under, 26–29, 30+{age_def}.</div>\n'
        f'    <div><b>Ranks</b> where each team\'s score ranked among all {N} that week (#1 highlighted, green for top 3, red for bottom 3); sorted by average.</div>\n'
        f'{sx_byes}'
        '    <div><b>Records</b> all-time league single-week and season highs and lows across all tracked seasons, plus current-season pace leaders.</div>\n'
        '  </div>'
    )

    return {
        'GL_ST': gl_st,
        'GL_LB': gl_lb,
        'GL_RO': gl_ro,
        'GL_MU': gl_mu,
        'GL_TH': gl_th,
        'GL_PO': gl_po,
        'GL_CM': gl_cm,
        'GL_SX': gl_sx,
    }


def players_key(P, past=False):
    c = _cfg(P, past=past)
    REC = c['REC']
    POS = c['POS']
    scoring = 'full PPR' if REC == 1 else 'half-PPR' if REC == 0.5 else 'standard' if REC == 0 else f'{REC:g} PPR'
    has_k = 'K' in POS
    has_def = 'DEF' in POS
    kdef = ''
    if has_k:
        kdef += '; <b>K</b> FG, FG%, LNG, XP, XP% and distance splits (0–19 to 50+)'
    if has_def:
        kdef += '; <b>DEF</b> SK, INT, FR, FF, TD, TO, SFTY, BLK, PA/G, YDS/G'
    return (
        f'<div class="key"><div><b>Players</b> top 50 NFL players at each position, rostered or not, ranked at his position by season points ({scoring}, league scoring) '
        'or by points per game. Per game needs at least 3 games played. <b>Tile</b> = position rank for the chosen sort. '
        '<b>Position / Team</b> switches the rank tile between position colours and NFL team colours. '
        '<b>GP</b> games played, (bye week), then the fantasy team that rosters him or Free agent.</div>'
        '<div><b>Stat line</b> season totals and rates in a 2×5 grid. <b>SNP%</b> offensive snap share; '
        '<b>QB</b> CMP/ATT, CMP%, PASS YD, PASS TD, INT, YD/ATT, SACKED, RUSH YD, RUSH TD; '
        '<b>RB</b> RUSH, RUSH YD, YD/CAR, RUSH TD, TGT, REC, REC YD, REC TD, FUM; '
        f'<b>WR / TE</b> TGT, REC, REC YD, REC TD, CATCH%, YD/REC, YD/TGT, LNG, RUSH YD{kdef}.</div></div>'
    )
