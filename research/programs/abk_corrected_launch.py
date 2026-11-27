#!/usr/bin/env python3
"""abk_corrected_launch.py — research/preregistered/2026-11-10_launch_corrected.md. Research only.
Corrected launch sim: filled bars, ANOW = median of the last 20 ATR14, three dollar frames (U unscaled / S scaled, cost unscaled /
S2 scaled incl. cost), cost $2.50 (headline) and $5.00 per MNQ, Lucid Flex 50K by its official pages (MLL to $50,100 after a
payout, 5 payouts then live), ETF EOD 50K real rules. Leg generators copied unchanged from abk_monthly.py / abk_monthly_firms.py."""
import os, sys, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
FILLED = '/media/theone/381C48C51C48803C/databento_20261110/cache_filled/NQ.csv'
UNFILLED = f'{ROOT}/data/edge_lab/cache/NQ.csv'
M0, M1 = 570, 955; NM = M1 - M0
KX = 955; KSET = ((590, 0.2), (630, 0.35), (660, 0.35), (690, 0.35))
L = [__doc__.strip().splitlines()[0], '']
def say(s=''): L.append(s); print(s, flush=True)

vix = {}
for r in pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv').itertuples():
    mo, dd, yy = r.DATE.split('/'); vix[int(yy) * 10000 + int(mo) * 100 + int(dd)] = r.CLOSE
vd = np.array(sorted(vix))
def pvix(d):
    i = np.searchsorted(vd, d) - 1; return vix[vd[i]] if i >= 0 else None

