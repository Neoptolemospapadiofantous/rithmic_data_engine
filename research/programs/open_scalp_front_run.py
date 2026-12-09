#!/usr/bin/env python3
"""open_scalp_front_run.py — research/preregistered/2026-12-09_open_scalp_front_run.md. Read-only research.
A resting buy stop at the scalp's level (in before the close confirms), small stop, ATR target, split by high / low ATR."""
import os
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/open_scalp_limit.py').read()
exec(src[:src.index("AUD = []; res =")])
OUT = f'{ROOT}/research/programs/out/open_scalp_front_run.txt'; LN.clear(); MIN = 60_000_000
cal = ep // 86400; n = len(ep); band = vw + sd
P = pd.DataFrame({'cal': cal, 'mod': mod, 'atr': atr}); w = (mod >= 569) & (mod < 600); P = P[w].copy()
P['med'] = P.groupby('mod').atr.transform(lambda x: x.rolling(20).median().shift(1)); med = np.full(n, np.nan); med[P.index.values] = P.med.values
idx = np.arange(1, n); i = idx[(mod[idx] >= 570) & (mod[idx] < 600) & (ep[idx] - ep[idx - 1] == 60)]; j = i - 1
L = np.maximum(ema[j] + atr[j], band[j])
arm = np.isfinite(L) & np.isfinite(med[j]) & (c[j] < L) & (c[j] > ema[j]) & (atr[j] > 0)
i, j, L = i[arm], j[arm], L[arm]
S = pd.DataFrame({'t0': [to_utc_us(e) for e in ep[i]], 'L': np.ceil(L / TICK) * TICK, 'atr': atr[j], 'ratio': atr[j] / med[j], 'day': cal[i], 'cl': c[i]}).sort_values('t0').reset_index(drop=True)
SK = (0.25, 0.5, 0.75, 1.0); TK = (1.5, 3.0)
def walk(px, e, R, tg):
    hs = np.flatnonzero(px <= e - R); ht = np.flatnonzero(px > e + tg); a_ = hs[0] if len(hs) else 10**9; b_ = ht[0] if len(ht) else 10**9
    if a_ == 10**9 and b_ == 10**9: return None, 0
    return ((px[a_] - e), -1) if a_ <= b_ else (tg, 1)
rows = []; armed = 0
for f in files:
    D = pd.read_csv(io.BytesIO(subprocess.run(['zstd', '-dc', f], capture_output=True).stdout), header=None, names=['k', 'ts', 'a', 'b', 'c', 'd'], dtype={'k': str})
    if D.empty: continue
    Q = D[D.k == 'Q']; Tt = D[D.k == 'T']; qts, qbid, qask = Q.ts.values, Q.a.values.astype(float), Q.c.values.astype(float); tts, tpx = Tt.ts.values, Tt.a.values.astype(float)
    if len(qts) == 0 or len(tts) == 0: continue
    for s in S[(S.t0 >= qts[0]) & (S.t0 <= qts[-1] - 32 * MIN)].itertuples():
        armed += 1; a0 = int(np.searchsorted(tts, s.t0)); a1 = int(np.searchsorted(tts, s.t0 + MIN)); hit = np.flatnonzero(tpx[a0:a1] >= s.L)
        if len(hit) == 0: continue
        k0 = a0 + hit[0]; e = tpx[k0] + TICK; tE = tts[k0]; i1 = int(np.searchsorted(tts, tE + 30 * MIN)); px = tpx[k0 + 1:i1]
        if len(px) == 0: continue
        be = qbid[int(np.searchsorted(qts, tE + 30 * MIN)) - 1]; r = {'day': s.day, 't0': s.t0, 'atr': s.atr, 'hi': s.ratio >= 1.2, 'failed': s.cl < s.L, 'slip': e - s.L}
        for sk in SK:
            R = max(TICK, math.ceil(sk * s.atr / TICK) * TICK)
            for tk in TK:
                v, kd = walk(px, e, R, math.ceil(tk * s.atr / TICK) * TICK); r[f's{sk}_t{tk}'] = (v if v is not None else be - e) - FEE; r[f's{sk}_t{tk}_k'] = kd
        # the confirmed entry on the same bar: only when it closed above L — the ask 250 ms after the close
        if not r['failed']:
            tC = s.t0 + MIN + LAT; q = int(np.searchsorted(qts, tC, side='right')) - 1; c0 = int(np.searchsorted(tts, tC, side='right')); pc = tpx[c0:int(np.searchsorted(tts, tC + 30 * MIN))]
            if q >= 0 and len(pc):
                R = math.ceil(0.5 * s.atr / TICK) * TICK; v, _ = walk(pc, qask[q], R, math.ceil(3.0 * s.atr / TICK) * TICK)
                r['conf'] = (v if v is not None else qbid[int(np.searchsorted(qts, tC + 30 * MIN)) - 1] - qask[q]) - FEE
        rows.append(r)
    del D, Q, Tt
