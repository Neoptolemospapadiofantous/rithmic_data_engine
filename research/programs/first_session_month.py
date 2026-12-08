#!/usr/bin/env python3
"""first_session_month.py — research/preregistered/2026-12-07_first_session_month.md. Read-only research.
The live flag rule on the first NY session of each month against the other days: net R per flag, random day sets, three periods.
→ out/first_session_month.txt (+ out/first_session_month/NQ.csv, the list)"""
import os, json, subprocess, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
OUT = f'{PR}/out/first_session_month.txt'; OD = f'{PR}/out/first_session_month'; os.makedirs(OD, exist_ok=True)
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'; BIN = f'{ROOT}/build-exp/wick_flag_replay_gate'
SKIP = 'research/programs/inputs_earnings/megacap_earnings_edgar.txt,config/skip_days/cpi.txt,config/skip_days/fomc.txt,config/skip_days/opex_week.txt'
L = []
def say(s=''): print(s, flush=True); L.append(s)
def done(v): say(); say(v); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
X = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0], names=['t']); X['m'] = (X.t % 86400) // 60; X = X[(X.m >= 570) & (X.m <= 959)]
t = pd.to_datetime(X.t, unit='s'); X['d'] = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(int); X = X[t.dt.weekday < 5]
n = X.groupby('d').size(); SESS = sorted(int(d) for d in n.index[n >= 200]); del X
bym = {}
for d in SESS: bym.setdefault(d // 100, []).append(d)
FIRST = {v[0] for v in bym.values()}; LAST = {v[-1] for k, v in bym.items() if k != SESS[-1] // 100}; FIRST3 = {d for v in bym.values() for d in v[:3]}
FIRST.discard(SESS[0])                                       # the cache starts mid-month
c = json.load(open(f'{ROOT}/config/abk_flags_config.json')); c.update({'wf_to': 90, 'wf_skip_news': SKIP}); json.dump(c, open(f'{OD}/NQ.json', 'w'), indent=1)
with open(f'{OD}/NQ.csv', 'w') as fo:
    rc = subprocess.run(['nice', '-n', '19', BIN, f'{OD}/NQ.json', f'{LIVE}/cache', '20100701', str(SESS[-1])], cwd=ROOT, stdout=fo, stderr=subprocess.DEVNULL).returncode
if rc != 0 or os.path.getsize(f'{OD}/NQ.csv') == 0: done(f'VERDICT: INVALID — the replay failed (exit {rc}); nothing is judged')
F = pd.read_csv(f'{OD}/NQ.csv', header=None).iloc[:, :12].copy()
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']; F['date'] = F.date.astype(int)
F['R'] = (F.pts - 0.5 - 0.25 * (F.reason == 'stop')) / (F.entry - F.stop).abs().clip(lower=0.25)
days = np.array(sorted(F.date.unique())); byday = {int(d): g.R.values for d, g in F.groupby('date')}
def mean_on(ds): v = [byday[d] for d in ds if d in byday]; return float(np.concatenate(v).mean()) if v else float('nan')
PERIODS = (('2010-18', 20100101, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20991231))
say('FLAGS ON THE FIRST SESSION OF THE MONTH — the live flag rule on NQ, net R per flag')
say(f'list: {len(F)} flags on {len(days)} flag days, {F.date.min()} → {F.date.max()} · all days net {F.R.mean():+.3f} R')
rng = np.random.default_rng(20261207); res = {}
for name, S_ in (('FIRST session of the month', FIRST), ('last session of the month (not judged)', LAST), ('first three sessions (not judged)', FIRST3)):
    fd = [int(d) for d in days if d in S_]; od = [int(d) for d in days if d not in S_]; a, b = mean_on(fd), mean_on(od)
    rnd = np.array([mean_on(rng.choice(days, len(fd), replace=False).tolist()) for _ in range(1000)]); p5, p95 = np.percentile(rnd, [5, 95]); pct = 100 * (rnd < a).mean()
    per = []
    for pn, lo, hi in PERIODS:
        x = mean_on([d for d in fd if lo <= d <= hi]); y = mean_on([d for d in od if lo <= d <= hi]); per.append((pn, x, y, sum(lo <= d <= hi for d in fd)))
    say(); say(f"{name}: {len(fd)} flag days, {sum(len(byday[d]) for d in fd)} flags · net {a:+.3f} R · other days {b:+.3f} R · random sets: 5th {p5:+.3f}, 95th {p95:+.3f}; this = {pct:.0f}th percentile")
    say('  ' + ' · '.join(f"{pn}: {x:+.3f} R on {k} days vs {y:+.3f}" for pn, x, y, k in per))
    res[name] = (a > p95 and all(x > y for _, x, y, _ in per), a < p5 and all(x < y for _, x, y, _ in per))
better, worse = res['FIRST session of the month']
say(); say(f"rule: BETTER (above the 95th percentile and above the other days in all three periods) {'yes' if better else 'no'} · WORSE (below the 5th percentile and below in all three) {'yes' if worse else 'no'}")
w = [x for x, ok in (('BETTER', better), ('WORSE — a skip-day candidate', worse)) if ok]
done(f"VERDICT: {'PASS ' + str(len(w)) + ' of 2 — ' + '; '.join(w) if w else 'FAIL 0 of 2 — the first session of the month is an ordinary flag day'}")
