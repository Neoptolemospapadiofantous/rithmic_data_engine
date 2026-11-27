#!/usr/bin/env python3
"""volume_by_time.py (2026-11-09) — when does NQ / ES trade? Descriptive only, no trading rule.
Founder: "check historically which times of the day has a lot of volume … first 2 hours of New York, pre market, London, first hour of Asia".
Data: edge_lab 1m caches (ET wall-clock, 24h, 2010-07 → 2026-11). Trading day 18:00 → 17:00 ET.
Per 30-min bucket: median contracts per minute, share of the day's volume, mean 1-minute high-low range (pts), and the bucket's range
in ATR-free terms (mean bucket high-low ÷ mean day high-low). Then named sessions. Output out/volume_by_time.txt."""
import sys, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
PERIODS = [('2010-19', 20100701, 20191231), ('2020-26', 20200101, 20261231), ('2025-26', 20250101, 20261231)]
SESSIONS = [  # name, start, end (ET minutes, half-open); overnight starts are ≥ 18:00
    ('Asia open 18:00-19:00', 1080, 1140), ('Tokyo open 19:00-20:00 (EST; 20:00 in EDT)', 1140, 1200),
    ('Asia mid 20:00-21:30', 1200, 1290), ('China/HK open 21:30-22:30', 1290, 1350), ('Asia late 22:30-02:00', 1350, 1560),
    ('London pre-open 02:00-03:00', 1560, 1620), ('London open 03:00-04:00', 1620, 1680), ('London 04:00-07:00', 1680, 1860),
    ('NY pre-market 07:00-08:30', 1860, 1950), ('NY data 08:30-09:30', 1950, 2010), ('NY open 09:30-10:30', 2010, 2070),
    ('NY 2nd hour 10:30-11:30', 2070, 2130), ('NY midday 11:30-14:00', 2130, 2280), ('NY afternoon 14:00-15:00', 2280, 2340),
    ('NY last hour 15:00-16:00', 2340, 2400), ('Post-close 16:00-17:00', 2400, 2460)]

def load(sym):
    A = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 2, 3, 5], names=['t', 'h', 'l', 'v'])
    d = pd.to_datetime(A.t, unit='s'); m = d.dt.hour * 60 + d.dt.minute
    A['tm'] = np.where(m >= 1080, m, m + 1440)            # minutes from 00:00 of the evening the trading day starts; 18:00 = 1080
    td = d.dt.normalize() + pd.to_timedelta((m >= 1080).astype(int), unit='D')
    A['td'] = td.dt.strftime('%Y%m%d').astype(int); A['dow'] = td.dt.dayofweek
    A['rng'] = A.h - A.l
    A = A[(A.dow < 5) & (A.tm < 2460)]
    full = A.groupby('td').v.sum(); n = A.groupby('td').size()
    A = A[A.td.isin(n[n >= 1000].index)]                   # skip half days / holidays (< 1,000 one-minute bars)
    return A

def report(sym, A, out):
    out(f'\n################ {sym} ################')
    for pname, a, b in PERIODS:
        X = A[(A.td >= a) & (A.td <= b)].copy()
        nd = X.td.nunique(); dayv = X.groupby('td').v.sum(); dayr = X.groupby('td').h.max() - X.groupby('td').l.min()
        X['b'] = X.tm // 30 * 30
        g = X.groupby(['td', 'b']).agg(v=('v', 'sum'), h=('h', 'max'), l=('l', 'min'), r1=('rng', 'mean'), n=('v', 'size'))
        g['share'] = g.v / dayv.reindex(g.index.get_level_values(0)).values
        g['vpm'] = g.v / g.n; g['br'] = (g.h - g.l) / dayr.reindex(g.index.get_level_values(0)).values
        s = g.groupby('b').agg(vpm=('vpm', 'median'), share=('share', 'mean'), r1=('r1', 'mean'), br=('br', 'mean'))
        top = s.vpm.max()
        out(f'\n[{sym} {pname}] {nd} full trading days, median day volume {dayv.median():,.0f}')
        out('  ET     contracts/min (median)  share of day  mean 1m range  bucket range ÷ day range')
        for bkt, r in s.iterrows():
            hh = (bkt % 1440) // 60; mm = bkt % 60; bar = '█' * int(round(30 * r.vpm / top))
            out(f'  {hh:02d}:{mm:02d}  {r.vpm:8,.0f}  {bar:30s} {r.share * 100:5.1f} %   {r.r1:6.2f}   {r.br:5.2f}')
        out(f'  sessions [{pname}]: contracts/min (median) | share of day | x the 24h average per minute | mean session range ÷ day range')
        avg = dayv.median() / 1380
        for name, s0, s1 in SESSIONS:
            Y = X[(X.tm >= s0) & (X.tm < s1)]
            gg = Y.groupby('td').agg(v=('v', 'sum'), n=('v', 'size'), h=('h', 'max'), l=('l', 'min'))
            vpm = (gg.v / gg.n).median(); sh = (gg.v / dayv.reindex(gg.index)).mean(); br = ((gg.h - gg.l) / dayr.reindex(gg.index)).mean()
            out(f'    {name:44s} {vpm:8,.0f} | {sh * 100:5.1f} % | {vpm / avg:4.1f}x | {br:4.2f}')

def main():
    lines = []
    def out(s): print(s); lines.append(s)
    out('volume_by_time — ET wall clock. NOTE: in the weeks when only one of US/Europe is on summer time, London events land an hour early/late in ET.')
    for sym in ('NQ', 'ES'):
        report(sym, load(sym), out)
    open(f'{ROOT}/research/programs/out/volume_by_time.txt', 'w').write('\n'.join(lines) + '\n')

if __name__ == '__main__':
    main()
