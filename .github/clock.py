#!/usr/bin/env python3
"""Run clock (brief RR-2, 2026-12-11). Identical in both repos; stdlib only.

GitHub starts only part of site.yml's scheduled runs, and late. This script, started by clock.yml, keeps the time
itself (America/New_York, so daylight saving needs no second cron) and dispatches site.yml: the daily refresh from
07:23, and a live run every 10 minutes inside the live windows below (from the season's schedule since RR-3).
clock.yml's crons only wake it up: which cron arrived never decides anything. Runs started by workflow_dispatch are
not scheduled starts.

The decision functions (window, next_mark, daily, live, run) take times and run lists as arguments, so they can be
tested with a fake clock; the gh calls are in class GH at the bottom. A failed gh call prints one WARNING line and the
loop goes on: the job never fails because one call failed.
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo('America/New_York')
UTC = timezone.utc
DAILY_AT = (7, 23)                # daily refresh due from this New York time, every day
STEP = 600                        # live marks: every 10 minutes on the clock (:00, :10, ...)
WAIT_MAX = timedelta(hours=8)     # outside the season: sleep until the next item only if it is this close, else exit
HANDOVER = 320 * 60               # job seconds: dispatch a fresh clock.yml run and exit (job timeout 350 min)
HANDOVER_LAST = 340 * 60          # a handover dispatch that keeps failing is given up here
DAILY_TRIES = 2                   # at most 2 daily runs a day ...
DAILY_RETRY = timedelta(minutes=20)   # ... the second 20 minutes after the first one finished without success
RECHECK = timedelta(minutes=10)   # look again after a daily dispatch, or after a failed gh call
ACTIVE = {'queued', 'in_progress', 'waiting', 'pending', 'requested'}
QUEUED = {'queued', 'waiting', 'pending', 'requested'}

# Live windows from the season's schedule (BBP pipeline/kick.json, Weeks 1-17; brief RR-3, 2026-12-12).
# New York wall time; an end not after the start is on the next day (weekday Mon=0).
# One-off days before 13 Dec 2026 are not listed. Outside SEASON there is no live window (the daily run goes on).
# Rewrite the three tables when the next season's schedule is out.
SEASON = ((2026, 9, 9), (2027, 1, 4))     # first and last New York date on which a window may START
WEEKLY = (
    (3, (19, 0), (1, 0)),                 # Thursday night (kickoff 20:15)
    (6, (9, 0), (1, 0)),                  # Sunday (09:30 international games some weeks; 13:00 to 20:20)
    (0, (19, 0), (1, 0)),                 # Monday night (kickoff 20:15)
)
DATES = {
    (2026, 12, 19): ((16, 0), (1, 0)),    # Sat, Week 15: 17:00 and 20:20
    (2026, 12, 25): ((12, 0), (1, 0)),    # Fri, Week 16: 13:00, 16:30, 20:15
}


def ts(s):
    """GitHub ISO time ('2026-12-13T14:00:05Z') -> aware UTC datetime."""
    return datetime.fromisoformat(s.replace('Z', '+00:00')).astimezone(UTC)


def at(d, hm):
    """New York wall time hm on date d -> UTC."""
    return datetime(d.year, d.month, d.day, hm[0], hm[1], tzinfo=NY).astimezone(UTC)


def nyday(t):
    return t.astimezone(NY).date()


def daily_at(d):
    return at(d, DAILY_AT)


def spans(d):
    """Live windows that start on New York date d, as (start, end) in UTC."""
    key = (d.year, d.month, d.day)
    if key < SEASON[0] or key > SEASON[1]:
        return []
    pair = [(s, e) for wd, s, e in WEEKLY if d.weekday() == wd]
    if key in DATES:
        pair.append(DATES[key])
    return [(at(d, s), at(d + timedelta(days=1) if e <= s else d, e)) for s, e in pair]


def in_season(t):
    """True from SEASON[0] (00:00 New York) until the end of the last live window that starts on SEASON[1] (01:00 the
    next day; midnight after SEASON[1] if it has none). Inside the season the clock never exits for a far next item:
    it sleeps and hands over every HANDOVER (RR-5)."""
    d = nyday(t)
    if (d.year, d.month, d.day) < SEASON[0]:
        return False
    last = datetime(*SEASON[1]).date()
    end = max((b for a, b in spans(last)), default=at(last + timedelta(days=1), (0, 0)))
    return t < end


def window(t):
    """The live window holding time t (UTC), or None."""
    d = nyday(t)
    for k in (1, 0):
        for a, b in spans(d - timedelta(days=k)):
            if a <= t < b:
                return a, b
    return None


def mark(t):
    """The 10-minute mark at or before t (New York offsets are whole hours, so UTC marks are New York marks)."""
    e = int(t.timestamp())
    return datetime.fromtimestamp(e - e % STEP, UTC)


def next_mark(t):
    """The first live mark after t, or None in the next 9 days."""
    d, nxt, best = nyday(t), mark(t) + timedelta(seconds=STEP), None
    for k in range(-1, 10):
        for a, b in spans(d + timedelta(days=k)):
            m = max(a, nxt)
            if m < b and (best is None or m < best):
                best = m
    return best


def daily(t, runs, sent):
    """Daily decision at t. runs = site.yml runs titled 'daily' created today (New York date); sent = time of this
    process's last daily dispatch (it may not be listed yet). -> (decision, time or None):
    before (due at), done, running (a daily run is queued or in progress: look again later), pending (sent, not
    listed yet), gave_up, retry (at), dispatch."""
    d = nyday(t)
    due = daily_at(d)
    if t < due:
        return 'before', due
    if any(r.get('conclusion') == 'success' for r in runs):
        return 'done', None
    if any(r['status'] in ACTIVE for r in runs):
        return 'running', None
    if sent and nyday(sent) == d and t - sent < timedelta(minutes=15) and not any(
            ts(r['createdAt']) >= sent - timedelta(seconds=60) for r in runs):
        return 'pending', None
    if len(runs) >= DAILY_TRIES:
        return 'gave_up', None
    if runs:
        again = max(ts(r['updatedAt']) for r in runs) + DAILY_RETRY
        if t < again:
            return 'retry', again
    return 'dispatch', None


def live(t, recent, last):
    """Live decision at t. recent = latest site.yml runs (None if the list failed); last = last mark this process
    handled. -> (decision, mark): out, handled, taken (a 'live' run was already created at or after this mark,
    e.g. by the clock run before a handover), queued (a site run is waiting: never stack a second pending build),
    dispatch."""
    w = window(t)
    if not w:
        return 'out', None
    m = mark(t)
    if last is not None and last >= m:
        return 'handled', m
    if recent:
        if any(r.get('displayTitle') == 'live' and ts(r['createdAt']) >= m - timedelta(seconds=5) for r in recent):
            return 'taken', m
        # a run waiting for the build's concurrency group can show as in_progress (its gate job ran):
        # two site runs in progress = one is waiting
        if any(r['status'] in QUEUED for r in recent) or sum(r['status'] == 'in_progress' for r in recent) >= 2:
            return 'queued', m
    return 'dispatch', m


def hm(t):
    return t.astimezone(NY).strftime('%H:%M ET')


def when(t):
    return t.astimezone(NY).strftime('%a %d %b %H:%M ET')


def run(io):
    """The loop. io supplies now(), elapsed(), sleep(s), log(t, text), run_id, handover, clocks(), site_recent(),
    site_today(since), dispatch_site(mode, tag), dispatch_clock(); a gh method returns None / False on failure."""
    st = {'last': None, 'sent': None, 'dnext': None, 'ddone': None}
    while True:
        t = io.now()
        d = nyday(t)
        # 1. another clock run active (not this one, not the run that handed over to it): the older run keeps the clock
        cl = io.clocks()
        if cl and any(r['databaseId'] < io.run_id and r['databaseId'] != io.handover and r['status'] in ACTIVE
                      for r in cl):
            io.log(t, 'another clock run is active: exit')
            return 0
        # 2. daily refresh
        if st['ddone'] != d and (st['dnext'] is None or t >= st['dnext']):
            if t < daily_at(d):
                st['dnext'] = daily_at(d)
            else:
                mid = at(d, (0, 0))
                runs = io.site_today(mid)
                if runs is None:
                    st['dnext'] = t + RECHECK
                else:
                    runs = [r for r in runs if r.get('displayTitle') == 'daily' and ts(r['createdAt']) >= mid]
                    k, x = daily(t, runs, st['sent'])
                    if k in ('done', 'gave_up'):
                        st['ddone'] = d
                        io.log(t, 'daily already ran' if k == 'done' else
                               f'daily failed {DAILY_TRIES} times today: no more tries')
                    elif k == 'pending':
                        st['dnext'] = t + RECHECK
                    elif k == 'running':
                        st['dnext'] = t + RECHECK
                        io.log(t, f"daily in progress: next check {hm(st['dnext'])}")
                    elif k == 'retry':
                        st['dnext'] = x
                        io.log(t, f'daily failed once: retry at {hm(x)}')
                    else:
                        if io.dispatch_site('weekly', 'daily'):
                            st['sent'] = t
                            io.log(t, 'daily dispatched')
                        st['dnext'] = t + RECHECK
        # 3. live mark
        if window(t):
            k, m = live(t, None, st['last'])
            if k != 'handled':
                k, m = live(t, io.site_recent(), st['last'])
                st['last'] = m
                if k == 'dispatch':
                    io.log(t, 'live dispatched' if io.dispatch_site('live', 'live') else 'live dispatch failed')
                elif k == 'queued':
                    io.log(t, 'live skipped: a site run is queued')
                elif k == 'taken':
                    io.log(t, f'live {hm(m)} already dispatched')
        # 4. next item: wait, hand over or exit (inside the season never exit for a far item: RR-5)
        dn = daily_at(d + timedelta(days=1)) if st['ddone'] == d else st['dnext']
        nm = next_mark(t)
        nxt = min(x for x in (dn, nm) if x is not None)
        if nxt - t > WAIT_MAX and not in_season(t):
            io.log(t, f'next item {when(nxt)} is more than 8 hours away: exit')
            return 0
        el = io.elapsed()
        if el >= HANDOVER:
            if io.dispatch_clock():
                io.log(t, 'handover dispatched: exit')
                return 0
            if el >= HANDOVER_LAST:
                io.log(t, 'handover failed: exit (the next cron wake-up starts a new clock)')
                return 0
            io.sleep(120)
            continue
        if not window(t) and nxt - t > timedelta(minutes=1):
            io.log(t, f'waiting until {when(nxt)}')
        io.sleep(max(1.0, min((nxt - t).total_seconds() + 1, HANDOVER - el)))


class GH:
    """The real clock and the gh calls (GH_TOKEN, GH_REPO from clock.yml)."""

    def __init__(self):
        self.t0 = time.monotonic()
        self.run_id = int(os.environ.get('GITHUB_RUN_ID') or 0)
        h = (os.environ.get('HANDOVER') or '').strip()
        self.handover = int(h) if h.isdigit() else -1

    def now(self):
        return datetime.now(UTC)

    def elapsed(self):
        return time.monotonic() - self.t0

    def sleep(self, s):
        sys.stdout.flush()
        time.sleep(s)

    def log(self, t, text):
        print(f'{hm(t)} · {text}', flush=True)

    def gh(self, *args):
        try:
            p = subprocess.run(['gh', *args], capture_output=True, text=True, timeout=90)
        except Exception as e:  # noqa: BLE001
            print(f'WARNING gh {args[0]} {args[1]}: {e}', flush=True)
            return None
        if p.returncode:
            err = (p.stderr or p.stdout).strip().splitlines()
            print(f'WARNING gh {" ".join(args[:3])}: {err[-1] if err else "exit " + str(p.returncode)}', flush=True)
            return None
        return p.stdout

    def runs(self, wf, n, extra=()):
        out = self.gh('run', 'list', '--workflow', wf, '-L', str(n), *extra, '--json',
                      'databaseId,displayTitle,status,conclusion,createdAt,updatedAt')
        try:
            return None if out is None else json.loads(out)
        except ValueError:
            print(f'WARNING gh run list {wf}: unreadable output', flush=True)
            return None

    def clocks(self):
        # up to about 41 wake-ups can start inside one clock's 320 minutes: 20 could push the active clock off the list
        return self.runs('clock.yml', 100)

    def site_recent(self):
        return self.runs('site.yml', 20)

    def site_today(self, since):
        return self.runs('site.yml', 200, ('--created', '>=' + since.strftime('%Y-%m-%d')))

    def dispatch_site(self, mode, tag):
        return self.gh('workflow', 'run', 'site.yml', '-f', f'mode={mode}', '-f', f'tag={tag}') is not None

    def dispatch_clock(self):
        return self.gh('workflow', 'run', 'clock.yml', '-f', f'handover={self.run_id}') is not None


if __name__ == '__main__':
    io = GH()
    io.log(io.now(), f'clock start (run {io.run_id}{", handover from " + str(io.handover) if io.handover > 0 else ""})')
    sys.exit(run(io))
