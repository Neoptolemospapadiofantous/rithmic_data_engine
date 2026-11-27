#!/usr/bin/env python3
"""fast_alpha_overlay.py — research/preregistered/2026-11-11_fast_alpha_overlay.md. Read-only.
Concretum QuanTips #2: ATR-band intraday breakout (BASE) with and without the 'wait for one counter 5-minute bar' execution overlay."""
import numpy as np, pandas as pd
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/fast_alpha_overlay.txt'
COST = {'NQ': 0.25, 'ES': 0.10}; NMIN = 390
PER = (('2010-19', 2010, 2019), ('2020-26', 2020, 2026), ('2025-26', 2025, 2026), ('2010-26', 2010, 2026))
L = [__doc__.strip().splitlines()[0], '']
def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else np.nan
def load(sym):
    d = pd.read_csv(f'{DB}/cache_filled/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
    d['day'] = pd.to_datetime(d.t // 86400, unit='D'); d['m'] = (d.t % 86400) // 60 - 570; d = d[(d.m >= 0) & (d.m < NMIN)]
    g = d.groupby('day'); ok = g.size() >= 350; days = ok[ok].index.values; d = d[d.day.isin(days)]; g = d.groupby('day')
    di = np.searchsorted(days, d.day.values); n = len(days)
    C = np.full((n, NMIN), np.nan); C[di, d.m.values] = d.c.values; C = pd.DataFrame(C).ffill(axis=1).bfill(axis=1).values
    O = g.o.first().values; H = g.h.max().values; Lo = g.l.min().values; Cl = g.c.last().values
    pc = np.concatenate([[np.nan], Cl[:-1]]); tr = np.maximum(H - Lo, np.maximum(np.abs(H - pc), np.abs(Lo - pc))); tr[0] = H[0] - Lo[0]
    atr = np.full(n, np.nan); atr[13] = tr[:14].mean()
    for i in range(14, n): atr[i] = (atr[i - 1] * 13 + tr[i]) / 14
    atr = np.concatenate([[np.nan], atr[:-1]])               # through yesterday
    return days, O, C, atr
def simulate(sym, overlay):
    days, O, C, atr = load(sym); n = len(days); cost = COST[sym]; daily = np.zeros(n); stats = dict(sig=0, nofill=0, pos=0)
    r5 = np.full((n, NMIN), np.nan); idx5 = np.arange(4, NMIN, 5)
    prev = np.concatenate([O[:, None], C[:, idx5[:-1]]], axis=1); r5[:, idx5] = C[:, idx5] / prev - 1.0
    missed = []
    for j in range(n):
        if not atr[j] > 0: continue
        up, dn, o = O[j] + 0.5 * atr[j], O[j] - 0.5 * atr[j], O[j]
        pos = 0; e = 0.0; pend_in = 0; pend_out = False; pnl = 0.0; first_sig = 0
        for i in range(14, 375):
            c = C[j, i]; dec = ((i + 1) % 15 == 0); b5 = ((i + 1) % 5 == 0)
            if overlay and b5:
                if pend_in != 0 and pos == 0 and pend_in * r5[j, i] < 0: pos, e, pend_in = pend_in, c, 0; stats['pos'] += 1
                elif pend_out and pos != 0 and pos * r5[j, i] > 0: pnl += 1e4 * (pos * (c - e) - cost) / e; pos = 0; pend_out = False
            if dec:
                if pos != 0 and not pend_out and ((c <= o) if pos > 0 else (c >= o)):
                    if overlay: pend_out = True
                    else: pnl += 1e4 * (pos * (c - e) - cost) / e; pos = 0
                if pos == 0 and pend_in == 0:
                    s = 1 if c > up else -1 if c < dn else 0
                    if s:
                        stats['sig'] += 1
                        if first_sig == 0: first_sig = s
                        if overlay: pend_in = s
                        else: pos, e = s, c; stats['pos'] += 1
        if pos != 0: c = C[j, -1]; pnl += 1e4 * (pos * (c - e) - cost) / e
        if overlay and pend_in != 0: stats['nofill'] += 1; missed.append(j)
        daily[j] = pnl
    f = np.sign(C[:, 29] - O); foll = 1e4 * (f * (C[:, -1] - C[:, 29]) - cost) / C[:, 29]; foll[f == 0] = 0
    return days, daily, stats, np.array(missed, int), foll, r5, C
for sym in ('NQ', 'ES'):
    days, base, sb, _, foll, r5, C = simulate(sym, False); _, ov, so, missed, _, _, _ = simulate(sym, True); yrs = pd.to_datetime(days).year.values
    L.append(f'== {sym}: {len(days)} sessions | BASE signals {sb["sig"]}, positions {sb["pos"]} | OVERLAY signals {so["sig"]}, positions {so["pos"]}, signals that never got a counter bar {so["nofill"]} ({100 * so["nofill"] / max(so["sig"], 1):.1f}%)')
    for nm, lo, hi in PER:
        m = (yrs >= lo) & (yrs <= hi); d = ov[m] - base[m]
        L.append(f'   {nm}: BASE {base[m].mean():+6.2f} bp/session (t {tstat(base[m]):+5.2f}) | OVERLAY {ov[m].mean():+6.2f} (t {tstat(ov[m]):+5.2f}) | overlay − base {d.mean():+6.2f} (paired t {tstat(d):+5.2f}) | follow the open at 10:00 {foll[m].mean():+6.2f} (t {tstat(foll[m]):+5.2f})')
        if sym == 'NQ' or nm == '2010-26': globals()[f'R_{sym}_{nm.replace("-", "_")}'] = (d.mean(), tstat(d))
    if len(missed): L.append(f'   sessions with a signal that never filled under the overlay: {len(missed)}; BASE earned {base[missed].mean():+6.2f} bp on them (all sessions {base.mean():+6.2f})')
    if sym == 'NQ':
        idx5 = np.arange(4, NMIN, 5); r = r5[:, idx5]; sg = np.sign(r); row = []
        for N in (1, 2, 3, 4):
            for dname, s in (('up', 1), ('down', -1)):
                cond = np.ones(r[:, N:].shape, bool)
                for k in range(1, N + 1): cond &= (sg[:, N - k:r.shape[1] - k] == s)
                nxt = r[:, N:][cond]; row.append(f'{N} {dname}: {1e4 * np.nanmean(nxt):+.2f} bp (n {int(cond.sum()):,})')
        L.append('   streak statistic, next 5-minute return after N same-sign bars (gross): ' + ' | '.join(row))
    L.append('')
ok = all(globals()[f'R_NQ_{p}'][0] > 0 for p in ('2010_19', '2020_26', '2025_26')) and R_NQ_2010_26[1] >= 2.5 and R_ES_2010_26[0] > 0
L.append(f'VERDICT (pre-registered): the overlay {"PASSES" if ok else "FAILS"} — NQ overlay − base {R_NQ_2010_19[0]:+.2f} / {R_NQ_2020_26[0]:+.2f} / {R_NQ_2025_26[0]:+.2f} bp per session, paired t 2010-26 {R_NQ_2010_26[1]:+.2f}; ES {R_ES_2010_26[0]:+.2f}')
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