class Data: pass
def build(cache, flags_csv, keep_short=True, anow_median=True):
    B1 = pd.read_csv(cache, header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
    dt = pd.to_datetime(B1.t, unit='s'); B1['date'] = dt.dt.strftime('%Y%m%d').astype(int); B1['m'] = dt.dt.hour * 60 + dt.dt.minute; B1['wd'] = dt.dt.weekday
    R = B1[(B1.m >= 570) & (B1.m < 960) & (B1.wd < 5)]
    GA = {k: g.reset_index(drop=True) for k, g in R.groupby('date')}
    alld = sorted(GA); full = [d for d in alld if len(GA[d]) >= 350]
    ATR = {}; Wp, Kp, Kinfo = {}, {}, {}; atr = None; prev = None; prevd = None; hist = []
    fullset = set(full)
    for d in alld:
        g = GA[d]
        if d not in fullset:
            if atr is not None and keep_short: ATR[d] = atr          # short session: flags only, no W / K, no ATR update
            continue
        o, h, l, c = g.o.iloc[0], g.h.max(), g.l.min(), g.c.iloc[-1]
        if prev is not None and atr is not None:
            ATR[d] = atr; ph, pl, pc = prev; v = pvix(d)
            if (pc - pl) / max(ph - pl, 1e-9) <= 0.3 and v is not None and v >= 20:
                ex = g[g.m >= 955]; Wp[d] = (ex.o.iloc[0] if len(ex) else c) - o
            side = 0
            for at, k in KSET:
                b = g[g.m == at - 1]
                if len(b) and abs(b.c.iloc[0] - o) > k * atr: side = 1 if b.c.iloc[0] > o else -1; em = at; E = b.c.iloc[0]; break
            if side:
                st = E - side * 0.25 * atr; tg = E + side * 0.75 * atr; res = None
                for b in g[g.m >= em].itertuples():
                    if b.m >= KX: res = (b.o - E) * side; break
                    if (b.l <= st) if side > 0 else (b.h >= st): res = -0.25 * atr; break
                    if (b.h >= tg) if side > 0 else (b.l <= tg): res = 0.75 * atr; break
                Kp[d] = res if res is not None else (c - E) * side; Kinfo[d] = (side, em, E, atr)
        gap = prevd is not None and (pd.Timestamp(str(d)) - pd.Timestamp(str(prevd))).days > 10
        tr = (h - l) if (prev is None or gap) else max(h - l, abs(h - prev[2]), abs(l - prev[2]))
        atr = tr if atr is None else atr + (tr - atr) / 14; prev = (h, l, c); prevd = d; hist.append(atr)
    D = Data(); D.ANOW_last = atr; D.ANOW = float(np.median(hist[-20:])) if anow_median else atr
    F = pd.read_csv(flags_csv, header=None).iloc[:, :12]
    F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    idx = [d for d in alld if d in ATR]; di = {d: j for j, d in enumerate(idx)}
    D.idx = idx; D.atr = np.array([ATR[d] for d in idx]); D.F = F; D.nW = len(Wp); D.nK = len(Kp)
    D.dropped_flags = int((~F.date.isin(set(idx))).sum())
    D.Ag = F.groupby('date').pts.sum().reindex(idx, fill_value=0.0).values; D.An = F.groupby('date').size().reindex(idx, fill_value=0).values
    D.Wg = pd.Series(Wp, dtype=float).reindex(idx, fill_value=0.0).values; D.Wn = pd.Series({d: 1 for d in Wp}, dtype=float).reindex(idx, fill_value=0).values
    D.Kg = pd.Series(Kp, dtype=float).reindex(idx, fill_value=0.0).values; D.Kn = pd.Series({d: 1 for d in Kp}, dtype=float).reindex(idx, fill_value=0).values
    # minute paths in POINTS, unscaled (abk_monthly_firms.py leg_paths): each open leg at its adverse bar extreme, closed legs at their result
    Ap = np.zeros((len(idx), NM)); Wpp = np.zeros_like(Ap); Kpp = np.zeros_like(Ap)
    for r in F.itertuples():
        if r.date not in di: continue
        g = GA[r.date]; lo = g.l.values; hi = g.h.values; mm = g.m.values; j = di[r.date]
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
        Ap[j] += path
    for d in Wp:
        g = GA[d]; j = di[d]; o = g.o.iloc[0]; k = g.m.values - M0; ok = (k >= 0) & (k < NM); Wpp[j, k[ok]] = g.l.values[ok] - o
    for d, (side, em, E, a) in Kinfo.items():
        g = GA[d]; j = di[d]; st = E - side * 0.25 * a; done = None
        for b in g[g.m >= em].itertuples():
            k = b.m - M0
            if k >= NM: break
            if done is None and b.m >= KX: done = (b.o - E) * side
            if done is not None: Kpp[j, k] = done; continue
            if (b.l <= st) if side > 0 else (b.h >= st): done = -0.25 * a; Kpp[j, k] = done; continue
            if (b.h >= E + side * 0.75 * a) if side > 0 else (b.l <= E + side * 0.75 * a): done = 0.75 * a; Kpp[j, k] = done; continue
            Kpp[j, k] = (b.l - E) if side > 0 else (E - b.h)
    D.Ap, D.Wpp, D.Kpp = Ap, Wpp, Kpp
    return D

def book(D, c, frame, cost, lim=None):
    """(closed $ per day, worst open $ of the day) for MNQ counts c = (flags, weak, cascade)"""
    sc = np.ones(len(D.idx)) if frame == 'U' else D.ANOW / D.atr
    csc = sc if frame == 'S2' else np.ones(len(D.idx))
    tot_close = np.zeros(len(D.idx)); tot_path = np.zeros((len(D.idx), NM))
    for i, (q, path, g, n) in enumerate(((c[0], D.Ap, D.Ag, D.An), (c[1], D.Wpp, D.Wg, D.Wn), (c[2], D.Kpp, D.Kg, D.Kn))):
        if q == 0: continue
        cst = cost * q * n * csc
        P = 2.0 * q * path * sc[:, None] - cst[:, None]; cl = 2.0 * q * g * sc - cst
        if lim is not None:                              # deployed per-leg flatten (launch_real_limits.py capped())
            hit = P <= lim[i]; anyhit = hit.any(axis=1); first = np.where(anyhit, hit.argmax(axis=1), NM)
            P = np.where(np.arange(NM)[None, :] >= first[:, None], lim[i], P); cl = np.where(anyhit, lim[i], cl)
        tot_close += cl; tot_path += P
    worst = np.minimum(tot_path.min(axis=1), tot_close)
    return pd.Series(tot_close, index=D.idx), pd.Series(worst, index=D.idx)

def sim_lucid(x, wx, eval_lock=True, pos_cycle=True, mll_after=True, max_pay=5, policy='buffer', first_only=False):
    start, dd, lock, et, emd, ec = 50000.0, 2000.0, 100.0, 3000.0, 2, 0.50
    days = x.index.values; vals = x.values; wv = wx.values; N = len(vals); i = 0
    evals = fails = passes = breaches = grads = 0; pays = []
    while i < N:
        evals += 1; bal = peak = start; floor = start - dd; best = 0.0; nd = 0; passed = False
        while i < N:                                   # evaluation
            v = vals[i]; w = min(wv[i], v); i += 1; nd += 1
            if bal + w <= floor: fails += 1; break
            bal += v; best = max(best, v); peak = max(peak, bal)
            floor = max(floor, min(peak - dd, start + lock) if eval_lock else peak - dd)
            prof = bal - start
            if prof >= et and nd >= emd and best <= ec * prof: passed = True; break
        if not passed: continue
        passes += 1; bal = peak = start; floor = start - dd; wins = 0; cyc = 0.0; npay = 0; pinned = False
        while i < N:                                   # funded
            v = vals[i]; w = min(wv[i], v); d = days[i]; i += 1
            if bal + w <= floor: breaches += 1; break
            bal += v; cyc += v; peak = max(peak, bal)
            if v >= 150.0: wins += 1
            if not pinned: floor = max(floor, min(peak - dd, start + lock))
            prof = bal - start
            if wins >= 5 and prof > 0 and (cyc > 0 or not pos_cycle):
                amt = min(2000.0, 0.5 * prof)
                if amt >= 500.0 and (policy == 'first' or bal - amt >= start + dd + lock):
                    bal -= amt; pays.append((d, 0.9 * amt)); npay += 1; wins = 0; cyc = 0.0; peak = bal
                    if first_only: return dict(evals=evals, fails=fails, passes=passes, breaches=breaches, grads=grads, pays=pays, fee=80.5 * evals)
                    if mll_after: floor = start + lock; pinned = True
                    if max_pay and npay >= max_pay: grads += 1; break
    return dict(evals=evals, fails=fails, passes=passes, breaches=breaches, grads=grads, pays=pays, fee=80.5 * evals)

def sim_etf(x, wx, first_only=False):                    # launch_real_limits.py sim_etf_real, unchanged rules
    start, dd, lock, dll = 50000.0, 2000.0, 100.0, 1100.0; et, emd = 3000.0, 5
    caps = [1250.0, 1500.0, 1750.0, 2000.0]; net_floor = start + dd + lock
    days = x.index.values; vals = x.values; wv = wx.values; N = len(vals); i = 0; evals = fails = passes = breaches = 0; pays = []
    def res(): return dict(evals=evals, fails=fails, passes=passes, breaches=breaches, grads=0, pays=pays, fee=347.0 * evals + 87.0 * passes)
    while i < N:
        evals += 1; bal = peak = start; floor = start - dd; nd = 0; passed = False
        while i < N:
            v = vals[i]; w = min(wv[i], v); i += 1; nd += 1
            if w <= -dll or bal + w <= floor: fails += 1; break
            bal += v; peak = max(peak, bal); floor = max(floor, min(peak - dd, start + lock))
            if bal - start >= et and nd >= emd: passed = True; break
        if not passed: continue
        passes += 1; bal = peak = start; floor = start - dd; cyc_days = []; npay = 0; locked = False
        while i < N:
            v = vals[i]; w = min(wv[i], v); d = days[i]; i += 1
            if (not locked and w <= -dll) or bal + w <= floor: breaches += 1; break
            bal += v; cyc_days.append(v); peak = max(peak, bal)
            if not locked and bal - start >= dd + lock: locked = True
            floor = start + lock if locked else max(floor, peak - dd)
            need = 8 if npay == 0 else 10; best = max(cyc_days) if cyc_days else 0.0
            atd = sum(1 for u in cyc_days if u >= 250.0 and u >= 0.30 * best)
            if atd >= need and bal > net_floor:
                amt = min(caps[min(npay, len(caps) - 1)], bal - net_floor)
                if amt >= 100.0:
                    bal -= amt; pays.append((d, amt)); npay += 1; cyc_days = []; peak = bal
                    if first_only: return res()
                    floor = start + lock if locked else max(floor, peak - dd)
    return res()

P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
def cal(idxv):
    a, b = pd.Timestamp(str(idxv[0])), pd.Timestamp(str(idxv[-1])); yrs = (b - a).days / 365.25
    months = [p.year * 100 + p.month for p in pd.period_range(a, b, freq='M')]; return yrs, months
def stats(runs, idxv, skip_months=()):
    yrs, months = cal(idxv); months = [m for m in months if m not in skip_months]
    pm = set(); cash = fee = 0.0; npay = ev = bl = 0
    for r in runs:
        pm |= set(int(d) // 100 for d, _ in r['pays']); cash += sum(a for _, a in r['pays']); fee += r['fee']
        npay += len(r['pays']); ev += r['evals']; bl += r['fails'] + r['breaches']
    gap = run_ = 0
    for m in months: run_ = 0 if m in pm else run_ + 1; gap = max(gap, run_)
    return dict(pm=100 * len(pm & set(months)) / len(months), pays=npay / yrs, ev=ev / yrs, bl=bl / yrs, net=(cash - fee) / yrs, gap=gap)
def cut(s, lo, hi): return s[(s.index >= lo) & (s.index <= hi)]
def first_pay(simf_list, lo, hi, H=252, step=5):
    """median sessions to the first payout from a fresh start; share of starts with none inside H sessions"""
    xs = [(cut(s, lo, hi), cut(w, lo, hi), f) for s, w, f in simf_list]; N = len(xs[0][0]); out = []
    for o in range(0, N - H + 1, step):
        best = None
        for s, w, f in xs:
            r = f(s.iloc[o:o + H], w.iloc[o:o + H], first_only=True)
            if r['pays']:
                k = int(np.searchsorted(s.index.values[o:o + H], r['pays'][0][0])) + 1; best = k if best is None else min(best, k)
        out.append(best)
    got = [k for k in out if k is not None]
    if not out: return 'n/a'
    med = np.median([k if k is not None else 10**6 for k in out])
    return (f'{int(med):3d}' if med < 10**6 else '>252') + f' sess, none in a year {100 * (1 - len(got) / len(out)):3.0f}% (n {len(out)})'
def fmt(label, z): return f'{label:46s} ' + ' | '.join(f'{k}: {z[k]["pm"]:3.0f}% {z[k]["pays"]:5.1f} {z[k]["ev"]:5.1f} {z[k]["bl"]:5.1f} {z[k]["net"]:+8.0f} {z[k]["gap"]:3d}' for k in z)
HDR = f'{"row":46s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"pay/y":>5s} {"ev/y":>5s} {"bl/y":>5s} {"net$/yr":>8s} {"gap":>3s}' for k in P)

# ── A. reconciliation with the independent sim (its settings: UNFILLED bars + list, U, $0.50, no eval lock, no positive cycle) ──
say('== A. Reconciliation with independent_account_sim.py (flags only, 3 MNQ, Lucid Flex 50K)')
DU = build(UNFILLED, f'{OUT}/flags_abkcfg_trades.csv', keep_short=True, anow_median=False)
say(f'unfilled bars: {len(DU.idx)} sessions kept (short sessions kept for flags), flag trades outside them {DU.dropped_flags}; old ANOW (last-day snapshot) {DU.ANOW_last:.0f} pts')
PI = {'2010-07..2019-12': (20100701, 20191231), '2020-01..2026-11': (20200101, 20261130), '2025-01..2026-11': (20250101, 20261130)}
TARGET = {'2010-07..2019-12': (1, 1, 13), '2020-01..2026-11': (7, 5, 16), '2025-01..2026-11': (3, 2, 2)}
s, w = book(DU, (3, 0, 0), 'U', 0.5)
td = s.index[(DU.An > 0)]                                   # its clock: trade days only
s_t, w_t = s[td], w[td]
for k, (lo, hi) in PI.items():
    r = sim_lucid(cut(s_t, lo, hi), cut(w_t, lo, hi), eval_lock=False, pos_cycle=False, mll_after=False, max_pay=None, policy='first')
    r2 = sim_lucid(cut(s, lo, hi), cut(w, lo, hi), eval_lock=False, pos_cycle=False, mll_after=False, max_pay=None, policy='first')
    say(f'  {k}: independent sim evals/passes/payouts {TARGET[k]} | this engine, its settings, trade days only {(r["evals"], r["passes"], len(r["pays"]))} | '
        f'all sessions {(r2["evals"], r2["passes"], len(r2["pays"]))} | net $/yr (its year count) {(sum(a for _, a in r["pays"]) - r["fee"]) / {"2010-07..2019-12": 9.5, "2020-01..2026-11": 6.5, "2025-01..2026-11": 1.5}[k]:+.0f}')
say('  then the OFFICIAL rules on the same unfilled book (U, $0.50): eval lock kept, positive cycle, MLL → 50,100 after a payout, 5 payouts then live')
for pol in ('first', 'buffer'):
    z = {}
    for k, (lo, hi) in PI.items():
        x = cut(s, lo, hi); z[k] = stats([sim_lucid(x, cut(w, lo, hi), policy=pol)], x.index.values, skip_months=(202604, 202605, 202606, 202607, 202608))
    say('  ' + fmt(f'official rules, policy {pol}', z))
say()

# ── B. corrected runs on the filled bars ──────────────────────────────────────────────────────────────
D = build(FILLED, f'{OUT}/flags_abkcfg_trades_filled.csv')
say(f'== B. Filled bars: {len(D.idx)} sessions ({D.idx[0]} → {D.idx[-1]}); flags {len(D.F)} (outside kept sessions {D.dropped_flags}), weak-day {D.nW}, cascade {D.nK}')
say(f'ANOW corrected = median of the last 20 ATR14 = {D.ANOW:.0f} pts (last-day value {D.ANOW_last:.0f}; the old engine used 680). Scale factor ANOW/ATR by period: '
    + ', '.join(f'{k} ×{np.mean(D.ANOW / D.atr[(np.array(D.idx) >= lo) & (np.array(D.idx) <= hi)]):.2f}' for k, (lo, hi) in P.items()))
say('columns: % months paid, payouts/yr, evaluations/yr, blowups/yr (failed evals + funded breaches), net $/yr, longest gap (months); calendar years')
say('Lucid: official rules, 5 payouts then live (live income not modelled), policy "buffer" unless stated. ETF: real rules. No flattens (R0).')
LIM = {'lucid': (-1300.0, -1500.0, -1200.0), 'etf': (-850.0, -1500.0, -800.0)}
def runset(frame, cost, lucid_kw=None, lim=False, sizes=((3, 0, 0), (3, 1, 3), (2, 1, 2))):
    lucid_kw = lucid_kw or {}
    fo = book(D, sizes[0], frame, cost); lu = book(D, sizes[1], frame, cost, LIM['lucid'] if lim else None); et = book(D, sizes[2], frame, cost, LIM['etf'] if lim else None)
    out = {n: {} for n in ('flags', 'lucid', 'etf', 'combo')}
    for k, (lo, hi) in P.items():
        ix = cut(lu[0], lo, hi).index.values
        rf = sim_lucid(cut(fo[0], lo, hi), cut(fo[1], lo, hi), **lucid_kw); rl = sim_lucid(cut(lu[0], lo, hi), cut(lu[1], lo, hi), **lucid_kw); re_ = sim_etf(cut(et[0], lo, hi), cut(et[1], lo, hi))
        out['flags'][k] = stats([rf], ix); out['lucid'][k] = stats([rl], ix); out['etf'][k] = stats([re_], ix); out['combo'][k] = stats([rl, re_], ix)
    return out, (fo, lu, et)
RES = {}
for cost in (2.5, 5.0):
    say(); say(f'-- cost ${cost:.2f} per MNQ per trade{" (HEADLINE cost)" if cost == 2.5 else " (stress)"}'); say(HDR)
    for frame in ('U', 'S', 'S2'):
        out, bk = runset(frame, cost); RES[(frame, cost)] = (out, bk)
        for n, lab in (('flags', 'Lucid flags only 3/0/0'), ('lucid', 'Lucid 3/1/3'), ('etf', 'ETF 2/1/2'), ('combo', 'COMBO Lucid 3/1/3 + ETF 2/1/2')):
            say(fmt(f'[{frame}] {lab}', out[n]))
say(); say('-- variants in the headline frame (S2, $2.50)'); say(HDR)
for lab, kw, lim in (('policy "first" (pay on the first eligible day)', dict(policy='first'), False),
                     ('no 5-payout cap (account continues)', dict(max_pay=None), False),
                     ('old engine rules (MLL stays, no cap, first)', dict(mll_after=False, max_pay=None, policy='first'), False),
                     ('deployed per-leg flattens', {}, True)):
    out, _ = runset('S2', 2.5, kw, lim)
    say(fmt(f'[S2] Lucid 3/1/3 — {lab}', out['lucid'])); say(fmt(f'[S2] COMBO — {lab}', out['combo']))
say(); say('-- median sessions to the FIRST payout from a fresh start (starts every 5 sessions, 252-session horizon)')
for frame in ('U', 'S2'):
    _, (fo, lu, et) = RES[(frame, 2.5)]
    for k in ('2020-26', '2025-26'):
        lo, hi = P[k]
        say(f'[{frame}] {k}: Lucid 3/1/3 {first_pay([(lu[0], lu[1], sim_lucid)], lo, hi)} | ETF 2/1/2 {first_pay([(et[0], et[1], sim_etf)], lo, hi)} | '
            f'either {first_pay([(lu[0], lu[1], sim_lucid), (et[0], et[1], sim_etf)], lo, hi)}')

# ── C. size sweep, description only ───────────────────────────────────────────────────────────────
say(); say('== C. Size sweep — Lucid, frame U (real dollars), $2.50, official rules, policy buffer — DESCRIPTION ONLY, not a selection')
PS = {k: P[k] for k in ('2020-26', '2025-26')}
say(f'{"flags/weak/cascade MNQ":46s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"pay/y":>5s} {"ev/y":>5s} {"bl/y":>5s} {"net$/yr":>8s} {"gap":>3s}' for k in PS))
for c in ((3, 1, 3), (5, 2, 5), (8, 3, 8), (10, 2, 1)):
    s, w = book(D, c, 'U', 2.5); z = {}
    for k, (lo, hi) in PS.items():
        x = cut(s, lo, hi); z[k] = stats([sim_lucid(x, cut(w, lo, hi))], x.index.values)
    x25 = cut(s, *P['2025-26'])
    say(fmt('%d/%d/%d' % c, z) + f' | 2025-26 mean $/session {x25.mean():+.0f}, sd {x25.std():.0f}, worst open day {cut(w, *P["2025-26"]).min():+.0f}')

# ── verdict ───────────────────────────────────────────────────────────────────────────────────────
h = RES[('S2', 2.5)][0]['combo']; u = RES[('U', 2.5)][0]['combo']
ok1 = all(h[k]['pm'] >= 50 and h[k]['net'] > 0 for k in P); ok2 = u['2025-26']['net'] > 0
say(); say(f'VERDICT (pre-registered: headline S2 / $2.50 combo ≥ 50 % of months and net > 0 in all three periods: {"yes" if ok1 else "NO"} — '
           + ', '.join(f'{k} {h[k]["pm"]:.0f}% {h[k]["net"]:+.0f}' for k in P) + f'; frame U 2025-26 combo net > 0: {"yes" if ok2 else "NO"} ({u["2025-26"]["net"]:+.0f})): '
           + ('PASS' if ok1 and ok2 else 'FAIL — expectations restated to the headline-frame rows above'))
open(f'{OUT}/launch_corrected.txt', 'w').write('\n'.join(L) + '\n')
