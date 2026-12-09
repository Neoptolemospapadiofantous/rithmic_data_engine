#!/usr/bin/env python3
"""open_scalp_stop_basis.py — research/preregistered/2026-12-09_open_scalp_stop_basis.md. Read-only research.
The open scalp with the stop measured from ATR multiples, the day's ATR, or price levels. → out/open_scalp_stop_basis.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/open_scalp_limit.py').read()
exec(src[:src.index("AUD = []; res =")])
OUT = f'{ROOT}/research/programs/out/open_scalp_stop_basis.txt'; LN.clear(); MIN = 60_000_000
cal = ep // 86400; rth = (mod >= 570) & (mod < 960); g_ = A[rth].groupby(cal[rth]); RG = (g_.h.max() - g_.l.min())[g_.c.size() >= 200]
DATR = RG.rolling(14).mean().shift(1)                                    # the 14 sessions before
low5 = pd.Series(l).rolling(5).min().values
S = pd.DataFrame({'t0': [to_utc_us(e + 60) for e in ep[sig]], 'atr': atr[sig], 'close': c[sig], 'day': cal[sig], 'low1': l[sig], 'low5': low5[sig], 'ema': ema[sig],
                  'band': (vw + sd)[sig], 'datr': DATR.reindex(cal[sig]).values}).sort_values('t0').reset_index(drop=True)
STOPS = [('A075', lambda s, e: 0.75 * s.atr), ('A10', lambda s, e: 1.0 * s.atr), ('A15', lambda s, e: 1.5 * s.atr), ('A20', lambda s, e: 2.0 * s.atr),
         ('D05', lambda s, e: 0.05 * s.datr), ('D10', lambda s, e: 0.10 * s.datr),
         ('L1', lambda s, e: e - (s.low1 - TICK)), ('L5', lambda s, e: e - (s.low5 - TICK)), ('LE', lambda s, e: e - (s.ema - TICK)), ('LV', lambda s, e: e - (s.band - TICK))]
NAMES = {'A075': '0.75 × ATR(1m)', 'A10': '1.0 × ATR(1m)', 'A15': '1.5 × ATR(1m) (as it is)', 'A20': '2.0 × ATR(1m)', 'D05': '0.05 × day ATR', 'D10': '0.10 × day ATR',
         'L1': 'under the signal bar low', 'L5': 'under the 5-bar low', 'LE': 'under the EMA 20', 'LV': 'under VWAP + 1 SD'}
def walk(px, e, R, tgt_pts, bid_end):
    hs = np.flatnonzero(px <= e - R); ht = np.flatnonzero(px > e + tgt_pts)
    a_ = hs[0] if len(hs) else 10**9; b_ = ht[0] if len(ht) else 10**9
    if a_ == 10**9 and b_ == 10**9: return bid_end - e
    return (px[a_] - e) if a_ <= b_ else tgt_pts
rows = []
for f in files:
    D = pd.read_csv(io.BytesIO(subprocess.run(['zstd', '-dc', f], capture_output=True).stdout), header=None, names=['k', 'ts', 'a', 'b', 'c', 'd'], dtype={'k': str})
    if D.empty: continue
    Q = D[D.k == 'Q']; Tt = D[D.k == 'T']; qts, qbid, qask = Q.ts.values, Q.a.values.astype(float), Q.c.values.astype(float); tts, tpx = Tt.ts.values, Tt.a.values.astype(float)
    if len(qts) == 0 or len(tts) == 0: continue
    for s in S[(S.t0 >= qts[0]) & (S.t0 <= qts[-1] - 35 * MIN)].itertuples():
        tE = s.t0 + LAT; q = int(np.searchsorted(qts, tE, side='right')) - 1
        if q < 0 or tE - qts[q] > 5_000_000 or not np.isfinite(s.datr): continue
        e = qask[q]; i0 = int(np.searchsorted(tts, tE, side='right')); i1 = int(np.searchsorted(tts, tE + 30 * MIN)); px = tpx[i0:i1]
        if len(px) == 0: continue
        qe = int(np.searchsorted(qts, tE + 30 * MIN)) - 1; be = qbid[qe]; r = {'day': s.day}
        for k, fn in STOPS:
            R = math.ceil(fn(s, e) / TICK) * TICK
            if not (2.0 <= R <= 60.0): r[k + '_R'] = np.nan; r[k + '_1'] = np.nan; r[k + '_10'] = np.nan; continue
            r[k + '_R'] = R; r[k + '_1'] = walk(px, e, R, R, be) - FEE; r[k + '_10'] = walk(px, e, R, 10.0, be) - FEE
        rows.append(r)
    del D, Q, Tt
X = pd.DataFrame(rows); X.to_csv(OUT.replace('.txt', '_trades.csv'), index=False)
def dt(v, days):
    m = v.notna(); d_ = v[m].groupby(days[m]).sum(); return d_.mean() / (d_.std(ddof=1) / math.sqrt(len(d_))) if len(d_) > 2 and d_.std(ddof=1) > 0 else 0.0
say('# The open scalp: what the stop is measured from — research/preregistered/2026-12-09_open_scalp_stop_basis.md')
say(f'entries {len(X):,} on {X.day.nunique()} days, 2023-03 → 2026-03 · market entry at the ask · honest stop fills · net of the {FEE}-pt fee')
say('\n## Target = 1 R (the stop\'s own distance)')
ok = []; base = X['A15_1'] / X['A15_R']
for k, _ in STOPS:
    R = X[k + '_R']; v = X[k + '_1']; m = v.notna(); r_ = v / R; d = (r_ - base)[m]
    say(f'  {NAMES[k]:<26} stop {R.median():5.1f} pts ({R.quantile(.1):.0f}–{R.quantile(.9):.0f}) · taken {int(m.sum()):3d} ({100*m.mean():.0f}%) · win {100*(v[m]>0).mean():2.0f}% · {v[m].mean():+6.2f} pts · {r_[m].mean():+.3f} R (t {dt(r_, X.day):+.2f}) · vs as-it-is {d.mean():+.3f} R (t {dt(r_ - base, X.day):+.2f})')
    if k != 'A15' and dt(r_ - base, X.day) >= 2.8 and r_[m].mean() > 0 and dt(r_, X.day) >= 2.0: ok.append(k)
say('\n## Target = a fixed 10 points (2 NQ × 10 points = $388 after the fee)')
for k, _ in STOPS:
    R = X[k + '_R']; v = X[k + '_10']; m = v.notna(); need = 100 * (R[m].median() + FEE) / (R[m].median() + 10.0)
    say(f'  {NAMES[k]:<26} stop {R.median():5.1f} pts · taken {int(m.sum()):3d} · reaches +10 first {100*(v[m] > 9).mean():2.0f}% (break-even needs about {need:.0f}%) · {v[m].mean():+6.2f} pts a trade (t {dt(v, X.day):+.2f}) · at 2 NQ ${40*v[m].mean():+.0f} a trade · average loss {v[m][v[m] < 0].mean():.1f} pts')
say(f'\nVERDICT: {"PASS " + ", ".join(ok) if ok else "FAIL"} — a different basis for the stop (ATR multiple, day ATR or a price level) against 1.5 × ATR(1m)')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
