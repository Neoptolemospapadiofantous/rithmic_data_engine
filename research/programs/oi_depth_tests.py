#!/usr/bin/env python3
"""oi_depth_tests.py — research/preregistered/2026-11-12_oi_depth_tests.md. Read-only research.
O1 open-interest class as a gate on the 10:00 hold, O2/O3 open-interest class as a day direction, D1 top-of-book depth gate.
→ out/oi_depth_tests.txt"""
import sys, glob, subprocess, numpy as np, pandas as pd
from datetime import date, timedelta
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V
ROOT = '/home/theone/Desktop/rithmic_engine'; DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{ROOT}/research/programs/out/oi_depth_tests.txt'
L = []
def say(s=''): L.append(s); print(s, flush=True)
def tst(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else 0.0
def zcsv(name, cols):
    f = glob.glob(f'{DB}/{name}/*.zst')[0]; p = subprocess.Popen(['zstd', '-dc', f], stdout=subprocess.PIPE)
    out = [ch for ch in pd.read_csv(p.stdout, usecols=cols, chunksize=3_000_000, dtype={'symbol': str})]; p.wait(); return pd.concat(out)
def ny(s): return pd.to_datetime(s, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)


def roll_window(d):
    y, m = d // 10000, d // 100 % 100; dd = date(y, m, d % 100)
    for mo in (3, 6, 9, 12):
        for yy in (y - 1, y, y + 1):
            f = date(yy, mo, 15); f += timedelta(days=(4 - f.weekday()) % 7)          # third Friday
            if f - timedelta(days=11) <= dd <= f + timedelta(days=3): return True     # roll Thursday (−8) − 3 … + 3
    return False


def oi_series(days):
    s = zcsv('nq_fut_stats', ['ts_recv', 'stat_type', 'quantity', 'symbol'])
    s = s[(s.stat_type == 9) & ~s.symbol.str.contains('-')].copy(); s['t'] = ny(s.ts_recv); s = s.sort_values('t')
    out = {}; last = {}; it = iter(s.itertuples()); row = next(it, None)
    for d in days:
        cut = pd.Timestamp(str(d)) + pd.Timedelta(hours=9, minutes=30)
        while row is not None and row.t < cut:
            last[row.symbol] = (row.t, float(row.quantity)); row = next(it, None)
        out[d] = sum(q for t, q in last.values() if (cut - t).days <= 5)
    return out


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); days = [d['day'] for d in D]
    say('Open interest + depth tests — research/preregistered/2026-11-12_oi_depth_tests.md'); say()
    toi = oi_series(days); cls = {}
    for n in range(2, len(D)):
        d = D[n]['day']
        if roll_window(d): continue
        doi = toi[d] - toi[days[n - 1]]; dp = D[n - 1]['c'][-1] - D[n - 2]['c'][-1]
        if doi == 0 or dp == 0 or toi[days[n - 1]] == 0: continue
        cls[d] = ('NEW LONGS' if dp > 0 and doi > 0 else 'SHORT COVERING' if dp > 0 else 'NEW SHORTS' if doi > 0 else 'LONG LIQUIDATION', doi)
    say(f'sessions with an OI class (roll windows excluded): {len(cls)}')
    h = pd.read_csv(f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'); h = h[h.stop_pts > 0].copy()
    h['R'] = h.net_pts / h.stop_pts; h = h[h.date.isin(cls)].copy()
    h['agree'] = [(c == 'NEW LONGS' and s > 0) or (c == 'NEW SHORTS' and s < 0) for c, s in zip(h.date.map(lambda d: cls[d][0]), h.dir)]
    say('== O1 OI gate on the 10:00 hold'); ok = True
    for lab, a, z in (('2011-19', 20110101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)):
        m = (h.date >= a) & (h.date <= z); x, y = h.R[m & h.agree], h.R[m & ~h.agree]
        say(f'  {lab}: agree {len(x):3d} {x.mean():+.3f}R | rest {len(y):3d} {y.mean():+.3f}R'); ok = ok and x.mean() > y.mean()
    rng = np.random.default_rng(71); gap = h.R[h.agree].mean() - h.R[~h.agree].mean(); c = []
    for _ in range(1000):
        sh = rng.permutation(h.agree.values); c.append(h.R[sh].mean() - h.R[~sh].mean())
    p95 = np.percentile(c, 95); ok = ok and h.agree.mean() >= 0.25 and gap > p95
    say(f'  agree share {100 * h.agree.mean():.0f}%, gap {gap:+.3f}R vs shuffled p95 {p95:+.3f} → O1 {"PASS" if ok else "FAIL"}'); say()
    # O2 / O3
    dm = {d['day']: d for d in D}; ent = {}
    for d0, (c0, doi) in cls.items():
        d = dm[d0]; k = np.flatnonzero(d['mm'] == 1); e = np.flatnonzero(d['mm'] >= 385)
        if len(k) and len(e): ent[d0] = (d['o'][int(k[0])], d['c'][int(e[0])])
    say('== description: next session 09:31 → 15:55, long, per class ($ per NQ after $5)')
    for c0 in ('NEW LONGS', 'SHORT COVERING', 'NEW SHORTS', 'LONG LIQUIDATION'):
        parts = []
        for lab, a, z in (('2011-19', 20110101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)):
            v = [((ent[d][1] - ent[d][0]) - 0.25) * 20 for d, (cc, _) in cls.items() if cc == c0 and d in ent and a <= d <= z]
            parts.append(f'{lab} n {len(v):4d} {np.mean(v):+7.1f} (t {tst(v):+.1f})')
        say(f'  {c0:17s} ' + ' | '.join(parts))
    say()
    q80 = pd.Series({d: abs(v) for d, (_, v) in cls.items()}).sort_index().rolling(250, min_periods=120).quantile(0.8).shift(1)
    for name, filt in (('O2 all new-money days', lambda d: True), ('O3 big |ΔOI| (≥ trailing 80th pct)', lambda d: abs(cls[d][1]) >= q80.get(d, np.inf))):
        res = [(d, (((ent[d][1] - ent[d][0]) * (1 if c0 == 'NEW LONGS' else -1)) - 0.25) * 20) for d, (c0, _) in cls.items()
               if c0 in ('NEW LONGS', 'NEW SHORTS') and d in ent and filt(d)]
        ok = True; parts = []
        for lab, a, z in (('2011-19', 20110101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)):
            v = [x for d, x in res if a <= d <= z]; parts.append(f'{lab} n {len(v):4d} {np.mean(v):+7.1f} t {tst(v):+.2f}')
            ok = ok and np.mean(v) > 0 and (tst(v) >= 2 if lab != '2025-26' else True)
        jd = [d for d, _ in res if 20200101 <= d <= 20241231]
        coin = [np.mean([((ent[d][1] - ent[d][0]) * rng.choice([1, -1]) - 0.25) * 20 for d in jd]) for _ in range(200)]
        jv = np.mean([x for d, x in res if 20200101 <= d <= 20241231]); ok = ok and jv > np.percentile(coin, 95)
        say(f'== {name}: ' + ' | '.join(parts) + f' | coin p95 {np.percentile(coin, 95):+.1f} → {"PASS" if ok else "FAIL"}')
    say()
    # D1 depth
    say('== D1 top-of-book depth gate on the hold (thin = below the prior 60 sessions\' 33rd percentile), 2011 → 2023-02')
    b = zcsv('nq_bbo1m_2010_23', ['ts_recv', 'bid_sz_00', 'ask_sz_00']); t = ny(b.ts_recv); mm = t.dt.hour * 60 + t.dt.minute
    k = (mm >= 570) & (mm < 600); dep = pd.Series((b.bid_sz_00 + b.ask_sz_00)[k].values,
                                                  index=(t.dt.year * 10000 + t.dt.month * 100 + t.dt.day)[k].values).groupby(level=0).mean()
    thr = dep.rolling(60, min_periods=40).quantile(0.33).shift(1)
    g = pd.read_csv(f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'); g = g[(g.stop_pts > 0) & g.date.isin(thr.dropna().index)].copy()
    g['R'] = g.net_pts / g.stop_pts; g['thin'] = [dep[d] < thr[d] for d in g.date]; ok = True
    for lab, a, z in (('2011-16', 20110101, 20161231), ('2017-23', 20170101, 20231231)):
        m = (g.date >= a) & (g.date <= z); x, y = g.R[m & g.thin], g.R[m & ~g.thin]
        say(f'  {lab}: thin {len(x):3d} {x.mean():+.3f}R | rest {len(y):3d} {y.mean():+.3f}R'); ok = ok and x.mean() > y.mean()
    gap = g.R[g.thin].mean() - g.R[~g.thin].mean(); c = []
    for _ in range(1000):
        sh = rng.permutation(g.thin.values); c.append(g.R[sh].mean() - g.R[~sh].mean())
    p95 = np.percentile(c, 95); ok = ok and g.thin.mean() >= 0.2 and gap > p95
    say(f'  thin share {100 * g.thin.mean():.0f}%, gap {gap:+.3f}R vs shuffled p95 {p95:+.3f} → D1 {"PASS" if ok else "FAIL"}')
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
