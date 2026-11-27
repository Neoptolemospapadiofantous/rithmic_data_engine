#!/usr/bin/env python3
"""account_distributions.py — research/preregistered/2026-11-10_account_distributions.md. Research only.
Account-level decisions on DISTRIBUTIONS: fresh starts every 5 sessions, block-bootstrap steady state, paired variant comparisons,
own-account comparison. Frame S (ANOW = 20-session median on filled bars) headline, U real dollars; $2.50 per MNQ headline.
Lucid Flex 50K default product (40 % / 3 days) headline, live account modelled after the 5th payout (LV1)."""
import sys, time, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
DOC = __doc__
exec(open(f'{ROOT}/research/programs/abk_corrected_launch.py').read().split("# ── A. reconciliation")[0])
L = [DOC.strip().splitlines()[0], '']
def say(s=''): L.append(s); print(s, flush=True)
T0 = time.time()
FLAGS = f'{OUT}/flags_abkcfg_trades_filled.csv'
D = build(FILLED, FLAGS)
idx = np.array(D.idx); n = len(idx); SC = D.ANOW / D.atr; di = {d: j for j, d in enumerate(D.idx)}
say(f'filled bars: {n} sessions {idx[0]} → {idx[-1]}; ANOW {D.ANOW:.0f} pts; flags {len(D.F)}, weak-day {D.nW}, cascade {D.nK}')

# ── per-trade rebuild (for R4, slippage, guards) — same arithmetic as abk_corrected_launch.build ───────────────────────────
B1 = pd.read_csv(FILLED, header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
dt = pd.to_datetime(B1.t, unit='s'); B1['date'] = dt.dt.strftime('%Y%m%d').astype(int); B1['m'] = dt.dt.hour * 60 + dt.dt.minute; B1['wd'] = dt.dt.weekday
R_ = B1[(B1.m >= 570) & (B1.m < 960) & (B1.wd < 5)]
GA = {k: (g.m.values, g.o.values, g.h.values, g.l.values, g.c.values) for k, g in R_.groupby('date')}
del B1, R_, dt
TR = [[] for _ in range(n)]          # per day: (leg 0 flags / 1 weak / 2 cascade, em, xm, path pts (NM,), pts, stopout)
for r in D.F.itertuples():
    if r.date not in di: continue
    mm, o_, hi, lo, c_ = GA[r.date]; j = di[r.date]
    em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]); dr = 1 if r.side == 'LONG' else -1; xm = 955
    if r.reason in ('stop', 'target'):
        for t in range(len(mm)):
            if mm[t] > em and ((lo[t] <= r.stop or hi[t] >= r.tgt) if dr > 0 else (hi[t] >= r.stop or lo[t] <= r.tgt)): xm = int(mm[t]); break
    path = np.zeros(NM)
    for t in range(len(mm)):
        k = mm[t] - M0
        if k < 0 or k >= NM or mm[t] < em: continue
        if mm[t] < xm: adv = (lo[t] - r.entry) if dr > 0 else (r.entry - hi[t]); path[k] = max(adv, -abs(r.entry - r.stop))
        else: path[k] = r.pts
    path[max(0, xm - M0):] = r.pts
    TR[j].append((0, em, xm, path, float(r.pts), r.reason == 'stop'))
for j in range(n):
    d = D.idx[j]
    if D.Wn[j] > 0:
        TR[j].append((1, 570, 955, D.Wpp[j].copy(), float(D.Wg[j]), False))
    if D.Kn[j] > 0:
        mm, o_, hi, lo, c_ = GA[d]; a = D.atr[j]; o = o_[0]; side = 0
        for at, kk in KSET:
            b = np.nonzero(mm == at - 1)[0]
            if len(b) and abs(c_[b[0]] - o) > kk * a: side = 1 if c_[b[0]] > o else -1; em = at; E = c_[b[0]]; break
        st = E - side * 0.25 * a; xm = 955; stopout = False
        for t in np.nonzero(mm >= em)[0]:
            if mm[t] >= KX: xm = int(mm[t]); break
            if (lo[t] <= st) if side > 0 else (hi[t] >= st): xm = int(mm[t]); stopout = True; break
            if (hi[t] >= E + side * 0.75 * a) if side > 0 else (lo[t] <= E + side * 0.75 * a): xm = int(mm[t]); break
        TR[j].append((2, em, xm, D.Kpp[j].copy(), float(D.Kg[j]), stopout))
    TR[j].sort(key=lambda t: (t[1], (1, 0, 2).index(t[0])))       # tie order: weak-day, flags, cascade
