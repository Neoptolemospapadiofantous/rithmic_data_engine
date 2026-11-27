#!/usr/bin/env python3
"""crypto_funding_test.py — research/preregistered/2026-11-03_crypto_funding.md. Read-only.
F1 funding-extreme fade (8 h / 24 h), F2a/F2b OI quadrant × funding (4 h), H1' (the OI quadrant with the decision price taken from the bar
that ENDS at the hour — the OI program used the bar that starts there), and maker-fill realism on H1' (limit traded through in 5 / 15 min).
Funding paid/received is charged in every read. Price: data/edge_lab/cache (bar-start epochs, ET wall clock); funding/OI: data/oi/binance."""
import sys, math, datetime as dt, numpy as np, pandas as pd
from zoneinfo import ZoneInfo
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from crypto_oi_test import load_px, ROOT
NY = ZoneInfo('America/New_York')
COST, MAKER, MK2 = 0.0012, 0.0006, 0.0004
def et_epoch(utc_series):
    w = pd.to_datetime(utc_series, utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    return ((w - pd.Timestamp('1970-01-01')) // pd.Timedelta('1s')).to_numpy(np.int64)

def build(sym):
    bars = load_px(sym)                                   # index ep (bar start), cols h l c
    ep = bars.index.to_numpy(np.int64); H = bars['h'].to_numpy(); L = bars['l'].to_numpy(); C = bars['c'].to_numpy()
    oi = pd.read_csv(f'{ROOT}/data/oi/binance/{sym}.csv')
    oi['ep'] = et_epoch(oi['time_utc']); oi = oi.drop_duplicates('ep').sort_values('ep').set_index('ep')
    fu = pd.read_csv(f'{ROOT}/data/oi/binance/{sym}_funding.csv')
    fu['ep'] = et_epoch(pd.to_datetime(fu['calc_time_ms'], unit='ms', utc=True)); fu = fu.drop_duplicates('ep').sort_values('ep')
    FE, FR = fu['ep'].to_numpy(np.int64), fu['rate'].to_numpy(float)
    lo, hi = max(oi.index.min(), ep.min(), FE.min()), min(oi.index.max(), ep.max())
    grid = np.arange((lo // 3600 + 1) * 3600, hi - 25 * 3600, 3600)
    # decision price at hour g = close of the last bar that STARTED at or before g - 60 (i.e. ended by g)
    k = np.searchsorted(ep, grid - 60, side='right') - 1
    P = np.where(k >= 0, C[np.clip(k, 0, None)], np.nan)
    O = oi['oi_coins'].reindex(oi.index.union(grid)).ffill().reindex(grid).to_numpy(float)
    return dict(sym=sym, ep=ep, H=H, L=L, C=C, grid=grid, P=P, O=O, FE=FE, FR=FR)

def fund_pnl(d, side, t0, t1):
    """funding P&L of a position held over (t0, t1): a long pays each settled rate, a short receives it."""
    a, b = np.searchsorted(d['FE'], t0, side='right'), np.searchsorted(d['FE'], t1, side='left')
    return -side * d['FR'][a:b].sum()

def year(g): return dt.datetime.fromtimestamp(int(g), dt.timezone.utc).year

def signals(d):
    grid, P, O, FE, FR = d['grid'], d['P'], d['O'], d['FE'], d['FR']
    n = len(grid); W90 = 90 * 24
    dp4 = np.full(n, np.nan); doi4 = np.full(n, np.nan)
    with np.errstate(divide='ignore', invalid='ignore'):
        dp4[4:] = P[4:] / P[:-4] - 1; doi4[4:] = O[4:] / O[:-4] - 1
    doi4[~np.isfinite(doi4)] = np.nan
    adp4, adoi4 = np.abs(dp4), np.abs(doi4)
    reads = {k: [] for k in ("H1' quadrant 4h", 'F1 funding fade 8h', 'F1 funding fade 24h', 'F2a quad not-crowded 4h', 'F2b quad vs funding 4h')}
    busy = {k: -1 for k in reads}
    h1sig = []                                            # (i, side) for the maker test
    fpos = np.searchsorted(FE, grid, side='right') - 1    # last settled print at or before each hour
    # F1 trigger hours: first hour at/after each settlement
    trig = {}
    for j in range(270, len(FE)):
        w = FR[j - 270:j]
        p95, p5 = np.percentile(w, 95), np.percentile(w, 5)
        s = -1 if FR[j] > p95 else (1 if FR[j] < p5 else 0)
        if s: trig[int(-(-FE[j] // 3600) * 3600)] = s
    gi = {int(g): i for i, g in enumerate(grid)}
    def take(key, i, side, hold):
        if i <= busy[key] or i + hold >= n or np.isnan(P[i]) or np.isnan(P[i + hold]): return False
        g = side * (P[i + hold] / P[i] - 1) + fund_pnl(d, side, grid[i], grid[i + hold])
        reads[key].append((year(grid[i]), g)); busy[key] = i + hold; return True
    for i in range(W90, n - 24):
        if np.isnan(P[i]): continue
        s1 = trig.get(int(grid[i]))
        if s1:
            take('F1 funding fade 8h', i, s1, 8); take('F1 funding fade 24h', i, s1, 24)
        w = adp4[i - W90:i]; w = w[~np.isnan(w)]
        wo = adoi4[i - W90:i]; wo = wo[~np.isnan(wo)]
        if len(w) <= 500 or len(wo) <= 500 or np.isnan(adoi4[i]) or np.isnan(adp4[i]): continue
        if not (adp4[i] >= np.percentile(w, 80) and adoi4[i] >= np.percentile(wo, 80)): continue
        up, oiu = dp4[i] > 0, doi4[i] > 0
        q, s = (('nl', 1) if oiu else ('sc', -1)) if up else (('ns', -1) if oiu else ('ll', 1))
        if take("H1' quadrant 4h", i, s, 4): h1sig.append((i, s))
        j = fpos[i]
        if j < 270: continue
        fw = FR[j - 270:j]; f = FR[j]; pct = 100 * np.mean(fw < f); med = np.median(fw)
        ok_a = {'nl': pct < 80, 'ns': pct > 20, 'll': pct <= 50, 'sc': pct >= 50}[q]
        if ok_a: take('F2a quad not-crowded 4h', i, s, 4)
        if (s == 1 and f < med) or (s == -1 and f > med): take('F2b quad vs funding 4h', i, s, 4)
    return reads, h1sig

rng = np.random.default_rng(20261103)
def line(name, rows, yrs, judge=True):
    if len(rows) < 10: print(f'  {name:28} too few ({len(rows)})'); return False
    g = np.array([r[1] for r in rows]); net = g - COST; netm = g - MAKER
    t = net.mean() / (net.std(ddof=1) / math.sqrt(len(net))); pf = net[net > 0].sum() / max(-net[net < 0].sum(), 1e-12)
    per = lambda a, b: np.mean([r[1] - COST for r in rows if a <= r[0] <= b] or [np.nan]) * 100
    ct = 100 * np.mean([(np.where(rng.random(len(g)) < .5, g, -g) - COST).mean() < net.mean() for _ in range(400)])
    nyr = len(rows) / yrs
    ok = judge and t >= 3 and pf >= 1.2 and per(2022, 2023) > 0 and per(2024, 2024) > 0 and per(2025, 2026) > 0 and ct >= 95 and nyr >= 30
    print(f'  {name:28} {nyr:6.0f}/yr gross {100*g.mean():+.3f}% net {100*net.mean():+.3f}% (maker {100*netm.mean():+.3f}%) t {t:+5.2f} PF {pf:4.2f} '
          f'| 22-23 {per(2022,2023):+.3f}% 24 {per(2024,2024):+.3f}% 25-26 {per(2025,2026):+.3f}% | rand-dir {ct:3.0f}% {"PASS" if ok else ("fail" if judge else "")}', flush=True)
    return ok

def maker(d, h1sig, hold=4):
    grid, P, ep, H, L = d['grid'], d['P'], d['ep'], d['H'], d['L']
    print(f'  maker realism on {len(h1sig)} H1\' signals (limit must trade THROUGH; cost 0.02 % x 2; funding charged)')
    allg = np.array([s * (P[i + hold] / P[i] - 1) + fund_pnl(d, s, grid[i], grid[i + hold]) for i, s in h1sig])
    print(f'    all signals at the decision price: gross {100*allg.mean():+.3f}%  net@0.04% {100*(allg-MK2).mean():+.3f}%')
    for better in (0.0, 0.0001):
        for mins in (5, 15):
            filled, missed, per_sig = [], [], []
            for (i, s), ga in zip(h1sig, allg):
                lim = P[i] * (1 - s * better)
                a = np.searchsorted(ep, grid[i]); b = np.searchsorted(ep, grid[i] + mins * 60)
                hit = (L[a:b] < lim).any() if s == 1 else (H[a:b] > lim).any()
                if hit:
                    g = s * (P[i + hold] / lim - 1) + fund_pnl(d, s, grid[i], grid[i + hold])
                    filled.append(g); per_sig.append(g - MK2)
                else:
                    missed.append(ga); per_sig.append(0.0)
            f, m, ps = np.array(filled), np.array(missed), np.array(per_sig)
            tt = ps.mean() / (ps.std(ddof=1) / math.sqrt(len(ps)))
            print(f'    limit {"at price" if better == 0 else "0.01% better"} {mins:2d} min: fill {100*len(f)/len(h1sig):5.1f}% | filled gross {100*f.mean():+.3f}% '
                  f'net {100*(f-MK2).mean():+.3f}% | missed gross {100*m.mean():+.3f}% | net per SIGNAL {100*ps.mean():+.4f}% (t {tt:+.2f})', flush=True)

if __name__ == '__main__':
    syms = sys.argv[1:] or ['BTCUSDT', 'ETHUSDT']
    res, pool = {}, {}
    for sym in syms:
        d = build(sym); reads, h1sig = signals(d)
        yrs = (d['grid'][-1] - d['grid'][90 * 24]) / (365.25 * 86400)
        print(f"\n===== {sym}: {len(d['grid'])} hours, {dt.datetime.fromtimestamp(int(d['grid'][0]), dt.timezone.utc).date()} → "
              f"{dt.datetime.fromtimestamp(int(d['grid'][-1]), dt.timezone.utc).date()}, {len(d['FE'])} funding prints")
        res[sym] = {k: line(k, rows, yrs) for k, rows in reads.items()}
        for k, rows in reads.items(): pool.setdefault(k, []).extend(rows)
        maker(d, h1sig)
        pool['_yrs'] = yrs
    if len(syms) == 2:
        print('\n===== both coins pooled (descriptive)')
        for k, rows in pool.items():
            if k != '_yrs': line(k, rows, pool['_yrs'] * 2, judge=False)
        print('\nPASS on both coins:', [k for k in res[syms[0]] if res[syms[0]][k] and res[syms[1]][k]] or 'none')
