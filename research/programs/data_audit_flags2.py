#!/usr/bin/env python3
"""data_audit_flags2.py (2026-11-06) — part 2: what the short RTH sessions are, roll days, cache vs Postgres bars_1m, ATR + earnings files,
and which flag trades sit on suspect sessions."""
import csv, datetime as dt, collections, subprocess, os
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
A = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',')
ep = A[:, 0].astype(np.int64)
def dm(e): t = dt.datetime.fromtimestamp(int(e), dt.timezone.utc); return t.year * 10000 + t.month * 100 + t.day, t.hour * 60 + t.minute
DM = [dm(e) for e in ep]
rth = collections.defaultdict(list)
for i, (d, m) in enumerate(DM):
    if 570 <= m < 960: rth[d].append(i)
def third_friday(y, mo):
    x = dt.date(y, mo, 15); return x + dt.timedelta(days=(4 - x.weekday()) % 7)
EXP = {int(third_friday(y, m).strftime('%Y%m%d')) for y in range(2010, 2027) for m in (3, 6, 9, 12)}
# US exchange holidays/early closes are approximated: days before/after Thanksgiving, Jul 3/4, Dec 24/26, Jan/Feb Mondays etc. → list them
short = sorted(d for d, ix in rth.items() if dt.date(d // 10000, d // 100 % 100, d % 100).weekday() < 5 and len(ix) < 385)
cat = collections.Counter(); rows = []
for d in short:
    ix = rth[d]; m0, m1 = DM[ix[0]][1], DM[ix[-1]][1]
    k = 'expiry Friday' if d in EXP else 'early close (ends ≤ 13:15)' if m1 <= 795 else 'late start / holes'
    if k == 'late start / holes':
        mins = sorted(DM[i][1] for i in ix); holes = 390 - len(ix)
        k += f''
        rows.append((d, len(ix), f'{m0 // 60:02d}:{m0 % 60:02d}-{m1 // 60:02d}:{m1 % 60:02d}'))
    cat[k.split(' (')[0] if 'early' in k else k] += 1
print('short RTH sessions by kind:', dict(cat))
print('late start / holes (date, bars, first-last):')
for r in rows: print('   ', r)
# expiry Fridays: how many have FULL RTH
ef = [d for d in EXP if 20100701 <= d <= 20261105]
print(f'expiry Fridays {len(ef)}: full RTH {sum(len(rth.get(d, [])) >= 385 for d in ef)}, short {sum(0 < len(rth.get(d, [])) < 385 for d in ef)}, none {sum(d not in rth for d in ef)}')
# roll: the continuous series jumps at the roll; overnight 16:59→18:00 gap > 0.8 % around roll weeks
c = A[:, 4]; o = A[:, 1]; big = []
for i in range(1, len(A)):
    if 1 * 3600 <= ep[i] - ep[i - 1] <= 72 * 3600 and abs(o[i] / c[i - 1] - 1) > 0.012: big.append((DM[i][0], round(100 * (o[i] / c[i - 1] - 1), 2)))
print(f'gaps across a session break > 1.2 %: {len(big)}  e.g. {big[:12]}')
# cache vs Postgres bars_1m overlap
env = {l.split('=', 1)[0]: l.split('=', 1)[1].strip().strip('\'"') for l in open(f'{ROOT}/.env') if '=' in l and not l.startswith('#')}
q = ("select extract(epoch from (minute at time zone 'America/New_York'))::bigint, open, high, low, close, volume from bars_1m "
     "where symbol='NQ' and minute >= '2026-09-19' and minute < '2026-11-06' order by 1")
out = subprocess.run(['psql', '-X', '-At', '-F,', '-h', env.get('PG_HOST', '127.0.0.1'), '-U', env.get('PG_USER', 'rithmic_user'), '-d', env.get('PG_DB', 'rithmic'), '-c', q],
                     capture_output=True, text=True, env={**os.environ, 'PGPASSWORD': env.get('PG_PASSWORD', '')}).stdout.split()
PG = {int(r.split(',')[0]): tuple(float(x) for x in r.split(',')[1:]) for r in out}
pg0 = min(PG, default=1e18); C = {int(r[0]): tuple(r[1:6]) for r in A[A[:, 0] >= pg0]}
common = set(PG) & set(C); diff = [k for k in common if any(abs(a - b) > 1e-6 for a, b in zip(PG[k][:4], C[k][:4]))]
vdiff = [k for k in common if abs(PG[k][4] - C[k][4]) > 0.5]
print(f'cache vs Postgres bars_1m 2026-09-19 → 11-05: Postgres {len(PG)}, cache {len(C)}, common {len(common)}; price differs {len(diff)}, volume differs {len(vdiff)}; '
      f'only in Postgres {len(set(PG) - set(C))}, only in cache {len(set(C) - set(PG))}')
for k in sorted(diff)[:5]: print('   ', dm(k), PG[k], C[k])
for k in sorted(set(PG) - set(C))[:3]: print('    only PG', dm(k))
# ATR file
atr = [r for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261106/nq_atr_edge_lab.csv')) if r and r[0][0].isdigit()]
av = np.array([float(r[1]) for r in atr]); ad = [int(r[0]) for r in atr]
print(f'ATR file: {len(av)} days {ad[0]} → {ad[-1]}, min {av.min():.1f} max {av.max():.1f}, duplicates {len(ad) - len(set(ad))}, sorted {ad == sorted(ad)}, '
      f'day-to-day change > 25 % {int((np.abs(np.diff(av) / av[:-1]) > 0.25).sum())}')
# earnings
for f in ('megacap_earnings_edgar.txt', 'nq_large15_earnings_edgar.txt'):
    L = [l.strip() for l in open(f'{ROOT}/research/programs/inputs_earnings/{f}') if l.strip() and not l.startswith('#')]
    hrs = collections.Counter(int(l[11:13]) for l in L)
    print(f'{f}: {len(L)} lines, duplicates {len(L) - len(set(L))}, first {L[0][:16]} last {L[-1][:16]}, by ET hour {dict(sorted(hrs.items()))}')
# flag trades on suspect sessions
tr = list(csv.reader(open(f'{ROOT}/research/programs/out/flag_pullback/nq_break.csv')))
sus = {d for d in short}; on = [t for t in tr if int(t[0]) in sus]
print(f'arm D trades on short RTH sessions: {len(on)} of {len(tr)}: ' + ', '.join(f'{t[0]} {t[3]} {t[11]}' for t in on[:15]))
