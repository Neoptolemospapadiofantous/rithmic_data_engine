#!/usr/bin/env python3
"""web_ideas_3.py — research/preregistered/2026-11-10_web_ideas_3.md. Read-only.
W1 crypto weekend → Monday · W2 conditional last 30 min (LETF rebalancing) · W3 0DTE-era intraday reversal · W4 quarter-hour effect."""
import numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'; OUT = f'{R}/research/programs/out'
COST = {'NQ': 0.25, 'ES': 0.10}; PV = {'NQ': 20.0, 'ES': 50.0}
rng = np.random.default_rng(11)
L = [__doc__.strip().splitlines()[0], 'cost $5/contract (NQ 0.25 pt, ES 0.10 pt); $ per 1 contract (NQ $20/pt, ES $50/pt)', '']

def load(sym):
    d = pd.read_csv(f'{R}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'],
                    dtype={'t': np.int64, 'o': np.float64, 'h': np.float64, 'l': np.float64, 'c': np.float64})
    return d.t.values, d.o.values, d.h.values, d.l.values, d.c.values

def stat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) < 2: return len(x), np.nan, np.nan
    return len(x), x.mean(), x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if x.std() > 0 else np.nan

def rth_days(t, o, h, l, c):
    """per NY date: open (09:30 bar), close (last bar ≤ 15:59), high, low, ATR14 shifted; matrix of 390 opens/closes"""
    day = t // 86400; mod = (t % 86400) // 60
    m = (mod >= 570) & (mod <= 959)
    dd = day[m]; mm = mod[m] - 570
    uniq, inv = np.unique(dd, return_inverse=True)
    O = np.full((len(uniq), 390), np.nan); C = O.copy(); H = O.copy(); Lo = O.copy()
    O[inv, mm] = o[m]; C[inv, mm] = c[m]; H[inv, mm] = h[m]; Lo[inv, mm] = l[m]
    cnt = (~np.isnan(C)).sum(1); keep = cnt >= 300
    uniq, O, C, H, Lo = uniq[keep], O[keep], C[keep], H[keep], Lo[keep]
    dopen = O[:, 0]; dclose = np.array([r[~np.isnan(r)][-1] for r in C])
    dh = np.nanmax(H, 1); dl = np.nanmin(Lo, 1)
    pc = np.r_[np.nan, dclose[:-1]]
    tr = np.maximum(dh - dl, np.maximum(np.abs(dh - pc), np.abs(dl - pc)))
    atr = pd.Series(tr).rolling(14).mean().shift(1).values
    return dict(day=uniq, O=O, C=C, open=dopen, close=dclose, prevclose=pc, atr=atr)

def year_of(day): return pd.to_datetime(day, unit='D').year.values

data = {s: load(s) for s in ('NQ', 'ES')}
D = {s: rth_days(*data[s]) for s in data}

# ───────────────────────── W1 crypto weekend → Monday ─────────────────────────
L.append('== W1 crypto weekend (BTC Fri 17:00 → Sun 17:59 ET) → NQ / ES Monday')
bt, bo, bh, bl, bc = load('BTCUSDT')
def btc_close_at(ts):   # close of the last BTC bar that STARTS before ts (its close is at or before ts)
    i = np.searchsorted(bt, ts, 'left') - 1
    return bc[i] if i >= 0 and ts - bt[i] <= 3600 else np.nan
