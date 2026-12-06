#!/usr/bin/env python3
"""vxn_eval_gate.py — does a VXN (implied volatility) gate raise the Lucid Pro 50K evaluation pass rate? (2026-11-29)
Pre-registration: research/preregistered/2026-11-29_vxn_eval_gate.md.  Output: research/programs/out/vxn_eval_gate.txt
Evaluation = NY flags at 2 NQ ($40/pt), prop_pipeline.flag_days(slip=1), LUCID_PRO_50K, 60-session window per start.
The eval loop below is the evaluation branch of prop_pipeline.run_pipeline(); it is checked against run_pipeline() itself."""
import os, sys, datetime as dt, random, statistics as S
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prop_pipeline import LUCID_PRO_50K as P, lists, flag_days, run_pipeline, ROOT, PO

CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache/NQ.csv'
WIN, USD, SEEDS, TGT_PTS = 60, 40.0, 200, P['target'] / 40.0
out = []
def say(s=''): print(s); out.append(s)

# ---- data -------------------------------------------------------------------------------------------------
L = lists(live=True); FL = flag_days(L, 1); last_flag = max(FL)
B = pd.read_csv(CACHE, header=None, usecols=[0, 4], names=['t', 'c'])
B = B[B.t >= int(dt.datetime(2019, 6, 1, tzinfo=dt.timezone.utc).timestamp())]           # epochs are ET wall clock
ts = pd.to_datetime(B.t, unit='s'); mins = ts.dt.hour * 60 + ts.dt.minute
B = B.assign(d=ts.dt.strftime('%Y%m%d').astype(int))[(mins >= 570) & (mins < 960)]
rth_close = B.groupby('d').c.last()
V = pd.read_csv(f'{ROOT}/data/regime/VXN_History.csv'); V['d'] = pd.to_datetime(V.DATE, format='%m/%d/%Y').dt.strftime('%Y%m%d').astype(int)
V = V.set_index('d').CLOSE.sort_index()
all_sess = sorted(set(int(d) for d in rth_close.index) | set(FL))
sess = [d for d in all_sess if 20211101 <= d <= last_flag]
vx_dates = V.index.values
def prior_vxn(d):
    i = np.searchsorted(vx_dates, d) - 1; return float(V.iloc[i]), int(vx_dates[i])
pc_dates = np.array(sorted(rth_close.index))
def prior_close(d):
    i = np.searchsorted(pc_dates, d) - 1; return float(rth_close.loc[pc_dates[i]])
vxn = {d: prior_vxn(d)[0] for d in sess}
em = {d: prior_close(d) * vxn[d] / 100 / np.sqrt(252) for d in sess}
# trailing-252-session percentile of the prior VXN close among the 252 VXN closes before it (no look-ahead)
def pct(d):
    i = np.searchsorted(vx_dates, d) - 1; w = V.values[max(0, i - 251): i + 1]; return float((w < w[-1]).mean())
vpct = {d: pct(d) for d in sess}
starts = sess[:len(sess) - WIN + 1]
yr = lambda d: d // 10000

# ---- evaluation (eval branch of run_pipeline) ---------------------------------------------------------------
def evaluate(i0, open_day):
    bal, floor = 0.0, -P['room']
    for k in range(WIN):
        d = sess[i0 + k]; day = 0.0; hit = False
        if open_day(d):
            for p in FL.get(d, ()):
                day += p * USD
                if P['dll'] and day <= -P['dll']: day = -P['dll']; break
                if bal + day >= P['target']: hit = True; break
        bal += day
        if hit: return 'pass', k + 1
        if bal <= floor: return 'fail', k + 1
        floor = max(floor, min(bal - P['room'], P['lock']))
    return 'open', WIN

