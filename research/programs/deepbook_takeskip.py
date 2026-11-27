#!/usr/bin/env python3
"""Deep order-book take/skip filter on passing signals (preregistered/2026-11-03_deepbook_takeskip.md).
Read-only. Parquet ts are real UTC; converted to ET wall clock they match edge_lab labels (row L = book at end of minute L).
Feature row used for a trade = entry_epoch - 60."""
import sys, numpy as np, pandas as pd, pyarrow.parquet as pq
PQ = '/home/theone/Desktop/bot/data/parquet/'
SCR = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports/'
FAM = {
    'A_gap_or_retest': ['data/readiness/all/reports/gap_or_retest__full.wf_trades.csv'],
    'A2_hw_gor_rr075': ['data/readiness/all/reports/hw_gap_or_retest_rr075_s1__full.wf_trades.csv'],
    'B_so_cascade': ['data/readiness/reports/so_cascade__full.wf_trades.csv'],
    'C_1000_pair': [SCR + 'pdm_mom__full.wf_trades.csv', SCR + 'pdm_gap__full.wf_trades.csv'],
}
MASK = {20260304, 20260305}
NPERM = 400
rng = np.random.default_rng(20261103)


def etw(ts):  # UTC tz-aware -> ET wall-clock epoch seconds
    t = ts.dt.tz_convert('America/New_York').dt.tz_localize(None)
    return ((t - pd.Timestamp('1970-01-01')).dt.total_seconds()).astype('int64').values


def load_features():
    mc = ['ts_1m', 'bk_imbal_l5', 'bk_imbal_l10', 'bk_microprice_dev', 'bk_resilience_bid_l5', 'bk_resilience_ask_l5',
          'bk_slope_bid_l10', 'bk_slope_ask_l10', 'z60_bk_depth_total_l5', 'bk_depth_bid_l5', 'bk_depth_ask_l5']
    m = pq.read_table(PQ + 'mbo_features_1m.parquet', columns=mc).to_pandas()
    m.index = etw(m.ts_1m)
    # sign convention check: imbal_l5 should rise with (bid - ask) depth
    chk = np.corrcoef(m.bk_imbal_l5, (m.bk_depth_bid_l5 - m.bk_depth_ask_l5) / (m.bk_depth_bid_l5 + m.bk_depth_ask_l5 + 1e-9))[0, 1]
    print(f'sign check corr(bk_imbal_l5, (bid-ask)/(bid+ask) L5) = {chk:.3f}  (+ => positive = bid-heavy)')
    f = pd.DataFrame(index=m.index)
    f['imb5'] = m.bk_imbal_l5.values; f['imb10'] = m.bk_imbal_l10.values; f['micro'] = m.bk_microprice_dev.values
    s = m.bk_resilience_bid_l5 + m.bk_resilience_ask_l5
    f['res5'] = np.where(s > 0, (m.bk_resilience_bid_l5 - m.bk_resilience_ask_l5) / s.replace(0, 1), np.nan)
    s = m.bk_slope_bid_l10 + m.bk_slope_ask_l10
    f['slope10'] = np.where(s != 0, (m.bk_slope_bid_l10 - m.bk_slope_ask_l10) / s.replace(0, 1), np.nan)
    f['depthz'] = m.z60_bk_depth_total_l5.values
    del m
    f = f[~f.index.duplicated()]
    l = pq.read_table(PQ + 'lob_features_1m.parquet', columns=['ts_1m', 'cancel_ratio_30s']).to_pandas()
    l.index = etw(l.ts_1m); l = l[~l.index.duplicated()]
    t = pq.read_table(PQ + 'tick_features_1m.parquet', columns=['ts_1m', 'volume_imbalance']).to_pandas()
    t.index = etw(t.ts_1m); t = t[~t.index.duplicated()]
    return f, l.cancel_ratio_30s, t.volume_imbalance


SIGNED = {'imb5', 'imb10', 'micro', 'res5', 'slope10', 'flow'}
FEATS = ['imb5', 'imb10', 'micro', 'res5', 'slope10', 'depthz', 'cancel', 'flow']