for sym in ('NQ', 'ES'):
    t, o, h, l, c = data[sym]; dd = D[sym]; daymap = {d: i for i, d in enumerate(dd['day'])}
    rows = []
    fridays = [d for d in dd['day'] if (d + 3) % 7 == 4]
    for fr in fridays:
        su, mo = fr + 2, fr + 3
        if mo not in daymap: continue
        b0 = btc_close_at(fr * 86400 + 17 * 3600); b1 = btc_close_at(su * 86400 + 17 * 3600 + 59 * 60)
        if np.isnan(b0) or np.isnan(b1): continue
        wk = b1 / b0 - 1
        js = np.searchsorted(t, su * 86400 + 18 * 3600)
        if js >= len(t) or t[js] >= mo * 86400 + 570 * 60: continue
        sun_open = o[js]; fri_close = dd['close'][daymap[fr]]
        mi = daymap[mo]; mon_open, mon_close = dd['open'][mi], dd['close'][mi]
        rows.append((mo, wk, sun_open - fri_close, mon_close - mon_open, mon_close - sun_open, dd['atr'][mi]))
    r = pd.DataFrame(rows, columns=['mon', 'wk', 'gap', 'rth', 'sunmon', 'atr']).dropna()
    post = r.mon >= (pd.Timestamp('2022-05-09') - pd.Timestamp('1970-01-01')).days
    L.append(f'-- {sym}: {len(r)} weekends with BTC (2020-01 → ), corr(weekend BTC, gap/ATR) {np.corrcoef(r.wk, r.gap / r.atr)[0,1]:+.3f}, '
             f'corr(BTC, Monday RTH/ATR) {np.corrcoef(r.wk, r.rth / r.atr)[0,1]:+.3f}, corr(BTC, Sun18→Mon close/ATR) {np.corrcoef(r.wk, r.sunmon / r.atr)[0,1]:+.3f}')
    for k in (0.02, 0.04):
        for side, sel, sg in (('SHORT', r.wk <= -k, -1), ('LONG ', r.wk >= k, 1)):
            for out_ in ('rth', 'sunmon'):
                pnl = (sg * r[out_] - COST[sym]) * PV[sym]
                a = stat(pnl[sel & ~post]); b = stat(pnl[sel & post]); al = stat(pnl[sel])
                L.append(f'   {side} k {k:.0%} {out_:6s} | pre-2022-05: n {a[0]:3d} ${a[1]:+8.1f} t {a[2]:+5.2f} | post: n {b[0]:3d} ${b[1]:+8.1f} t {b[2]:+5.2f} | all t {al[2]:+5.2f}')
L.append('')

# ───────────────────────── W2 conditional last 30 min ─────────────────────────
L.append('== W2 15:30 → 15:59 in the direction of the day so far, conditional on size (LETF rebalancing)')
for sym in ('NQ', 'ES'):
    dd = D[sym]; yrs = year_of(dd['day'])
    p1530 = dd['O'][:, 360]; pend = dd['C'][:, 389]
    for ref_name, ref in (('vs prior close', dd['prevclose']), ('vs 09:30 open', dd['open'])):
        R_ = p1530 / ref - 1; mv = pend - p1530
        for thr in (0.0, 0.01, 0.015, 0.02):
            sel = (np.abs(R_) >= thr) & ~np.isnan(mv) & ~np.isnan(R_) & (R_ != 0)
            pnl = (np.sign(R_) * mv - COST[sym]) * PV[sym]
            cells = []
            for lo, hi in ((2010, 2019), (2020, 2026), (2025, 2026)):
                n, m_, tt = stat(pnl[sel & (yrs >= lo) & (yrs <= hi)]); cells.append(f'{lo}-{hi % 100:02d}: n {n:4d} ${m_:+8.1f} t {tt:+5.2f}')
            L.append(f'-- {sym} {ref_name:14s} |R| ≥ {thr:4.1%} | ' + ' | '.join(cells))
L.append('')

# ───────────────────────── W3 0DTE-era intraday reversal ─────────────────────────
L.append('== W3 autocorrelation of consecutive RTH blocks (returns in ATR), 2016-21 vs 0DTE era 2022-11 → 2026; fade after a 30-min move')
def blocks(dd, w):
    starts = list(range(0, 390 - w + 1, w)); B = []
    for s in starts:
        B.append(dd['C'][:, s + w - 1] - dd['O'][:, s])
    return np.array(B).T, starts   # days × blocks
def ac(B):
    x = B[:, :-1].ravel(); y = B[:, 1:].ravel(); ok = ~np.isnan(x) & ~np.isnan(y)
    return np.corrcoef(x[ok], y[ok])[0, 1] if ok.sum() > 10 else np.nan
