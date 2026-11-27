#!/usr/bin/env python3
"""flags_agree_1030_confirm.py — research/preregistered/2026-11-22_flags_agree_1030_confirm.md. Read-only. → out/flags_agree_1030_confirm.txt
Usage: python3 flags_agree_1030_confirm.py <dir with flags_filled.csv>"""
import sys, numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; SC = sys.argv[1]; DB = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
def load(fn):
    B = pd.read_csv(f'{DB}/{fn}', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c']); t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute
    return B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
N = load('NQ.csv'); DAY = {d: g[['m', 'o', 'h', 'l', 'c']].values for d, g in N.groupby('d') if len(g) >= 350}; E = load('ES.csv'); EO = E.groupby('d').o.first(); EC = E[E.m <= 629].groupby('d').c.last()
rng = []; agree = {}; trend = {}
for d in sorted(DAY):
    g = DAY[d]; A = np.mean(rng[-14:]) if len(rng) >= 14 else None; r = g[:, 2].max() - g[:, 3].min(); rng.append(r)
    if not A or d not in EO.index or d not in EC.index: continue
    i = int(np.searchsorted(g[:, 0], 630)) - 1; net = g[i, 4] - g[0, 1]; s = np.sign(net); agree[d] = bool(abs(net) >= 0.25 * A and (EC[d] - EO[d]) * s > 0)
    n2 = g[-1, 4] - g[0, 1]; cl = (g[-1, 4] - g[:, 3].min()) / r if r > 0 else .5; trend[d] = abs(n2) >= 0.6 * r and ((n2 > 0 and cl >= 0.8) or (n2 < 0 and cl <= 0.2))
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F = pd.read_csv(f'{SC}/flags_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1); F['R'] = (F.pts - 0.25) / (F.entry - F.stop).abs(); F['m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int)
F = F[(F.m >= 630) & F.date.isin(agree)].copy(); F['a'] = F.date.map(agree); A_ = pd.Series(agree); T_ = pd.Series(trend)
L = []
def say(s=''): L.append(s); print(s, flush=True)
def blk(nm, lo, hi):
    X = F[(F.date >= lo) & (F.date <= hi)]; a = X[X.a].R; o = X[~X.a].R; dd = A_[(A_.index >= lo) & (A_.index <= hi)]; tt = T_.reindex(dd.index)
    se = np.sqrt(a.var(ddof=1) / len(a) + o.var(ddof=1) / len(o)); say(f'   {nm}: AGREE2 days {a.mean():+.2f} R (n {len(a)}, winners {100*(a>0).mean():.0f} %) · other days {o.mean():+.2f} R (n {len(o)}, winners {100*(o>0).mean():.0f} %) · difference {a.mean()-o.mean():+.2f} R (t {(a.mean()-o.mean())/se:+.1f}) · AGREE2 on {100*dd.mean():.0f} % of days, TREND day after AGREE2 {100*tt[dd.values].mean():.0f} % vs all {100*tt.mean():.0f} %')
    return a.mean() - o.mean(), len(a)
say(__doc__.strip().splitlines()[0]); say('flags entered at 10:30 or later · AGREE2 at 10:30 = NQ ≥ 0.25 ATR14 from its open and ES on the same side of its open'); say()
d, n = blk('CONFIRM 2010-07 → 2018-04', 20100101, 20180430); ok = d >= 0.15 and n >= 30
blk('reported 2018-05 → 2019', 20180501, 20191231); blk('reported 2020-24', 20200101, 20241231); blk('reported 2025-26', 20250101, 20261231)
say(); say(f'VERDICT: confirmation {"PASS" if ok else "FAIL"} (difference {d:+.2f} R, {n} AGREE2 flags; needs ≥ +0.15 R and ≥ 30) → {"PASS" if ok else "FAIL"}')
open(f'{ROOTP}/out/flags_agree_1030_confirm.txt', 'w').write('\n'.join(L) + '\n')
