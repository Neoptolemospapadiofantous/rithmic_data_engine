#!/usr/bin/env python3
"""gor_vwap_combos.py — 2026-10-31, research/preregistered/2026-10-31_gor_vwap_combos.md (T3 overlap, T4 combinations).

usage: gor_vwap_combos.py VWAP_DUMP.csv SESSIONS.txt
  VWAP_DUMP.csv  ny_e2e.py DUMP=150,150,1 output (pts_net already in today's-ATR points, cost 1.5)
  SESSIONS.txt   one YYYYMMDD per NQ RTH session (the denominator for per-session numbers)
Reads data/readiness/reports/{gap_or_retest,monday_long,weak_day_long}__full.wf_trades.csv (net_pts at that day's price → × 307/atr).
Read-only. Window 2015-01-01 → the last VWAP dump date.
"""
import csv, sys, collections, random, statistics as st
ROOT = '/home/theone/Desktop/rithmic_engine'; ANOW = 307.0
vw_f, ses_f = sys.argv[1], sys.argv[2]
def hm(s): h, m = s.split(':'); return int(h) * 60 + int(m)
VW = collections.defaultdict(list)                         # date → [(entry_min, exit_min, side, pts)]
for r in csv.DictReader(open(vw_f)):
    VW[int(r['date'])].append((hm(r['entry_et']), hm(r['exit_et']), 1 if r['side'] == 'BUY' else -1, float(r['pts_net'])))
