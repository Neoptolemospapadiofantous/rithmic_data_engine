#!/usr/bin/env python3
"""eval_sizing_now.py — 2026-11-30, research/preregistered/2026-11-30_eval_sizing_now.md. Research only, read-only.
Is the LIVE Lucid Pro 50K evaluation (config/lucidpro_eval_flags_config.json: NY flags, 20 MNQ = $40/pt, ≤ 2 flags a day,
skip a flag whose stop is > 30 pts, day flatten −$1,100) sized right for the current market (NQ daily ATR ~760 in late Nov 2026
vs ~307 in October)? Variants on the same flag list (edge_lab_live flags_abkcfg_trades.csv, to 2026-11-26):
  LIVE      20 MNQ, skip stop > 30          NOSKIP20  20 MNQ, no skip (the day flatten caps the loss)
  N10       10 MNQ, no skip                 RISK1000 / RISK800 / RISK600   MNQ = floor(R / (stop × $2)), cap 20, no skip
Cost: the measured 1.82 $/MNQ round trip (0.91 pt) + 1 tick on entry + 1 tick on a stop exit. Evaluation only, one per start,
≤ 60 sessions; pass = closed balance ≥ +$3,000 (EOD trailing $2,000 floor, lock +$100, day loss capped at −$1,100) — the
day logic of prop_pipeline.run_pipeline. A coin-flip control flips each flag's side (points → −points, same cost) for 200 seeds."""
import numpy as np, pandas as pd, statistics as S
F = pd.read_csv('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['sp'] = (F.entry - F.stop).abs(); F = F.sort_values(['date', 'hhmm']).groupby('date').head(2)
COST = 0.91 + 0.25; STOPSLIP = 0.25
ROOM, TGT, LOCK, DLL = 2000.0, 3000.0, 100.0, 1100.0
sess = sorted(F.date.unique()); idx = {d: i for i, d in enumerate(sess)}
def mnq(name, sp):
    if name == 'LIVE': return 0 if sp > 30 else 20
    if name == 'NOSKIP20': return 20
    if name == 'N10': return 10
    R = float(name[4:]); return int(min(20, R // (sp * 2.0)))
VAR = ['LIVE', 'NOSKIP20', 'N10', 'RISK1000', 'RISK800', 'RISK600']
def day_usd(name, flip=None):
    out = {}
    for k, r in enumerate(F.itertuples()):
        q = mnq(name, r.sp)
        if q <= 0: continue
        g = -r.pts if (flip is not None and flip[k]) else r.pts
        net = g - COST - (STOPSLIP if r.reason == 'stop' else 0)
        out.setdefault(r.date, []).append(net * 2.0 * q)
    return out
def evaluate(days, start):
    bal, floor = 0.0, -ROOM
    for j in range(idx[start], min(len(sess), idx[start] + 60)):
        day = 0.0
        for u in days.get(sess[j], ()):
            day += u
            if day <= -DLL: day = -DLL; break
            if bal + day >= TGT: return 'pass', j - idx[start] + 1
        bal += day
        if bal <= floor: return 'fail', j - idx[start] + 1
        floor = max(floor, min(bal - ROOM, LOCK))
    return 'open', None
last = len(sess) - 60
ERAS = {'all starts': (0, 99999999), '→ 2023': (0, 20231231), '2024 → 2025-10': (20240101, 20251031), 'LATER 2025-11 →': (20251101, 99999999), 'HIGH-VOL 2026-05 →': (20260501, 99999999)}
def table(days):
    res = {d: evaluate(days, d) for d in sess[:last + 1]}
    row = {}
    for e, (lo, hi) in ERAS.items():
        st = [d for d in res if lo <= d <= hi]
        if not st: continue
        p = [res[d] for d in st]; pas = [x[1] for x in p if x[0] == 'pass']
        row[e] = (len(st), 100 * len(pas) / len(st), 100 * sum(x[0] == 'fail' for x in p) / len(st), S.median(pas) if pas else float('nan'))
    return row
rng = np.random.default_rng(20261130)
print(__doc__.split('\n')[0]); print(f'flags {len(F)} (≤ 2 a day) {sess[0]} → {sess[-1]} · starts {sess[0]} → {sess[last]} · cost {COST + 0}pt + stop slip {STOPSLIP}')
print('stop > 30 pts share by period: ' + ' · '.join(f'{e} {100 * (F[(F.date >= lo) & (F.date <= hi)].sp > 30).mean():.0f}%' for e, (lo, hi) in ERAS.items()))
for v in VAR:
    real = table(day_usd(v)); cf = [table(day_usd(v, rng.random(len(F)) < 0.5)) for _ in range(200)]
    print(f'\n== {v}')
    for e in real:
        n, pp, fp, md = real[e]; c = np.mean([t[e][1] for t in cf])
        print(f'  {e:20s} starts {n:4d} · PASS {pp:3.0f}% · FAIL {fp:3.0f}% · open {100 - pp - fp:3.0f}% · median {md:4.0f} sessions · coin flip PASS {c:3.0f}% · edge {pp - c:+4.0f}')