del GA
LEGLIM = {'lucid': (-1300.0, -1500.0, -1200.0), 'etf': (-850.0, -1500.0, -800.0)}

def daily(c, frame='S', cost=2.5, rule='R0', guard=None, leglim=None, slip=0.0):
    cl = np.zeros(n); wo = np.zeros(n)
    for j in range(n):
        trs = TR[j]
        if not trs: continue
        s = SC[j] if frame == 'S' else 1.0
        acc = []
        for t in trs:
            if c[t[0]] == 0: continue
            if rule == 'R4' and any(u[1] <= t[1] < u[2] for u in acc): continue
            acc.append(t)
        if not acc: continue
        leg = np.zeros((3, NM)); lc = [0.0, 0.0, 0.0]
        for (lg, em, xm, path, pts, so) in acc:
            q = c[lg]; k0 = em - M0; p = 2.0 * q * s * path[k0:] - (cost + slip) * q; fin = 2.0 * q * s * pts - (cost + slip) * q
            if slip and so:
                kx = xm - M0
                if kx < NM: p[kx - k0:] -= slip * q
                fin -= slip * q
            leg[lg, k0:] += p; lc[lg] += fin
        if leglim is not None:
            for lg in range(3):
                hit = np.nonzero(leg[lg] <= leglim[lg])[0]
                if len(hit): leg[lg, hit[0]:] = leglim[lg]; lc[lg] = leglim[lg]
        tot = leg.sum(axis=0); close = lc[0] + lc[1] + lc[2]
        if guard is not None:
            hit = np.nonzero(tot <= -guard)[0]
            if len(hit): k = hit[0]; cl[j] = tot[k]; wo[j] = tot[:k + 1].min(); continue
        cl[j] = close; wo[j] = min(tot.min(), close)
    return cl, wo

# check against abk_corrected_launch.book()
for c in ((3, 1, 3), (2, 1, 2)):
    for fr in ('S', 'U'):
        a, b = daily(c, fr, 2.5); s0, w0 = book(D, c, fr, 2.5)
        say(f'check {c} frame {fr}: max |closed − book()| = {np.abs(a - s0.values).max():.6f} $; worst-open mean diff {float((b - w0.values).mean()):+.2f} $ (cost charged from the entry minute here)')

