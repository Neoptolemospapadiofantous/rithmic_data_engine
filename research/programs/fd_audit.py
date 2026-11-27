#!/usr/bin/env python3
"""fd_audit.py — research/preregistered/2026-11-12_false_discovery_audit_and_hold.md, Part F. Read-only research.
Era stability, Harvey-Liu-Zhu t ≥ 3, Holm / BH at m = 1,106, Deflated Sharpe, White Reality Check + Hansen SPA + Romano-Wolf StepM,
PBO by CSCV over the passing set. → out/fd_audit.txt"""
import sys, itertools, numpy as np, pandas as pd
from scipy.stats import norm, skew, kurtosis
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V, daily_target_book as B, distance_from_open_tests as DT
ROOT = '/home/theone/Desktop/rithmic_engine'; REP = f'{ROOT}/data/readiness/reports'
OUT = f'{ROOT}/research/programs/out/fd_audit.txt'
READY = ['so_cascade', 'gap_or_retest', 'strong_open', 'gap_breakout', 'bdh_opt', 'flag5_trend', 'weak_day_long', 'monday_long',
         'cascade_noon', 'mom_scan_3_pb', 'bos_ema_gap', 'dir_market', 'ema_cross_vwap', 'pat_3bar', 'scalp_m1_1000',
         'es_cascade', 'es_gap_or_retest', 'es_weak_day']
FAM = {'weak_day_long': 36, 'es_weak_day': 36, 'WV': 36, 'monday_long': 65, 'flag5_trend': 198,
       'bos_ema_gap': 139, 'ema_cross_vwap': 139, 'pat_3bar': 139}          # everything else: opening drive / morning momentum = 93
M_PROGRAM = 1106; ERAS = [(2011, 2015), (2016, 2020), (2021, 2024), (2025, 2026)]
L = []
def say(s=''): L.append(s); print(s, flush=True)
def tst(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else 0.0


def build():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); days = [d['day'] for d in D if d['day'] >= 20110101]; idx = {k: i for i, k in enumerate(days)}
    X = {}; TR = {}
    for leg in READY:
        a = pd.read_csv(f'{REP}/{leg}__full.wf_trades.csv').sort_values(['date', 'entry_epoch']).groupby('date').head(1)
        pv, c = (50.0, 0.10) if leg.startswith('es_') else (20.0, 0.25)
        s = np.zeros(len(days)); tr = []
        for r in a.itertuples():
            if int(r.date) in idx: v = (r.gross_pts - c) * pv; s[idx[int(r.date)]] = v; tr.append((int(r.date), v))
        X[leg] = s; TR[leg] = tr
    E = B.entries(D)
    for leg, tp, sp in (('M10', 15.25, 30.0), ('WV', 15.25, 45.75)):
        s = np.zeros(len(days)); tr = []
        for k, (d, ev) in E.items():
            if k not in idx: continue
            e = next((x for x in ev if x[0] == leg), None)
            if e: v = B.exit_pnl(d, e[1], e[2], e[3], tp, sp); s[idx[k]] = v; tr.append((k, v))
        X[leg] = s; TR[leg] = tr
    s = np.zeros(len(days)); tr = []
    for d in D:
        if d['day'] not in idx: continue
        sd = V.side(d)[0]
        if not sd: continue
        r = DT.hold(d, sd, 30, 0.15 * d['atr'], True)
        if r is None: continue
        v = (r - 0.25) * 20; s[idx[d['day']]] = v; tr.append((d['day'], v))
    X['HOLD'] = s; TR['HOLD'] = tr
    names = list(X); return names, np.column_stack([X[k] for k in names]), np.array(days), TR


def sboot_idx(T, rng, p=0.1):
    idx = np.empty(T, int); idx[0] = rng.integers(T)
    new = rng.random(T) < p; starts = rng.integers(T, size=T)
    for t in range(1, T): idx[t] = starts[t] if new[t] else (idx[t - 1] + 1) % T
    return idx


