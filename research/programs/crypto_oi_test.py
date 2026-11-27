#!/usr/bin/env python3
"""crypto_oi_test.py — research/preregistered/2026-11-03_crypto_open_interest.md. Read-only.
Binance 5-min OI (UTC) × 1-min price cache (ET wall clock) → H1 quadrant, H2 flush, H3 crowding, H4 taker extreme."""
import sys, math, datetime as dt, numpy as np, pandas as pd
from zoneinfo import ZoneInfo
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261103)
NY = ZoneInfo('America/New_York')
def load_px(sym, cols=(0, 2, 3, 4)):
    """1-min price cache, ET wall-clock epochs. ETH has only ETHLOG.csv (= 10000 × ln price, same rows) → exp(x / 1e4)."""
    import os
    names = {0: 'ep', 1: 'o', 2: 'h', 3: 'l', 4: 'c'}
    f = f'{ROOT}/data/edge_lab/cache/{sym}.csv'
    if os.path.exists(f):
        d = pd.read_csv(f, header=None, usecols=list(cols), names=[names[c] for c in cols])
    else:
        d = pd.read_csv(f"{ROOT}/data/edge_lab/cache/{sym.replace('USDT', 'LOG')}.csv", header=None, usecols=list(cols), names=[names[c] for c in cols])
        for c in d.columns[1:]: d[c] = np.exp(d[c] / 1e4)
    return d.drop_duplicates('ep').set_index('ep')