# ── account sims on arrays ─────────────────────────────────────────────────────────────────────────────────────────
def sim_lu(v, w, ec=0.40, emd=3, fee=80.5, live='LV1'):
    N = len(v); i = 0; cash = fees = 0.0; evals = blows = 0; pp = []
    while i < N:
        evals += 1; fees += fee; bal = peak = 50000.0; floor = 48000.0; best = 0.0; nd = 0; passed = False
        while i < N:
            x = v[i]; ww = x if x < w[i] else w[i]; i += 1; nd += 1
            if bal + ww <= floor: blows += 1; break
            bal += x
            if x > best: best = x
            if bal > peak: peak = bal
            f2 = peak - 2000.0
            if f2 > 50100.0: f2 = 50100.0
            if f2 > floor: floor = f2
            prof = bal - 50000.0
            if prof >= 3000.0 and nd >= emd and best <= ec * prof: passed = True; break
        if not passed: continue
        bal = peak = 50000.0; floor = 48000.0; wins = 0; cyc = 0.0; npay = 0; pinned = False; grad = False
        while i < N:
            x = v[i]; ww = x if x < w[i] else w[i]; pos = i; i += 1
            if bal + ww <= floor: blows += 1; break
            bal += x; cyc += x
            if bal > peak: peak = bal
            if x >= 150.0: wins += 1
            if not pinned:
                f2 = peak - 2000.0
                if f2 > 50100.0: f2 = 50100.0
                if f2 > floor: floor = f2
            prof = bal - 50000.0
            if wins >= 5 and prof > 0 and cyc > 0:
                amt = 2000.0 if 0.5 * prof > 2000.0 else 0.5 * prof
                if amt >= 500.0 and bal - amt >= 52100.0:
                    bal -= amt; cash += 0.9 * amt; pp.append(pos); npay += 1; wins = 0; cyc = 0.0; peak = bal; floor = 50100.0; pinned = True
                    if npay >= 5: grad = True; break
        if not grad or live == 'LVC': continue
        bal = peak = 0.0; floor = -2000.0; cum = 0.0; nd = 0; bonus = False          # live account
        while i < N:
            x = v[i]; ww = x if x < w[i] else w[i]; pos = i; i += 1; nd += 1
            if bal + ww <= floor: blows += 1; i += 10; break
            bal += x; cum += x
            if bal > peak: peak = bal
            f2 = peak - 2000.0
            if f2 > 100.0: f2 = 100.0
            if f2 > floor: floor = f2
            if live == 'LV1':
                if not bonus and cum >= 4000.0 and nd >= 20: cash += 1800.0; bonus = True; pp.append(pos)
                if bal >= 2600.0: amt = bal - 2100.0; bal -= amt; cash += 0.9 * amt; pp.append(pos); peak = bal
    return cash, fees, evals, blows, pp

def sim_et(v, w):
    N = len(v); i = 0; cash = fees = 0.0; evals = blows = 0; pp = []; caps = (1250.0, 1500.0, 1750.0, 2000.0)
    while i < N:
        evals += 1; fees += 347.0; bal = peak = 50000.0; floor = 48000.0; nd = 0; passed = False
        while i < N:
            x = v[i]; ww = x if x < w[i] else w[i]; i += 1; nd += 1
            if ww <= -1100.0 or bal + ww <= floor: blows += 1; break
            bal += x
            if bal > peak: peak = bal
            f2 = min(peak - 2000.0, 50100.0)
            if f2 > floor: floor = f2
            if bal - 50000.0 >= 3000.0 and nd >= 5: passed = True; break
        if not passed: continue
        fees += 87.0; bal = peak = 50000.0; floor = 48000.0; cyc = []; npay = 0; locked = False
        while i < N:
            x = v[i]; ww = x if x < w[i] else w[i]; pos = i; i += 1
            if (not locked and ww <= -1100.0) or bal + ww <= floor: blows += 1; break
            bal += x; cyc.append(x)
            if bal > peak: peak = bal
            if not locked and bal - 50000.0 >= 2100.0: locked = True
            floor = 50100.0 if locked else max(floor, peak - 2000.0)
            need = 8 if npay == 0 else 10
            if len(cyc) >= need and bal > 52100.0:
                best = max(cyc); atd = sum(1 for u in cyc if u >= 250.0 and u >= 0.30 * best)
                if atd >= need:
                    amt = min(caps[min(npay, 3)], bal - 52100.0)
                    if amt >= 100.0:
                        bal -= amt; cash += amt; pp.append(pos); npay += 1; cyc = []; peak = bal
                        floor = 50100.0 if locked else max(floor, peak - 2000.0)
    return cash, fees, evals, blows, pp

