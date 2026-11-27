#!/usr/bin/env python3
"""final_audit_decay.py — check H of research/preregistered/2026-11-04_final_audit.md. Read-only.
Edge decay per leg from the full-history walk-forward trades: yearly mean net R, OLS slope (t), halves, 2023-26 vs 2011-22, trades/yr."""
import csv, math, sys, statistics as st
COL = 'gross_pts' if '--gross' in sys.argv else 'net_pts'   # --gross: before cost (cost is fixed pts, so it shrinks in R as NQ's range grew)
R = 'data/readiness/reports'; A = 'data/readiness/all/reports'
LEGS = [('10:00 pair: momentum', f'{A}/pdm_mom__full.wf_trades.csv'), ('10:00 pair: gap', f'{A}/pdm_gap__full.wf_trades.csv'),
        ('strong-open cascade', f'{R}/so_cascade__full.wf_trades.csv'), ('weak-day long', f'{R}/weak_day_long__full.wf_trades.csv'),
        ('gap retest 0.75R (funded)', f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv'), ('monday long', f'{R}/monday_long__full.wf_trades.csv'),
        ('ES cascade', f'{R}/es_cascade__full.wf_trades.csv'), ('strong open', f'{R}/strong_open__full.wf_trades.csv'),
        ('gap or retest 2R', f'{R}/gap_or_retest__full.wf_trades.csv'), ('gap breakout', f'{R}/gap_breakout__full.wf_trades.csv'),
        ('bdh_opt', f'{R}/bdh_opt__full.wf_trades.csv'), ('flag5 trend', f'{R}/flag5_trend__full.wf_trades.csv')]
def tstat(x): return st.mean(x) / (st.stdev(x) / math.sqrt(len(x))) if len(x) > 2 and st.stdev(x) > 0 else float('nan')
print(f'{COL} R per trade (net_pts / stop_pts; no-stop legs / 0.5 ATR) — yearly means, slope per year (t), halves, 2023-26 vs 2011-22\n')
for name, f in LEGS:
    rows = list(csv.DictReader(open(f)))
    T = []
    for r in rows:
        sp = float(r['stop_pts']); den = sp if sp > 0 else 0.5 * float(r['atr'])
        T.append((int(r['date']), float(r[COL]) / den))
    T.sort(); yrs = {}
    for d, x in T: yrs.setdefault(d // 10000, []).append(x)
    Y = sorted(y for y in yrs if len(yrs[y]) >= 5)   # partial first/last years kept if ≥ 5 trades
    xs = Y; ys = [st.mean(yrs[y]) for y in Y]; mx, my = st.mean(xs), st.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs); b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    res = [y - (my + b * (x - mx)) for x, y in zip(xs, ys)]; se = math.sqrt(sum(e * e for e in res) / (len(xs) - 2) / sxx); tb = b / se
    h = len(T) // 2; h1 = [x for _, x in T[:h]]; h2 = [x for _, x in T[h:]]
    old = [x for d, x in T if d < 20230101]; new = [x for d, x in T if d >= 20230101]
    mo, mn = st.mean(old), st.mean(new)
    verdict = 'DECAYS' if (b < 0 and tb <= -2) or (mo > 0 and mn < 0.5 * mo) else 'FADING' if (b < 0 and tb <= -1) else 'STABLE'
    print(f'{name:26} n {len(T):5d}  slope {b:+.4f} R/yr (t {tb:+.2f})  1st half {st.mean(h1):+.3f} 2nd {st.mean(h2):+.3f}  '
          f'2011-22 {mo:+.3f} (t {tstat(old):+.1f}) 2023-26 {mn:+.3f} (t {tstat(new):+.1f}, n {len(new)})  → {verdict}')
    print('    ' + ' '.join(f'{y % 100:02d}:{st.mean(yrs[y]):+.2f}/{len(yrs[y])}' for y in sorted(yrs)))