X = pd.DataFrame(rows); X.to_csv(OUT.replace('.txt', '_trades.csv'), index=False)
def dt(v, d):
    m = v.notna(); g = v[m].groupby(d[m]).sum(); return g.mean() / (g.std(ddof=1) / math.sqrt(len(g))) if len(g) > 2 and g.std(ddof=1) > 0 else 0.0
say('# The open scalp, front-run at the breakout price — research/preregistered/2026-12-09_open_scalp_front_run.md')
say(f'armed minutes {armed:,} · triggered {len(X):,} on {X.day.nunique()} days, 2023-03 → 2026-03 · high ATR {int(X.hi.sum())} / low {int((~X.hi).sum())} · ATR14(1m) median {X.atr.median():.1f} pts')
say(f'fill: {X.slip.mean():.2f} pts above the level on average (incl. the 1 tick) · the level is crossed and the minute still closes back under it {100*X.failed.mean():.0f}% of the time')
for nm, m in (('HIGH ATR (≥ 1.2 × its usual)', X.hi), ('low ATR', ~X.hi), ('all', X.hi | True)):
    Y = X[m]; say(f'\n## {nm} — {len(Y)} trades on {Y.day.nunique()} days'); am = Y.atr.median()
    say('  stop → target    stop pts  target pts  target%  stopped%   pts a trade     t     at 2 NQ   win needed')
    for sk in SK:
        for tk in TK:
            v = Y[f's{sk}_t{tk}']; kd = Y[f's{sk}_t{tk}_k']
            say(f'  {sk:>4} × → {tk} ×   {sk*am:6.1f}    {tk*am:7.1f}    {100*(kd==1).mean():4.0f}    {100*(kd==-1).mean():5.0f}      {v.mean():+6.2f}   {dt(v, Y.day):+5.2f}   ${40*v.mean():+6.0f}     {100*(sk*am+FEE+0.25)/(sk*am+tk*am):4.0f}%')
H = X[X.hi]; v = H['s0.5_t3.0']; days = np.sort(H.day.unique()); mid = days[len(days) // 2] if len(days) else 0
h1, h2 = v[H.day < mid].mean(), v[H.day >= mid].mean(); t = dt(v, H.day)
say(f'\njudged cell (high ATR, stop 0.5 ×, target 3.0 ×): {v.mean():+.2f} pts a trade, t {t:+.2f}, n {len(v)} · first half {h1:+.2f} · second half {h2:+.2f}')
B = X[X.conf.notna()] if 'conf' in X else X.iloc[:0]
if len(B): say(f'early vs confirmed, same bars that did close above the level (n {len(B)}), stop 0.5 × / target 3.0 ×: early {B["s0.5_t3.0"].mean():+.2f} · confirmed {B.conf.mean():+.2f} · but the early entry also takes the {int(X.failed.sum())} bars that closed back under: {X[X.failed]["s0.5_t3.0"].mean():+.2f} pts each')
ok = len(v) > 30 and v.mean() > 0 and t >= 2.5 and h1 > 0 and h2 > 0
say(f'\nVERDICT: {"PASS" if ok else "FAIL"} — front-running the open scalp at the breakout price with a small stop on high-ATR minutes')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
