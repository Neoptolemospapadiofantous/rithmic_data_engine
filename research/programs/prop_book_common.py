#!/usr/bin/env python3
"""prop_book_common.py — shared loader + Lucid Flex 50K account simulator for book_search.py and barrier_sizing.py (2026-11-03). Read-only.
Same rules as payout_levers_flex.py (DLL fix included); trades scaled to today's size by 307/ATR; one position a day (earliest entry wins)."""
import csv, os, random, statistics as st
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
F = dict(start=50000, dd=2000, target=3000, econs=0.5, emin=2, dll=1200, lock_at=2100, wday=150, cap=2000, pmin=500, split=0.9,
         fee=90.30, budget=361.2)
INF = 1 << 62

def read_trades(path, one_r=False, cost='edge'):
    """{date: (entry_epoch, net_pts, mae_pts, mfe_pts)} in today's points (× 307/ATR). cost='edge' = edge_lab net (1 pt era cost);
    cost='today' = gross × k − 1.36 − 0.5 on stopped trades."""
    T = {}
    for r in csv.DictReader(open(path)):
        d = int(r['date']); sp = float(r['stop_pts']); k = 307.0 / float(r['atr']); ent = int(float(r['entry_epoch']))
        gross = float(r['gross_pts']); net = float(r['net_pts']); mae = min(0.0, float(r['mae'])); mfe = max(0.0, float(r['mfe']))
        stopped = sp > 0 and gross <= -0.95 * sp
        if one_r and mfe >= sp > 0: net = sp - 1.0; gross = sp; mae = max(mae, -sp); stopped = False
        elif one_r: mae = max(mae, -sp) if sp > 0 else mae
        n = net * k if cost == 'edge' else gross * k - 1.36 - (0.5 if stopped else 0.0)
        if d not in T or ent < T[d][0]: T[d] = (ent, n, mae * k, mfe * k)
    return T

