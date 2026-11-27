#!/usr/bin/env python3
"""launch_cost_sizing.py — research/preregistered/2026-11-10_launch_cost_sizing.md. Research only.
Launch accounts (Lucid Flex 50K 3/1/3 + ETF EOD 50K 2/1/2): (1) extra slippage, (2) eval vs funded sizing, (3) volatility sizing."""
import os, numpy as np, pandas as pd
os.environ['MODE'] = 'path'; os.environ.setdefault('FLAGS_CSV', 'flags_abkcfg_trades.csv')
DOC = __doc__
exec(open('/home/theone/Desktop/rithmic_engine/research/programs/launch_real_limits.py').read().split("L = [DOC")[0])
DOC = __doc__ = """launch_cost_sizing.py — research/preregistered/2026-11-10_launch_cost_sizing.md. Research only.
Launch accounts (Lucid Flex 50K 3/1/3 + ETF EOD 50K 2/1/2): (1) extra slippage, (2) eval vs funded sizing, (3) volatility sizing."""

# ── slippage events per leg per day (entries + non-target exits) ─────────────────────────────────────────────────
Fev = F.assign(e=1 + (F.reason != 'target').astype(int)).groupby('date').e.sum().reindex(idx, fill_value=0)
Kev = pd.Series({d: 1 + (0 if abs(Kp[d] - 0.75 * ATR[d]) < 1e-9 else 1) for d in Kp}).reindex(idx, fill_value=0)
Wev = pd.Series({d: 2 for d in Wp}).reindex(idx, fill_value=0)
EV = (Fev.values, Wev.values, Kev.values)
LEGS = ((Ap_, Ag, An), (Wp_, Wg, Wn), (Kp_, Kg, Kn))
BASE_LIM = LIM

def legbook(q, lim, ticks=0, f=None):
    """q: per leg a scalar or per-day array of MNQ; f: per-day multiplier on points (None = the base normalisation)."""
    nD = len(idx); tot_close = np.zeros(nD); tot_path = np.zeros((nD, Ap_.shape[1]))
    for li, ((path, g, n), L) in enumerate(zip(LEGS, lim)):
        qq = np.broadcast_to(np.asarray(q[li], dtype=float), (nD,))
        if not qq.any(): continue
        ff = np.ones(nD) if f is None else f
        cost = 5.0 * qq * n.values + 0.5 * ticks * qq * EV[li]
        P = 2.0 * qq[:, None] * path * ff[:, None] - cost[:, None]
        cl = 2.0 * qq * g.values * ff - cost
        hit = P <= L; anyhit = hit.any(axis=1); first = np.where(anyhit, hit.argmax(axis=1), P.shape[1])
        P = np.where(np.arange(P.shape[1])[None, :] >= first[:, None], L, P); cl = np.where(anyhit, L, cl)
        tot_close += cl; tot_path += P
    return pd.Series(tot_close, index=idx), pd.Series(np.minimum(tot_path.min(axis=1), tot_close), index=idx)

