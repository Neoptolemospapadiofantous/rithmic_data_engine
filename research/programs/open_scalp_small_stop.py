#!/usr/bin/env python3
"""open_scalp_small_stop.py — DESCRIPTIVE, run after research/preregistered/2026-12-09_open_scalp_stop_basis.md was read
(founder 2026-12-09: 'what about going for that ATR but with small stop loss'): a small stop with a large, ATR-sized target on the
open scalp's entries. Same tape, entries, honest stop fills and fee as open_scalp_stop_basis.py. → out/open_scalp_small_stop.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/open_scalp_stop_basis.py').read()
exec(src[:src.index("STOPS = [")])
OUT = f'{ROOT}/research/programs/out/open_scalp_small_stop.txt'; LN.clear()
SK = (0.25, 0.5, 0.75, 1.0, 1.5); TK = (1.5, 2.0, 3.0, 4.5)                # stop and target in ATR14(1m) multiples
def walk(px, e, R, tgt_pts, bid_end):
    hs = np.flatnonzero(px <= e - R); ht = np.flatnonzero(px > e + tgt_pts)
    a_ = hs[0] if len(hs) else 10**9; b_ = ht[0] if len(ht) else 10**9
    if a_ == 10**9 and b_ == 10**9: return bid_end - e, 0
    return ((px[a_] - e), -1) if a_ <= b_ else (tgt_pts, 1)
rows = []
for f in files:
    D = pd.read_csv(io.BytesIO(subprocess.run(['zstd', '-dc', f], capture_output=True).stdout), header=None, names=['k', 'ts', 'a', 'b', 'c', 'd'], dtype={'k': str})
    if D.empty: continue
    Q = D[D.k == 'Q']; Tt = D[D.k == 'T']; qts, qbid, qask = Q.ts.values, Q.a.values.astype(float), Q.c.values.astype(float); tts, tpx = Tt.ts.values, Tt.a.values.astype(float)
    if len(qts) == 0 or len(tts) == 0: continue
    for s in S[(S.t0 >= qts[0]) & (S.t0 <= qts[-1] - 35 * MIN)].itertuples():
        tE = s.t0 + LAT; q = int(np.searchsorted(qts, tE, side='right')) - 1
        if q < 0 or tE - qts[q] > 5_000_000: continue
        e = qask[q]; i0 = int(np.searchsorted(tts, tE, side='right')); i1 = int(np.searchsorted(tts, tE + 30 * MIN)); px = tpx[i0:i1]
        if len(px) == 0: continue
        be = qbid[int(np.searchsorted(qts, tE + 30 * MIN)) - 1]; r = {'day': s.day, 'atr': s.atr}
        for sk in SK:
            R = max(TICK, math.ceil(sk * s.atr / TICK) * TICK)
            for tk in TK:
                v, kd = walk(px, e, R, math.ceil(tk * s.atr / TICK) * TICK, be); r[f's{sk}_t{tk}'] = v - FEE; r[f's{sk}_t{tk}_k'] = kd
        rows.append(r)
    del D, Q, Tt
X = pd.DataFrame(rows)
def dt(v):
    d_ = v.groupby(X.day).sum(); return d_.mean() / (d_.std(ddof=1) / math.sqrt(len(d_))) if len(d_) > 2 and d_.std(ddof=1) > 0 else 0.0
am = X.atr.median()
say('# The open scalp with a small stop and a large ATR-sized target — DESCRIPTIVE (founder 2026-12-09), not a registered test')
say(f'entries {len(X):,} on {X.day.nunique()} days, 2023-03 → 2026-03 · ATR14(1m) median {am:.1f} pts · net of the {FEE}-pt fee · honest stop fills · out at 30 minutes')
say('\nstop → target      stop pts  target pts   win%   stopped%   pts a trade      t    at 2 NQ    win needed')
for sk in SK:
    for tk in TK:
        v = X[f's{sk}_t{tk}']; kd = X[f's{sk}_t{tk}_k']; sp, tp_ = sk * am, tk * am
        say(f'  {sk:>4} × → {tk:>3} ×     {sp:6.1f}    {tp_:7.1f}    {100*(kd==1).mean():4.0f}    {100*(kd==-1).mean():5.0f}     {v.mean():+7.2f}    {dt(v):+5.2f}    ${40*v.mean():+6.0f}      {100*(sp+FEE)/(sp+tp_):4.0f}%')
    say('')
open(OUT, 'w').write('\n'.join(LN) + '\n')