def run(sym):
    oi = pd.read_csv(f'{ROOT}/data/oi/binance/{sym}.csv')
    t_utc = pd.to_datetime(oi['time_utc'], utc=True)
    et_wall = t_utc.dt.tz_convert(NY).dt.tz_localize(None)
    oi['ep'] = (et_wall - pd.Timestamp('1970-01-01')) // pd.Timedelta('1s')
    oi = oi.drop_duplicates('ep').sort_values('ep').set_index('ep')
    px = load_px(sym)['c']
    # hourly grid (ET wall clock epochs on the hour) — last known values at or before each hour
    lo, hi = max(oi.index.min(), px.index.min()), min(oi.index.max(), px.index.max())
    grid = np.arange((lo // 3600 + 1) * 3600, hi, 3600)
    P = px.reindex(px.index.union(grid)).ffill().reindex(grid).to_numpy()
    O = oi['oi_coins'].reindex(oi.index.union(grid)).ffill().reindex(grid).to_numpy(float)
    TT = oi['toptrader_ls_sum'].reindex(oi.index.union(grid)).ffill().reindex(grid).to_numpy(float) if 'toptrader_ls_sum' in oi else np.full(len(grid), np.nan)
    TK5 = oi['taker_ls_vol'].astype(float)
    TK = TK5.rolling(12, min_periods=6).mean().reindex(oi.index.union(grid)).ffill().reindex(grid).to_numpy(float)
    yr = np.array([dt.datetime.utcfromtimestamp(int(g)).year for g in grid])
    n = len(grid); W90 = 90 * 24
    def trailing_pct(x, q, i):
        w = x[max(0, i - W90):i]; w = w[~np.isnan(w)]
        return np.percentile(w, q) if len(w) > 500 else np.nan
    sig = {k: [] for k in ('H1 quadrant 4h', 'H2 flush 4h', 'H2 flush 12h', 'H3 crowding 12h', 'H4 taker fade 4h')}
    quad = {q: [] for q in ('new longs → long', 'new shorts → short', 'short covering → short', 'long liquidation → long')}
    dp4 = np.full(n, np.nan); doi4 = np.full(n, np.nan); doi1 = np.full(n, np.nan); dp1 = np.full(n, np.nan)
    dp4[4:] = P[4:] / P[:-4] - 1; doi4[4:] = O[4:] / O[:-4] - 1; doi1[1:] = O[1:] / O[:-1] - 1; dp1[1:] = P[1:] / P[:-1] - 1
    adp4, adoi4 = np.abs(dp4), np.abs(doi4)
    busy = {k: -1 for k in sig}
    for i in range(W90, n - 12):
        if np.isnan(P[i]): continue
        def take(key, side, hold, extra=None):
            if i <= busy[key] or i + hold >= n or np.isnan(P[i + hold]): return
            g = side * (P[i + hold] / P[i] - 1)
            sig[key].append((yr[i], g, i)); busy[key] = i + hold
            if extra: quad[extra].append((yr[i], g, i))
        # H1
        if i % 1 == 0:
            p80, o80 = trailing_pct(adp4, 80, i), trailing_pct(adoi4, 80, i)
            if not np.isnan(p80) and adp4[i] >= p80 and adoi4[i] >= o80:
                up, oiu = dp4[i] > 0, doi4[i] > 0
                q, s = (('new longs → long', 1) if oiu else ('short covering → short', -1)) if up else (('new shorts → short', -1) if oiu else ('long liquidation → long', 1))
                take('H1 quadrant 4h', s, 4, q)
        # H2
        p1 = trailing_pct(doi1, 1, i)
        if not np.isnan(p1) and doi1[i] <= p1 and dp1[i] != 0:
            take('H2 flush 4h', -np.sign(dp1[i]), 4); take('H2 flush 12h', -np.sign(dp1[i]), 12)
        # H3
        w = TT[max(0, i - 30 * 24):i]; w = w[~np.isnan(w)]
        if len(w) > 300 and not np.isnan(TT[i]):
            z = (TT[i] - w.mean()) / (w.std() + 1e-12)
            if z >= 2: take('H3 crowding 12h', -1, 12)
            elif z <= -2: take('H3 crowding 12h', 1, 12)
        # H4
        if not np.isnan(TK[i]):
            hi2, lo2 = trailing_pct(TK, 98, i), trailing_pct(TK, 2, i)
            if not np.isnan(hi2):
                if TK[i] >= hi2: take('H4 taker fade 4h', -1, 4)
                elif TK[i] <= lo2: take('H4 taker fade 4h', 1, 4)
    yrs = (grid[-1] - grid[W90]) / (365.25 * 86400)
    print(f'\n===== {sym}: {n} hours, {dt.datetime.utcfromtimestamp(int(grid[0])).date()} → {dt.datetime.utcfromtimestamp(int(grid[-1])).date()}')
    out = {}
    def line(name, rows, judge):
        if len(rows) < 10: print(f'  {name:28} too few ({len(rows)})'); return False
        g = np.array([r[1] for r in rows]); net = g - 0.0012; netm = g - 0.0006
        t = net.mean() / (net.std(ddof=1) / math.sqrt(len(net))); pf = net[net > 0].sum() / max(-net[net < 0].sum(), 1e-12)
        per = lambda a, b: np.mean([r[1] - 0.0012 for r in rows if a <= r[0] <= b] or [np.nan]) * 100
        ct = 100 * np.mean([(np.where(rng.random(len(g)) < .5, g, -g) - 0.0012).mean() < net.mean() for _ in range(400)])
        nyr = len(rows) / yrs
        ok = judge and t >= 3 and pf >= 1.2 and per(2022, 2023) > 0 and per(2024, 2024) > 0 and per(2025, 2026) > 0 and ct >= 95 and nyr >= 30
        print(f'  {name:28} {nyr:6.0f}/yr gross {100*g.mean():+.3f}% net {100*net.mean():+.3f}% (maker {100*netm.mean():+.3f}%) t {t:+5.2f} PF {pf:4.2f} '
              f'| 22-23 {per(2022,2023):+.3f}% 24 {per(2024,2024):+.3f}% 25-26 {per(2025,2026):+.3f}% | rand-dir {ct:3.0f}% {"PASS" if ok else ("fail" if judge else "")}', flush=True)
        return ok
    for k, rows in sig.items(): out[k] = line(k, rows, True)
    for q, rows in quad.items(): line('   ' + q, rows, False)
    return out
if __name__ == '__main__':
    res = {s: run(s) for s in (sys.argv[1:] or ['BTCUSDT', 'ETHUSDT'])}
    if len(res) == 2:
        both = [k for k in res['BTCUSDT'] if res['BTCUSDT'][k] and res['ETHUSDT'].get(k)]
        print('\nPASS on both coins:', both or 'none')
