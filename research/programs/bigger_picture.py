#!/usr/bin/env python3
"""bigger_picture.py — DESCRIPTION (no rule, no P&L claim). Founder 2026-11-12: "we want the bigger picture … per session, per day,
per month etc". NQ RTH 2010-26 (hole-filled cache). For year / quarter / month / week / day: the same seven type rules as
session_stories (first segment ≈ the first sixth of the period), how early the closing side of the open is known, and how the
timeframes nest (does the day follow the week / month so far, does the 10:00 hold do better with them). → out/bigger_picture.txt"""
import sys, numpy as np, pandas as pd
from collections import Counter
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V, session_stories as S
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/bigger_picture.txt'
TYPES = ['TREND UP', 'TREND DOWN', 'DRIFT UP', 'DRIFT DOWN', 'RANGE', 'REVERSAL UP', 'REVERSAL DOWN']
L = []
def say(s=''): L.append(s); print(s, flush=True)


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ')
    df = pd.DataFrame({'day': [d['day'] for d in D], 'o': [d['o'][0] for d in D], 'c': [d['c'][-1] for d in D],
                       'h': [d['h'].max() for d in D], 'l': [d['l'].min() for d in D]})
    dt = pd.to_datetime(df.day.astype(str)); df['Y'] = dt.dt.year; df['Q'] = dt.dt.year * 10 + dt.dt.quarter
    df['M'] = dt.dt.year * 100 + dt.dt.month; iso = dt.dt.isocalendar(); df['W'] = iso.year.values * 100 + iso.week.values
    df = df[df.day >= 20110101].reset_index(drop=True)
    say('THE BIGGER PICTURE — NQ regular hours 2011-26. Description only: what each timeframe looks like and what is known when.'); say()
    say('== 1. Type mix per timeframe (same rules as the sessions; "first part" = the first ~sixth of the period)')
    rows = {}
    for name, key in (('YEAR', 'Y'), ('QUARTER', 'Q'), ('MONTH', 'M'), ('WEEK', 'W')):
        out = []
        for k, g in df.groupby(key):
            if len(g) < 3: continue
            o, c, h, l = g.o.values, g.c.values, g.h.values, g.l.values
            hi, lo = h.max(), l.min(); rng = hi - lo; net = c[-1] - o[0]; n1 = max(1, len(g) // 6)
            out.append((k, S.day_type(0, c[n1 - 1] - o[0], rng, net, (c[-1] - lo) / rng if rng > 0 else .5, 0), g))
        rows[name] = out; cnt = Counter(t for _, t, _ in out)
        say(f'  {name:8s} ({len(out):4d}): ' + ' · '.join(f'{t} {100 * cnt[t] / len(out):.0f}%' for t in TYPES))
    cnt = Counter()
    for d in D:
        if d['day'] < 20110101: continue
        o, h, l, c = d['o'], d['h'], d['l'], d['c']; rng = h.max() - l.min()
        cnt[S.day_type(0, c[min(59, len(c) - 1)] - o[0], rng, c[-1] - o[0], (c[-1] - l.min()) / rng if rng > 0 else .5, 0)] += 1
    n = sum(cnt.values()); say(f'  {"DAY (NY)":8s} ({n:4d}): ' + ' · '.join(f'{t} {100 * cnt[t] / n:.0f}%' for t in TYPES)); say()
    say('== 2. When is the closing side of the period\'s open known? P(closes on the side it is on now), by share of the period gone')
    say('     and by distance from the open in units of the period\'s average range (last 12 periods)')
    for name in ('YEAR', 'QUARTER', 'MONTH', 'WEEK'):
        per = rows[name]; avg = []; res = {f: Counter() for f in (0.25, 0.5, 0.75)}; tot = {f: Counter() for f in (0.25, 0.5, 0.75)}
        for i, (k, t, g) in enumerate(per):
            o0 = g.o.values[0]; cf = g.c.values[-1]; rng = g.h.max() - g.l.min()
            if len(avg) >= 6:
                ar = np.mean(avg[-12:])
                for f in res:
                    j = max(0, int(round(f * len(g))) - 1); now = g.c.values[j]; dist = abs(now - o0) / ar
                    b = 'any' ; same = np.sign(now - o0) == np.sign(cf - o0)
                    for bb in ('any', 'near' if dist < 0.25 else 'mid' if dist < 0.5 else 'far'):
                        res[f][bb] += same; tot[f][bb] += 1
            avg.append(rng)
        say(f'  {name:8s} ' + ' | '.join(f'{int(f * 100)}% gone: all {100 * res[f]["any"] / max(tot[f]["any"], 1):3.0f}% · far (≥0.5) {100 * res[f]["far"] / max(tot[f]["far"], 1):3.0f}% (n {tot[f]["far"]:3d})' for f in res))
    say('  DAY      (from out/day_type_when_known.txt) 10:00: all 67% · ≥0.5 ATR 86% | 12:00: 80% · 94% | 14:00: 86% · 99%'); say()
    say('== 3. How the timeframes nest — does today close the way the bigger picture is going so far?')
    df['dir'] = np.sign(df.c - df.o); cl = df.c.values; op = df.o.values
    def agree(keycol):
        a = n = 0; ab = nb = 0; first_o = {}
        for i in range(1, len(df)):
            k = df[keycol].iat[i]
            if k not in first_o: first_o[k] = op[i]; continue           # first day of the period: nothing known yet
            sofar = np.sign(cl[i - 1] - first_o[k]); dd = df.dir.iat[i]
            if sofar == 0 or dd == 0: continue
            n += 1; a += sofar == dd
        return a / n, n
    for nm, col in (('week so far', 'W'), ('month so far', 'M'), ('quarter so far', 'Q'), ('year so far', 'Y')):
        p, n = agree(col); say(f'  today closes (vs its open) the way the {nm:15s} is going: {100 * p:.1f}% of {n} days (50 % = no link)')
    yd = np.sign(df.c.values[:-1] - df.o.values[:-1]); td = df.dir.values[1:]; m = (yd != 0) & (td != 0)
    say(f'  today closes the way YESTERDAY closed: {100 * np.mean(yd[m] == td[m]):.1f}% of {m.sum()} days'); say()
    say('== 4. The 10:00 hold vs the bigger picture (walk-forward trades, R per trade; description — trend50 / gap were already tested as features)')
    h = pd.read_csv(f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'); h = h[h.stop_pts > 0].copy(); h['R'] = h.net_pts / h.stop_pts
    idx = {d: i for i, d in enumerate(df.day)}; firsts = {}
    for col in ('W', 'M', 'Q', 'Y'):
        fo = df.groupby(col).o.first(); firsts[col] = fo
    for nm, col in (('week', 'W'), ('month', 'M'), ('quarter', 'Q'), ('year', 'Y')):
        ag = []; dg = []
        for d, s, r in zip(h.date, h.dir, h.R):
            i = idx.get(d)
            if i is None or i == 0: continue
            k = df[col].iat[i]; sofar = np.sign(cl[i - 1] - firsts[col][k])
            if df[col].iat[i - 1] != k or sofar == 0: continue
            (ag if sofar == s else dg).append(r)
        say(f'  with the {nm:7s} so far: {len(ag):3d} trades {np.mean(ag):+.3f}R | against: {len(dg):3d} trades {np.mean(dg):+.3f}R')
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
