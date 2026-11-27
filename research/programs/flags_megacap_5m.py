#!/usr/bin/env python3
"""flags_megacap_5m.py — research/preregistered/2026-11-22_flags_megacap_5m.md. Read-only. → out/flags_megacap_5m.txt
Usage: python3 flags_megacap_5m.py <dir with flags_filled.csv>"""
import sys, glob, numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; SC = sys.argv[1]; DB = '/media/theone/381C48C51C48803C/databento_20261110'; WIN = 5
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F = pd.read_csv(f'{SC}/flags_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1); F = F[F.date >= 20180501].reset_index(drop=True)
F['R'] = (F.pts - 0.25) / (F.entry - F.stop).abs(); F['m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int); F['s'] = np.where(F.side == 'LONG', 1, -1); F['key'] = F.date * 1000 + F.m - 1
F['p'] = F.date.map(lambda d: 0 if d < 20200101 else 1 if d < 20250101 else 2); PN = ['2018-19', '2020-24', '2025-26']; MINN = [40, 40, 20]
M = pd.read_csv(glob.glob(f'{DB}/mega_1m/*.zst')[0], usecols=['ts_event', 'close', 'symbol']); t = pd.to_datetime(M.ts_event, utc=True).dt.tz_convert('America/New_York')
M['d'] = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(int); M['m'] = (t.dt.hour * 60 + t.dt.minute).astype(int); M = M[(M.m >= 570) & (M.m < 960)].sort_values(['symbol', 'd', 'm']).reset_index(drop=True)
M['key'] = M.d * 1000 + M.m; Fs = F.sort_values('key'); cnt = np.zeros(len(F)); av = np.zeros(len(F))
for sy in sorted(M.symbol.unique()):
    X = M[M.symbol == sy][['key', 'close']].sort_values('key'); A = pd.merge_asof(Fs[['key', 's']].reset_index(), X, on='key', direction='backward', tolerance=2).set_index('index')
    K = Fs[['key']].reset_index(); K['key'] -= WIN; Bq = pd.merge_asof(K.sort_values('key'), X.rename(columns={'close': 'c0'}), on='key', direction='backward', tolerance=2).set_index('index')
    d_ = (A.close - Bq.c0.reindex(A.index)) * A.s; ok = d_.notna() & ((A.index.map(F.m) - 1 - WIN) >= 570); av[A.index[ok]] += 1; cnt[A.index[ok & (d_ > 0)]] += 1
sh = np.where(av >= 6, cnt / np.maximum(av, 1), np.nan); F['g'] = [-1 if np.isnan(x) else 2 if x >= 0.75 else 0 if x <= 0.375 else 1 for x in sh]; X = F[F.g >= 0]
L = []
def say(s=''): L.append(s); print(s, flush=True)
say(__doc__.strip().splitlines()[0]); say(f'megacaps\' change over the last {WIN} minutes at the minute before entry · {len(X)} flags with ≥ 6 stocks of data · periods ' + ' | '.join(PN) + ' · R per flag (n)'); res = []
for k, nm in ((2, 'STRONG (≥ 75 % with the flag)'), (1, 'MIDDLE'), (0, 'WEAK (≤ 37.5 % with the flag)')):
    x = X[X.g == k]; o = X[X.g != k]; per = [x[x.p == p].R.mean() for p in range(3)]; oth = [o[o.p == p].R.mean() for p in range(3)]; n = [int((x.p == p).sum()) for p in range(3)]; en = all(a >= b for a, b in zip(n, MINN))
    v = 'FILTER' if en and all(q < 0 for q in per) else 'SIZE HINT' if en and all(a <= b - 0.15 for a, b in zip(per, oth)) else 'read only' if en else 'too few'; res.append(v)
    say(f'   {nm:30s} ' + ' | '.join(f'{a:+.2f} ({b})' for a, b in zip(per, n)) + f' · winners {100*(x.R>0).mean():.0f} % · the other flags ' + ' | '.join(f'{a:+.2f}' for a in oth) + f'   → {v}')
say(); say('VERDICT: ' + ' · '.join(f'{a} {b}' for a, b in zip(['STRONG', 'MIDDLE', 'WEAK'], res)) + ' → ' + ('PASS' if any(v in ('FILTER', 'SIZE HINT') for v in res) else 'FAIL'))
open(f'{ROOTP}/out/flags_megacap_5m.txt', 'w').write('\n'.join(L) + '\n')
