#!/usr/bin/env python3
"""level_exits.py — research/preregistered/2026-11-03_level_exits.md. Read-only.
VWAP / volume-profile levels as STOPS and TARGETS on the opening trades that already work (entry kept, exit changed),
vs the original exit and vs the same rule on random pseudo-levels."""
import csv, math, sys, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
LEGS = {'pdm_mom': (f'{A}/pdm_mom__full.wf_trades.csv', (2,)), 'pdm_gap': (f'{A}/pdm_gap__full.wf_trades.csv', (2,)),
        'gap_or_retest': (f'{A}/gap_or_retest__full.wf_trades.csv', (2,)),
        'gor_rr075': (f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv', (0.75,)),
        'so_cascade': (f'{RR}/so_cascade__full.wf_trades.csv', (2, 3))}
COST, STOPX, TODAY_ATR = 1.36, 0.5, 307.0
NDRAW = int(sys.argv[1]) if len(sys.argv) > 1 else 100
rng = np.random.default_rng(20261103)
VARS = ['T', 'Tc', 'S', 'TR', 'ST', 'STR']

a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
order = np.lexsort((t,)); a, t, day, mod = a[order], t[order], day[order], mod[order]
ds, starts = np.unique(day, return_index=True); ends = np.append(starts[1:], len(t))
DIX = {int(d): (int(s), int(e)) for d, s, e in zip(ds, starts, ends)}

def profile(c, v):   # identical to level_probability_map.py
    ok = ~np.isnan(c) & (v > 0); c, v = c[ok], v[ok]
    if len(c) < 60: return None
    w = 0.0005 * c.mean(); b = np.floor(c / w).astype(int); lo = b.min()
    vol = np.bincount(b - lo, weights=v); poc = int(vol.argmax()); tot = vol.sum(); L = R = poc; acc = vol[poc]
    while acc < 0.7 * tot:
        nl = vol[L - 1] if L > 0 else -1; nr = vol[R + 1] if R + 1 < len(vol) else -1
        if nr >= nl: R += 1; acc += vol[R]
        else: L -= 1; acc += vol[L]
    return (lo + poc + 0.5) * w, (lo + R + 1) * w, (lo + L) * w

def rth(d):
    if d not in DIX: return None
    s, e = DIX[d]; m = mod[s:e]; k = np.nonzero((m >= 570) & (m < 960))[0] + s
    return k if len(k) >= 300 else None

_static = {}
def static_levels(d):
    if d in _static: return _static[d]
    out = None; pd_ = d - 1
    while pd_ > d - 8 and rth(pd_) is None: pd_ -= 1
    pk = rth(pd_)
    if pk is not None:
        pp = profile(a[pk, 4], a[pk, 5])
        s, e = DIX[d]; on = list(np.nonzero(mod[s:e] < 570)[0] + s)
        if d - 1 in DIX: s1, e1 = DIX[d - 1]; on = list(np.nonzero(mod[s1:e1] >= 1080)[0] + s1) + on
        on = np.array(on, int)
        if pp is not None and len(on) > 60:
            op = profile(a[on, 4], a[on, 5])
            if op is not None:
                out = np.array([pp[0], pp[1], pp[2], np.nanmax(a[pk, 2]), np.nanmin(a[pk, 3]),
                                op[0], op[1], op[2], np.nanmax(a[on, 2]), np.nanmin(a[on, 3])])
    _static[d] = out; return out

def sim(P, o, h, l, sp, tp):
    """long-space path (edge_lab simulate): sp per bar array, tp scalar (inf = none). Returns gross, stopped, mae, x."""
    n = len(o); k0 = np.arange(n) > 0
    sop = k0 & (o <= sp); sev = sop | (l <= sp)
    top = k0 & (o >= tp); tev = top | (h >= tp)
    si = int(np.argmax(sev)) if sev.any() else n; ti = int(np.argmax(tev)) if tev.any() else n
    if si < n and si <= ti: x = si; px = o[x] if sop[x] else sp[x]; st = True
    elif ti < n: x = ti; px = o[x] if top[x] else tp; st = False
    else: return None
    return px - P, st, min(float(np.min(l[:x + 1])) - P, px - P), x

TR = []   # one dict per trade
for leg, (path, rrs) in LEGS.items():
    nm = 0; nt = 0
    for r in csv.DictReader(open(path)):
        ymd = int(r['date']); ent = int(float(r['entry_epoch'])); d = ent // 86400
        k = rth(d); S = static_levels(d)
        if k is None or S is None: continue
        ti = np.nonzero(t[k] == ent)[0]
        if not len(ti): continue
        e = int(ti[0]); B = a[k]; m = mod[k]
        fl = np.nonzero(m >= 955)[0]
        dr = int(float(r['dir'])); stp = float(r['stop_pts']); atr = float(r['atr']); g0 = float(r['gross_pts'])
        o, h, l, c, v = B[:, 1], B[:, 2], B[:, 3], B[:, 4], np.nan_to_num(B[:, 5])
        tp_ = (h + l + c) / 3; cv = np.cumsum(v); pv = np.cumsum(tp_ * v)
        vw = np.where(cv > 0, pv / np.where(cv > 0, cv, 1), np.nan)
        sd = np.sqrt(np.clip(np.where(cv > 0, np.cumsum(v * tp_ * tp_) / np.where(cv > 0, cv, 1), np.nan) - vw ** 2, 0, None))
        last = int(fl[0]) if len(fl) else len(o) - 1
        # bars e..last-1 are traded; flat exit at o[last] (or close of the final bar if no 15:55 bar)
        sl = slice(e, last)
        if last <= e: continue
        flat_px = o[last] if len(fl) else c[-1]
        vwp = np.concatenate([[np.nan], vw])[e:last]; sdp = np.concatenate([[np.nan], sd])[e:last]   # value of the bar before
        dyn = np.vstack([vwp, vwp + sdp, vwp - sdp, vwp + 2 * sdp, vwp - 2 * sdp])               # 5 × n
        if dr > 0: O, H, L, C, P, FX, DY, ST = o[sl], h[sl], l[sl], c[sl], o[e], flat_px, dyn, S.copy()
        else: O, H, L, C, P, FX, DY, ST = -o[sl], -l[sl], -h[sl], -c[sl], -o[e], -flat_px, -dyn, -S
        # infer the original target multiple: the one reproducing the file's exit
        best = None
        for rr in rrs:
            res = sim(P, O, H, L, np.full(len(O), P - stp), P + rr * stp)
            g = res[0] if res else FX - P
            if best is None or abs(g - g0) < best[0]: best = (abs(g - g0), rr)
        nt += 1; nm += best[0] < 0.26
        TR.append(dict(leg=leg, ymd=ymd, y=ymd // 10000, P=P, O=O, H=H, L=L, C=C, FX=FX, DY=DY, ST=ST, stp=stp, atr=atr,
                       rr=best[1], g0=g0, ent=ent))
    print(f'{leg}: {nt} trades loaded, original exit reproduced within 1 tick on {100 * nm / max(nt, 1):.1f} %', flush=True)

def run(T, var, shift=None):
    """returns gross, stopped, mae for variant var ('O' = original) with levels optionally shifted (long space)."""
    P, O, H, L, C, stp, atr = T['P'], T['O'], T['H'], T['L'], T['C'], T['stp'], T['atr']
    n = len(O); ST = T['ST']; DY = T['DY']
    if shift is not None: ST = ST + shift[:10]; DY = DY + shift[10:, None]
    sp = np.full(n, P - stp); tp = P + T['rr'] * stp
    if var != 'O':
        L0 = np.concatenate([ST, DY[:, 0]]); L0 = L0[~np.isnan(L0)]
        if var in ('T', 'Tc', 'ST', 'STR'):
            up = L0[L0 - P >= 0.5 * stp]
            if len(up):
                cand = up.min() - 0.25
                if var != 'Tc' or cand < tp: tp = cand
        if var in ('S', 'ST', 'STR'):
            dn = L0[(P - L0 >= 0.15 * atr) & (P - L0 <= 0.5 * atr)]
            if len(dn): sp = np.full(n, dn.max() - 0.5)
        if var in ('TR', 'STR'):
            Lm = np.vstack([np.repeat(ST[:, None], n, 1), DY])          # 15 × n, long space
            ok = (C[None, :] > Lm) & (Lm > P)
            cand = np.where(ok, Lm, -np.inf).max(0) - 0.5
            cand = np.maximum.accumulate(cand)
            trail = np.concatenate([[-np.inf], cand[:-1]])              # from the next bar
            sp = np.maximum(sp, trail)
    res = sim(P, O, H, L, sp, tp)
    if res is None: return T['FX'] - P, False, min(float(np.min(L)) - P, T['FX'] - P)
    return res[0], res[1], res[2]

def net(T, g, s): return (g - COST - (STOPX if s else 0)) * TODAY_ATR / T['atr']
def pf(x): x = np.asarray(x); lo = -x[x < 0].sum(); return x[x > 0].sum() / lo if lo > 0 else float('inf')
def mdd(x): cc = np.cumsum(np.asarray(x) * 2.0); return float((np.maximum.accumulate(np.concatenate([[0.0], cc]))[1:] - cc).max())
PER = (('2011-18', 2011, 2018), ('2019-24', 2019, 2024), ('2025-26', 2025, 2026))

RES = {}   # (leg, var) -> arrays of net today, net R, gross, stopped, mae
for T in TR:
    for var in ['O'] + VARS:
        g, s, mae = run(T, var)
        RES.setdefault((T['leg'], var), []).append((net(T, g, s), (g - COST - (STOPX if s else 0)) / T['stp'], g, s, mae))
print('runs done', flush=True)

# random-level control
CTRL = collections.defaultdict(lambda: np.zeros(NDRAW))
for dI in range(NDRAW):
    for T in TR:
        sh = rng.choice([-1, 1], 15) * rng.uniform(0.1, 0.3, 15) * T['atr']
        for var in VARS:
            g, s, _ = run(T, var, sh)
            CTRL[(T['leg'], var)][dI] += net(T, g, s)
    if dI % 10 == 9: print(f'  control draw {dI + 1}/{NDRAW}', flush=True)

passes = collections.defaultdict(list)
print('\nToday-size points per trade (×307/ATR) at REAL cost (1.36 + 0.5 on stops); R = original stop')
for leg in LEGS:
    idx = [i for i, T in enumerate(TR) if T['leg'] == leg]; yrs = np.array([TR[i]['y'] for i in idx])
    base = np.array([x[0] for x in RES[(leg, 'O')]])
    print(f'\n=== {leg} ({len(idx)} trades)')
    print(f'  {"exit":5} {"net pts":>8} {"net R":>7} {"win%":>5} {"PF":>5} {"maxDD$":>7} | ' + ' | '.join(f'{p} pts PF' for p, _, _ in PER)
          + ' | Δ vs orig (t) | per-period Δ | random-level beaten')
    for var in ['O'] + VARS:
        X = RES[(leg, var)]; nt_ = np.array([x[0] for x in X]); nr = np.array([x[1] for x in X])
        per = []
        for p, lo, hi in PER:
            mk = (yrs >= lo) & (yrs <= hi); per.append(f'{nt_[mk].mean():+6.2f} {pf(nt_[mk]):4.2f}' if mk.any() else '   n/a     ')
        line = f'  {var:5} {nt_.mean():+8.2f} {nr.mean():+7.3f} {100 * np.mean(nt_ > 0):5.1f} {pf(nt_):5.2f} {mdd(nt_):7.0f} | ' + ' | '.join(per)
        if var != 'O':
            df = nt_ - base; tt = df.mean() / (df.std(ddof=1) / math.sqrt(len(df))) if df.std() > 0 else 0
            pdl = [df[(yrs >= lo) & (yrs <= hi)].mean() for _, lo, hi in PER]
            cm = CTRL[(leg, var)] / len(idx); beat = 100 * np.mean(nt_.mean() > cm)
            ok = df.mean() > 0 and tt >= 2 and all(x > 0 for x in pdl) and beat >= 95
            if ok: passes[var].append(leg)
            line += (f' | {df.mean():+.2f} ({tt:+.1f}) | ' + ' '.join(f'{x:+.2f}' for x in pdl) +
                     f' | {beat:3.0f}% (rand mean {cm.mean():+.2f}) {"PASS" if ok else "fail"}')
        print(line, flush=True)
print('\nPASS legs per variant:', dict(passes) if passes else 'none')
two = [v for v, ls in passes.items() if len(ls) >= 2]
print('variants passing on >= 2 legs:', two or 'none → account step skipped (pre-registered)')
