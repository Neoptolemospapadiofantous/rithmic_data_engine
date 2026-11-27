#!/usr/bin/env python3
"""megacap_lead_auction.py — research/preregistered/2026-11-11_megacap_lead_auction.md. Read-only.
Part C: do the megacap stocks lead NQ at minutes? Part D: does their opening / closing auction imbalance say where NQ goes?"""
import subprocess, glob, numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{R}/research/programs/out/megacap_lead_auction.txt'
rng = np.random.default_rng(20261111)
COST = {'NQ': 0.25, 'ES': 0.10}; M0, M1 = 570, 959; NC = M1 - M0 + 1
ER = (('DISCOVERY 2018-21', 20180501, 20211231), ('JUDGE 2022-26', 20220101, 20261231), ('2025-26', 20250101, 20261231))
L = [__doc__.strip().splitlines()[0], '']
def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else np.nan
def zread(name, usecols):
    f = glob.glob(f'{DB}/{name}/*.csv.zst')[0]; p = subprocess.Popen(['zstd', '-dc', f], stdout=subprocess.PIPE)
    head = pd.read_csv(f, nrows=0, compression='zstd').columns.tolist(); use = [c for c in usecols if c in head]
    parts = [ch for ch in pd.read_csv(p.stdout, usecols=use, chunksize=2_000_000, dtype={'symbol': str})]; p.wait()
    return pd.concat(parts, ignore_index=True), head
def ny(s): return pd.to_datetime(s, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)

