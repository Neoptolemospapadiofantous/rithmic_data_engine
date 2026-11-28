#!/usr/bin/env python3
"""gor_trail_drawdown_honest.py — research/preregistered/2026-11-28_trail_fill_audit.md (the 2026-11-24 program, honest fill). Read-only research. → out/gor_trail_drawdown.txt
Gap retest (NQ, ES): 0.5 R trailing stop, with and without the 45-minute path gate, judged on drawdown first.
SMOKE=1: trade counts and the base re-walk parity only (nothing written)."""
import os, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/gor_trail_drawdown_honest.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
PER = [('2011-19', 20110101, 20191231), ('2020 → Nov-24', 20200101, 20241105), ('last 2 yrs', 20241106, 20991231)]
L = []
def say(s=''): L.append(s); print(s, flush=True)

class Mkt:
    def __init__(s, sym, lst, pv, slip):
        b = pd.read_csv(f'{C}/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
        s.T = b.t.values.astype(np.int64); s.O = b.o.values.astype(float); s.H = b.h.values.astype(float); s.Lo = b.l.values.astype(float); s.Cl = b.c.values.astype(float)
        t = pd.read_csv(f'{C}/out_filled/reports/{lst}__full.wf_trades.csv'); s.t = t[t.stop_pts > 0].reset_index(drop=True); s.pv = pv; s.slip = slip; s.sym = sym
        s.path = np.array([s.eff(int(e) - 2700, int(e), int(d)) for e, d in zip(s.t.entry_epoch, s.t.dir)])
    def eff(s, a, b, side):
        i, j = np.searchsorted(s.T, a), np.searchsorted(s.T, b)
        if j - i < 10 or s.T[j - 1] - s.T[i] > (b - a) + 60: return np.nan
        c = s.Cl[i:j]; p = np.abs(np.diff(c)).sum(); return (c[-1] - c[0]) * side / p if p > 0 else np.nan
    def walk(s, r, k):
        """(gross points, minutes held, moved-stop exit?) with a k·R trail; k None = the list's exit after a re-walk of its own stop"""
        i = np.searchsorted(s.T, r.entry_epoch); j = np.searchsorted(s.T, r.exit_epoch); d = int(r.dir); E = s.O[i]; R = float(r.stop_pts); hold = (r.exit_epoch - r.entry_epoch) / 60
        if k is None or j <= i: return float(r.gross_pts), hold, False
        stop = -R; best = 0.0
        for q in range(i, j):
            adv = (s.Lo[q] - E) if d > 0 else (E - s.H[q]); fav = (s.H[q] - E) if d > 0 else (E - s.Lo[q])
            if q > i and stop > -R:                                                     # honest fill (2026-11-28): a bar opening past the
                op = (s.O[q] - E) * d                                                       # moved stop fills at its open, not at the stop
                if op <= stop: return op - s.slip, (s.T[q] - r.entry_epoch) / 60 + 1, True
            if adv <= stop:
                if stop > -R: return stop - s.slip, (s.T[q] - r.entry_epoch) / 60 + 1, True
                return float(r.gross_pts), hold, False                                   # the original stop: the list's own fill stands
            if fav > best: best = fav
            if best >= k * R and best - k * R > stop: stop = best - k * R
        return float(r.gross_pts), hold, False
    def arm(s, k=None, gate=False):
        w = [s.walk(r, k) for r in s.t.itertuples()]; g = np.array([x[0] for x in w]); hm = np.array([x[1] for x in w])
        keep = np.ones(len(g), bool) if not gate else ~(s.path <= 0.14)
        return 3 * (s.pv * g - 2.5), hm, keep

def dd(u):
    if not len(u): return 0.0
    eq = np.cumsum(u); return float((eq - np.maximum.accumulate(np.maximum(eq, 0))).min())
def yrs(a, z, last): return (pd.to_datetime(str(min(z, last))) - pd.to_datetime(str(a))).days / 365.25
def streak(u):
    run = mx = 0
    for x in u: run = run + 1 if x <= 0 else 0; mx = max(mx, run)
    return mx

NQ = Mkt('NQ', 'gap_or_retest', 2.0, 0.50); ES = Mkt('ES', 'es_gap_or_retest', 5.0, 0.50)
say('Gap retest with a 0.5 R trail — drawdown first — HONEST FILL re-run (research/preregistered/2026-11-28_trail_fill_audit.md)')
for M in (NQ, ES):
    hit = sum(1 for r in M.t.itertuples() if np.searchsorted(M.T, r.entry_epoch) < len(M.T) and M.T[np.searchsorted(M.T, r.entry_epoch)] == r.entry_epoch)
    say(f'{M.sym}: {len(M.t)} trades {int(M.t.date.min())} → {int(M.t.date.max())}; entry bar found for {hit}; path value for {int(np.isfinite(M.path).sum())}; gate would skip {int((M.path <= 0.14).sum())}')
if os.environ.get('SMOKE'): raise SystemExit
say('3 micros, $2.50 a micro a trade, moved-stop exits 2 ticks worse.'); say()
ARMS = {'BASE': (None, False), 'T1 trail 0.5 R': (0.5, False), 'T2 trail 0.5 R + path gate': (0.5, True)}
RES = {}
for M in (NQ, ES):
    last = int(M.t.date.max()); say(f'== {M.sym}')
    for an, (k, gate) in ARMS.items():
        u, hm, keep = M.arm(k, gate); RES[(M.sym, an)] = (u, keep); parts = []
        for lab, a, z in PER:
            m = ((M.t.date >= a) & (M.t.date <= z)).values & keep; x = u[m]
            parts.append(f'{lab}: n {m.sum():3d} ${x.sum() / yrs(a, z, last):+7,.0f}/yr dd ${dd(x):7,.0f} win {100 * (x > 0).mean():2.0f}% hold {np.median(hm[m]):3.0f}m run {streak(x):2d}')
        say(f'  {an:28s} | ' + ' | '.join(parts))
    say()
say('== NQ sensitivity (no verdict): trail width')
for k in (0.4, 0.6, 0.75):
    u, hm, keep = NQ.arm(k); say(f'  trail {k} R | ' + ' | '.join(f'{lab}: ${u[((NQ.t.date >= a) & (NQ.t.date <= z)).values].sum() / yrs(a, z, int(NQ.t.date.max())):+7,.0f}/yr dd ${dd(u[((NQ.t.date >= a) & (NQ.t.date <= z)).values]):7,.0f}' for lab, a, z in PER))
say()
rng = np.random.default_rng(20261124); verd = []
for an in list(ARMS)[1:]:
    ub, kb = RES[('NQ', 'BASE')]; uc, kc = RES[('NQ', an)]; d = NQ.t.date.values
    D = all(dd(uc[(d >= a) & (d <= z) & kc]) > dd(ub[(d >= a) & (d <= z)]) for _, a, z in PER)
    idx = np.where(d >= 20200101)[0]; nb = len(idx) // 20; wins = 0
    for _ in range(1000):
        pick = np.concatenate([idx[s * 20:(s + 1) * 20] for s in rng.integers(0, nb, nb)]); wins += dd(np.where(kc[pick], uc[pick], 0.0)) > dd(ub[pick])
    Bp = wins / 10.0
    n1 = uc[(d >= 20200101) & (d <= 20241105) & kc].sum(); n2 = uc[(d >= 20241106) & kc].sum(); nall = uc[(d >= 20200101) & kc].sum(); ball = ub[d >= 20200101].sum()
    P = n1 > 0 and n2 > 0 and nall >= 0.5 * ball
    eb, _ = RES[('ES', 'BASE')]; ec, ek = RES[('ES', an)]; de = ES.t.date.values
    mcount = sum(dd(ec[(de >= a) & (de <= z) & ek]) > dd(eb[(de >= a) & (de <= z)]) for _, a, z in PER); enet = ec[(de >= 20200101) & ek].sum(); Mk = mcount >= 2 and enet > 0
    ok = D and Bp >= 80 and P and Mk
    say(f'{an}: D drawdown smaller in all 3 periods {"yes" if D else "NO"} · B bootstrap smaller in {Bp:.0f} % (need 80) · P net 2020-24 ${n1:+,.0f}, last 2 yrs ${n2:+,.0f}, {100 * nall / ball if ball else 0:.0f} % of base (need > 0, > 0, 50) {"yes" if P else "NO"} · M ES smaller in {mcount}/3, ES net 2020 → ${enet:+,.0f} {"yes" if Mk else "NO"} → {"PASS (candidate)" if ok else "FAIL"}')
    verd.append(f'{an.split(" ")[0]} {"PASS (candidate)" if ok else "FAIL"}')
say(); say('VERDICT: ' + ' · '.join(verd))
open(OUT, 'w').write('\n'.join(L) + '\n')