def main():
    names, X, days, TR = build(); T, N = X.shape; rng = np.random.default_rng(31)
    say(f'False-discovery audit — {N} strategies, {T} sessions 2011-01 → {days[-1]} · daily $ per contract after $5'); say()
    # F1 / F2 / F3
    say('== F1 eras (mean $/trade, t) · F2 full-period t · F3 one-sided p')
    tfull = {}; eras_pos = {}
    for k in names:
        tr = TR[k]; v = np.array([x for _, x in tr]); tfull[k] = tst(v); parts = []; pos = 0
        for a, b in ERAS:
            e = np.array([x for dd, x in tr if a * 10000 <= dd <= b * 10000 + 1231])
            parts.append(f'{e.mean() if len(e) else 0:+7.0f} ({tst(e):+.1f})'); pos += len(e) > 0 and e.mean() > 0
        eras_pos[k] = pos
        say(f'{k:17s} n {len(v):5d}  ' + '  '.join(parts) + f'  | {pos}/4 eras + | t {tfull[k]:+.2f}  p {1 - norm.cdf(tfull[k]):.2e}')
    p = {k: 1 - norm.cdf(tfull[k]) for k in names}; order = sorted(names, key=lambda k: p[k])
    holm = {}; ok = True
    for r, k in enumerate(order):
        ok = ok and p[k] <= 0.05 / (M_PROGRAM - r); holm[k] = ok
    bh_r = max([r + 1 for r, k in enumerate(order) if p[k] <= (r + 1) * 0.10 / M_PROGRAM] or [0]); bh = {k: (r < bh_r) for r, k in enumerate(order)}
    say(f'Holm at m {M_PROGRAM} survives: {", ".join(k for k in order if holm[k]) or "none"}')
    say(f'BH q 10 % at m {M_PROGRAM} survives: {", ".join(k for k in order if bh[k]) or "none"}'); say()
    # F4 deflated Sharpe
    say('== F4 Deflated Sharpe (daily, N = family test count; trial variance = variance of daily Sharpes across the set)')
    sr = X.mean(0) / X.std(0, ddof=1); vsr = sr.var(ddof=1); g = 0.5772156649; dsr = {}
    for j, k in enumerate(names):
        n = FAM.get(k, 93); sr0 = np.sqrt(vsr) * ((1 - g) * norm.ppf(1 - 1 / n) + g * norm.ppf(1 - 1 / (n * np.e)))
        sk = skew(X[:, j]); ku = kurtosis(X[:, j], fisher=False)
        z = (sr[j] - sr0) * np.sqrt(T - 1) / np.sqrt(max(1 - sk * sr[j] + (ku - 1) / 4 * sr[j] ** 2, 1e-12)); dsr[k] = norm.cdf(z)
        say(f'{k:17s} daily SR {sr[j]:+.4f} (annual {sr[j] * np.sqrt(252):+.2f})  SR0 {sr0:.4f} (N {n})  skew {sk:+.1f} kurt {ku:.0f}  DSR {dsr[k]:.3f}')
    say()
    # F5 reality check, SPA, StepM
    say('== F5 White Reality Check / Hansen SPA / Romano-Wolf StepM (stationary bootstrap, block 10, 2,000 draws)')
    mu = X.mean(0); om = X.std(0, ddof=1); BS = 2000; MB = np.empty((BS, N))
    for b in range(BS): MB[b] = X[sboot_idx(T, rng)].mean(0)
    rc_stat = np.sqrt(T) * mu.max(); rc_null = np.sqrt(T) * (MB - mu).max(1); say(f'Reality Check p {np.mean(rc_null >= rc_stat):.4f}')
    tstat = np.sqrt(T) * mu / om; thr = -np.sqrt(om ** 2 * 2 * np.log(np.log(T)) / T)
    cent = MB - np.where(mu >= thr, mu, 0.0); spa_null = (np.sqrt(T) * cent / om).max(1).clip(min=0)
    say(f'Hansen SPA p {np.mean(spa_null >= max(tstat.max(), 0)):.4f}')
    rem = list(range(N)); rej = set(); Z = np.sqrt(T) * (MB - mu) / om
    while rem:
        c = np.percentile(Z[:, rem].max(1), 95); new = [j for j in rem if tstat[j] > c]
        if not new: break
        rej |= set(new); rem = [j for j in rem if j not in new]
    step = {k: (j in rej) for j, k in enumerate(names)}
    say(f'StepM 5 % survives: {", ".join(k for k in names if step[k]) or "none"}'); say()
    # F6 PBO
    S = 16; blocks = np.array_split(np.arange(T), S); bs_sum = np.array([X[b].sum(0) for b in blocks]); bs_sq = np.array([(X[b] ** 2).sum(0) for b in blocks])
    bn = np.array([len(b) for b in blocks]); logits = []
    for comb in itertools.combinations(range(S), S // 2):
        ins = np.zeros(S, bool); ins[list(comb)] = True
        def shp(m):
            n = bn[m].sum(); s1 = bs_sum[m].sum(0); s2 = bs_sq[m].sum(0); mu_ = s1 / n; return mu_ / np.sqrt(np.maximum(s2 / n - mu_ ** 2, 1e-12))
        si, so = shp(ins), shp(~ins); best = int(np.argmax(si)); w = (so < so[best]).sum() + 1
        w = w / (N + 1); logits.append(np.log(w / (1 - w)))
    pbo = float(np.mean(np.array(logits) <= 0))
    say(f'== F6 PBO by CSCV (S 16, {len(logits)} splits, pick the best in-sample Sharpe): PBO {pbo:.3f}'); say()
    say('== VERDICT (KEEP = all four of F2 t ≥ 3, F4 DSR ≥ 0.95, F5 StepM, ≥ 3/4 eras positive; WATCH = 2-3; DROP = 0-1)')
    for k in sorted(names, key=lambda k: -tfull[k]):
        flags = [tfull[k] >= 3, dsr[k] >= 0.95, step[k], eras_pos[k] >= 3]; n = sum(flags)
        v = 'KEEP' if n == 4 else 'WATCH' if n >= 2 else 'DROP'
        say(f'{k:17s} {v:5s}  t≥3 {"y" if flags[0] else "n"}  DSR {"y" if flags[1] else "n"}  StepM {"y" if flags[2] else "n"}  eras {eras_pos[k]}/4'
            f'  | Holm(m 1,106) {"y" if holm[k] else "n"}  BH {"y" if bh[k] else "n"}')
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