def trades(paths, f, can, flow):
    df = pd.concat([pd.read_csv(p) for p in paths], ignore_index=True)
    df = df[(df.date >= 20230301) & (df.date <= 20260318) & ~df.date.isin(MASK)].copy()
    n0 = len(df)
    df['R'] = df.net_pts / df.stop_pts
    L = df.entry_epoch.values - 60
    for c in ['imb5', 'imb10', 'micro', 'res5', 'slope10', 'depthz']:
        df[c] = f[c].reindex(L).values
    df['cancel'] = can.reindex(L).values
    df['flow'] = flow.reindex(L).values
    for c in SIGNED:
        df[c] = df[c] * df.dir
    d = pd.to_datetime(df.date.astype(str))
    df['q'] = d.dt.year * 10 + (d.dt.month - 1) // 3 + 1
    return df.sort_values('entry_epoch').reset_index(drop=True), n0


def wf(q, x, R):
    """Walk-forward take mask over test quarters; returns (test_idx bool, take bool)."""
    qs = np.unique(q)
    test = np.zeros(len(q), bool); take = np.zeros(len(q), bool)
    for i, qq in enumerate(qs):
        if i < 4: continue
        past = (q < qq) & ~np.isnan(x); cur = (q == qq) & ~np.isnan(x)
        if past.sum() < 20 or cur.sum() == 0: continue
        thr = np.median(x[past])
        hi = x[past] >= thr
        side_hi = R[past][hi].mean() >= R[past][~hi].mean() if hi.any() and (~hi).any() else True
        test[cur] = True
        take[cur] = (x[cur] >= thr) if side_hi else (x[cur] < thr)
    return test, take


def stats(R):
    if len(R) == 0: return (0, np.nan, np.nan, np.nan)
    g = R[R > 0].sum(); l = -R[R < 0].sum()
    return (len(R), R.mean(), (R > 0).mean(), g / l if l > 0 else np.inf)


def main():
    f, can, flow = load_features()
    out = []
    P = lambda s: (print(s), out.append(s))
    summary = {}
    for fam, paths in FAM.items():
        df, n0 = trades(paths, f, can, flow)
        q = df.q.values; R = df.R.values
        P(f'\n=== {fam}: {n0} trades in 2023-03..2026-03 (masked 03-04/05); missing feature rows: ' +
          ', '.join(f'{c} {int(df[c].isna().sum())}' for c in FEATS))
        P(f'    all trades: n {len(R)} meanR {R.mean():+.3f} PF {stats(R)[3]:.2f}')
        years = None
        for c in FEATS:
            x = df[c].values.astype(float)
            test, take = wf(q, x, R)
            if test.sum() == 0: P(f'  {c:8s} no test trades'); continue
            span_days = (df.entry_epoch[test].max() - df.entry_epoch[test].min()) / 86400 / 365.25
            Rt, Rs = R[test & take], R[test & ~take]
            obs = Rt.mean() - Rs.mean()
            null = np.empty(NPERM)
            for k in range(NPERM):
                xp = x.copy()
                for qq in np.unique(q):
                    m = q == qq; xp[m] = rng.permutation(xp[m])
                t2, k2 = wf(q, xp, R)
                null[k] = R[t2 & k2].mean() - R[t2 & ~k2].mean()
            p = (np.sum(null >= obs) + 1) / (NPERM + 1)
            st, ss, sa = stats(Rt), stats(Rs), stats(R[test])
            P(f'  {c:8s} OOS n {test.sum():4d} | take n {st[0]:4d} ({st[0]/max(span_days,1e-9):.0f}/yr) R {st[1]:+.3f} win {st[2]:.0%} PF {st[3]:.2f}'
              f' | skip n {ss[0]:4d} R {ss[1]:+.3f} win {ss[2]:.0%} PF {ss[3]:.2f} | all PF {sa[3]:.2f} | diff {obs:+.3f} perm p {p:.3f}')
            summary[(fam, c)] = (obs, p)
    P('\n=== Bar: diff > 0 with p < 0.05 in >= 2 of 3 families (A, B, C; A2 shown only)')
    for c in FEATS:
        res = [summary.get((fm, c), (np.nan, 1)) for fm in ['A_gap_or_retest', 'B_so_cascade', 'C_1000_pair']]
        npass = sum(1 for o, p in res if o > 0 and p < 0.05)
        P(f'  {c:8s} ' + '  '.join(f'{o:+.3f}/p{p:.2f}' for o, p in res) + f'  -> passes {npass}/3 {"PASS" if npass >= 2 else "FAIL"}')
    open('research/programs/out/deepbook_takeskip.txt', 'w').write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