# ── NQ / ES grids ───────────────────────────────────────────────────────────────────────────────────────────────────────
def fut(sym):
    d = pd.read_csv(f'{DB}/cache_filled/{sym}.csv', header=None, usecols=[0, 1, 4], names=['t', 'o', 'c'])
    d = d[d.t >= 1525132800]; d['day'] = (pd.to_datetime(d.t // 86400, unit='D').dt.strftime('%Y%m%d')).astype(int); d['m'] = (d.t % 86400) // 60
    d = d[(d.m >= M0) & (d.m <= M1)]; days = np.unique(d.day.values); di = np.searchsorted(days, d.day.values)
    C = np.full((len(days), NC), np.nan); O = np.full((len(days), NC), np.nan); C[di, d.m.values - M0] = d.c.values; O[di, d.m.values - M0] = d.o.values
    n = (~np.isnan(C)).sum(1); keep = n >= 350
    return days[keep], pd.DataFrame(C[keep]).ffill(axis=1).values, O[keep]
FUT = {s: fut(s) for s in ('NQ', 'ES')}
days = FUT['NQ'][0]; NQ = FUT['NQ'][1]

# ── Part C ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
print('megacap bars…', flush=True)
b, head = zread('mega_1m', ['ts_event', 'close', 'symbol'])
t = ny(b.ts_event); b['day'] = t.dt.strftime('%Y%m%d').astype(int); b['m'] = t.dt.hour * 60 + t.dt.minute
b = b[(b.m >= M0) & (b.m <= M1) & b.day.isin(days)]
names = sorted(b.symbol.unique()); LR = []
for s in names:
    x = b[b.symbol == s]; di = np.searchsorted(days, x.day.values); G = np.full((len(days), NC), np.nan); G[di, x.m.values - M0] = x.close.values
    G = pd.DataFrame(G).ffill(axis=1).values; LR.append(np.log(G))
LR = np.array(LR)                                                  # names × days × minutes (log price)
have = (~np.isnan(LR[:, :, 60])).sum(0)
L.append(f'== Part C: megacap basket {names}; sessions {len(days)}; median names per session {int(np.median(have))} (min {int(have.min())})')
lnq = np.log(NQ)
def ret(Lg, k):                                                    # k-minute log return ending at each minute, bp
    out = np.full(Lg.shape, np.nan); out[..., k:] = 1e4 * (Lg[..., k:] - Lg[..., :-k]); return out
def mc_ret(k): return np.nanmean(ret(LR, k), axis=0)
def cl_ols(y, X, g):
    X = np.column_stack([np.ones(len(y))] + X); b_, *_ = np.linalg.lstsq(X, y, rcond=None); u = y - X @ b_
    Xi = np.linalg.inv(X.T @ X); df = pd.DataFrame(X * u[:, None]); S = df.groupby(g).sum().values; V = Xi @ (S.T @ S) @ Xi
    return b_, b_ / np.sqrt(np.diag(V))
L.append('   (a) NQ next-h return (bp) on the basket\'s last-L return and NQ\'s own last-L return; coefficient on the basket (day-clustered t)')
dayix = np.repeat(np.arange(len(days))[:, None], NC, 1)
for Lk in (1, 5):
    mc = mc_ret(Lk); own = ret(lnq, Lk)
    for h in (1, 5):
        fwd = np.full(lnq.shape, np.nan); fwd[:, :-h] = 1e4 * (lnq[:, h:] - lnq[:, :-h]); row = []
        cols = np.arange(5, NC - h - 4, h)
        for nm, lo, hi in ER:
            dm = (days >= lo) & (days <= hi); y = fwd[dm][:, cols].ravel(); x1 = mc[dm][:, cols].ravel(); x2 = own[dm][:, cols].ravel(); g = dayix[dm][:, cols].ravel()
            ok = ~(np.isnan(y) | np.isnan(x1) | np.isnan(x2)); bb, tt = cl_ols(y[ok], [x1[ok], x2[ok]], g[ok])
            row.append(f'{nm}: {bb[1]:+.3f} (t {tt[1]:+5.1f})')
        L.append(f'     L {Lk} h {h:2d} | ' + ' | '.join(row))
L.append('   (b) trade: basket 5-min return − NQ 5-min return ≥ 2 sd of its clock bucket → NQ in that direction; net of $5 (bp)')
Dv = mc_ret(5) - ret(lnq, 5)
bucket = (np.arange(NC) // 30)
ms = np.full((len(days), bucket.max() + 1), np.nan)
for k in range(bucket.max() + 1): ms[:, k] = np.nanmean(Dv[:, bucket == k] ** 2, axis=1)
sd = np.sqrt(pd.DataFrame(ms).rolling(20, min_periods=15).mean().shift(1).values)[:, bucket]
okC = False
for hold in (5, 15):
    tr = []
    for j in range(len(days)):
        i = 5
        while i <= 355:
            v = Dv[j, i]
            if not np.isnan(v) and not np.isnan(sd[j, i]) and sd[j, i] > 0 and abs(v) >= 2 * sd[j, i] and i + hold < NC:
                s = np.sign(v); e = NQ[j, i]; x = NQ[j, i + hold]; tr.append((j, i, s, 1e4 * (s * (x - e) - COST['NQ']) / e)); i += hold
            else: i += 1
    T = pd.DataFrame(tr, columns=['j', 'i', 's', 'net']); T['day'] = days[T.j.values]; row = []; st = {}
    for nm, lo, hi in ER:
        x = T[(T.day >= lo) & (T.day <= hi)]; runs = []
        for _ in range(200):
            ri = rng.integers(5, 356, len(x)); e = NQ[x.j.values, ri]; xx = NQ[x.j.values, np.minimum(ri + hold, NC - 1)]
            runs.append(np.nanmean(1e4 * (x.s.values * (xx - e) - COST['NQ']) / e))
        runs = np.array(runs); st[nm] = (x.net.mean(), tstat(x.net), np.nanmedian(runs), np.nanpercentile(runs, 95))
        row.append(f'{nm}: n {len(x)} net {x.net.mean():+5.2f} (t {tstat(x.net):+5.2f}) control median {np.nanmedian(runs):+5.2f} p95 {np.nanpercentile(runs, 95):+5.2f}')
    a, bq, c_ = st[ER[0][0]], st[ER[1][0]], st[ER[2][0]]
    ok = a[0] > 0 and bq[0] > 0 and c_[0] > 0 and a[1] >= 3 and a[0] > a[3] and bq[0] > bq[2]; okC |= ok
    L.append(f'     hold {hold:2d} min | ' + ' | '.join(row) + f' → {"pass" if ok else "fail"}')
L.append(f'   VERDICT C: {"PASS" if okC else "FAIL"}'); L.append('')
del b, LR

# ── Part D ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
print('imbalance…', flush=True)
im, head = zread('mega_imbalance', ['ts_recv', 'ts_event', 'symbol', 'ref_price', 'paired_qty', 'total_imbalance_qty', 'side', 'auction_type'])
L.append(f'== Part D: auction imbalance messages {len(im):,}; columns in the file: {head}')
tcol = 'ts_recv' if 'ts_recv' in im.columns else 'ts_event'
t = ny(im[tcol]); im['day'] = t.dt.strftime('%Y%m%d').astype(int); im['sec'] = t.dt.hour * 3600 + t.dt.minute * 60 + t.dt.second + t.dt.microsecond / 1e6
im['yr'] = im.day // 10000
if 'auction_type' in im.columns:
    for era, a, b_ in (('2018-21', 2018, 2021), ('2022-26', 2022, 2026)):
        x = im[(im.yr >= a) & (im.yr <= b_)]
        L.append(f'   step 0 {era}: ' + ' ; '.join(f'type {k}: {len(g):,} msgs, first {g.sec.min() / 3600:.3f} h, median {g.sec.median() / 3600:.3f} h' for k, g in x.groupby('auction_type')))
sgn = im.side.map({'B': 1, 'A': -1, 'S': -1}).fillna(0).values
im['sd'] = sgn * im.total_imbalance_qty.astype(float) * im.ref_price.astype(float); im['pd'] = im.paired_qty.astype(float) * im.ref_price.astype(float)
def signal(lo_s, cut_s, typ):
    x = im[(im.sec >= lo_s) & (im.sec < cut_s)]
    if 'auction_type' in x.columns and x.auction_type.isin(typ).any(): x = x[x.auction_type.isin(typ)]
    x = x.sort_values('sec').groupby(['day', 'symbol']).last(); g = x.groupby('day')
    s = (g.sd.sum() / g.pd.sum().replace(0, np.nan))[g.size() >= 5]; return s.dropna()
S_open = signal(9 * 3600, 9 * 3600 + 29 * 60 + 30, ['O']); S_close = signal(15 * 3600 + 50 * 60, 15 * 3600 + 50 * 60 + 30, ['C'])
L.append(f'   sessions with a signal: open {len(S_open)}, close {len(S_close)}; share with a buy imbalance: open {100 * (S_open > 0).mean():.0f}%, close {100 * (S_close > 0).mean():.0f}%')
def cell(label, S, e_col, x_col, big=False):
    out = {}; txt = []
    if big:
        thr = S[(S.index >= ER[0][1]) & (S.index <= ER[0][2])].abs().median(); S = S[S.abs() >= thr]
    for sym in ('NQ', 'ES'):
        dd, C, O = FUT[sym]; ix = {d_: i for i, d_ in enumerate(dd)}; rows = []
        for d_, s in S.items():
            i = ix.get(d_)
            if i is None or s == 0: continue
            e = O[i, e_col] if not np.isnan(O[i, e_col]) else C[i, e_col]; x = C[i, x_col]
            if np.isnan(e) or np.isnan(x): continue
            rows.append((d_, np.sign(s), 1e4 * (x - e) / e, 1e4 * COST[sym] / e))
        T = pd.DataFrame(rows, columns=['day', 's', 'g', 'c']); T['net'] = T.s * T.g - T.c; T['yr'] = T.day // 10000
        for nm, lo, hi in ER:
            x = T[(T.day >= lo) & (T.day <= hi)]; runs = []
            if sym == 'NQ':
                for _ in range(1000):
                    s2 = x.s.values.copy()
                    for y_ in np.unique(x.yr): i_ = np.where(x.yr.values == y_)[0]; s2[i_] = rng.permutation(s2[i_])
                    runs.append((s2 * x.g.values - x.c.values).mean() if len(x) else np.nan)
                runs = np.array(runs); out[nm] = (x.net.mean(), tstat(x.net), np.nanmedian(runs), np.nanpercentile(runs, 95))
                txt.append(f'NQ {nm}: n {len(x)} net {x.net.mean():+5.2f} bp (t {tstat(x.net):+5.2f}) control median {out[nm][2]:+5.2f} p95 {out[nm][3]:+5.2f}')
            else: txt.append(f'ES {nm}: {x.net.mean():+5.2f} (t {tstat(x.net):+4.1f})')
    a, b_, c_ = out[ER[0][0]], out[ER[1][0]], out[ER[2][0]]
    ok = a[0] > 0 and b_[0] > 0 and c_[0] > 0 and a[1] >= 3 and b_[1] >= 2 and a[0] > a[3] and b_[0] > b_[2]
    L.append(f'   {label}: ' + ' | '.join(txt) + f' → {"PASS" if ok else "FAIL"}'); return ok
d1 = cell('D1 open imbalance → NQ 09:30 → 09:59', S_open, 0, 29)
d2 = cell('D2 close imbalance → NQ 15:51 → 15:59', S_close, 15 * 60 + 51 - M0, NC - 1)
d3 = cell('D3 close, large imbalances only', S_close, 15 * 60 + 51 - M0, NC - 1, big=True)
L.append('')
L.append(f'VERDICT (pre-registered, 4 cells): C {"PASS" if okC else "FAIL"} · D1 {"PASS" if d1 else "FAIL"} · D2 {"PASS" if d2 else "FAIL"} · D3 {"PASS" if d3 else "FAIL"}  ⇒  {sum([okC, d1, d2, d3])}/4')
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