# equivalence with abk_corrected_launch sims (single path, 2020-26, its settings)
m_ = (idx >= 20200101) & (idx <= 20261231)
a, b = daily((3, 1, 3), 'S', 2.5); r0 = sim_lucid(pd.Series(a[m_], index=idx[m_]), pd.Series(b[m_], index=idx[m_]))
r1 = sim_lu(a[m_].tolist(), b[m_].tolist(), ec=0.5, emd=2, live='LVC')
a2, b2 = daily((2, 1, 2), 'S', 2.5); e0 = sim_etf(pd.Series(a2[m_], index=idx[m_]), pd.Series(b2[m_], index=idx[m_])); e1 = sim_et(a2[m_].tolist(), b2[m_].tolist())
say(f'check sims vs abk_corrected_launch (2020-26 single path): Lucid evals/payouts {r0["evals"]}/{len(r0["pays"])} vs {r1[2]}/{len(r1[4])}; ETF {e0["evals"]}/{len(e0["pays"])} vs {e1[2]}/{len(e1[4])}')
say()

PER = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), 'recent 2024-26': (20240101, 20261231)}
PM = {k: np.nonzero((idx >= lo) & (idx <= hi))[0] for k, (lo, hi) in PER.items()}
MON = idx // 100
RULES = {'default': dict(ec=0.40, emd=3, fee=80.5), 'addon': dict(ec=0.50, emd=2, fee=90.3), 'fee150': dict(ec=0.40, emd=3, fee=150.0)}

def fresh(arrs, per, H=252, step=5, rule='default', live='LV1'):
    """arrs: dict name → (closed, worst, 'lu'|'et'); returns per-start arrays for the combination of all accounts in arrs"""
    pos = PM[per]; out = dict(net=[], pm=[], first=[], ev=[], nopay=[], npay=[])
    for o in range(0, len(pos) - H + 1, step):
        sl = pos[o:o + H]; net = 0.0; months = set(); first = None; ev = 0; npay = 0
        for nm, (cl, wo, kind) in arrs.items():
            v = cl[sl].tolist(); w = wo[sl].tolist()
            cash, fees, e, bl, pp = sim_lu(v, w, live=live, **RULES[rule]) if kind == 'lu' else sim_et(v, w)
            net += cash - fees; ev += e; npay += len(pp)
            for p in pp: months.add(MON[sl[p]])
            if pp and (first is None or pp[0] + 1 < first): first = pp[0] + 1
        nm_ = len(set(MON[sl].tolist()))
        out['net'].append(net); out['pm'].append(100.0 * len(months) / nm_); out['first'].append(first if first else H + 1); out['ev'].append(ev); out['nopay'].append(first is None); out['npay'].append(npay)
    return {k: np.array(v, dtype=float) for k, v in out.items()}

def frow(label, z, H):
    q = np.percentile(z['net'], [5, 25, 50, 75, 95]); med = np.median(z['first'])
    return (f'{label:44s} n {len(z["net"]):3d} | net$ 5/25/50/75/95: {q[0]:+7.0f} {q[1]:+7.0f} {q[2]:+7.0f} {q[3]:+7.0f} {q[4]:+7.0f} | P(net>0) {100 * (z["net"] > 0).mean():3.0f}% | '
            f'%months paid med {np.median(z["pm"]):3.0f} mean {z["pm"].mean():3.0f} | no payout {100 * z["nopay"].mean():3.0f}% | evals {z["ev"].mean():4.1f} | 1st payout med ' + (f'{int(med)}' if med <= H else f'>{H}') + ' sess')

BASE = {}
def base(frame, cost):
    key = (frame, cost)
    if key not in BASE:
        lu = daily((3, 1, 3), frame, cost); et = daily((2, 1, 2), frame, cost); BASE[key] = (lu, et)
    return BASE[key]
def accts(lu, et):
    return {'Lucid 3/1/3': {'L': (lu[0], lu[1], 'lu')}, 'ETF 2/1/2': {'E': (et[0], et[1], 'et')}, 'BOTH': {'L': (lu[0], lu[1], 'lu'), 'E': (et[0], et[1], 'et')}}

