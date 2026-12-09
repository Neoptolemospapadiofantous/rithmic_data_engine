#!/usr/bin/env python3
"""open_scalp_limit.py — research/preregistered/2026-12-09_open_scalp_limit.md. Read-only research.
The 09:30-10:00 long scalp entered at market, joining the bid, or on a pullback limit — fills from trades + quotes. → out/open_scalp_limit.txt"""
import glob, math, os, subprocess, io, numpy as np, pandas as pd
from zoneinfo import ZoneInfo
from datetime import datetime, timezone
ROOT = '/home/theone/Desktop/rithmic_engine'; DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{ROOT}/research/programs/out/open_scalp_limit.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)
FEE, TICK, LAT = 0.288, 0.25, 250_000
A = pd.read_csv(f'{DB}/edge_lab_live/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['ep', 'o', 'h', 'l', 'c', 'v']).sort_values('ep').reset_index(drop=True)
A = A[A.ep >= 1672531200].reset_index(drop=True)                      # 2023 on (warm-up before 2023-03)
ep = A.ep.values; mod = (ep % 86400) // 60; tday = (ep + 6 * 3600) // 86400
o, h, l, c, v = (A[k].values.astype(float) for k in ('o', 'h', 'l', 'c', 'v')); n = len(A)
pc = np.concatenate([[c[0]], c[:-1]]); tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
atr = pd.Series(tr).rolling(14).mean().values; ema = pd.Series(c).ewm(span=20, adjust=False).mean().values
d = np.abs(np.diff(c, prepend=c[0])); eff = np.abs(c - np.concatenate([np.full(10, np.nan), c[:-10]])) / pd.Series(d).rolling(10).sum().replace(0, np.nan).values
tp = (h + l + c) / 3; pv = pd.Series(tp * v).groupby(tday).cumsum().values; vv = pd.Series(v).groupby(tday).cumsum().values
vw = pv / np.where(vv > 0, vv, np.nan); sd = np.sqrt(pd.Series((tp - vw) ** 2 * v).groupby(tday).cumsum().values / np.where(vv > 0, vv, np.nan))
rvol = v / pd.Series(v).rolling(20).mean().replace(0, np.nan).values
sig = (mod >= 570) & (mod < 600) & ((c - ema) / atr > 1) & (eff > 0.6) & ((c - vw) / sd > 1) & (rvol > 1.5) & np.isfinite(atr)
NY = ZoneInfo('America/New_York')
def to_utc_us(e):                                                     # the cache's epochs are New York wall clock
    w = datetime.fromtimestamp(int(e), timezone.utc).replace(tzinfo=None)
    return int(w.replace(tzinfo=NY).timestamp() * 1_000_000)
S = pd.DataFrame({'t0': [to_utc_us(e + 60) for e in ep[sig]], 'atr': atr[sig], 'close': c[sig], 'day': (ep[sig] // 86400)}).sort_values('t0').reset_index(drop=True)
say('# The 09:30–10:00 long scalp with limit entries — research/preregistered/2026-12-09_open_scalp_limit.md')
files = sorted(glob.glob(f'{DB}/open_ticks/*.csv.zst')); say(f'signals 2023-03 on: {len(S):,} on {S.day.nunique()} days · tick files {len(files)}')
AUD = []; res = {k: [] for k in 'MLP'}; busy = {k: 0 for k in 'MLP'}; meta = {'m_slip': [], 'stop_slip': [], 'l_missed_mkt': [], 'p_missed_mkt': []}
def exit_trade(T, i0, pe, a, t_end, qts, qbid):
    """Exit from trade index i0 (first trade after the fill). Returns (exit price, kind, exit ts)."""
    tgt = math.ceil((pe + 1.5 * a) / TICK) * TICK; stp = math.floor((pe - 1.5 * a) / TICK) * TICK
    i1 = int(np.searchsorted(T[0], t_end)); px = T[1][i0:i1]
    hit_t = np.flatnonzero(px > tgt); hit_s = np.flatnonzero(px <= stp)
    it = hit_t[0] if len(hit_t) else 10**9; is_ = hit_s[0] if len(hit_s) else 10**9
    if it == 10**9 and is_ == 10**9:
        q = int(np.searchsorted(qts, t_end)) - 1; return (qbid[q] if q >= 0 else pe), 'time', t_end
    if is_ <= it:
        ts = T[0][i0 + is_]; q = int(np.searchsorted(qts, ts, side='right')) - 1; b = min(stp, qbid[q]) if q >= 0 else stp
        meta['stop_slip'].append(stp - b); return b, 'stop', ts
    return tgt, 'target', T[0][i0 + it]
for f in files:
    lo_, hi_ = None, None
    D = pd.read_csv(io.BytesIO(subprocess.run(['zstd', '-dc', f], capture_output=True).stdout), header=None, names=['k', 'ts', 'a', 'b', 'c', 'd'], dtype={'k': str})
    if D.empty: continue
    Q = D[D.k == 'Q']; Tt = D[D.k == 'T']
    qts, qbid, qbsz, qask = Q.ts.values, Q.a.values.astype(float), Q.b.values.astype(float), Q.c.values.astype(float)
    T = (Tt.ts.values, Tt.a.values.astype(float), Tt.b.values.astype(float), Tt.c.values.astype(int))
    if len(qts) == 0 or len(T[0]) == 0: continue
    for s in S[(S.t0 >= qts[0]) & (S.t0 <= qts[-1] - 35 * 60 * 1_000_000)].itertuples():
        tE = s.t0 + LAT; q = int(np.searchsorted(qts, tE, side='right')) - 1
        if q < 0 or tE - qts[q] > 5_000_000: continue                # no fresh quote (a hole in the file)
        bid, ask, bsz = qbid[q], qask[q], qbsz[q]
        # audit (2026-12-09, founder: 'there must be a mistake'): the tape's last trade at the signal time against the 1-minute close
        _j = int(np.searchsorted(T[0], s.t0, side='right')) - 1
        AUD.append((s.t0, s.day, s.close, T[1][_j] if _j >= 0 else np.nan, (s.t0 - T[0][_j]) / 1e6 if _j >= 0 else np.nan, bid, ask, s.atr))
        a = s.atr; i0 = int(np.searchsorted(T[0], tE, side='right')); t30 = lambda t: t + 30 * 60 * 1_000_000
        # M — market
        xm, km, tm = exit_trade(T, i0, ask, a, t30(tE), qts, qbid); m_net = xm - ask - FEE
        if tE >= busy['M']: res['M'].append((s.day, m_net, km, s.t0)); busy['M'] = tm; meta['m_slip'].append(ask - s.close)
        # L — join the bid, 60 s
        if tE >= busy['L']:
            i1 = int(np.searchsorted(T[0], tE + 60_000_000)); px, sz, by = T[1][i0:i1], T[2][i0:i1], T[3][i0:i1]
            thr = np.flatnonzero(px < bid); at = np.cumsum(np.where((px == bid) & (by == 0), sz, 0.0)); qf = np.flatnonzero(at > bsz)
            k = min(thr[0] if len(thr) else 10**9, qf[0] if len(qf) else 10**9)
            if k < 10**9:
                x, kd, tx = exit_trade(T, i0 + k + 1, bid, a, t30(T[0][i0 + k]), qts, qbid); res['L'].append((s.day, x - bid - FEE, kd, s.t0)); busy['L'] = tx
            else: meta['l_missed_mkt'].append(m_net); busy['L'] = tE + 60_000_000
        # P — pullback limit 0.25 ATR below the bid, 180 s, filled only on a trade through it
        if tE >= busy['P']:
            lim = math.floor((bid - 0.25 * a) / TICK) * TICK; i1 = int(np.searchsorted(T[0], tE + 180_000_000)); thr = np.flatnonzero(T[1][i0:i1] < lim)
            if len(thr):
                k = thr[0]; x, kd, tx = exit_trade(T, i0 + k + 1, lim, a, t30(T[0][i0 + k]), qts, qbid); res['P'].append((s.day, x - lim - FEE, kd, s.t0)); busy['P'] = tx
            else: meta['p_missed_mkt'].append(m_net); busy['P'] = tE + 180_000_000
    del D, Q, Tt
pd.DataFrame(AUD, columns=['t0', 'day', 'bar_close', 'tape_last', 'tape_age_s', 'bid', 'ask', 'atr']).to_csv(OUT.replace('.txt', '_audit.csv'), index=False)
for _k in 'MLP': pd.DataFrame(res[_k], columns=['day', 'net', 'kind', 't0']).to_csv(OUT.replace('.txt', f'_trades_{_k}.csv'), index=False)
HALF = (datetime(2024, 9, 1) - datetime(1970, 1, 1)).days
def line(k, name):
    R = pd.DataFrame(res[k], columns=['day', 'net', 'kind', 't0'])
    if len(R) < 10: say(f'  {name}: n {len(R)}'); return None
    dsum = R.groupby('day').net.sum(); t = dsum.mean() / (dsum.std(ddof=1) / math.sqrt(len(dsum))) if len(dsum) > 2 else 0.0
    h1, h2 = R[R.day < HALF].net, R[R.day >= HALF].net; kinds = R.kind.value_counts(normalize=True)
    say(f'  {name}: trades {len(R):,} on {R.day.nunique()} days · net {R.net.mean():+.2f} pts (${20*R.net.mean():+.0f} a contract) · win {100*(R.net>0).mean():.0f}% · t {t:+.2f} · '
        f'halves {h1.mean():+.2f} (n {len(h1)}) / {h2.mean():+.2f} (n {len(h2)}) · exits: target {100*kinds.get("target",0):.0f}% stop {100*kinds.get("stop",0):.0f}% time {100*kinds.get("time",0):.0f}% · '
        f'at a 0.125-pt fee {R.net.mean()+FEE-0.125:+.2f}')
    return R.net.mean(), t, len(R), h1.mean() if len(h1) else float('nan'), h2.mean() if len(h2) else float('nan')
say(f'\n## Results, one position at a time, net of the {FEE}-pt fee ($5.76 a contract)')
rm = line('M', 'M  market          '); rl = line('L', 'L  join the bid    '); rp = line('P', 'P  pullback limit  ')
nm = len(res['M'])
say(f'\n## Fills')
say(f'  market entry: the ask 250 ms after the close was {np.mean(meta["m_slip"]):+.2f} pts from the signal close (median {np.median(meta["m_slip"]):+.2f})')
if meta['stop_slip']: say(f'  stop exits: filled {np.mean(meta["stop_slip"]):.2f} pts below the stop on average (median {np.median(meta["stop_slip"]):.2f}, worst {np.max(meta["stop_slip"]):.2f}), {len(meta["stop_slip"])} stops')
for k, nmn, miss in (('L', 'join the bid', 'l_missed_mkt'), ('P', 'pullback', 'p_missed_mkt')):
    tot = len(res[k]) + len(meta[miss])
    if tot: say(f'  {nmn}: filled {len(res[k])} of {tot} orders ({100*len(res[k])/tot:.0f}%) · the {len(meta[miss])} UNFILLED signals made {np.mean(meta[miss]) if meta[miss] else float("nan"):+.2f} pts each at market')
ok = False
for r, nm_ in ((rl, 'L'), (rp, 'P')):
    if r and rm and r[2] >= 300 and r[0] > 0 and r[1] >= 2.3 and r[3] > 0 and r[4] > 0 and r[0] > rm[0]: ok = True
say(f'\nVERDICT: {"PASS" if ok else "FAIL"} — the 09:30-10:00 long scalp with limit entries, fills from the tape, 2023-03 → 2026-03')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
