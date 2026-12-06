#!/usr/bin/env python3
"""gor_earn_settle_events.py (2026-11-29) — rebuild the edge_lab `earn` day list from the SEC EDGAR release file and
check it reproduces data/edge_lab/cache/events.csv, then write an EXTENDED copy (through today) for the
desk_regime_gor_earn holdout (research/preregistered/2026-11-29_gor_earn_settle.md).

Source : research/programs/inputs_earnings/megacap_earnings_edgar.txt + nq_large15_earnings_edgar.txt (8-K item 2.02
         acceptance times, ET, from data.sec.gov submissions API); tickers AAPL MSFT AMZN META GOOGL NVDA AVGO
Rule   : acceptance before 09:30 ET -> that session reacts; at/after 09:30 -> the next trading session.
         Trading sessions = RTH days present in the NQ minute cache (argv[1] = <cache>/NQ.csv epochs, ET wall clock).
Output : argv[2] = extended events.csv (never the live file). Prints the overlap comparison.
usage  : gor_earn_settle_events.py <NQ.csv> <out events.csv> [tickers=AAPL,MSFT,...] [exclude_tsla_deliveries=1]
"""
import sys, datetime as dt, bisect, collections

ROOT = '/home/theone/Desktop/rithmic_engine'
nq, out = sys.argv[1], sys.argv[2]
# the live events.csv was built from these 7 (CHANGES.md 2026-10-16, preregistered/2026-10-16_earnings_mornings.md): no TSLA
tickers = set((sys.argv[3] if len(sys.argv) > 3 else 'AAPL,MSFT,AMZN,META,GOOGL,NVDA,AVGO').split(','))
ex_tsla_del = (sys.argv[4] if len(sys.argv) > 4 else '1') == '1'

days = set()
with open(nq) as f:
    for line in f:
        t = int(line.split(',', 1)[0]); s = t % 86400
        if 34200 <= s < 57600: days.add(t // 86400)
E = dt.date(1970, 1, 1)
tdays = sorted(int((E + dt.timedelta(d)).strftime('%Y%m%d')) for d in days)
# also accept plain weekdays not in the cache (expiry Fridays have no NQ.c.0 RTH bars) as sessions
def sessions_from(d0):
    i = bisect.bisect_left(tdays, d0)
    return tdays[i] if i < len(tdays) else None

rel = []
SRC = [f'{ROOT}/research/programs/inputs_earnings/megacap_earnings_edgar.txt',
       f'{ROOT}/research/programs/inputs_earnings/nq_large15_earnings_edgar.txt']   # AVGO (incl. Avago) lives here
for line in (l for fn in SRC for l in open(fn)):
    if line.startswith('#') or not line.strip(): continue
    ts, tk = line.strip().split(',')
    if tk not in tickers: continue
    t = dt.datetime.strptime(ts, '%Y-%m-%d %H:%M')
    # TSLA files 8-K 2.02 for quarterly DELIVERY numbers (released ~2nd of the month after quarter end, morning)
    if ex_tsla_del and tk == 'TSLA' and t.month in (1, 4, 7, 10) and t.day <= 5 and t.hour < 16: continue
    rel.append((t, tk))

def react(t):
    d = t.date()
    if t.hour * 60 + t.minute >= 570:  # at/after 09:30 ET -> next session
        d = d + dt.timedelta(1)
    # walk weekdays: first weekday >= d that is a cache session; if the cache skips a weekday (expiry Friday hole)
    while True:
        k = int(d.strftime('%Y%m%d'))
        if k in set_t: return k
        if d.weekday() < 5 and k > tdays[0] and not holiday(d) and k <= tdays[-1] and k not in set_t and is_hole(k):
            return k
        d += dt.timedelta(1)
        if k > tdays[-1]: return None

set_t = set(tdays)
def holiday(d): return False
def is_hole(k):  # weekday missing from the cache but surrounded by sessions = expiry-Friday hole, still a session
    d = dt.datetime.strptime(str(k), '%Y%m%d').date()
    return d.weekday() == 4 and 15 <= d.day <= 21 and d.month in (3, 6, 9, 12)

ev = collections.defaultdict(set)
for t, tk in rel:
    k = react(t)
    if k: ev[k].add(tk)
mine = set(ev)
live = {int(r.split(',')[0]) for r in open(f'{ROOT}/data/edge_lab/cache/events.csv') if ',earn' in r}
lo, hi = min(live), max(live)
ov = {d for d in mine if lo <= d <= hi}
print(f'releases used {len(rel)} · reaction days {len(mine)} · live events.csv {len(live)} ({lo}..{hi})')
print(f'overlap window: mine {len(ov)} · both {len(ov & live)} · only mine {len(ov - live)} · only live {len(live - ov)}')
print('only mine :', sorted(ov - live)[:40])
print('only live :', sorted(live - ov)[:40])
for y in (2024, 2025):
    a = {d for d in mine if d // 10000 == y}; b = {d for d in live if d // 10000 == y}
    print(f'{y}: mine {len(a)} live {len(b)} both {len(a & b)}')
ext = sorted(live | {d for d in mine if d > hi})
with open(out, 'w') as g:
    for d in ext: g.write(f'{d},earn\n')
print(f'wrote {out}: {len(ext)} days (live file kept as is up to {hi}; {len(ext) - len(live)} rebuilt days after it)')
print('added:', [(d, sorted(ev[d])) for d in ext if d > hi])