# ── 1. fresh starts ────────────────────────────────────────────────────────────────────────────────────────────────────
say('== 1. FRESH STARTS (a new trader every 5 sessions; Lucid default product 40 % / 3 days $80.50, live account modelled LV1; ETF real rules)')
FS = {}
for frame, cost in (('S', 2.5), ('U', 2.5), ('S', 5.0), ('U', 5.0)):
    lu, et = base(frame, cost)
    for H in (252, 126):
        say(f'-- frame {frame}, ${cost:.2f} per MNQ, horizon {H} sessions' + ('  ← HEADLINE' if (frame, cost, H) == ('S', 2.5, 252) else ''))
        for per in PER:
            for nm, ar in accts(lu, et).items():
                z = fresh(ar, per, H); FS[(frame, cost, H, per, nm)] = z
                say(frow(f'{per} {nm}', z, H))
say()
say('-- rule / live-treatment variants, frame S, $2.50, 252 sessions (Lucid 3/1/3 and BOTH)')
lu, et = base('S', 2.5); VAR = {}
for lab, rule, live in (('add-on 50 % / 2 days $90.30', 'addon', 'LV1'), ('LV0: live income zero', 'default', 'LV0'), ('LVC: new evaluation after payout 5', 'default', 'LVC'), ('fee stress $150 per evaluation', 'fee150', 'LV1')):
    for per in ('2020-26', 'recent 2024-26'):
        for nm in ('Lucid 3/1/3', 'BOTH'):
            z = fresh(accts(lu, et)[nm], per, 252, rule=rule, live=live); VAR[(lab, per, nm)] = z
            say(frow(f'[{lab[:22]}] {per[:7]} {nm}', z, 252))
say(f'(elapsed {time.time() - T0:.0f}s)'); say()

# ── 2. steady state by block bootstrap ─────────────────────────────────────────────────────────────────────────────────
rng = np.random.default_rng(20261110); NB, BL, NP = 63, 20, 500
BIDX = {}
for per, pos in PM.items():
    st = rng.integers(0, len(pos) - BL + 1, size=(NP, NB)); BIDX[per] = (pos[(st[:, :, None] + np.arange(BL)[None, None, :]).reshape(NP, NB * BL)])