def load_pool(cost='edge'):
    rows = list(csv.DictReader(open(f'{ROOT}/data/readiness/all/scorecard.csv')))
    pool = {}
    for r in rows:
        if r['level'].startswith('RESEARCH') and os.path.exists(f"{A}/{r['id']}__full.wf_trades.csv"):
            pool[r['id']] = read_trades(f"{A}/{r['id']}__full.wf_trades.csv", cost=cost)
    pair = {**read_trades(f'{FULL}/pdm_mom__full.wf_trades.csv', True, cost), **read_trades(f'{FULL}/pdm_gap__full.wf_trades.csv', True, cost)}
    pool['M_pair'] = pair
    pool['M_cascade'] = read_trades(f'{RR}/so_cascade__full.wf_trades.csv', cost=cost)
    pool['M_weak'] = read_trades(f'{RR}/weak_day_long__full.wf_trades.csv', cost=cost)
    pool['M_gor075'] = read_trades(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv', cost=cost)
    return pool

class Legs:
    """Per-leg arrays on a common calendar, with per-year edge shrink."""
    def __init__(self, pool):
        self.names = list(pool); self.SES = sorted(set().union(*[set(L) for L in pool.values()])); N = len(self.SES)
        ix = {d: i for i, d in enumerate(self.SES)}; self.year = np.array([d // 10000 for d in self.SES])
        self.ent = {}; self.net0 = {}; self.mae = {}; self.has = {}; self.ym = {}
        for k, L in pool.items():
            e = np.full(N, INF, dtype=np.int64); n = np.zeros(N); m = np.zeros(N); h = np.zeros(N, bool)
            for d, (en, nt, ma, _) in L.items(): i = ix[d]; e[i] = en; n[i] = nt; m[i] = ma; h[i] = True
            self.ent[k] = e; self.net0[k] = n; self.mae[k] = m; self.has[k] = h
            ym = np.zeros(N)
            for y in np.unique(self.year[h]): sel = h & (self.year == y); ym[sel] = n[sel].mean()
            self.ym[k] = ym
        self.net = dict(self.net0)
    def shrink(self, keep):
        self.net = {k: np.where(self.has[k], self.net0[k] - (1 - keep) * self.ym[k], 0.0) for k in self.names}
    def book(self, legs):
        """legs: list of names → (has, net, mae) day arrays, earliest entry wins."""
        if not legs: N = len(self.SES); return np.zeros(N, bool), np.zeros(N), np.zeros(N)
        E = np.stack([self.ent[k] for k in legs]); j = E.argmin(0); idx = np.arange(E.shape[1])
        has = E[j, idx] < INF
        net = np.stack([self.net[k] for k in legs])[j, idx]; mae = np.stack([self.mae[k] for k in legs])[j, idx]
        return has, np.where(has, net, 0.0), np.where(has, mae, 0.0)

def account(i0, end, ev, fu, eq=3, fq=2, policy=None):
    """ev / fu = (has, net, mae) lists (Python lists for speed). policy(prof, room, t, attempts_left, best_day) → eval size (overrides eq).
    Returns (first payout offset in sessions or None, paid $, fees $)."""
    eh, en, em = ev; fh, fn, fm = fu
    i = i0; spent = 0.0; paid = 0.0; first = None
    while i < end and spent + F['fee'] <= F['budget'] + 1e-6:
        spent += F['fee']; bal = peak = F['start']; best = 0.0; days = 0; ok = False
        while i < end:
            if not eh[i]: i += 1; continue
            q = eq if policy is None else policy(bal - F['start'], bal - (peak - F['dd']), i - i0, round((F['budget'] - spent) / F['fee']), best)
            p = en[i] * 2 * q; dip = em[i] * 2 * q; i += 1
            if q == 0: continue
            if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']
            if bal + dip <= peak - F['dd']: break
            bal += p; peak = max(peak, bal); best = max(best, p); days += 1; prof = bal - F['start']
            if prof >= F['target'] and days >= F['emin'] and best <= F['econs'] * prof: ok = True; break
        if not ok: continue
        bal = peak = F['start']; locked = False; wins = 0; cyc0 = bal
        while i < end:
            if not fh[i]: i += 1; continue
            p = fn[i] * 2 * fq; dip = fm[i] * 2 * fq; i += 1
            if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']
            floor = F['start'] + 100 if locked else peak - F['dd']
            if bal + dip <= floor: break
            bal += p; peak = max(peak, bal); locked = locked or bal - F['start'] > F['lock_at']
            wins += p >= F['wday']
            if wins >= 5 and bal - cyc0 > 0:
                amt = min(F['cap'], 0.5 * (bal - F['start']))
                if amt >= F['pmin']:
                    bal -= amt; paid += amt * F['split']; wins = 0; cyc0 = bal; locked = True
                    if first is None: first = i - i0
    return first, paid, spent

def tolists(b): return [list(map(bool, b[0])), list(map(float, b[1])), list(map(float, b[2]))]

def starts(SES, lo, hi, step=5): return [i for i in range(0, len(SES), step) if lo <= SES[i] <= hi]

def outcomes(SES, st_idx, ev, fu, H=252, cap_date=None, **kw):
    """Per start: (le3, never, ev$, quarter key)."""
    capi = len(SES) if cap_date is None else next((i for i, d in enumerate(SES) if d >= cap_date), len(SES))
    out = []
    for i0 in st_idx:
        f, p, s = account(i0, min(i0 + H, capi), ev, fu, **kw)
        d = SES[i0]; out.append((f is not None and f <= 63, p == 0, p - s, (d // 10000) * 10 + ((d // 100) % 100 - 1) // 3))
    return out

def summ(o): n = len(o); return 100 * sum(x[0] for x in o) / n, 100 * sum(x[1] for x in o) / n, st.mean(x[2] for x in o)

def boot(oa, ob=None, reps=2000, seed=7):
    """Quarter-block bootstrap 90 % interval of (le3 %, never %) for oa, or of the paired difference oa − ob."""
    rng = random.Random(seed); Q = {}
    for j, x in enumerate(oa): Q.setdefault(x[3], []).append(j)
    keys = list(Q); L3 = []; NV = []
    for _ in range(reps):
        js = [j for q in (rng.choice(keys) for _ in keys) for j in Q[q]]
        a3 = sum(oa[j][0] for j in js) / len(js); an = sum(oa[j][1] for j in js) / len(js)
        if ob is not None: a3 -= sum(ob[j][0] for j in js) / len(js); an -= sum(ob[j][1] for j in js) / len(js)
        L3.append(100 * a3); NV.append(100 * an)
    L3.sort(); NV.sort(); lo, hi = int(0.05 * reps), int(0.95 * reps) - 1
    return (L3[lo], L3[hi]), (NV[lo], NV[hi])