def leg(name):
    out = collections.defaultdict(list)
    for r in csv.DictReader(open(f'{ROOT}/data/readiness/reports/{name}__full.wf_trades.csv')):
        k = ANOW / float(r['atr']); te = int(r['entry_epoch']); tx = int(r['exit_epoch'])
        out[int(r['date'])].append(((te % 86400) // 60, (tx % 86400) // 60, int(r['dir']), float(r['net_pts']) * k))
    return out
GOR, MON, WEAK = leg('gap_or_retest'), leg('monday_long'), leg('weak_day_long')
last = max(VW)
SES = sorted(d for d in (int(x) for x in open(ses_f)) if 20150101 <= d <= last)
def period(d):
    y = d // 10000; return '2015-18' if y <= 2018 else '2019-22' if y <= 2022 else '2023-24' if y <= 2024 else '2025-26'

# ── T3 overlap ───────────────────────────────────────────────────────────────
gd = {d for d in SES if GOR.get(d)}; vd = {d for d in SES if VW.get(d)}
both = gd & vd
same = {d for d in both if GOR[d][0][2] == VW[d][0][2]}
print(f'T3 OVERLAP {SES[0]}–{SES[-1]}: sessions {len(SES)}, GOR days {len(gd)}, VWAP days {len(vd)}, both {len(both)} '
      f'({100*len(both)/max(1,len(gd)):.0f}% of GOR days, {100*len(both)/max(1,len(vd)):.0f}% of VWAP days); '
      f'same first direction {len(same)} ({100*len(same)/max(1,len(both)):.0f}%)')
g = [sum(t[3] for t in GOR.get(d, [])) for d in SES]; v = [sum(t[3] for t in VW.get(d, [])) for d in SES]
print(f'  daily P&L correlation (all sessions) {st.correlation(g, v):+.2f}; on days both trade '
      f'{st.correlation([sum(t[3] for t in GOR[d]) for d in both], [sum(t[3] for t in VW[d]) for d in both]):+.2f}')
first = {d: ('G' if GOR[d][0][0] <= VW[d][0][0] else 'V') for d in both}
print(f'  on shared days GOR enters first {sum(1 for x in first.values() if x == "G")} / VWAP first {sum(1 for x in first.values() if x == "V")}')
def avg(xs): return sum(xs) / len(xs) if xs else float('nan')
for nm, L in (('GOR', GOR), ('VWAP', VW)):
    a = [sum(t[3] for t in L[d]) for d in same]; o = [sum(t[3] for t in L[d]) for d in both - same]
    n_ = [sum(t[3] for t in L[d]) for d in SES if L.get(d) and d not in both]
    print(f'  {nm:4}: per day on shared SAME-direction days {avg(a):+7.2f} (n {len(a)}), shared OPPOSITE {avg(o):+7.2f} (n {len(o)}), '
          f'own days without the other {avg(n_):+7.2f} (n {len(n_)})')
    for p in ('2015-18', '2019-22', '2023-24', '2025-26'):
        a = [sum(t[3] for t in L[d]) for d in same if period(d) == p]; n_ = [sum(t[3] for t in L[d]) for d in SES if L.get(d) and d not in both and period(d) == p]
        print(f'        {p}: same-dir shared {avg(a):+7.2f} (n {len(a):3}) vs alone {avg(n_):+7.2f} (n {len(n_):3})')

# ── T4 combinations ──────────────────────────────────────────────────────────
def day_pnl(d, mode):
    G, V = GOR.get(d, []), VW.get(d, [])
    if mode == 'gor': return sum(t[3] for t in G)
    if mode == 'vwap': return sum(t[3] for t in V)
    if mode in ('sleeves', 'first'):
        if not G or not V: return sum(t[3] for t in G) + sum(t[3] for t in V)
        gfirst = G[0][0] <= V[0][0]
        if mode == 'first': return sum(t[3] for t in (G if gfirst else V))
        # sleeves: the later leg's trades in the opposite direction to the earlier leg's first trade are skipped (no hedging)
        lead = G if gfirst else V; lag = V if gfirst else G; s0 = lead[0][2]
        return sum(t[3] for t in lead) + sum(t[3] for t in lag if t[2] == s0)
    raise ValueError(mode)
def series(mode, extra=()):
    out = []
    for d in SES:
        x = day_pnl(d, mode) if mode else 0.0
        for L in extra: x += sum(t[3] for t in L.get(d, []))
        out.append(x)
    return out
def mdd(xs):
    peak = cur = 0.0; m = 0.0
    for x in xs:
        cur += x; peak = max(peak, cur); m = max(m, peak - cur)
    return m
def boot_dd(xs, n=2000, block=20, horizon=252, seed=20261031):
    rnd = random.Random(seed); out = []
    for _ in range(n):
        path = []
        while len(path) < horizon:
            i = rnd.randrange(0, len(xs) - block); path += xs[i:i + block]
        out.append(mdd(path[:horizon]))
    out.sort(); return out[int(0.95 * n)]
rows = [('(a) GOR alone', 'gor', ()), ('(b) VWAP alone', 'vwap', ()), ('(c) GOR + VWAP sleeves', 'sleeves', ()),
        ('(d) first signal only', 'first', ()), ('(e) GOR + MON + WEAK', 'gor', (MON, WEAK)),
        ('(f) (c) + MON + WEAK', 'sleeves', (MON, WEAK)), ('    MON + WEAK only', None, (MON, WEAK))]
print('\nT4 per session (today\'s-ATR NQ points, 1 unit per leg, cost incl.)')
print(f"{'book':26} {'/session':>9} {'mean/sd':>8} {'win days':>8} {'worst':>7} {'95% 1y DD':>9} | " + ' '.join(f'{p:>8}' for p in ('2015-18', '2019-22', '2023-24', '2025-26')))
for name, mode, extra in rows:
    xs = series(mode, extra); sd = st.pstdev(xs) or 1
    tr = [x for x in xs if x != 0]
    per = {p: avg([x for d, x in zip(SES, xs) if period(d) == p]) for p in ('2015-18', '2019-22', '2023-24', '2025-26')}
    print(f"{name:26} {avg(xs):+9.2f} {avg(xs)/sd:8.3f} {100*sum(x>0 for x in tr)/max(1,len(tr)):7.0f}% {min(xs):+7.0f} {boot_dd(xs):9.0f} | "
          + ' '.join(f'{per[p]:+8.2f}' for p in per))
mon = series(None, (MON,)); wk = series(None, (WEAK,))
print(f"\n  correlations of daily P&L: GOR–MON {st.correlation(g, mon):+.2f}, GOR–WEAK {st.correlation(g, wk):+.2f}, "
      f"VWAP–MON {st.correlation(v, mon):+.2f}, VWAP–WEAK {st.correlation(v, wk):+.2f}, MON–WEAK {st.correlation(mon, wk):+.2f}")
