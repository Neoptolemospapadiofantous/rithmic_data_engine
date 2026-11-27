#!/usr/bin/env python3
"""top_stocks_direction.py — research/preregistered/2026-11-04_top_stocks_direction.md. Read-only.
Top-8 Nasdaq-100 stocks (prior-day breadth / leadership, opening breadth, earnings reporter gap) as NQ direction signals and as
filters on the working legs; compared with NQ's own prior-day change and opening gap."""
import json, csv, bisect, math, statistics as st, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
SD = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/freedata/nasdaq'
rng = np.random.default_rng(20261104)
NAMES = ['aapl', 'amzn', 'avgo', 'googl', 'meta', 'msft', 'nvda', 'tsla']
def load(s):
    out = {}
    for r in json.load(open(f'{SD}/{s}.json'))['data']['tradesTable']['rows']:
        m, d, y = r['date'].split('/'); f = lambda x: float(x.replace('$', '').replace(',', ''))
        out[int(y + m + d)] = (f(r['open']), f(r['close']))
    return out
STK = {s: load(s) for s in NAMES + ['qqq']}
SDAYS = sorted(STK['qqq'])
EARN = {int(r[0]) for r in csv.reader(open(f'{ROOT}/data/edge_lab/cache/events.csv')) if len(r) > 1 and r[1] == 'earn'}
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 4]).to_numpy(float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda dd: int(pd.Timestamp(int(dd), unit='D').strftime('%Y%m%d'))
def at(m, col):
    idx = np.nonzero(mod == m)[0]; return {ymd(day[i]): a[i, col] for i in idx}
O930, O931, C1029, C1554, C1559 = at(570, 1), at(571, 1), at(629, 2), at(954, 2), at(959, 2)
NQD = sorted(d for d in O931 if d in C1554 and d in C1559 and d in O930 and d in C1029)
COST = 1.36
def sig(d):
    """signals for NQ session d (None = neutral / unknown)"""
    i = bisect.bisect_left(SDAYS, d); out = {}
    if i < 2 or i >= len(SDAYS) or SDAYS[i] != d: return out
    p, pp = SDAYS[i - 1], SDAYS[i - 2]
    rets = [STK[s][p][1] / STK[s][pp][1] - 1 for s in NAMES if p in STK[s] and pp in STK[s]]
    ups = sum(r > 0 for r in rets); out['S1 breadth prior day'] = 1 if ups >= 6 else (-1 if ups <= 2 else 0)
    lead = np.mean(rets) - (STK['qqq'][p][1] / STK['qqq'][pp][1] - 1)
    out['S2 leadership prior day'] = 1 if lead > 0.003 else (-1 if lead < -0.003 else 0)
    gaps = {s: STK[s][d][0] / STK[s][p][1] - 1 for s in NAMES if d in STK[s] and p in STK[s]}
    og = sum(g > 0 for g in gaps.values()); out['S3 opening breadth'] = 1 if og >= 6 else (-1 if og <= 2 else 0)
    if d in EARN and gaps:
        rep = max(gaps, key=lambda s: abs(gaps[s])); out['S4 earnings reporter gap'] = int(np.sign(gaps[rep]))
    else: out['S4 earnings reporter gap'] = 0
    j = bisect.bisect_left(NQD, d)
    if j >= 2: out['N1 NQ prior-day change'] = int(np.sign(C1559[NQD[j - 1]] - C1559[NQD[j - 2]]))
    if j >= 1: out['N3 NQ opening gap'] = int(np.sign(O930[d] - C1559[NQD[j - 1]]))
    return out
SIG = {d: sig(d) for d in NQD if d >= 20161101}
KEYS = ['S1 breadth prior day', 'S2 leadership prior day', 'S3 opening breadth', 'S4 earnings reporter gap', 'N1 NQ prior-day change', 'N3 NQ opening gap']
PER = (('2016-19', 20161101, 20191231), ('2020-22', 20200101, 20221231), ('2023-26', 20230101, 20261231))
def report(SIG, KEYS):
    print('A. DIRECTION ALONE — NQ entry 09:31 open, exit 10:30 / 15:55, net of 1.36 pts; % of price ×100 = bps; random-direction control')
    for k in KEYS:
        for hz, X in (('10:30', C1029), ('15:55', C1554)):
            rows = [(d, s[k], (X[d] - O931[d]) * s[k] - COST, (X[d] - O931[d]) / O931[d]) for d, s in SIG.items() if s.get(k)]
            if len(rows) < 30: print(f'  {k:28} {hz} too few ({len(rows)})'); continue
            bps = np.array([1e4 * (r[2] / O931[r[0]]) for r in rows]); raw = np.array([1e4 * r[3] for r in rows]); cst = np.array([1e4 * COST / O931[r[0]] for r in rows])
            tt = bps.mean() / (bps.std(ddof=1) / math.sqrt(len(bps)))
            ctl = 100 * np.mean([(np.where(rng.random(len(raw)) < .5, raw, -raw) - cst).mean() < bps.mean() for _ in range(400)])
            per = ' '.join(f'{g} {np.mean([b for r, b in zip(rows, bps) if lo <= r[0] <= hi] or [np.nan]):+6.1f}' for g, lo, hi in PER)
            print(f'  {k:28} {hz}  n {len(rows):5d}  net {bps.mean():+6.2f} bps  t {tt:+5.2f}  win {100*np.mean(bps>0):3.0f}%  rand {ctl:3.0f}%  | {per}', flush=True)
    print('\nB. AS A FILTER ON THE LEGS — net pts per trade at today\'s ATR (×307/atr): AGREE / DISAGREE / neutral, by period')
    A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
    LEGS = {'pair (10:00)': [f'{A}/pdm_mom__full.wf_trades.csv', f'{A}/pdm_gap__full.wf_trades.csv'], 'cascade': [f'{RR}/so_cascade__full.wf_trades.csv'],
            'weak-day long': [f'{RR}/weak_day_long__full.wf_trades.csv'], 'gap retest 0.75R': [f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv']}
    for leg, files in LEGS.items():
        T = {}
        for f in files:
            for r in csv.DictReader(open(f)):
                d = int(r['date'])
                if d not in T and d in SIG: T[d] = (int(r['dir']), float(r['net_pts']) * 307.0 / float(r['atr']))
        print(f'  -- {leg}: {len(T)} trades in the overlap')
        for k in KEYS:
            cells = []
            for g, lo, hi in PER:
                ag = [v for d, (di, v) in T.items() if lo <= d <= hi and SIG[d].get(k, 0) == di]
                dg = [v for d, (di, v) in T.items() if lo <= d <= hi and SIG[d].get(k, 0) == -di]
                ne = [v for d, (di, v) in T.items() if lo <= d <= hi and SIG[d].get(k, 0) == 0]
                m = lambda x: f'{np.mean(x):+6.1f}({len(x):3d})' if x else '   -  (  0)'
                cells.append(f'{g} {m(ag)} {m(dg)} {m(ne)}')
            print(f'    {k:28} ' + ' | '.join(cells), flush=True)
if __name__ == '__main__':
    report(SIG, KEYS)