def boot(arrs, per, rule='default', live='LV1'):
    I = BIDX[per]; net = np.zeros(NP); pm = np.zeros(NP)
    cols = {nm: (cl[I], wo[I], kind) for nm, (cl, wo, kind) in arrs.items()}
    for p in range(NP):
        months = set(); t = 0.0
        for nm, (CL, WO, kind) in cols.items():
            cash, fees, e, bl, pp = sim_lu(CL[p].tolist(), WO[p].tolist(), live=live, **RULES[rule]) if kind == 'lu' else sim_et(CL[p].tolist(), WO[p].tolist())
            t += cash - fees; months |= set(x // 21 for x in pp)
        net[p] = t / 5.0; pm[p] = 100.0 * len(months) / 60.0
    return net, pm
def brow(label, net, pm):
    a = np.percentile(pm, [5, 50, 95]); b = np.percentile(net, [5, 50, 95])
    return f'{label:44s} % months paid 5/50/95: {a[0]:3.0f} {a[1]:3.0f} {a[2]:3.0f} | net $/yr 5/50/95: {b[0]:+7.0f} {b[1]:+7.0f} {b[2]:+7.0f} | P(net>0) {100 * (net > 0).mean():3.0f}%'
say('== 2. STEADY STATE — block bootstrap (20-session blocks, 500 paths × 5 years per period), frame S, $2.50')
BS = {}
for per in PER:
    for nm, ar in accts(lu, et).items():
        net, pm = boot(ar, per); BS[(per, nm, 'base')] = net; say(brow(f'{per} {nm}', net, pm))
for lab, rule, live in (('LV0 live income zero', 'default', 'LV0'), ('add-on 50 % / 2 days', 'addon', 'LV1')):
    for per in ('2020-26', 'recent 2024-26'):
        net, pm = boot(accts(lu, et)['Lucid 3/1/3'], per, rule=rule, live=live); say(brow(f'[{lab}] {per[:7]} Lucid 3/1/3', net, pm))
say(f'(elapsed {time.time() - T0:.0f}s)'); say()

# ── 3. decisions, paired ───────────────────────────────────────────────────────────────────────────────────────────────
rng2 = np.random.default_rng(7)
def ci_blocks(d, B=50, draws=2000):
    m = len(d)
    if m == 0: return (np.nan, np.nan)
    nb = int(np.ceil(m / B)); st = rng2.integers(0, m, size=(draws, nb)); ix = (st[:, :, None] + np.arange(B)[None, None, :]) % m
    mu = d[ix.reshape(draws, -1)[:, :m]].mean(axis=1); return np.percentile(mu, 5), np.percentile(mu, 95)
def paired(label, base_arrs, var_arrs, boot_base=None, do_boot=True):
    res = {}; txt = []
    for per in ('2020-26', 'recent 2024-26'):
        zb = fresh(base_arrs, per, 252); zv = fresh(var_arrs, per, 252)
        dn = zv['net'] - zb['net']; dp = (zv['net'] > 0).astype(float) - (zb['net'] > 0).astype(float)
        c1 = ci_blocks(dn); c2 = ci_blocks(dp)
        sig = (1 if (c1[0] > 0 and c2[0] > 0) else -1 if (c1[1] < 0 and c2[1] < 0) else 0); res[per] = sig
        txt.append(f'{per[:7]}: Δnet {dn.mean():+6.0f} [{c1[0]:+6.0f},{c1[1]:+6.0f}] ΔP(net>0) {100 * dp.mean():+4.0f}pp [{100 * c2[0]:+4.0f},{100 * c2[1]:+4.0f}] (var med {np.median(zv["net"]):+6.0f}, P {100 * (zv["net"] > 0).mean():3.0f}%)')
    bt = ''
    if do_boot:
        nb0, _ = boot(base_arrs, '2020-26'); nv0, _ = boot(var_arrs, '2020-26'); q = np.percentile(nv0 - nb0, [5, 50, 95]); bt = f' | bootstrap 2020-26 Δnet$/yr 5/50/95 {q[0]:+6.0f} {q[1]:+6.0f} {q[2]:+6.0f}'
    v = 'WINS' if all(s == 1 for s in res.values()) else 'LOSES' if all(s == -1 for s in res.values()) else 'no detectable difference'
    say(f'{label:40s} ' + ' | '.join(txt) + bt + f' → {v}')
    return v
say('== 3. DECISIONS — paired on the same fresh starts (252 sessions; 90 % CI by block bootstrap over starts) and the same bootstrap paths; frame S, $2.50')
bl = {'L': (lu[0], lu[1], 'lu')}; be = {'E': (et[0], et[1], 'et')}; bb = {**bl, **be}
def mk(c_l, c_e, **kw):
    kl = dict(kw); ke = dict(kw)
    if kw.get('leglim') == 'dep': kl['leglim'] = LEGLIM['lucid']; ke['leglim'] = LEGLIM['etf']
    a = daily(c_l, 'S', 2.5, **kl); b = daily(c_e, 'S', 2.5, **ke) if c_e else None
    return a, b
DEC = {}
say('-- baseline = Lucid 3/1/3 alone')
for lab, kw in (('(a) R4 one position at a time', dict(rule='R4')), ('(b) account flatten −800', dict(guard=800)), ('(b) account flatten −1,000', dict(guard=1000)), ('(b) account flatten −1,500', dict(guard=1500)),
                ('(b) deployed per-leg flattens', dict(leglim='dep')), ('(d) +2 ticks entry and stop', dict(slip=1.0))):
    a, b = mk((3, 1, 3), (2, 1, 2), **kw); DEC[('L', lab)] = paired(lab + ' [Lucid]', bl, {'L': (a[0], a[1], 'lu')})
    DEC[('B', lab)] = paired(lab + ' [both]', bb, {'L': (a[0], a[1], 'lu'), 'E': (b[0], b[1], 'et')})
for lab, c in (('(c) size 1/1/1', (1, 1, 1)), ('(c) size 2/1/2', (2, 1, 2)), ('(c) size 5/2/5', (5, 2, 5)), ('(c) flags only 3/0/0', (3, 0, 0)), ('(c) flags only 5/0/0', (5, 0, 0))):
    a = daily(c, 'S', 2.5); DEC[('L', lab)] = paired(lab + ' [Lucid]', bl, {'L': (a[0], a[1], 'lu')})
DEC[('L', '(e)')] = paired('(e) add ETF 2/1/2 to Lucid [both − Lucid]', bl, bb)
say(f'(elapsed {time.time() - T0:.0f}s)'); say()

# ── 4. own account ─────────────────────────────────────────────────────────────────────────────────────────────────────
say('== 4. OWN ACCOUNT (no prop rules), $2.50 per MNQ: net $/yr (calendar years) · max drawdown (EOD peak → intraday worst) · worst 252-session window · worst day')
P3 = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
for c in ((3, 1, 3), (10, 2, 1)):
    for fr in ('U', 'S'):
        cl, wo = daily(c, fr, 2.5); row = []
        for k, (lo, hi) in P3.items():
            m = (idx >= lo) & (idx <= hi); x = cl[m]; w = wo[m]
            yrs = (pd.Timestamp(str(idx[m][-1])) - pd.Timestamp(str(idx[m][0]))).days / 365.25
            eq = np.cumsum(x); before = np.concatenate([[0.0], eq[:-1]]); peak = np.maximum.accumulate(np.concatenate([[0.0], eq]))[:-1]
            dd = float((peak - (before + np.minimum(w, x))).max()); roll = pd.Series(x).rolling(252).sum().min() if len(x) >= 252 else float('nan')
            row.append(f'{k}: {x.sum() / yrs:+7.0f}/yr DD {dd:6.0f} worst12m {roll:+7.0f} worst day {np.minimum(w, x).min():+6.0f}')
        say(f'{"%d/%d/%d" % c:8s} frame {fr} | ' + ' | '.join(row))
say('  (earlier "+$33.0k/yr, DD $11.9k" for 10/2/1 came from the frame scaled to ATR 680 at $5 — superseded by the rows above)')
say()

# ── verdict ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def chk(z): return np.median(z['net']) > 0 and (z['net'] > 0).mean() >= 0.60
better = 'BOTH' if np.median(FS[('S', 2.5, 252, '2020-26', 'BOTH')]['net']) > np.median(FS[('S', 2.5, 252, '2020-26', 'Lucid 3/1/3')]['net']) else 'Lucid 3/1/3'
ok = all(chk(FS[('S', 2.5, 252, per, better)]) for per in ('2020-26', 'recent 2024-26'))
def line(tag, get):
    return f'{tag}: ' + ', '.join(f'{per[:7]} {nm[:5]} med {np.median(get(per, nm)["net"]):+.0f} P {100 * (get(per, nm)["net"] > 0).mean():.1f}%' for per in ('2020-26', 'recent 2024-26') for nm in ('Lucid 3/1/3', 'BOTH'))
say(f'VERDICT "prop is worth it" (frame S, $2.50, default product, LV1, 252-session fresh starts; better of Lucid / both in 2020-26 = {better}; needs median net > 0 and P(net > 0) ≥ 60 % in 2020-26 AND recent): ' + ('PASS' if ok else 'FAIL'))
say('  ' + line('headline', lambda per, nm: FS[('S', 2.5, 252, per, nm)]))
say('  ' + line('LV0', lambda per, nm: VAR[('LV0: live income zero', per, nm)]))
say('  ' + line('add-on', lambda per, nm: VAR[('add-on 50 % / 2 days $90.30', per, nm)]))
say('  ' + line('fee $150', lambda per, nm: VAR[('fee stress $150 per evaluation', per, nm)]))
say('  ' + line('frame U', lambda per, nm: FS[('U', 2.5, 252, per, nm)]))
open(f'{OUT}/account_distributions.txt', 'w').write('\n'.join(L) + '\n')
