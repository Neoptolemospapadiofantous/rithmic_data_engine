#!/usr/bin/env python3
"""futures_oi_price.py — research/preregistered/2026-11-10_futures_oi_price.md. Read-only.
Futures open interest with price: do moves on new positions continue and moves on closing positions reverse?"""
import subprocess, glob, datetime as dt, numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{R}/research/programs/out/futures_oi_price.txt'
rng = np.random.default_rng(20261110)
COST = {'NQ': 0.25, 'ES': 0.10}
PERIODS = (('2010-19', 2010, 2019), ('2020-26', 2020, 2026), ('2025-26', 2025, 2026))
L = [__doc__.strip().splitlines()[0], '']

def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return (x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std() > 0 else np.nan

def load_oi(name):
    """open-interest records (stat_type 9) of outright contracts: NY receive time, symbol, quantity."""
    f = glob.glob(f'{DB}/{name}/*.csv.zst')[0]
    p = subprocess.Popen(['zstd', '-dc', f], stdout=subprocess.PIPE)
    parts = []
    for ch in pd.read_csv(p.stdout, usecols=['ts_recv', 'quantity', 'stat_type', 'symbol'], chunksize=2_000_000):
        ch = ch[(ch.stat_type == 9) & ~ch.symbol.astype(str).str.contains('[-:]', regex=True)]
        parts.append(ch[['ts_recv', 'quantity', 'symbol']])
    p.wait()
    d = pd.concat(parts, ignore_index=True)
    d['t'] = pd.to_datetime(d.ts_recv, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
    return d.sort_values('t').reset_index(drop=True)

def load_days(sym):
    """per session: 09:30 open, 10:30 close, 15:55 close, 15:59 close, RTH bar count (hole-filled cache)."""
    d = pd.read_csv(f'{DB}/cache_filled/{sym}.csv', header=None, usecols=[0, 1, 4], names=['t', 'o', 'c'])
    d['day'] = pd.to_datetime(d.t // 86400, unit='D'); d['m'] = (d.t % 86400) // 60
    x = d[(d.m >= 570) & (d.m <= 959)]
    g = x.groupby('day')
    def last_le(mm):
        return x[x.m <= mm].groupby('day').c.last()
    out = pd.DataFrame({'o930': x[x.m <= 575].groupby('day').o.first(), 'c1030': last_le(629), 'c1555': last_le(954),
                        'c1559': g.c.last(), 'n': g.size()})
    return out.dropna()

def third_friday(y, mth):
    d = dt.date(y, mth, 15)
    while d.weekday() != 4: d += dt.timedelta(days=1)
    return pd.Timestamp(d)

def build(sym, statname):
    oi = load_oi(statname); px = load_days(sym)
    L.append(f'== {sym}: {len(oi):,} open-interest records of outright contracts, {oi.symbol.nunique()} contracts, {oi.t.min():%Y-%m-%d} → {oi.t.max():%Y-%m-%d}; price sessions {len(px)}')
    # step 0: publication clock
    hh = oi.t.dt.hour
    for nm, a, b in (('2010-14', 2010, 2014), ('2015-19', 2015, 2019), ('2020-26', 2020, 2026)):
        s = hh[(oi.t.dt.year >= a) & (oi.t.dt.year <= b)]
        if len(s) == 0: L.append(f'   step 0 {nm}: no records'); continue
        top = (s.value_counts(normalize=True).sort_values(ascending=False).head(5) * 100).round(0)
        L.append(f'   step 0 {nm}: receive hour NY (share %): ' + ', '.join(f'{int(h):02d}h {int(v)}%' for h, v in top.items()) + f' | before 09:00: {100 * (s < 9).mean():.0f}%')
    # OI known at 09:00 of each price day: latest record per contract before the cut, stale > 5 days = 0
    days = px.index.values
    cuts = pd.to_datetime(days) + pd.Timedelta(hours=9)
    tot = np.zeros(len(days)); fresh = np.zeros(len(days), bool)
    for s_, g in oi.groupby('symbol'):
        tt = g.t.values; q = g.quantity.values.astype(float)
        k = np.searchsorted(tt, cuts.values, side='left') - 1
        ok = k >= 0
        age = np.full(len(days), np.timedelta64(10**6, 'h')); age[ok] = cuts.values[ok] - tt[k[ok]]
        use = ok & (age <= np.timedelta64(5 * 24, 'h'))
        tot[use] += q[k[use]]
        fresh |= ok & (age <= np.timedelta64(24, 'h'))
    px = px.assign(oi=tot, fresh=fresh)
    L.append(f'   sessions with an open-interest record received in the 24 h before 09:00: {100 * fresh.mean():.0f}% | total OI median {np.median(tot[tot > 0]):,.0f}')
    px['doi'] = px.oi.diff()
    px['rprev'] = (px.c1559 - px.o930).shift(1)
    px['z'] = px.doi / np.sqrt((px.doi ** 2).rolling(60).mean().shift(1))
    # drop the expiry / roll zone: 8 sessions before a quarterly third Friday … 5 sessions after
    idx = px.index; bad = np.zeros(len(px), bool)
    for y in range(2010, 2027):
        for m in (3, 6, 9, 12):
            p = idx.searchsorted(third_friday(y, m))
            bad[max(0, p - 8):min(len(px), p + 6)] = True
    px['keep'] = (~bad) & (px.n >= 200) & (px.doi != 0) & (px.rprev != 0) & px.doi.notna() & px.rprev.notna() & (px.oi > 0) & (px.oi.shift(1) > 0)
    L.append(f'   kept sessions {int(px.keep.sum())} of {len(px)} (roll zone dropped {int(bad.sum())})')
    return px

def cell_rows(px, sym, exit_col, zmin):
    k = px[px.keep & ((px.z.abs() >= zmin) if zmin > 0 else True)].copy()
    k['dir'] = np.sign(k.doi)                       # = S × sign(rprev)
    k['gross'] = 1e4 * (k[exit_col] - k.o930) / k.o930
    k['cost'] = 1e4 * COST[sym] / k.o930
    k['net'] = k.dir * k.gross - k.cost
    k['yr'] = k.index.year
    return k

def control(k, runs=1000):
    """dOI sign shuffled inside each calendar year → per-period mean net."""
    res = {p[0]: [] for p in PERIODS}
    yrs = k.yr.values; gross = k.gross.values; cost = k.cost.values; d = k.dir.values
    groups = [np.where(yrs == y)[0] for y in np.unique(yrs)]
    for _ in range(runs):
        ds = d.copy()
        for g in groups: ds[g] = rng.permutation(d[g])
        net = ds * gross - cost
        for nm, a, b in PERIODS:
            m = (yrs >= a) & (yrs <= b)
            res[nm].append(net[m].mean() if m.any() else np.nan)
    return {nm: np.array(v) for nm, v in res.items()}

print('loading…', flush=True)
P = {'NQ': build('NQ', 'nq_fut_stats'), 'ES': build('ES', 'es_fut_stats')}
L.append('')

# ── description: the four classes + baselines ──────────────────────────────────────────────────────────────────────────
L.append('== Classes (description): signed return of D on YESTERDAY\'s side, 09:30 → 15:55, gross bp')
for sym in ('NQ', 'ES'):
    k = cell_rows(P[sym], sym, 'c1555', 0); side = np.sign(k.rprev) * k.gross
    for nm, a, b in PERIODS:
        m = (k.yr >= a) & (k.yr <= b); row = []
        for un, us in (('up', 1), ('down', -1)):
            for on, os_ in (('OI up', 1), ('OI down', -1)):
                s = side[m & (np.sign(k.rprev) == us) & (np.sign(k.doi) == os_)]
                row.append(f'{un}+{on} {s.mean():+5.1f} (n {len(s)}, t {tstat(s):+4.1f})' if len(s) else f'{un}+{on} n 0')
        base = side[m]; lng = k.gross[m]
        L.append(f'   {sym} {nm}: ' + ' | '.join(row) + f' || continue yesterday {base.mean():+5.1f} (t {tstat(base):+4.1f}) · always long {lng.mean():+5.1f} (t {tstat(lng):+4.1f})')
L.append('')

# ── the four cells ─────────────────────────────────────────────────────────────────────────────────────────────────────
L.append('== Cells: direction = sign(dOI) (continue yesterday on new positions, fade it on closing positions); entry 09:30 open; net of $5')
verdicts = []
for exit_col, en in (('c1555', 'exit 15:55'), ('c1030', 'exit 10:30')):
    for zmin, zn in ((0, 'all sessions'), (1, '|z| ≥ 1')):
        k = cell_rows(P['NQ'], 'NQ', exit_col, zmin); ke = cell_rows(P['ES'], 'ES', exit_col, zmin)
        ctl = control(k); txt = []; st = {}
        for nm, a, b in PERIODS:
            x = k.net[(k.yr >= a) & (k.yr <= b)]; c = ctl[nm]
            st[nm] = (x.mean() if len(x) else np.nan, tstat(x), np.nanmedian(c), np.nanpercentile(c, 95))
            beat = 100 * np.mean(c < st[nm][0]) if len(x) else np.nan
            txt.append(f'{nm}: n {len(x)} ({len(x) / (b - a + 1):.0f}/yr) net {st[nm][0]:+5.2f} bp (t {st[nm][1]:+4.2f}) | control median {st[nm][2]:+5.2f} p95 {st[nm][3]:+5.2f} beats {beat:.0f}%')
        es_all = ke.net.mean(); es_t = tstat(ke.net)
        d, j, r = st['2010-19'], st['2020-26'], st['2025-26']
        ok = (d[0] > 0 and j[0] > 0 and r[0] > 0 and d[1] >= 3 and d[0] > d[3] and j[0] > j[2] and es_all > 0)
        why = []
        if not (d[0] > 0 and j[0] > 0 and r[0] > 0): why.append('net not > 0 in all three periods')
        if not d[1] >= 3: why.append(f'2010-19 t {d[1]:+.2f} < 3')
        if not d[0] > d[3]: why.append('not above control p95 in 2010-19')
        if not j[0] > j[2]: why.append('not above control median in 2020-26')
        if not es_all > 0: why.append('ES net ≤ 0')
        verdicts.append((f'{en}, {zn}', ok, d[1]))
        L.append(f'   {en}, {zn}')
        for t_ in txt: L.append('     NQ ' + t_)
        L.append(f'     ES 2010-26: n {len(ke)} net {es_all:+5.2f} bp (t {es_t:+4.2f})')
        L.append(f'     → {"PASS" + (" (candidate, needs forward data)" if d[1] < 3.5 else "") if ok else "fail: " + "; ".join(why)}')
npass = sum(v[1] for v in verdicts)
L.append('')
L.append(f'VERDICT (pre-registered): {"PASS" if npass else "FAIL"} ({npass}/4 cells) — ' + '; '.join(f'{n}: {"pass" if o else "fail"}' for n, o, _ in verdicts))
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