# check against run_pipeline (no gate): pass = a payout reachable 3 funded days later with budget = one fee; fail = a rebuy with budget = two fees
chk_bad = 0; nchk = 0
idx = {d: i for i, d in enumerate(sess)}
for i0 in range(0, len(starts), 7):
    st = starts[i0]; mine, kd = evaluate(i0, lambda d: True)
    winA = sess[i0: i0 + WIN + 3]; tA = {d: FL[d] for d in sess[i0: i0 + WIN] if d in FL}
    rA = run_pipeline(st, winA, {d: j for j, d in enumerate(winA)}, tA, USD, {d: 1e6 for d in winA}, fee=1.0, budget=1.0, months=24, stop_at_first=True)
    winB = sess[i0: i0 + WIN + 1]
    rB = run_pipeline(st, winB, {d: j for j, d in enumerate(winB)}, tA, USD, {}, fee=1.0, budget=2.0, months=24)
    theirs = 'pass' if rA['first'] is not None else ('fail' if rB['evals'] == 2 else 'open')
    nchk += 1; chk_bad += theirs != mine
    if theirs == 'pass':
        pd_ = dt.date(st // 10000, st // 100 % 100, st % 100) + dt.timedelta(days=round(rA['first'] * 30.4))
        pd_i = winA.index(int(pd_.strftime('%Y%m%d'))) - 3 + 1
        chk_bad += pd_i != kd
assert chk_bad == 0, f'eval loop disagrees with run_pipeline on {chk_bad} of {nchk}'

def run(open_day, start_ok=lambda d: True):
    return {st: evaluate(i0, open_day) for i0, st in enumerate(starts) if start_ok(st)}
ERAS = [('all', lambda d: True), ('early <2024', lambda d: d < 20240101), ('late 2024+', lambda d: d >= 20240101), ('2025-11+', lambda d: d >= 20251101)]
def stats(res, era):
    r = [v for st, v in res.items() if era(st)]
    if not r: return None
    n = len(r); ps = [k for o, k in r if o == 'pass']
    return dict(n=n, p=100 * len(ps) / n, f=100 * sum(o == 'fail' for o, _ in r) / n, med=S.median(ps) if ps else float('nan'))

# ---- cells ---------------------------------------------------------------------------------------------------
gT = lambda d: vpct[d] >= 1 / 3
cells = [('no gate', lambda d: True), ('G_T  VXN pct >= 1/3 (FROZEN)', gT), ('top tercile VXN pct >= 2/3', lambda d: vpct[d] >= 2 / 3)]
for k in (0.5, 1, 1.5, 2, 2.5, 3, 4): cells.append((f'EM >= {k:g} x {TGT_PTS:.0f} pts', lambda d, k=k: em[d] >= k * TGT_PTS))
res = {name: run(f) for name, f in cells}

def control(gate, seeds=SEEDS):
    """Same number of stand-aside sessions per calendar year as `gate`, at random; mean over seeds per era."""
    closed_n = {}
    for d in sess: closed_n[yr(d)] = closed_n.get(yr(d), 0) + (not gate(d))
    by_y = {}
    for d in sess: by_y.setdefault(yr(d), []).append(d)
    acc = {e: [] for e, _ in ERAS}
    for s in range(seeds):
        rng = random.Random(1000 + s); closed = set()
        for y, ds in by_y.items(): closed |= set(rng.sample(ds, closed_n[y]))
        r = run(lambda d: d not in closed)
        for e, f in ERAS: acc[e].append(stats(r, f))
    return acc

ctl_T = control(gT)
ctl_top = control(cells[2][1], 50)

say('VXN evaluation gate — Lucid Pro 50K evaluation, NY flags at 2 NQ (prop_pipeline flag_days, 1 tick slip), 60-session window')
say(f'VXN: Cboe VXN_History.csv → data/regime/VXN_History.csv (last close {int(V.index[-1])}); prior close only. Sessions {sess[0]} → {sess[-1]}, '
    f'{len(starts)} starts ({starts[0]} → {starts[-1]}). Eval loop checked against run_pipeline on {nchk} starts: 0 differences.')
say(f'EM/75 since 2021-11: min {min(em[d] for d in sess)/TGT_PTS:.2f}, median {S.median(em[d] for d in sess)/TGT_PTS:.2f}  → k <= 2 gates nothing.')
say(f'G_T stands aside on {100*sum(not gT(d) for d in sess)/len(sess):.0f}% of sessions; by year: ' +
    ', '.join(f'{y} {100*sum(not gT(d) for d in sess if yr(d)==y)/sum(1 for d in sess if yr(d)==y):.0f}%' for y in sorted({yr(d) for d in sess})))
say()
hdr = f'{"cell":34s}' + ''.join(f' | {e:>24s}' for e, _ in ERAS)
say(hdr); say(f'{"":34s}' + ' |   pass%  fail%  med d    n' * len(ERAS)); say('-' * len(hdr))
def row(name, sts): say(f'{name:34s}' + ''.join(f' | {s["p"]:6.1f} {s["f"]:6.1f} {s["med"]:5.0f} {s["n"]:5d}' if s else ' |' + ' ' * 25 for s in sts))
for name, _ in cells: row(name, [stats(res[name], f) for _, f in ERAS])
for lab, acc in (('CONTROL for G_T (200 seeds, mean)', ctl_T), ('CONTROL for top tercile (50 seeds)', ctl_top)):
    row(lab, [dict(n=a[0]['n'], p=S.mean(x['p'] for x in a), f=S.mean(x['f'] for x in a), med=S.mean(x['med'] for x in a)) for a in (acc[e] for e, _ in ERAS)])
say()
say('CONTROL for G_T — seed spread of pass % (5th / 95th pct): ' + ', '.join(
    f'{e} {np.percentile([x["p"] for x in ctl_T[e]],5):.1f}/{np.percentile([x["p"] for x in ctl_T[e]],95):.1f}' for e, _ in ERAS))
say(f'G_T rank among control seeds (share of seeds with pass % >= G_T): ' + ', '.join(
    f'{e} {100*np.mean([x["p"] >= stats(res[cells[1][0]], f)["p"] for x in ctl_T[e]]):.0f}%' for e, f in ERAS))

# START gate: start only on G_T days, trade every day; control = same number of random starts
say(); say('START gate (context): start the evaluation only on G_T days, trade every day')
allres = res['no gate']
for e, f in ERAS:
    on = [v for st, v in allres.items() if f(st) and gT(st)]; off = [v for st, v in allres.items() if f(st) and not gT(st)]
    pr = lambda r: 100 * sum(o == 'pass' for o, _ in r) / len(r) if r else float('nan')
    say(f'  {e:12s}: starts on G_T days pass {pr(on):5.1f}% (n {len(on)}) · starts on compressed days {pr(off):5.1f}% (n {len(off)}) · all {pr(on+off):5.1f}%')

# verdict
sT = {e: stats(res[cells[1][0]], f) for e, f in ERAS}; s0 = {e: stats(res['no gate'], f) for e, f in ERAS}
cT = {e: S.mean(x['p'] for x in ctl_T[e]) for e, _ in ERAS}
ok = all(sT[e]['p'] >= s0[e]['p'] + 10 and sT[e]['p'] >= cT[e] + 10 for e in ('early <2024', 'late 2024+'))
say(); say('VERDICT (frozen G_T; both eras need +10 pts vs no gate AND vs control): ' + ('PASS' if ok else 'FAIL'))
for e in ('early <2024', 'late 2024+', '2025-11+'):
    say(f'  {e:12s}: G_T {sT[e]["p"]:.1f}%  vs no gate {s0[e]["p"]:.1f}% ({sT[e]["p"]-s0[e]["p"]:+.1f})  vs control {cT[e]:.1f}% ({sT[e]["p"]-cT[e]:+.1f})')
open(f'{PO}/vxn_eval_gate.txt', 'w').write('\n'.join(out) + '\n')
