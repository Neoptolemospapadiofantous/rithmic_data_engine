#!/usr/bin/env python3
"""gap_retest_filters_revalidate.py — research/preregistered/2026-11-29_gap_retest_filters_revalidate.md. Read-only research.
Six earlier-passed gap-retest filters, kept vs removed on the current walk-forward list + the plan's Lucid Pro funded book with the
gap leg filtered. Account code of pass_big_fund_small.py executed unchanged. → out/gap_retest_filters_revalidate.txt"""
import os, sys, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR)); PO = f'{PR}/out'
sys.path.insert(0, PR)
from m10_validate import days_of
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
OUT = f'{PO}/gap_retest_filters_revalidate.txt'
L = []
def say(s=''): print(s, flush=True); L.append(s)

# ---------- the gap-retest list ----------
T = pd.read_csv(f'{C}/out_filled/reports/gap_or_retest__full.wf_trades.csv'); T = T[T.stop_pts > 0].reset_index(drop=True)
G = pd.DataFrame({'date': T.date.astype(int), 'm': (T.entry_epoch.astype(np.int64) % 86400) // 60, 'dir': T.dir.astype(int),
                  'net': T.gross_pts - 0.25 - 0.50, 'stop': T.stop_pts}); G['R'] = G.net / G.stop
v = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); vd = pd.to_datetime(v.DATE, format='%m/%d/%Y')
VX = pd.Series(v.CLOSE.values.astype(float), index=(vd.dt.year * 10000 + vd.dt.month * 100 + vd.dt.day).values).sort_index(); VCH = VX.pct_change()
def prior(series, d):
    i = series.index.searchsorted(d, side='left') - 1
    return series.iloc[i] if i >= 0 else np.nan
G['vch'] = [prior(VCH, d) for d in G.date]
fomc = {int(x.strip().replace('-', '')) for x in open(f'{C}/cache/fomc.txt') if x.strip()}
D = days_of(f'{C}/cache/NQ.csv', 'NQ'); pm = {}; prev = None
for d in D:
    if prev is not None: pm[d['day']] = prev['c'][-1] - prev['o'][0]
    prev = d
G['pmove'] = [pm.get(d, np.nan) for d in G.date]
FILT = {'A1 entry before 11:00': (G.m < 660, None), 'A2 entry before 11:30': (G.m < 690, None),
        'B skip VIX rose >= 3 %': (~(G.vch >= 0.03), G.vch.notna()), 'C VIX fell >= 3 % (size 2x)': (G.vch <= -0.03, G.vch.notna()),
        'D skip FOMC days': (~G.date.isin(fomc), None), 'E rebound gap only': (G.dir * G.pmove < 0, G.pmove.notna() & (G.pmove != 0))}

# ---------- the 2026-11-27 account code, unchanged ----------
src = open(f'{PR}/pass_big_fund_small.py').read().split('BOOKS = {')[0]
ns = {'__file__': f'{PR}/pass_big_fund_small.py'}
exec(compile(src, 'pass_big_fund_small.py[account code]', 'exec'), ns)
F, OTH, flag_pts, oth_pts, pipeline, flag_days = ns['F'], ns['OTH'], ns['flag_pts'], ns['oth_pts'], ns['pipeline'], ns['flag_days']
SESS = sorted(set(F.date.astype(int)) | set().union(*[set(o.date) for o in OTH.values()]) | set(G.date))
SESS = [d for d in SESS if 20200101 <= d <= 20261105]; ns['SESS'] = SESS; ns['IDX'] = {d: i for i, d in enumerate(SESS)}
MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
SZ = {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1}
def book(gw):                                  # gw = MNQ per gap-retest trade (array aligned with G)
    tot = (flag_pts(1) * 2 * SZ['flags']).groupby(F.date.astype(int)).sum()
    for k in ('hold', 'cascade', 'weak'): tot = tot.add((oth_pts(k, 1) * 2 * SZ[k]).groupby(OTH[k].date).sum(), fill_value=0)
    tot = tot.add((G.net * 2 * gw).groupby(G.date).sum(), fill_value=0)
    return {int(d): float(u) for d, u in tot.items()}
def acct(starts, fund):
    ev = flag_days(1); rr = [pipeline(s, ev, 40.0, None, fund, 50.0) for s in starts]; n = len(rr); mo = [x[1] for x in rr if x[0]]
    return dict(p6=sum(1 for x in rr if x[0] and x[1] <= 6) / n, med=S.median(mo) if mo else float('nan'), ev=sum(x[3] for x in rr) / n)

rng = np.random.default_rng(20261130)
def pdrop(R, k):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())

