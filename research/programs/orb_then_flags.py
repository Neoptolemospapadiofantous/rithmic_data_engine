#!/usr/bin/env python3
"""orb_then_flags.py — founder 2026-11-08 "so orb then flags": ORB 15 (gap side, midpoint stop, hold) and arm F flags (≤2/day) combined on
1 NQ under different priority rules. Read-only. Flag exit minutes rebuilt from the 1m cache (first bar hitting stop / 1.25× target, else 15:55)."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; S = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/48b92cb4-fc67-5ae4-a7b1-679085b46f05/scratchpad'
O = pd.read_csv(f'{ROOT}/research/programs/out/orb_new_15_hold1555.csv'); O['usd'] = 20 * (O.pts - 0.25)
F = pd.read_csv(f'{S}/mg/R2_base_reenter_upto2.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['usd'] = 20 * (F.pts - 0.25); F['entry_m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int); F['dir'] = np.where(F.side == 'LONG', 1, -1)
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 2, 3], names=['t', 'h', 'l'])
d = pd.to_datetime(B.t, unit='s'); B['date'] = d.dt.strftime('%Y%m%d').astype(int); B['m'] = d.dt.hour * 60 + d.dt.minute
G = {k: g for k, g in B[B.date.isin(set(F.date)) & (B.m >= 570) & (B.m < 960)].groupby('date')}
xm = []
for r in F.itertuples():
    g = G.get(r.date); e = 955
    if r.reason in ('stop', 'target') and g is not None:
        a = g[g.m > r.entry_m]
        hit = a[(a.l <= r.stop) | (a.h >= r.tgt)] if r.dir > 0 else a[(a.h >= r.stop) | (a.l <= r.tgt)]
        if len(hit): e = int(hit.m.iloc[0])
    xm.append(e)
F['exit_m'] = xm
orb = {r.date: (r.entry_m, r.exit_m, r.usd) for r in O.itertuples()}
def book(rule):
    days = {}
    for dte in sorted(set(F.date) | set(orb)):
        pnl = 0.0; n2 = 0; o = orb.get(dte); fl = F[F.date == dte].sort_values('entry_m')
        take_orb = o is not None
        if rule == 'flags only': take_orb = False
        if rule == 'first come' and o is not None and len(fl):   # whichever trade comes first owns the account until it exits
            first = fl.iloc[0]
            if first.entry_m < o[0] and first.exit_m > o[0]: take_orb = False
        if take_orb: pnl += o[2]
        for f in fl.itertuples():
            if rule == 'orb only': break
            if take_orb and rule in ('orb then flags', 'first come') and o[0] <= f.entry_m < o[1]: continue        # ORB open → skip the flag
            if take_orb and rule == 'flags after orb' and f.entry_m < o[1]: continue                                # flags only once the ORB is closed
            if take_orb and f.entry_m < o[0] < f.exit_m: n2 += 1                                                   # a flag still open when ORB fires
            pnl += f.usd
        days[dte] = (pnl, n2)
    s = pd.Series({k: v[0] for k, v in days.items()}); both = sum(v[1] for v in days.values())
    return s, both
print('1 NQ, $5 a trade · ORB 15 gap side (midpoint stop, hold 15:55) + arm F flags (≤2/day)')
print(f'{"rule":40s} {"period":8s} {"$/yr":>9s} {"max DD":>8s} {"losing months":>13s} {"worst day":>9s} {"days 2 contracts":>16s}')
for rule, lab in (('orb only', 'ORB 15 alone'), ('flags only', 'flags alone'), ('orb then flags', 'ORB first, flags when ORB not open'),
                  ('flags after orb', 'flags only after the ORB trade closed'), ('first come', 'first trade owns the day (strict 1 contract)'), ('both', 'both, independently (up to 2 NQ)')):
    s, both = book(rule)
    for p, lo, hi, yrs in (('2010-19', 20100101, 20191231, 9.5), ('2020-26', 20200101, 20261231, 6.85)):
        x = s[(s.index >= lo) & (s.index <= hi)]; eq = x.cumsum()
        print(f'{(lab if p == "2010-19" else ""):40s} {p:8s} {x.sum()/yrs:+9.0f} {(eq.cummax()-eq).max():8.0f} {100*(x.groupby(x.index//100).sum()<0).mean():12.0f}% {x.min():+9.0f} {(both if p=="2010-19" else ""):>16}')
