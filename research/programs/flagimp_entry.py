#!/usr/bin/env python3
"""flagimp_entry.py — scores research/preregistered/2026-11-08_flagimp_entry.md from out/flagimp_entry/replay_*.csv
(flagimp_entry.cpp) → out/flagimp_entry/score.txt. 1 NQ ($20/pt), cost 0.25 pts a trade on top of the tick fills."""
import csv, glob, math, sys, statistics as st
TAG = (sys.argv[1] + '_') if len(sys.argv) > 1 else ''   # e.g. lat500 → lat500_replay_*.csv, score_lat500.txt (post-hoc RT latency sensitivity)
ROOT = '/home/theone/Desktop/rithmic_engine'; O = f'{ROOT}/research/programs/out/flagimp_entry'
COST, PV = 0.25, 20.0
JUDGED = ['H5', 'H15', 'H30', 'RT60', 'TS15', 'TS30']; LEGS = ['B'] + JUDGED + ['RT60T']
base = list(csv.reader(open(f'{O}/base_trades.csv')))
rows = {}
for f in glob.glob(f'{O}/{TAG}replay_*.csv'):
    for a in csv.reader(open(f)):
        rows[(int(a[0]), a[1])] = a
P = {'DISC 2023-03..2024-09': (20230301, 20240930, 1.585), 'CONF 2024-10..2026-03': (20241001, 20260319, 1.468)}
def leg(i, name, real=True):
    a = rows.get((i, name))
    if a is None or a[2] != '1' or a[7] == 'U': return None
    di = 1 if base[i][2] == 'LONG' else -1
    ei, er, sp, xi, xr = map(float, (a[4], a[5], a[6], a[8], a[9]))
    pts = di * ((xr - er) if real else (xi - ei)) - COST
    return pts, pts / max(abs(ei - sp), 0.25), a[7], float(a[3])
def tval(x):
    if len(x) < 3: return 0.0
    s = st.stdev(x); return st.mean(x) / s * math.sqrt(len(x)) if s > 0 else 0.0
def p2(t): return math.erfc(abs(t) / math.sqrt(2))
out = []; W = out.append
nob = [i for i in range(len(base)) if leg(i, 'B') is None]
W(f'flagimp_entry — {len(base)} arm-D 1m trades (09:45-11:00) 2023-03-01 → 2026-03-19; {len(nob)} without a break print in the entry minute (excluded)')
# sanity: B ideal vs the replay CSV
chk = [(leg(i, 'B', False)[0] + COST, float(base[i][9])) for i in range(len(base)) if leg(i, 'B') is not None]
same = sum(abs(a - b) < 1e-6 for a, b in chk)
W(f'sanity: B on ticks at exact prices = the 1m replay pts on {same}/{len(chk)} trades; tick-ideal total {sum(a for a, _ in chk):+.2f} vs bar {sum(b for _, b in chk):+.2f} pts')
for real in (True, False):
    W(''); W('=' * 20 + (' REAL FILLS (primary)' if real else ' EXACT PRICES (sensitivity)') + ' =' * 1)
    res = {}
    for pn, (a, b, yrs) in P.items():
        ids = [i for i in range(len(base)) if a <= int(base[i][0]) <= b and leg(i, 'B') is not None]
        bp = [leg(i, 'B', real)[0] for i in ids]; mb = st.mean(bp) * PV
        W(f'\n{pn}: {len(ids)} flags')
        W(f"{'leg':6} {'trades':>6} {'win%':>5} {'$ total':>9} {'$/yr':>8} {'$/tr':>7} {'R/tr':>6} | {'Δ$/flag':>8} {'t':>5} {'p':>6} {'skip%':>5} {'rand-skip Δ':>11}")
        for L in LEGS:
            v = [leg(i, L, real) for i in ids]; f = [x for x in v if x is not None]
            d = [((x[0] if x else 0.0) - y) * PV for x, y in zip(v, bp)]
            tot = sum(x[0] for x in f) * PV; win = 100 * sum(x[0] > 0 for x in f) / max(len(f), 1)
            skip = 1 - len(f) / len(ids); t = tval(d)
            res[(pn, L)] = (st.mean(d), t, len(f), tot)
            W(f"{L:6} {len(f):6d} {win:5.1f} {tot:+9.0f} {tot / yrs:+8.0f} {tot / max(len(f), 1):+7.1f} {st.mean([x[1] for x in f]) if f else 0:+6.3f} | "
              f"{st.mean(d):+8.1f} {t:+5.2f} {p2(t):6.3f} {100 * skip:5.1f} {-skip * mb:+11.1f}")
    if real:
        W('\nVERDICT (registered rule: Δ > 0 both periods, confirmation t ≥ 2 or Holm p < 0.05 over 6, $/yr not lower)')
        cp = sorted(((p2(res[('CONF 2024-10..2026-03', L)][1]), L) for L in JUDGED))
        holm = {}; run = 0.0
        for k, (p, L) in enumerate(cp): run = max(run, min(1.0, p * (len(cp) - k))); holm[L] = run
        for L in JUDGED:
            dd, tc = res[('DISC 2023-03..2024-09', L)][0], res[('CONF 2024-10..2026-03', L)]
            ok = dd > 0 and tc[0] > 0 and (tc[1] >= 2 or holm[L] < 0.05)
            W(f"{L:6} Δ disc {dd:+7.1f} | conf {tc[0]:+7.1f} (t {tc[1]:+.2f}, Holm p {holm[L]:.3f}) → {'PASS' if ok else 'FAIL'}")
open(f'{O}/score{"_" + TAG[:-1] if TAG else ""}.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
