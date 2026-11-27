#!/usr/bin/env python3
"""crypto_wick_flags.py — research/preregistered/2026-11-07_crypto_wick_flags.md. Read-only. Today's gap-side wick flags on BTC / ETH."""
import csv, datetime as dt, math, statistics as st
O = '/home/theone/Desktop/rithmic_engine/research/programs/out/crypto_wick_flags'
COSTS = {'zero-fee 0.02 %': (0.0002, 0.0001), 'taker 0.12 %': (0.0012, 0.0001)}   # round trip, extra on a stop
ERAS = (('2020-22', 20200101, 20221231), ('2023-26', 20230101, 20261231))
def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')
def load(path, cost):
    rt, sx = cost; T = []
    for a in csv.reader(open(path)):
        d = int(a[0]); ent, stp = float(a[4]), float(a[5]); sp = abs(ent - stp)
        if sp <= 0: continue
        c = ent * (rt + (sx if a[11] == 'stop' else 0.0))
        T.append(dict(d=d, side=a[2], wd=dt.date(d // 10000, d // 100 % 100, d % 100).weekday(), r=float(a[9]) / sp - c / sp,
                      win=a[11] == 'target', stoppct=100 * sp / ent))
    return T
def days(lo, hi): return (dt.date(hi // 10000, hi // 100 % 100, hi % 100) - dt.date(lo // 10000, lo // 100 % 100, lo % 100)).days + 1
for sym in ('BTCUSDT', 'ETHUSDT'):
    for cn, cost in COSTS.items():
        G = load(f'{O}/{sym}_gap.csv', cost); B = load(f'{O}/{sym}_both.csv', cost)
        line = f'{sym} {cn:15} gap side:'
        for g, lo, hi in ERAS:
            v = [t['r'] for t in G if lo <= t['d'] <= hi]; hi2 = min(hi, 20261106)
            line += f' | {g} {st.mean(v):+.3f} R/trade (n {len(v)}, {len(v) / days(lo, hi2):.2f}/day, t {tstat(v):+.2f})'
        allv = [t['r'] for t in G]
        line += f' | 2020-26 {st.mean(allv):+.3f} t {tstat(allv):+.2f} | target hit {100 * st.mean(t["win"] for t in G):.0f} % | median stop {st.median(t["stoppct"] for t in G):.2f} % of price'
        wk = [t['r'] for t in G if t['wd'] < 5]; we = [t['r'] for t in G if t['wd'] >= 5]
        line += f'\n   weekdays {st.mean(wk):+.3f} (n {len(wk)}) weekends {st.mean(we) if we else float("nan"):+.3f} (n {len(we)})'
        # gap side vs the other side in the both-sides run (side known from the gap: a both-sides trade whose key is in the gap run = with-gap)
        gk = {(t['d'], t['side']) for t in G}
        against = [t['r'] for t in B if (t['d'], t['side']) not in gk and not any(u['d'] == t['d'] and u['side'] == t['side'] for u in G)]
        line += f' | both-sides run, trades on the side the gap run never took: {st.mean(against) if against else float("nan"):+.3f} (n {len(against)})'
        print(line)
