#!/usr/bin/env python3
"""path_to_300.py — research/preregistered/2026-11-11_path_to_300.md. Read-only research.
Founder: "combine ideas strategies and lets get to 300 a day". Every validated leg on its own (sub-)account in parallel; mixes weighted
on 2011-19 only; judged 2020-24 and 2025-26; the size that makes $300 a day and what it costs. → out/path_to_300.txt"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V, daily_target_book as B
ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/path_to_300.txt'
EL = ['so_cascade', 'gap_or_retest', 'strong_open', 'gap_breakout', 'bdh_opt', 'flag5_trend', 'weak_day_long', 'monday_long',
      'cascade_noon', 'mom_scan_3_pb']
L = []
def say(s=''): L.append(s); print(s, flush=True)


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ')
    days = [d['day'] for d in D if d['day'] >= 20110101]; idx = {k: i for i, k in enumerate(days)}
    M = {}
    for leg in EL:
        a = pd.read_csv(f'{ROOT}/data/readiness/reports/{leg}__full.wf_trades.csv').sort_values(['date', 'entry_epoch'])
        a = a.groupby('date').head(1)                                   # one trade per leg per day
        s = np.zeros(len(days))
        for r in a.itertuples():
            if int(r.date) in idx: s[idx[int(r.date)]] = (r.gross_pts - 0.25) * 20
        M[leg] = s
    E = B.entries(D)
    for leg, tp, sp in (('M10', 15.25, 30.0), ('WV', 15.25, 45.75)):
        s = np.zeros(len(days))
        for k, (d, ev) in E.items():
            if k not in idx: continue
            e = next((x for x in ev if x[0] == leg), None)
            if e: s[idx[k]] = B.exit_pnl(d, e[1], e[2], e[3], tp, sp)
        M[leg] = s
    legs = list(M); X = np.column_stack([M[k] for k in legs]); dk = np.array(days)
    fit = dk <= 20191231; jud = (dk >= 20200101) & (dk <= 20241231); rec = dk >= 20250101
    say(f'path to $300/day — {len(legs)} legs, {len(days)} sessions 2011-26, $ per 1 NQ per leg, legs in parallel')
    say('leg              fit mean   t   | judge mean   t  | recent mean | trades/yr')
    for j, k in enumerate(legs):
        f, g, r = X[fit, j], X[jud, j], X[rec, j]
        tt = lambda v: v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if v.std() > 0 else 0
        say(f'{k:15s} {f.mean():+8.1f} {tt(f):+5.2f} | {g.mean():+8.1f} {tt(g):+5.2f} | {r.mean():+8.1f} | {(X[:, j] != 0).sum() / 15.9:5.0f}')
    C = np.corrcoef(X[fit].T)
    off = C[~np.eye(len(legs), dtype=bool)]
    say(f'daily correlation between legs (2011-19): median {np.median(off):+.2f}, range {off.min():+.2f} .. {off.max():+.2f}')
    sd = X[fit].std(axis=0); mu = X[fit].mean(axis=0)
    tfit = mu / (sd / np.sqrt(fit.sum()))
    W = {'P0 equal (1 NQ each)': np.ones(len(legs)),
         'P1 equal risk': (1 / sd) * sd.mean()}
    cov = np.cov(X[fit].T) + np.eye(len(legs)) * 1e-6
    w = np.linalg.solve(cov, mu); w = np.clip(w, 0, None); w = w / w.sum() * W['P1 equal risk'].sum() if w.sum() > 0 else W['P1 equal risk']
    W['P2 max-Sharpe (fit), 50 % shrunk'] = 0.5 * w + 0.5 * W['P1 equal risk']
    W['P3 equal risk, fit t ≥ 2 only'] = np.where(tfit >= 2, W['P1 equal risk'], 0)
    for name, w in W.items():
        p = X @ w
        say(f'== {name}: weights ' + ', '.join(f'{k} {x:.2f}' for k, x in zip(legs, w) if x > 0))
        for lab, m in (('2011-19 fit', fit), ('2020-24 judge', jud), ('2025-26 recent', rec)):
            v = p[m]; eq = np.cumsum(v); dd = float((np.maximum.accumulate(eq) - eq).max())
            sh = v.mean() / v.std() * np.sqrt(252) if v.std() > 0 else 0
            say(f'   {lab:14s}: {v.mean():+7.1f} $/day sd {v.std():6.0f} Sharpe {sh:4.2f} green {100 * (v > 0).mean():4.1f}% '
                f'(of traded {100 * (v > 0).sum() / max((v != 0).sum(), 1):4.1f}%) worst {v.min():+7,.0f} maxDD {dd:8,.0f}')
        g = p[jud]
        if g.mean() <= 0: say('   judge mean ≤ 0 → no $300 scale'); continue
        k = 300 / g.mean(); q = p * k
        res = []
        for lab, m in (('2011-19', fit), ('2020-24', jud), ('2025-26', rec)):
            v = q[m]; eq = np.cumsum(v); dd = float((np.maximum.accumulate(eq) - eq).max())
            mo = pd.Series(v, index=pd.to_datetime([str(x) for x in dk[m]])).resample('ME').sum()
            res.append((lab, v.mean(), dd, v.min(), 100 * (mo < 0).mean()))
        say(f'   SCALE ×{k:.2f} for $300/day in 2020-24 (= {k * w.sum():.1f} NQ in total across legs):')
        for lab, mean, dd, worst, lm in res:
            say(f'      {lab}: {mean:+7.0f} $/day · max DD {dd:9,.0f} · worst day {worst:+8,.0f} · losing months {lm:4.1f}%')
        q20 = q[dk >= 20200101]
        for N in (1, 3, 5):
            x = q20 / N; ok = 0; tot = 0
            for s in range(len(x) - 20):
                eq = pk = 0.0; tot += 1
                for i in range(20):
                    eq += x[s + i]; pk = max(pk, eq)
                    if eq >= 3000: ok += 1; break
                    if pk - eq >= 2000: break
            say(f'      split over {N} account(s): each +$3,000 before −$2,000 within 20 sessions {100 * ok / tot:4.1f}%')
        usable = res[1][4] <= 30 and res[2][1] > 0 and res[0][1] > 0
        say(f'   verdict: {"USABLE" if usable else "not usable"} · capital needed ≈ max DD × 1.5 = ${1.5 * max(r[2] for r in res):,.0f}')
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