for sym in ('NQ', 'ES'):
    dd = D[sym]; yrs = year_of(dd['day']); d0 = (pd.Timestamp('2022-11-01') - pd.Timestamp('1970-01-01')).days
    pre = (yrs >= 2016) & (yrs <= 2021); era = dd['day'] >= d0
    for w in (30, 60):
        B, starts = blocks(dd, w); Ba = B / dd['atr'][:, None]
        a0, a1 = ac(Ba[pre]), ac(Ba[era])
        ip, ie = np.where(pre)[0], np.where(era)[0]
        bs = [ac(Ba[rng.choice(ie, len(ie))]) - ac(Ba[rng.choice(ip, len(ip))]) for _ in range(400)]
        L.append(f'-- {sym} {w}-min blocks: autocorr 2016-21 {a0:+.3f}, 0DTE era {a1:+.3f}, diff {a1 - a0:+.3f} (95 % CI {np.nanpercentile(bs, 2.5):+.3f} … {np.nanpercentile(bs, 97.5):+.3f})')
        if w == 30:
            tod = []
            for k in range(len(starts) - 1):
                def one(mask):
                    x, y = Ba[mask, k], Ba[mask, k + 1]; ok = ~np.isnan(x) & ~np.isnan(y)
                    return np.corrcoef(x[ok], y[ok])[0, 1]
                hh = 570 + starts[k]; tod.append(f'{hh // 60:02d}:{hh % 60:02d} {one(pre):+.2f}/{one(era):+.2f}')
            L.append('   by block start (2016-21 / 0DTE): ' + ' · '.join(tod))
            for x in (0.15, 0.25):
                cells = []
                for nm, mask in (('2016-21', pre), ('2023-24', (yrs >= 2023) & (yrs <= 2024)), ('2025-26', yrs >= 2025), ('2023-26', yrs >= 2023)):
                    pn = []
                    for k in range(B.shape[1] - 1):
                        r0, r1 = B[mask, k], B[mask, k + 1]; a = dd['atr'][mask]
                        s = (np.abs(r0) >= x * a) & ~np.isnan(r1)
                        pn.append((-np.sign(r0[s]) * r1[s] - COST[sym]) * PV[sym])
                    n, m_, tt = stat(np.concatenate(pn)); cells.append(f'{nm}: n {n:5d} ${m_:+7.1f} t {tt:+5.2f}')
                L.append(f'   fade after |30-min move| ≥ {x} ATR, next 30 min | ' + ' | '.join(cells))
L.append('')

# ───────────────────────── W4 quarter-hour effect ─────────────────────────
L.append('== W4 quarter-hour: first minute after :00/:15/:30/:45 vs the minute (and 15 min) before; direction fitted on the first half, judged on the second')
def qh(sym, t, o, c, cost_fn):
    mod = (t % 86400) // 60
    idx = {}
    pos = np.searchsorted(t, t - 60); ok1 = (pos < len(t)) & (t[np.minimum(pos, len(t) - 1)] == t - 60)
    pos15 = np.searchsorted(t, t - 900); ok15 = (pos15 < len(t)) & (t[np.minimum(pos15, len(t) - 1)] == t - 900)
    q = (mod % 15 == 0) & ok1 & ok15
    qi = np.where(q)[0]; p1 = pos[qi]; p15 = pos15[qi]
    out = c[qi] - o[qi]; s1 = c[p1] - o[p1]; s15 = c[p1] - o[p15]
    sess = np.where((mod[qi] >= 570) & (mod[qi] <= 959), 'RTH', 'ON')
    res = {}
    for sname in (['RTH', 'ON'] if sym != 'BTC' else ['24h']):
        m = (sess == sname) if sym != 'BTC' else np.ones(len(qi), bool)
        half = np.arange(m.sum()) < m.sum() // 2
        for signame, s in (('1m', s1), ('15m', s15)):
            ss, oo, cc = s[m], out[m], cost_fn(c[qi][m])
            nz = ss != 0
            dirn = np.sign(np.corrcoef(np.sign(ss[half & nz]), oo[half & nz])[0, 1])
            g = dirn * np.sign(ss[~half & nz]) * oo[~half & nz]; nt = g - cc[~half & nz]
            n, mg, tg = stat(g); _, mn, tn = stat(nt)
            res[(sname, signame)] = (dirn, n, mg, tg, mn, tn)
    return res
cost_pts = {'NQ': lambda p: np.full(len(p), 0.25), 'ES': lambda p: np.full(len(p), 0.10), 'BTC': lambda p: 0.0004 * p}
for sym in ('NQ', 'ES', 'BTC'):
    t, o, h, l, c = (data[sym] if sym != 'BTC' else (bt, bo, bh, bl, bc))
    for (sn, sg), (dirn, n, mg, tg, mn, tn) in qh(sym, t, o, c, cost_pts[sym]).items():
        L.append(f'-- {sym:3s} {sn:3s} signal {sg:3s}: fitted {"continue" if dirn > 0 else "reverse "} | OOS n {n:7d} gross {mg:+.4f} pt t {tg:+6.2f} | net {mn:+.4f} pt t {tn:+7.2f}')
open(f'{OUT}/web_ideas_3.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
