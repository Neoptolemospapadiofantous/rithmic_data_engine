"""T2 - ECB / BOE / BOJ decision days: go with the reaction. Pre-registered: research/preregistered/2026-12-08_night_five.md (T2).
Output out/night_cb_days.txt. Read-only."""
import calendar, csv, datetime as dt, os
from zoneinfo import ZoneInfo
import numpy as np
from night_common import ROOT, H18, load_nq, sessions, summarize, Out, COST, SLIP_SIDE, STOP_EXTRA

DATES = os.environ.get('NIGHT_CB', f'{ROOT}/research/programs/inputs_20261208/cb_dates.csv')
# Unscheduled announcements (inputs_20261208/cb_dates_NOTES.md): their release time is not the fixed one, so the rule cannot place them.
UNSCHEDULED = {'ECB': {'2020-03-18'}, 'BOE': {'2020-03-11', '2020-03-19'}, 'BOJ': {'2010-08-30', '2011-11-30', '2020-03-16', '2020-05-22'}}
NY = ZoneInfo('America/New_York'); FLAT = 925                      # 09:25 ET in minutes since 18:00


def ann_minute(bank, day):
    """Announcement time as minutes since 18:00 ET of the session that ends on `day` (None for BOJ: no fixed time)."""
    if bank == 'ECB':
        hm = (14, 15) if day >= dt.date(2022, 7, 21) else (13, 45); tz = ZoneInfo('Europe/Berlin')
    elif bank == 'BOE':
        hm = (12, 0); tz = ZoneInfo('Europe/London')
    else:
        return None
    t = dt.datetime(day.year, day.month, day.day, hm[0], hm[1], tzinfo=tz).astimezone(NY)
    return (t.hour * 60 + t.minute) + 6 * 60                       # 00:00 ET = minute 360 of the session


def at_or_before(m, x, back=5):
    """Index of the last bar with minute <= x, no older than `back` minutes (thin overnight minutes have no bar)."""
    i = int(np.searchsorted(m, x, side='right')) - 1
    return i if i >= 0 and x - m[i] <= back else None


def at_or_after(m, x, fwd=5):
    i = int(np.searchsorted(m, x, side='left'))
    return i if i < len(m) and m[i] - x <= fwd else None


def trade(o, h, l, c, m, atr, bank, a):
    """One trade or None. Returns net points."""
    if bank == 'BOJ':
        e_m = 480                                                   # 02:00 ET; move since the 18:00 open
        p1 = at_or_before(m, e_m - 1); i = at_or_after(m, e_m)
        if p1 is None or i is None: return None
        move = c[p1] - o[0]; need, stopk = 0.10, 0.20
    else:
        e_m = a + 15
        if e_m >= FLAT - 10: return None
        p0 = at_or_before(m, a - 1); p1 = at_or_before(m, e_m - 1); i = at_or_after(m, e_m)
        if p0 is None or p1 is None or i is None or p1 <= p0: return None
        move = c[p1] - c[p0]; need, stopk = 0.03, 0.15
    if not (atr > 0) or abs(move) < need * atr: return None
    side = 1 if move > 0 else -1; entry = o[i]; stop = entry - side * stopk * atr
    x = i
    while True:
        if (side > 0 and l[x] <= stop) or (side < 0 and h[x] >= stop):
            px = min(stop, o[x]) if side > 0 else max(stop, o[x]); extra = STOP_EXTRA; break
        if x + 1 >= len(m) or m[x + 1] >= FLAT:
            px = c[x]; extra = 0.0; break
        x += 1
    return side * (px - entry) - COST - 2 * SLIP_SIDE - extra


def main():
    b = load_nq(); g = sessions(b); O = Out('night_cb_days.txt'); say = O.say
    A = {k: b[k].to_numpy(float) for k in 'ohlc'}; M = b.m.to_numpy()
    by_day = {r.day: (int(r.start), int(r.end), r.atr) for r in g.itertuples()}
    ev = {}
    for row in csv.DictReader(open(DATES)):
        bank = row['bank'].strip().upper(); d = dt.date.fromisoformat(row['date'].strip())
        if row['date'].strip() in UNSCHEDULED.get(bank, ()): continue
        ev.setdefault(bank, set()).add(d)
    say('T2 - central-bank decision days outside the US: go with the reaction, flat 09:25 ET (NQ points per trade after cost)')
    for bank in ('ECB', 'BOE', 'BOJ'):
        days = sorted(ev.get(bank, ())); per = {}
        for d in days: per[d.year] = per.get(d.year, 0) + 1
        say(f'{bank}: {len(days)} dates | per year ' + ' '.join(f'{y}:{n}' for y, n in sorted(per.items())))
    say()
    npass = 0; nread = 0
    for bank in ('ECB', 'BOE', 'BOJ'):
        rows, ctrl = [], []
        for d in sorted(ev.get(bank, ())):
            for dd, bucket in ((d, rows), (d - dt.timedelta(days=7), ctrl), (d + dt.timedelta(days=7), ctrl)):
                if bucket is ctrl and dd in ev[bank]: continue
                if dd not in by_day: continue
                s, e, atr = by_day[dd]
                net = trade(A['o'][s:e], A['h'][s:e], A['l'][s:e], A['c'][s:e], M[s:e], atr, bank, ann_minute(bank, dd))
                if net is not None: bucket.append((dd, net))
        ok, _ = summarize(f'{bank} decision day', rows, ctrl, 30, say); npass += ok; nread += 1
    say(); say('Control = the same rule at the same clock time on the same weekday one week before and after each event.')
    O.close(npass, nread, 'ECB / BOE / BOJ decision days, trade with the reaction')


if __name__ == '__main__':
    main()
