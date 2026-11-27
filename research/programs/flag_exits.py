#!/usr/bin/env python3
"""flag_exits.py — 2026-11-10 (founder: "test all"). Pre-registered: research/preregistered/2026-11-10_flag_exits.md. Research only.

Arm F gap-side flags (config/abk_flags_config.json) with 11 exit variants, same entry rule, replayed by the CURRENT
data/flags_forward/wick_flag_replay on NQ and ES 1-minute caches. Points per trade per 1 contract, cost $5/contract
(NQ 0.25 pt, ES 0.10 pt). PASS = 2010-19 better with paired t >= 3, 2020-26 and 2025-26 >= base, ES better.
"""
import os, subprocess, io, math
import numpy as np, pandas as pd

ROOT = '/home/theone/Desktop/rithmic_engine'
BIN = f'{ROOT}/data/flags_forward/wick_flag_replay'
CFG = f'{ROOT}/config/abk_flags_config.json'
OUT = f'{ROOT}/research/programs/out'
ESC = os.environ.get('ES_CACHE', '/tmp/flag_exits_escache')   # a dir whose NQ.csv is a link to the ES cache (the binary reads NQ.csv)
CACHE = {'NQ': f'{ROOT}/data/edge_lab/cache', 'ES': ESC}
PV = {'NQ': 20.0, 'ES': 50.0}; COST = {'NQ': 0.25, 'ES': 0.10}
VARIANTS = {
    'A base 2xpole': {},
    'T1 1xpole': {'EXIT_TGT': '1'}, 'T3 3xpole': {'EXIT_TGT': '3'}, 'T4 4xpole': {'EXIT_TGT': '4'},
    'TR05 trail .5R': {'TRAIL_R': '0.5', 'TRAIL_ARM': '1', 'TRAIL_NOTGT': '1'},
    'TR1 trail 1R': {'TRAIL_R': '1', 'TRAIL_ARM': '1', 'TRAIL_NOTGT': '1'},
    'BE at +1R': {'EXIT_BE': '1'},
    'P50 half@1R': {'SPLIT_FIRST': '1'},
    'TS60 time': {'EXIT_TIME': '60'}, 'TS120 time': {'EXIT_TIME': '120'},
    'EOD hold': {'EXIT_TGT': 'p99999'},
}
PER = {'2010-19': (20100701, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
COLS = ['date', 'why', 'dir', 'hm', 'entry', 'stop', 'target', 'units', 'exit', 'pts', 'usd', 'reason']

def run(sym, env):
    if sym == 'ES' and not os.path.exists(f'{ESC}/NQ.csv'):
        os.makedirs(ESC, exist_ok=True); os.symlink(f'{CACHE["NQ"]}/ES.csv', f'{ESC}/NQ.csv')
    e = {k: v for k, v in os.environ.items() if not k.startswith(('EXIT_', 'TRAIL_', 'SPLIT_', 'TGT_'))}; e.update(env)
    r = subprocess.run([BIN, CFG, CACHE[sym], '20100701', '20261231'], capture_output=True, text=True, env=e, check=True)
    d = pd.read_csv(io.StringIO(r.stdout), header=None, names=COLS, usecols=range(12))
    d['net'] = d.pts - COST[sym]; d['key'] = d.date.astype(str) + d.hm + d.dir
    return d

def bdays(lo, hi, d):
    a = pd.Timestamp(str(max(lo, 20100701))); b = min(pd.Timestamp(str(hi)), pd.Timestamp(str(int(d.date.max()))))
    return max(1, len(pd.bdate_range(a, b)))

def stats(d, sym, lo, hi):
    x = d[(d.date >= lo) & (d.date <= hi)]; n = len(x)
    if n == 0: return dict(n=0, pt=0, usd=0, yr=0, dd=0, streak=0, win=0)
    usd = x.net.values * PV[sym]; eq = np.cumsum(usd); dd = float(np.max(np.maximum.accumulate(np.r_[0, eq])[1:] - eq))
    s = m = 0
    for v in usd: s = s + 1 if v < 0 else 0; m = max(m, s)
    return dict(n=n, pt=x.net.mean(), usd=usd.mean(), yr=usd.sum() / (bdays(lo, hi, d) / 252), dd=dd, streak=m, win=100 * (x.net > 0).mean())

def paired_t(a, b, lo, hi):
    a = a[(a.date >= lo) & (a.date <= hi)].set_index('key').net; b = b[(b.date >= lo) & (b.date <= hi)].set_index('key').net
    a = a[~a.index.duplicated()]; b = b[~b.index.duplicated()]; k = a.index.intersection(b.index); dif = (b[k] - a[k]).values
    if len(dif) < 3 or dif.std(ddof=1) == 0: return len(k), 0.0, 0.0
    return len(k), dif.mean(), dif.mean() / (dif.std(ddof=1) / math.sqrt(len(dif)))

res = {(v, s): run(s, env) for v, env in VARIANTS.items() for s in ('NQ', 'ES')}
base = 'A base 2xpole'
lines = [__doc__.strip().splitlines()[0], '',
         'per period: trades | net pts/trade | $/trade (1 contract) | $/yr | max DD $ | longest losing streak | win %',
         f'{"variant":15s} {"mkt":3s} {"period":7s} {"n":>5s} {"pt/tr":>6s} {"$/tr":>7s} {"$/yr":>8s} {"maxDD":>7s} {"strk":>4s} {"win%":>5s}']
for v in VARIANTS:
    for s, pers in (('NQ', PER), ('ES', {'2010-26': (20100701, 20261231)})):
        for k, (lo, hi) in pers.items():
            z = stats(res[(v, s)], s, lo, hi)
            lines.append(f'{v:15s} {s:3s} {k:7s} {z["n"]:5d} {z["pt"]:+6.2f} {z["usd"]:+7.1f} {z["yr"]:+8.0f} {z["dd"]:7.0f} {z["streak"]:4d} {z["win"]:5.1f}')
    lines.append('')
lines += ['PASS check vs base (paired = shared entries date+minute+side, 2010-19 NQ, diff of net pts):']
for v in VARIANTS:
    if v == base: continue
    g = {}
    for k, (lo, hi) in PER.items(): g[k] = (stats(res[(v, 'NQ')], 'NQ', lo, hi), stats(res[(base, 'NQ')], 'NQ', lo, hi))
    ze, zb = stats(res[(v, 'ES')], 'ES', 20100701, 20261231), stats(res[(base, 'ES')], 'ES', 20100701, 20261231)
    npair, md, t = paired_t(res[(base, 'NQ')], res[(v, 'NQ')], *PER['2010-19'])
    c1 = g['2010-19'][0]['usd'] > g['2010-19'][1]['usd'] and g['2010-19'][0]['yr'] > g['2010-19'][1]['yr'] and t >= 3
    c2 = g['2020-26'][0]['usd'] >= g['2020-26'][1]['usd'] and g['2020-26'][0]['yr'] >= g['2020-26'][1]['yr']
    c3 = g['2025-26'][0]['usd'] >= g['2025-26'][1]['usd'] and g['2025-26'][0]['yr'] >= g['2025-26'][1]['yr']
    c4 = ze['usd'] > zb['usd']
    lines.append(f'  {v:15s} paired n={npair:4d} diff {md:+.2f} pt t={t:+5.2f} | 10-19 {"ok" if c1 else "--"} 20-26 {"ok" if c2 else "--"} '
                 f'25-26 {"ok" if c3 else "--"} ES {"ok" if c4 else "--"} → {"PASS" if c1 and c2 and c3 and c4 else "fail"}')
PASSED = [l.split()[0] for l in lines if l.endswith('PASS')]
for v in VARIANTS:   # NQ trade file of every passing variant, for the prop combo re-run (FLAGS_CSV)
    if v.split()[0] in PASSED: res[(v, 'NQ')][COLS].to_csv(f'{OUT}/flag_exits_{v.split()[0]}_trades.csv', header=False, index=False)
open(f'{OUT}/flag_exits.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
