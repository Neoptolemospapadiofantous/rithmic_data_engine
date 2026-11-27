#!/usr/bin/env python3
"""flag_vol_sizing.py — research/preregistered/2026-11-11_flag_vol_sizing.md. Research only.
Flag-leg size by yesterday's realised-volatility tercile, judged on the Lucid Flex 50K account (engine = account_distributions.py)."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
_src = open(f'{ROOT}/research/programs/account_distributions.py').read()
exec(_src.split('# ── 1. fresh starts')[0])                      # build, TR, daily, sim_lu, sim_et, PER, PM, fresh, frow, …
L[:] = [__doc__.strip().splitlines()[0], '']
# pieces of sections 2-3 that are definitions only
rng = np.random.default_rng(20261110); NB, BL, NP = 63, 20, 500
BIDX = {}
for per, pos in PM.items():
    st = rng.integers(0, len(pos) - BL + 1, size=(NP, NB)); BIDX[per] = (pos[(st[:, :, None] + np.arange(BL)[None, None, :]).reshape(NP, NB * BL)])
exec('def boot' + _src.split('def boot')[1].split('def brow')[0])
exec('rng2 = np.random.default_rng(7)\ndef ci_blocks' + _src.split('def ci_blocks')[1].split("say('== 3. DECISIONS")[0])

# ── signal ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
b = pd.read_csv(FILLED, header=None, usecols=[0, 4], names=['t', 'c'])
dt_ = pd.to_datetime(b.t, unit='s'); b['date'] = dt_.dt.strftime('%Y%m%d').astype(int); b['m'] = dt_.dt.hour * 60 + dt_.dt.minute
b = b[(b.m >= 570) & (b.m < 960)]
b['r2'] = np.log(b.c).groupby(b.date).diff() ** 2
rv = np.sqrt(b.groupby('date').r2.sum()).reindex(idx)
rvv = rv.values; rank = np.full(n, np.nan)
for j in range(251, n):
    y = rvv[j - 1]; w = rvv[j - 251:j - 1]
    if np.isfinite(y) and np.isfinite(w).sum() >= 200: rank[j] = np.nanmean(w < y)
terc = np.where(np.isnan(rank), 1, np.where(rank < 1 / 3, 0, np.where(rank > 2 / 3, 2, 1)))
say(f'signal: {int(np.isfinite(rank).sum())} of {n} sessions ranked; LOW {100 * (terc[np.isfinite(rank)] == 0).mean():.0f}% / middle {100 * (terc[np.isfinite(rank)] == 1).mean():.0f}% / HIGH {100 * (terc[np.isfinite(rank)] == 2).mean():.0f}%')

# ── description: flags by tercile ───────────────────────────────────────────────────────────────────────────────────────
say('== Flags by yesterday-volatility tercile (1 MNQ, $2.50 cost): trades | R per trade | $ per trade real | $ per trade frame S')
F = D.F[D.F.date.isin(di)].copy(); F['j'] = F.date.map(di); F['terc'] = terc[F.j.values]
F['R'] = (F.pts - 0.25) / (F.entry - F.stop).abs(); F['usd'] = 2.0 * F.pts - 2.5; F['usdS'] = 2.0 * F.pts * SC[F.j.values] - 2.5
for nm, lo, hi in (('2010-19', 20100101, 20191231), ('2020-26', 20200101, 20261231), ('2025-26', 20250101, 20261231)):
    x = F[(F.date >= lo) & (F.date <= hi)]; row = []
    for k, kn in ((0, 'LOW'), (1, 'middle'), (2, 'HIGH')):
        y = x[x.terc == k]
        row.append(f'{kn} n {len(y):4d} R {y.R.mean():+.3f} ${y.usd.mean():+6.1f} S${y.usdS.mean():+6.1f}')
    say(f'   {nm}: ' + ' | '.join(row))
say()

# ── variants ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def daily_q(qf, frame='S', cost=2.5):
    """account_distributions.daily with rule R0, no guard / leg limits, flag size per day = qf[j]; weak-day 1, cascade 3"""
    cl = np.zeros(n); wo = np.zeros(n)
    for j in range(n):
        trs = TR[j]
        if not trs: continue
        s = SC[j] if frame == 'S' else 1.0; tot = np.zeros(NM); close = 0.0; any_ = False
        for (lg, em, xm, path, pts, so) in trs:
            q = (qf[j], 1, 3)[lg]
            if q == 0: continue
            k0 = em - M0; tot[k0:] += 2.0 * q * s * path[k0:] - cost * q; close += 2.0 * q * s * pts - cost * q; any_ = True
        if any_: cl[j] = close; wo[j] = min(tot.min(), close)
    return cl, wo
base_q = np.full(n, 3)
for fr in ('S', 'U'):
    a, _ = daily_q(base_q, fr); b0, _ = daily((3, 1, 3), fr, 2.5)
    say(f'check frame {fr}: daily_q(3) vs daily((3,1,3)) max |diff| = {np.abs(a - b0).max():.6f} $')
VARS = (('V1 cut low 1/3/3', (1, 3, 3)), ('V2 tilt 2/3/4', (2, 3, 4)), ('V3 skip low 0/3/3', (0, 3, 3)), ('V4 up high 3/3/5', (3, 3, 5)))
RES = {}
for fr in ('S', 'U'):
    say(f'== Paired against Lucid 3/1/3, frame {fr}, $2.50 per MNQ (fresh starts every 5 sessions, 252 sessions; 90 % CI by block bootstrap over starts)')
    cb, wb = daily_q(base_q, fr); bl = {'L': (cb, wb, 'lu')}
    for per in ('2010-19', '2020-26', 'recent 2024-26'):
        z = fresh(bl, per, 252); say('   ' + frow(f'baseline {per}', z, 252))
    for lab, (ql, qm, qh) in VARS:
        qf = np.array([ql, qm, qh])[terc]; cv, wv = daily_q(qf, fr); va = {'L': (cv, wv, 'lu')}; txt = []; sig = {}
        for per in ('2010-19', '2020-26', 'recent 2024-26'):
            zb = fresh(bl, per, 252); zv = fresh(va, per, 252)
            dn = zv['net'] - zb['net']; dp = (zv['net'] > 0).astype(float) - (zb['net'] > 0).astype(float); c1 = ci_blocks(dn); c2 = ci_blocks(dp)
            sig[per] = (1 if (c1[0] > 0 and c2[0] > 0) else -1 if (c1[1] < 0 and c2[1] < 0) else 0, dn.mean())
            txt.append(f'{per[:7]}: Δnet {dn.mean():+6.0f} [{c1[0]:+6.0f},{c1[1]:+6.0f}] ΔP(net>0) {100 * dp.mean():+4.0f}pp [{100 * c2[0]:+4.0f},{100 * c2[1]:+4.0f}] (var med {np.median(zv["net"]):+6.0f}, P {100 * (zv["net"] > 0).mean():3.0f}%, 1st payout med {int(np.median(zv["first"]))})')
        RES[(fr, lab)] = sig
        say(f'   {lab:20s} ' + ' | '.join(txt))
    say()
say('VERDICT (pre-registered; WINS needs both CIs > 0 in 2020-26 and 2024-26 on frame S, and frame U mean Δnet ≥ 0 in both):')
nw = 0
for lab, _ in VARS:
    s = RES[('S', lab)]; u = RES[('U', lab)]
    win = s['2020-26'][0] == 1 and s['recent 2024-26'][0] == 1 and u['2020-26'][1] >= 0 and u['recent 2024-26'][1] >= 0
    lose = s['2020-26'][0] == -1 and s['recent 2024-26'][0] == -1
    nw += win
    say(f'   {lab}: ' + ('WINS (candidate — forward record only)' if win else 'LOSES' if lose else 'no detectable difference → keep fixed size'))
say(f'   ⇒ {nw}/4 variants win')
open(f'{OUT}/flag_vol_sizing.txt', 'w').write('\n'.join(L) + '\n')
