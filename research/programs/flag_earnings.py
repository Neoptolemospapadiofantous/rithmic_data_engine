#!/usr/bin/env python3
"""flag_earnings.py — research/preregistered/2026-11-05_flag_earnings_gaps.md. Read-only.
Gap-side flags on mega-cap earnings sessions vs other sessions: mean net R per trade E − O, within-year session-label permutation.
usage: flag_earnings.py TRADES_CSV [EARN_SESSIONS SESSIONS]   (the s_wick_t_1_x_0 replay, wick_flag_replay CSV format)
  EARN_SESSIONS / SESSIONS (amendment 2026-11-05, see the pre-registration): one YYYYMMDD per line — the earnings sessions under the
  engine's own rule (a release from the prior full RTH session's 16:00 to this session's 09:30) and every RTH session of the bar cache
  (the permutation's population). Without them: the first run's labels (session_affected from the CSV, mapped on the ATR file's days,
  which has gaps)."""
import csv, math, sys
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; SEED = 20261105; NPERM = 5000
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
trades = []
for a in csv.reader(open(sys.argv[1])):
    d = int(a[0])
    if d not in ATR: continue
    s = abs(float(a[4]) - float(a[5]))
    if s <= 0: continue
    trades.append((d, float(a[9]) / s - (1.36 + (0.5 if a[11] in ('stop', 'trail') else 0.0)) / (s * 307.0 / ATR[d])))
earn, tick = set(), {}
CORR = len(sys.argv) > 3
for r in csv.DictReader(open(f'{ROOT}/research/programs/inputs_earnings/megacap_earnings_edgar.csv')):
    if r['session_affected'] in ('', 'None') or r['timing'] == 'during_rth': continue
    d = int(r['session_affected']); earn.add(d); tick.setdefault(d, set()).add(r['ticker'])
if CORR:
    earn = {int(l) for l in open(sys.argv[2]) if l.strip()}
    SESS = [int(l) for l in open(sys.argv[3]) if l.strip()]
    tick = {}   # by-ticker read needs the old mapping; skipped in the corrected run

d_arr = np.array([d for d, _ in trades]); x = np.array([v for _, v in trades]); yr = d_arr // 10000
def diff(mask):
    return x[mask].mean() - x[~mask].mean() if mask.any() and (~mask).any() else float('nan')
def tt(v): return v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 else float('nan')
E = np.array([d in earn for d in d_arr])
obs = diff(E)
print(f'gap-side trades {len(x)} ({d_arr.min()}-{d_arr.max()}); earnings sessions in file {len(earn)}')
print(f'E (earnings sessions) n {E.sum()} on {len(set(d_arr[E]))} days: mean {x[E].mean():+.3f} R t {tt(x[E]):+.2f}')
print(f'O (other sessions)    n {(~E).sum()} on {len(set(d_arr[~E]))} days: mean {x[~E].mean():+.3f} R t {tt(x[~E]):+.2f}')
print(f'DIFF E − O {obs:+.3f} R')
halves = {}
for name, lo, hi in (('2010-18', 2010, 2018), ('2019-26', 2019, 2026)):
    m = (yr >= lo) & (yr <= hi); halves[name] = x[E & m].mean() - x[~E & m].mean()
    print(f'  {name}: E n {int((E & m).sum())} {x[E & m].mean():+.3f}  O n {int((~E & m).sum())} {x[~E & m].mean():+.3f}  diff {halves[name]:+.3f}')

# permutation: within each year, give the earnings label to the same number of the year's trading sessions (all sessions, as in
# reality an earnings morning may have no flag), so the number of labelled TRADES varies as it would by chance
rng = np.random.default_rng(SEED)
sess_by_year = {}
for d in (SESS if CORR else ATR):
    if d_arr.min() <= d <= d_arr.max(): sess_by_year.setdefault(d // 10000, []).append(d)
n_earn_by_year = {y: sum(1 for d in earn if d in set(s)) for y, s in sess_by_year.items()}
null = []
for _ in range(NPERM):
    lab = set()
    for y, s in sess_by_year.items():
        k = n_earn_by_year[y]
        if k: lab.update(rng.choice(s, size=k, replace=False).tolist())
    null.append(diff(np.array([d in lab for d in d_arr])))
null = np.array(null); p = float((np.abs(null) >= abs(obs)).mean())
print(f'permutation ({NPERM}, within year, by session): two-sided p {p:.4f}; null sd {null.std():.3f}, 95% band '
      f'{np.percentile(null, 2.5):+.3f} … {np.percentile(null, 97.5):+.3f}')

nE = int(E.sum())
if obs >= 0.15 and p <= 0.05 and nE >= 80 and all(v > 0 for v in halves.values()): verdict = 'EARNINGS BETTER'
elif obs <= -0.15 and p <= 0.05 and nE >= 80 and all(v < 0 for v in halves.values()): verdict = 'EARNINGS WORSE'
else: verdict = 'NO EFFECT'
print(f'\nVERDICT: {verdict}')

print('\ndescriptive only — by reporting ticker (a session with two reporters counts for both):')
for t in ('AAPL', 'MSFT', 'AMZN', 'META', 'GOOGL', 'TSLA', 'NVDA'):
    m = np.array([t in tick.get(d, ()) for d in d_arr])
    if m.any(): print(f'  {t:6} n {int(m.sum()):3d} mean {x[m].mean():+.3f}')
print('descriptive only — E trades per year: ' + ' '.join(f'{y}:{int((E & (yr == y)).sum())}' for y in sorted(set(yr))))
