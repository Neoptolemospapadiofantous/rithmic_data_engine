#!/usr/bin/env python3
"""hold_gates.py — research/preregistered/2026-11-12_hold_gates.md. Read-only research.
G1 volatility gates, G2 order-flow agreement at 10:00, G3 weekday / event cells — on the 10:00 hold and book C (in R). → out/hold_gates.txt"""
import sys, csv, numpy as np, pandas as pd
from datetime import datetime
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import session_stories as S
ROOT = '/home/theone/Desktop/rithmic_engine'; REP = f'{ROOT}/data/readiness/reports'; C = S.C
OUT = f'{ROOT}/research/programs/out/hold_gates.txt'
LEGS = ['gap_or_retest', 'cascade_noon', 'so_cascade', 'gap_breakout', 'es_cascade', 'es_gap_or_retest']
PER = [('FIT', 20110101, 20191231), ('JUDGE', 20200101, 20241231), ('RECENT', 20250101, 20261231)]
L = []
def say(s=''): L.append(s); print(s, flush=True)
def tst(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else 0.0


def trades():
    h = pd.read_csv(f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'); h['src'] = 'hold'
    parts = [h]
    for leg in LEGS:
        a = pd.read_csv(f'{REP}/{leg}__full.wf_trades.csv').sort_values(['date', 'entry_epoch']).groupby('date').head(1); a['src'] = leg; parts.append(a)
    t = pd.concat(parts, ignore_index=True); t = t[t.stop_pts > 0].copy(); t['R'] = t.net_pts / t.stop_pts; t['date'] = t.date.astype(int)
    return t


def day_features():
    """per NQ RTH day: prior close, ATR14, ATR100, the 09:30-09:59 aggressor delta (NaN without aggressor data)."""
    df = pd.read_csv(f'{C}/NQ.csv', header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'])
    t = df.t.values.astype(np.int64); mod = (t % 86400) // 60; dk = pd.to_datetime(t // 86400, unit='D')
    key = (dk.year * 10000 + dk.month * 100 + dk.day).values; rth = (mod >= 570) & (mod < 960)
    r = pd.DataFrame({'day': key[rth], 'h': df.h.values[rth], 'l': df.l.values[rth], 'c': df.c.values[rth], 'mod': mod[rth],
                      'd': (2 * df.bv.values[rth] - df.v.values[rth]), 'bv': df.bv.values[rth]})
    g = r.groupby('day'); day = pd.DataFrame({'rng': g.h.max() - g.l.min(), 'close': g.c.last()})
    first = r[r['mod'] < 600].groupby('day'); dsum = first.d.sum(); bsum = first.bv.sum(); dsum[bsum <= 0] = np.nan; day['delta'] = dsum
    day['atr14'] = day.rng.rolling(14).mean().shift(1); day['atr100'] = day.rng.rolling(100).mean().shift(1)
    day['pclose'] = day.close.shift(1); day['relv'] = day.atr14 / day.pclose
    day['relv_med'] = day.relv.rolling(250, min_periods=120).median()
    return day


def vix():
    o = {}
    for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
        try: o[int(datetime.strptime(r[0], '%m/%d/%Y').strftime('%Y%m%d'))] = float(r[4])
        except (ValueError, IndexError): pass
    ks = sorted(o); return o, ks


def gate_report(name, t, keep):
    ok = True; parts = []
    for lab, a, z in PER:
        m = (t.date >= a) & (t.date <= z); k = t.R[m & keep]; s = t.R[m & ~keep]
        parts.append(f'{lab} kept {len(k):4d} {k.mean():+.3f}R | skipped {len(s):4d} {s.mean() if len(s) else 0:+.3f}R')
        ok = ok and len(k) and len(s) and k.mean() > s.mean()
    neg = sum(1 for lab, a, z in PER if (s := t.R[(t.date >= a) & (t.date <= z) & ~keep]).size and s.mean() <= 0)
    share = t.R[keep].sum() / t.R.sum(); ok = ok and neg >= 2 and share >= 0.85
    say(f'  {name:26s} ' + ' || '.join(parts) + f' || kept {100 * share:.0f}% of R, skipped ≤ 0 in {neg}/3 → {"PASS" if ok else "fail"}')


def main():
    t = trades(); F = day_features(); VX, VK = vix()
    import bisect
    t['vixp'] = [VX[VK[bisect.bisect_left(VK, d) - 1]] if bisect.bisect_left(VK, d) > 0 else np.nan for d in t.date]
    t = t.join(F[['relv', 'relv_med', 'atr14', 'atr100', 'delta']], on='date')
    say('Gates on the 10:00 hold and book C — research/preregistered/2026-11-12_hold_gates.md · walk-forward trades, R = net / stop'); say()
    G = {'VIX prior close ≥ 18': t.vixp >= 18, 'ATR/price ≥ 250d median': t.relv >= t.relv_med, 'ATR14 / ATR100 ≥ 1': t.atr14 >= t.atr100}
    for book, sel in (('HOLD', t.src == 'hold'), ('BOOK C (6 legs + hold)', t.src.notna())):
        tb = t[sel]; say(f'== G1 volatility gates — {book} (n {len(tb)}, base R/trade ' +
                          ', '.join(f'{lab} {tb.R[(tb.date >= a) & (tb.date <= z)].mean():+.3f}' for lab, a, z in PER) + ')')
        for nm, g in G.items(): gate_report(nm, tb, g[sel].fillna(False).values)
        say()
    h = t[t.src == 'hold']
    say('  HOLD R per year 2011-17: ' + ' '.join(f'{y}:{h.R[h.date // 10000 == y].sum():+.1f}' for y in range(2011, 2018)))
    for nm, g in G.items():
        k = g[t.src == 'hold'].fillna(False).values
        say(f'    with {nm:24s}: ' + ' '.join(f'{y}:{h.R[(h.date // 10000 == y) & k].sum():+.1f}' for y in range(2011, 2018)))
    say()
    say('== G2 order flow at 10:00 (09:30-09:59 aggressor delta agrees with the hold\'s side), 2023-03 →')
    f = h[h.delta.notna()].copy(); agree = np.sign(f.delta) == f.dir; ok = True
    for lab, a, z in (('2023-24', 20230101, 20241231), ('2025-26', 20250101, 20261231)):
        m = (f.date >= a) & (f.date <= z); ag, dg = f.R[m & agree], f.R[m & ~agree]
        say(f'  {lab}: agree {len(ag):3d} {ag.mean():+.3f}R | disagree {len(dg):3d} {dg.mean():+.3f}R'); ok = ok and ag.mean() > dg.mean()
    gap = f.R[agree].mean() - f.R[~agree].mean(); rng = np.random.default_rng(51); ctrl = []
    for _ in range(1000):
        sh = rng.permutation(np.sign(f.delta.values)); a2 = sh == f.dir.values; ctrl.append(f.R[a2].mean() - f.R[~a2].mean())
    p95 = np.percentile(ctrl, 95); ok = ok and tst(f.R[agree]) >= 2 and agree.mean() >= 0.4 and gap > p95
    say(f'  2023-26 agree t {tst(f.R[agree]):+.2f}, share {100 * agree.mean():.0f}%, gap {gap:+.3f}R vs shuffled p95 {p95:+.3f} → G2 {"PASS" if ok else "FAIL"}'); say()
    say('== G3 weekday / event cells (mean R, t; SKIP CANDIDATE = R < 0 with t ≤ −2 in BOTH 2011-19 and 2020-26, n ≥ 20 each)')
    ev = {}
    for r in csv.reader(open(f'{C}/releases.csv')): ev.setdefault(int(r[0]), set()).add(r[1].upper())
    for r in open(f'{C}/fomc.txt'):
        if r.strip(): ev.setdefault(int(r.strip().replace('-', '')), set()).add('FOMC')
    for r in csv.DictReader(open(f'{ROOT}/research/programs/inputs_earnings/megacap_earnings_edgar.csv')):
        if r['session_affected'].isdigit(): ev.setdefault(int(r['session_affected']), set()).add('EARNINGS')
    t['dow'] = [datetime.strptime(str(d), '%Y%m%d').strftime('%a') for d in t.date]
    for book, sel in (('HOLD', t.src == 'hold'), ('BOOK C', t.src.notna())):
        tb = t[sel]; cells = {d: tb.dow == d for d in ('Mon', 'Tue', 'Wed', 'Thu', 'Fri')}
        for e in ('CPI', 'NFP', 'PPI', 'FOMC', 'EARNINGS'): cells[e] = tb.date.map(lambda d, e=e: e in ev.get(d, ()))
        for nm, m in cells.items():
            a = tb.R[m & (tb.date <= 20191231)]; b = tb.R[m & (tb.date >= 20200101)]
            cand = len(a) >= 20 and len(b) >= 20 and a.mean() < 0 and b.mean() < 0 and tst(a) <= -2 and tst(b) <= -2
            say(f'  {book:6s} {nm:8s} 2011-19 n {len(a):4d} {a.mean() if len(a) else 0:+.3f} (t {tst(a):+.1f}) | 2020-26 n {len(b):4d} {b.mean() if len(b) else 0:+.3f} (t {tst(b):+.1f})'
                + ('  ← SKIP CANDIDATE' if cand else ''))
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