def run(name, s, ws, lo, hi):
    m = (s.index >= lo) & (s.index <= hi); x = s[m]; wx = ws[m]; pr, act = PRICE[name]
    if name == 'etf_eod_50k': ev, bl, ps, pp = sim_etf_real(x, wx)
    else: PASSES[0] = 0; ev, bl, pp = sim(PLN[name], x, wx); ps = PASSES[0]
    return dict(pp=pp, cost=ev * pr + ps * act, months=sorted(set(x.index // 100)), yrs=len(x) / 252, blows=bl, evals=ev)

L = [DOC.strip().splitlines()[0], f'MODE path, FLAGS_CSV={os.environ["FLAGS_CSV"]}, ATR now (ATR_ref) {ANOW:.0f} pts', '']
hdr = f'{"row":40s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"pay/yr":>6s} {"blow/yr":>7s} {"net$/yr":>8s} {"gap":>3s}' for k in P)
def fmt(label, z): return f'{label:40s} ' + ' | '.join(f'{k}: {z[k]["pm"]:3.0f}% {z[k]["pays"]:6.1f} {z[k]["blows"]:7.1f} {z[k]["net"]:+8.0f} {z[k]["gap"]:3d}' for k in P)
VERD = []

# ── (1) cost stress ───────────────────────────────────────────────────────────────────────────────────────────────
L += ['== (1) COST STRESS: + k ticks on every entry and non-target exit, every leg', hdr]
combo = {}
for k_ in (0, 1, 2):
    acc = {}
    for name in ('lucid_flex_50k', 'etf_eod_50k'):
        s, ws = legbook(PICK[name], LIM[name], ticks=k_)
        acc[name] = {p: run(name, s, ws, lo, hi) for p, (lo, hi) in P.items()}
        L.append(fmt(f'{name} {"%d/%d/%d" % PICK[name]} +{k_} tick', {p: stats([acc[name][p]]) for p in P}))
    combo[k_] = {p: stats([acc['lucid_flex_50k'][p], acc['etf_eod_50k'][p]]) for p in P}
    L.append(fmt(f'COMBO +{k_} tick', combo[k_]))
ok1 = all(combo[2][p]['pm'] >= 50 and combo[2][p]['net'] > 0 for p in P)
VERD.append(f'(1) cost stress: combo at +2 ticks ≥ 50 % months and net > 0 in all periods → {"PASS" if ok1 else "FAIL"}')

# ── (2) eval vs funded sizing (Lucid Flex) ───────────────────────────────────────────────────────────────────────
def sim_split(p, xe, we, xf, wf):
    (name, start, dd, lock, dl, wmin, wneed, minp, cons, share, caps, intra, buf, mult, minpay, maxm, et, ec, emd, edl, split, exc) = p
    days = xe.index.values; ve = xe.values; wve = we.values; vf = xf.values; wvf = wf.values; N = len(ve); i = 0
    evals = blows = 0; pays = []; first = None
    while i < N:
        evals += 1; bal = peak = start; floor = start - dd; best = 0.0; nd = 0; passed = False
        while i < N:
            v = ve[i]; w = min(wve[i], v); i += 1; nd += 1
            if edl > 0 and w <= -edl: v = w = -edl
            if bal + w <= floor: blows += 1; break
            bal += v; best = max(best, v); peak = max(peak, bal); floor = max(floor, min(peak - dd, start + lock))
            prof = bal - start
            if prof >= et and nd >= emd and (ec <= 0 or best <= ec * prof): passed = True; break
        if not passed: continue
        bal = peak = start; floor = start - dd; wins = 0; best = cyc = 0.0; npay = 0
        while i < N:
            v = vf[i]; w = min(wvf[i], v); d = days[i]; i += 1
            if dl > 0 and w <= -dl: v = w = -dl
            if bal + w <= floor: blows += 1; break
            bal += v
            if v >= wmin and wmin > 0: wins += 1
            cyc += v; best = max(best, v); peak = max(peak, bal); floor = max(floor, min(peak - dd, start + lock))
            prof = bal - start; ok = cons <= 0 or (cyc > 0 and best <= cons * cyc)
            if wins >= wneed and prof > 0 and ok and (npay == 0 or cyc > 0):
                cap = caps[min(npay, len(caps) - 1)]; amt = 0.0
                if exc: amt = min(cap, bal - exc) if bal >= exc + minpay else 0.0
                elif mult > 0:
                    if prof > buf and cyc > 0: amt = min(cap, mult * cyc, prof - buf)
                    if amt < minpay: amt = 0.0
                elif prof >= minp:
                    amt = min(cap, share * prof)
                    if amt < minpay: amt = 0.0
                if amt > 0:
                    bal -= amt; pays.append((d, amt * split)); npay += 1; wins = 0; best = cyc = 0.0; peak = bal
                    if first is None: first = i
    return evals, blows, pays, first

LP = PLN['lucid_flex_50k']; base_q = PICK['lucid_flex_50k']
def scaled_lim(q): return tuple(BASE_LIM['lucid_flex_50k'][j] * (q[j] / base_q[j]) for j in range(3))
VARS = {'base 3/1/3 → 3/1/3': ((3, 1, 3), (3, 1, 3)), 'E×1.5 5/2/5 → 3/1/3': ((5, 2, 5), (3, 1, 3)),
        'E×2 6/2/6 → 3/1/3': ((6, 2, 6), (3, 1, 3)), 'F×0.67 3/1/3 → 2/1/2': ((3, 1, 3), (2, 1, 2))}
L += ['', '== (2) LUCID FLEX 50K: evaluation size → funded size', hdr + ' | fees$/yr (10-19/20-26/25-26) | med sessions to 1st payout (no payout ≤ 252)']
res2 = {}
for lab, (qe, qf) in VARS.items():
    se, we = legbook(qe, scaled_lim(qe)); sf, wf = legbook(qf, scaled_lim(qf)); z = {}; fees = []; ttp = []
    for p, (lo, hi) in P.items():
        m = (se.index >= lo) & (se.index <= hi)
        ev, bl, pp, _ = sim_split(LP, se[m], we[m], sf[m], wf[m]); yrs = m.sum() / 252; months = sorted(set(se[m].index // 100))
        pm = set(d // 100 for d, _ in pp); gap = r_ = 0
        for mo in months: r_ = 0 if mo in pm else r_ + 1; gap = max(gap, r_)
        z[p] = dict(pm=100 * len(pm) / len(months), pays=len(pp) / yrs, blows=bl / yrs, net=(sum(a for _, a in pp) - ev * PRICE['lucid_flex_50k'][0]) / yrs, gap=gap)
        fees.append(ev * PRICE['lucid_flex_50k'][0] / yrs)
        X = [a[m] for a in (se, we, sf, wf)]; n = len(X[0]); tt = []
        for o in range(0, n - 20, 5):
            sl = slice(o, min(n, o + 252)); r = sim_split(LP, X[0].iloc[sl], X[1].iloc[sl], X[2].iloc[sl], X[3].iloc[sl])[3]
            tt.append(r if r is not None else np.nan)
        tt = np.array(tt, dtype=float); ttp.append((np.nanmedian(tt) if np.isfinite(tt).any() else np.nan, 100 * np.isnan(tt).mean()))
    res2[lab] = z
    L.append(fmt(lab, z) + ' | ' + '/'.join(f'{f_:.0f}' for f_ in fees) + ' | ' + ' / '.join(f'{a:.0f} ({b:.0f} %)' for a, b in ttp))
b2 = res2['base 3/1/3 → 3/1/3']; pass2 = []
for lab, z in res2.items():
    if lab.startswith('base'): continue
    ok = all(z[p]['pm'] > b2[p]['pm'] and z[p]['blows'] <= 1.25 * b2[p]['blows'] for p in P)
    if ok: pass2.append(lab)
VERD.append(f'(2) eval vs funded sizing: variants beating the base on months paid (all periods) with blowups ≤ 1.25× → {pass2 if pass2 else "none — FAIL"}')

# ── (3) volatility sizing ──────────────────────────────────────────────────────────────────────────────────────────
atr = pd.Series({d: ATR[d] for d in idx})
a250 = atr.rolling(250, min_periods=60).mean().shift(1).bfill()       # prior sessions only (bfill only for the first 60 days)
f_fixed = (atr / a250).values                                         # base paths are × ANOW/ATR14 → × ATR14/ATR250 gives × ANOW/ATR250
L += ['', f'== (3) VOLATILITY SIZING (price level normalised by the prior-250-session mean ATR; ATR_ref = ANOW = {ANOW:.0f})', hdr]
res3 = {}
for lab in ('FIXED', 'VOL'):
    acc = {}
    for name in ('lucid_flex_50k', 'etf_eod_50k'):
        q0 = PICK[name]
        if lab == 'FIXED': q = q0
        else:
            ratio = (a250 / atr).values
            q = tuple(np.minimum(40, np.maximum(1, np.floor(q0[j] * ratio + 0.5))) if q0[j] else 0 for j in range(3))
        s, ws = legbook(q, LIM[name], f=f_fixed)
        acc[name] = {p: run(name, s, ws, lo, hi) for p, (lo, hi) in P.items()}
        L.append(fmt(f'{name} {lab}', {p: stats([acc[name][p]]) for p in P}))
    res3[lab] = {p: stats([acc['lucid_flex_50k'][p], acc['etf_eod_50k'][p]]) for p in P}
    L.append(fmt(f'COMBO {lab}', res3[lab]))
ok3 = all(res3['VOL'][p]['pm'] > res3['FIXED'][p]['pm'] and res3['VOL'][p]['blows'] <= res3['FIXED'][p]['blows'] for p in P)
VERD.append(f'(3) volatility sizing: VOL beats FIXED on months paid with ≤ blowups in all periods → {"PASS" if ok3 else "FAIL"}')

L += ['', 'VERDICTS (pre-registered):'] + VERD
open(f'{OUT}/launch_cost_sizing.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