say('GAP-RETEST FILTERS RE-VALIDATED — current walk-forward list + the plan\'s Lucid Pro funded book (S1, $50 evaluations)')
yrs = (pd.Timestamp(str(G.date.max())) - pd.Timestamp(str(G.date.min()))).days / 365.25
say(f'{len(G)} trades {G.date.min()} → {G.date.max()} ({len(G)/yrs:.0f} a year) · mean R {G.R.mean():+.3f} · entries by half hour: '
    + ' '.join(f'{h//60:02d}:{h%60:02d} {int(((G.m >= h) & (G.m < h + 30)).sum())}' for h in range(570, 840, 30)))
base_fund = book(np.ones(len(G))); B = {k: acct(s, base_fund) for k, s in (('main', MAIN), ('e1', ERA1), ('e2', ERA2))}
say(f'unfiltered book: paid ≤6 mo main {100*B["main"]["p6"]:.0f}% · 2021-23 {100*B["e1"]["p6"]:.0f}% · 2024-25 {100*B["e2"]["p6"]:.0f}% · median {B["main"]["med"]:.1f} mo · evaluations {B["main"]["ev"]:.2f}')
dd = G.date.values; Rv = G.R.values; P1 = dd <= 20191231; P2 = dd >= 20200101; L2 = dd >= 20241106
res = []
for name, (keep, known) in FILT.items():
    k = keep.values.astype(bool); u = np.ones(len(G), bool) if known is None else known.values.astype(bool)
    def cell(per): q = u & per; kk = k[q]; r = Rv[q]; return int(kk.sum()), int((~kk).sum()), r[kk].mean() if kk.any() else np.nan, r[~kk].mean() if (~kk).any() else np.nan, r, kk
    n1, m1, k1, r1, ra, ka = cell(P1); n2, m2, k2, r2, rb, kb = cell(P2); n3, m3, k3, r3, _, _ = cell(L2)
    gw = np.where(k & u, 2.0, 1.0) if name.startswith('C') else np.where(u & ~k, 0.0, 1.0)
    fund = book(gw); A = {kk: acct(s, fund) for kk, s in (('main', MAIN), ('e1', ERA1), ('e2', ERA2))}
    res.append(dict(nm=name, n1=n1, m1=m1, k1=k1, r1=r1, n2=n2, m2=m2, k2=k2, r2=r2, n3=n3, k3=k3, r3=r3, p1=pdrop(ra, ka), p2=pdrop(rb, kb), A=A,
                    peryr=(k & u).sum() / yrs, wk=100 * (Rv[k & u] > 0).mean(), wr=100 * (Rv[u & ~k] > 0).mean()))
run = 0.0
for rank, j in enumerate(np.argsort([r['p1'] for r in res])): run = max(run, min(1.0, (len(res) - rank) * res[j]['p1'])); res[j]['holm'] = run
say(); say('filter                      | kept/yr | P1 2011-19 kept n R  removed n R   p (Holm)   | P2 2020→ kept n R  removed n R   p     | L2 kept R removed R | win% kept/removed | book paid ≤6 mo main / 21-23 / 24-25 · median · evals | verdict')
cands = []
for r in res:
    d1, d2, d3 = r['k1'] - r['r1'], r['k2'] - r['r2'], r['k3'] - r['r3']; A = r['A']
    c1 = min(r['n1'], r['n2']) >= 30 and min(r['m1'], r['m2']) >= 20; c2 = bool(np.isfinite([d1, d2, d3]).all() and d1 > 0 and d2 > 0 and d3 > 0)
    c3 = r['holm'] <= 0.05 and r['p2'] <= 0.10
    c4 = A['main']['p6'] - B['main']['p6'] >= -0.02 and A['e1']['p6'] - B['e1']['p6'] >= -0.03 and A['e2']['p6'] - B['e2']['p6'] >= -0.03
    ok = c1 and c2 and c3 and c4
    if ok: cands.append(r['nm'])
    say(f"{r['nm']:<27} | {r['peryr']:5.0f}   | {r['n1']:>4} {r['k1']:+.3f} {r['m1']:>5} {r['r1']:+.3f}  {r['p1']:.3f} ({r['holm']:.2f}) | {r['n2']:>4} {r['k2']:+.3f} {r['m2']:>5} {r['r2']:+.3f}  {r['p2']:.3f} | "
        f"{r['k3']:+.3f} {r['r3']:+.3f}      | {r['wk']:.0f} / {r['wr']:.0f}           | {100*A['main']['p6']:.0f}% / {100*A['e1']['p6']:.0f}% / {100*A['e2']['p6']:.0f}% · {A['main']['med']:.1f} · {A['main']['ev']:.2f}"
        f"            | {'CANDIDATE' if ok else 'FAIL'} ({'ok' if c1 else 'n'} {'ok' if c2 else 'sign'} {'ok' if c3 else 'p'} {'ok' if c4 else 'book'})")
say(); say(f"VERDICT: {'PASS (' + ', '.join(cands) + ')' if cands else 'FAIL'} — {len(cands)} of {len(res)} earlier gap-retest filters hold on the current list and the Lucid funded book")
open(OUT, 'w').write('\n'.join(L) + '\n')
