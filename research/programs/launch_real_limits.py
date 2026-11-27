#!/usr/bin/env python3
"""launch_real_limits.py — research/preregistered/2026-11-10_launch_real_limits.md. Research only.
Lucid Flex 50K 3/1/3 + Elite Trader Funding EOD 50K 2/1/2 with the deployed per-leg daily flattens and ETF's real EOD rules."""
import os, numpy as np, pandas as pd
os.environ['MODE'] = 'path'
DOC = __doc__
src = open('/home/theone/Desktop/rithmic_engine/research/programs/abk_allfirms.py').read().split("plans = NEW")[0]
exec(src)
PLN = {p[0]: p for p in NEW + PL}
PICK = {'lucid_flex_50k': (3, 1, 3), 'etf_eod_50k': (2, 1, 2)}
LIM = {'lucid_flex_50k': (-1300.0, -1500.0, -1200.0), 'etf_eod_50k': (-850.0, -1500.0, -800.0)}   # flags, weak, cascade (deployed configs)

def capped(c, lim):
    """per-leg flatten: (closed $ per day, worst combined open $ per day)"""
    tot_close = np.zeros(len(idx)); tot_path = np.zeros((len(idx), Ap_.shape[1]))
    for q, path, g, n, L in ((c[0], Ap_, Ag, An, lim[0]), (c[1], Wp_, Wg, Wn, lim[1]), (c[2], Kp_, Kg, Kn, lim[2])):
        if q == 0: continue
        cost = 5.0 * q * n.values
        P = 2.0 * q * path - cost[:, None]
        cl = 2.0 * q * g.values - cost
        hit = P <= L
        anyhit = hit.any(axis=1); first = np.where(anyhit, hit.argmax(axis=1), P.shape[1])
        cols = np.arange(P.shape[1])[None, :]
        P = np.where(cols >= first[:, None], L, P)
        cl = np.where(anyhit, L, cl)
        tot_close += cl; tot_path += P
    worst = np.minimum(tot_path.min(axis=1), tot_close)
    return pd.Series(tot_close, index=idx), pd.Series(worst, index=idx)

def sim_etf_real(x, wx):
    start, dd, lock, dll = 50000.0, 2000.0, 100.0, 1100.0; et, emd = 3000.0, 5
    caps = [1250.0, 1500.0, 1750.0, 2000.0]; net_floor = start + dd + lock
    days = x.index.values; vals = x.values; wv = wx.values; N = len(vals); i = 0; evals = blows = passes = 0; pays = []
    while i < N:
        evals += 1; bal = peak = start; floor = start - dd; nd = 0; passed = False; locked = False
        while i < N:                                     # evaluation (DLL hard, EOD trailing)
            v = vals[i]; w = min(wv[i], v); i += 1; nd += 1
            if w <= -dll or bal + w <= floor: blows += 1; break
            bal += v; peak = max(peak, bal); floor = max(floor, min(peak - dd, start + lock))
            if bal - start >= et and nd >= emd: passed = True; break
        if not passed: continue
        passes += 1
        bal = peak = start; floor = start - dd; cyc_days = []; npay = 0; locked = False
        while i < N:                                     # funded
            v = vals[i]; w = min(wv[i], v); d = days[i]; i += 1
            if (not locked and w <= -dll) or bal + w <= floor: blows += 1; break
            bal += v; cyc_days.append(v); peak = max(peak, bal)
            if not locked and bal - start >= dd + lock: locked = True
            floor = start + lock if locked else max(floor, peak - dd)
            need = 8 if npay == 0 else 10
            best = max(cyc_days) if cyc_days else 0.0
            atd = sum(1 for u in cyc_days if u >= 250.0 and u >= 0.30 * best)
            if atd >= need and bal > net_floor:
                amt = min(caps[min(npay, len(caps) - 1)], bal - net_floor)
                if amt >= 100.0:
                    bal -= amt; pays.append((d, amt)); npay += 1; cyc_days = []; peak = bal
                    floor = start + lock if locked else max(floor, peak - dd)
    return evals, blows, passes, pays

def run_acct(name, variant, lo, hi):
    c = PICK[name]
    if variant == 1: s, ws = books[c], wbooks[c]
    else: s, ws = capped(c, LIM[name])
    m = (s.index >= lo) & (s.index <= hi); x = s[m]; wx = ws[m]
    pr, act = PRICE[name]
    if name == 'etf_eod_50k' and variant == 3:
        ev, bl, ps, pp = sim_etf_real(x, wx)
    else:
        PASSES[0] = 0; ev, bl, pp = sim(PLN[name], x, wx); ps = PASSES[0]
    return dict(pp=pp, cost=ev * pr + ps * act, months=sorted(set(x.index // 100)), yrs=len(x) / 252, blows=bl)

def stats(accts):
    pm = set(); cash = cost = 0.0; npay = blows = 0
    for a in accts: pm |= set(d // 100 for d, _ in a['pp']); cash += sum(v for _, v in a['pp']); cost += a['cost']; npay += len(a['pp']); blows += a['blows']
    months = accts[0]['months']; yrs = accts[0]['yrs']; gap = run_ = 0
    for mo in months: run_ = 0 if mo in pm else run_ + 1; gap = max(gap, run_)
    return dict(pm=100 * len(pm) / len(months), pays=npay / yrs, blows=blows / yrs, net=(cash - cost) / yrs, gap=gap)

L = [DOC.strip().splitlines()[0], 'MODE path, FLAGS_CSV=' + os.environ.get('FLAGS_CSV', '?'), '']
hdr = f'{"row":44s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"pay/yr":>6s} {"blow/yr":>7s} {"net$/yr":>8s} {"gap":>3s}' for k in P)
L.append(hdr)
def fmt(label, z): return f'{label:44s} ' + ' | '.join(f'{k}: {z[k]["pm"]:3.0f}% {z[k]["pays"]:6.1f} {z[k]["blows"]:7.1f} {z[k]["net"]:+8.0f} {z[k]["gap"]:3d}' for k in P)
res = {}
for name, vlist in (('lucid_flex_50k', (1, 2, 4)), ('etf_eod_50k', (1, 2, 3))):
    for v in vlist:
        vv = 2 if (name == 'lucid_flex_50k' and v == 4) else v
        res[(name, v)] = {k: run_acct(name, vv, lo, hi) for k, (lo, hi) in P.items()}
        L.append(fmt(f'{name} {"%d/%d/%d" % PICK[name]} variant {v}', {k: stats([res[(name, v)][k]]) for k in P}))
L.append('')
for lab, lv, ev in (('COMBO variant 1 (sweep)', 1, 1), ('COMBO variant 2 (deployed flattens)', 2, 2), ('COMBO Lucid v4 + ETF v3 (PASS test)', 4, 3)):
    z = {k: stats([res[('lucid_flex_50k', lv)][k], res[('etf_eod_50k', ev)][k]]) for k in P}
    L.append(fmt(lab, z))
z = {k: stats([res[('lucid_flex_50k', 4)][k], res[('etf_eod_50k', 3)][k]]) for k in P}
ok = all(z[k]['pm'] >= 55 and z[k]['net'] > 0 for k in P)
L += ['', f'VERDICT (pre-registered: combo Lucid v4 + ETF v3 ≥ 55 % months paid and net > 0 in all three periods): {"PASS" if ok else "FAIL"}']
open(f'{OUT}/launch_real_limits.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
