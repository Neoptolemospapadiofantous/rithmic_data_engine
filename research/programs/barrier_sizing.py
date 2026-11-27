#!/usr/bin/env python3
"""barrier_sizing.py — research/preregistered/2026-11-03_barrier_sizing.md. Eval size as a function of distance to target / to the floor,
book M on Lucid Flex 50K (funded gor075 @2 fixed). Rule grid + DP table (prop_dp.py adapted). Read-only."""
import sys, itertools
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from prop_book_common import *
M_EVAL = ['M_pair', 'M_cascade', 'M_weak']; M_FUND = ['M_gor075']
TR = (20160101, 20210930); CAP = 20220101; TE = (20220101, 20251231)

def rule(b, T, u, R, d):
    def pol(prof, room, t, att, best):
        if R is not None and room <= R: return d
        if T is not None and prof >= F['target'] - T: return u
        return b
    pol.name = f'base {b}' + (f', {u} within ${T} of target' if T else '') + (f', {d} within ${R} of floor' if R else ''); return pol

def grid():
    P = {}
    for b in (2, 3, 4):
        for T, u in [(None, b)] + [(T, u) for T in (500, 1000, 1500) for u in (b + 1, b + 2)]:
            for R, d in [(None, b)] + [(R, d) for R in (500, 700, 1000) for d in sorted({max(1, b - 1), 1})]:
                pol = rule(b, T, u, R, d); P[pol.name] = pol
    return list(P.values())

def dp_policy(Lg, SES, H=63, ATT=4, KS=range(0, 7), STEP=50, B=50):
    """Backward induction (as prop_dp.py) on training days 2016-01 … 2021-12: eval k ∈ KS per leg, funded fixed 2."""
    lo, hi = 20160101, 20211231
    ev = Lg.book(M_EVAL); fu = Lg.book(M_FUND)
    tri = [i for i, d in enumerate(SES) if lo <= d <= hi]
    def bins(book, ks):
        has, net, mae = book; x = sorted((2 * net[i], 2 * mae[i]) for i in tri)   # $ at 1 MNQ, no-trade days = (0, 0)
        out = {}
        for k in ks:
            bp, bd, bw = [], [], []
            for b in range(B):
                ch = x[b * len(x) // B:(b + 1) * len(x) // B]
                if not ch: continue
                pk = []; dk = []
                for p, d in ch:
                    p, d = k * p, k * d
                    if d <= -F['dll']: p = d = -F['dll']
                    pk.append(p); dk.append(d)
                bp.append(st.mean(pk)); bd.append(st.mean(dk)); bw.append(len(ch) / len(x))
            out[k] = (np.array(bp), np.array(bd), np.array(bw))
        return out
    EB = bins(ev, KS); FB = bins(fu, [2])[2]
    TARGET, TRAIL, WINS = F['target'], F['dd'], 5
    P_GRID = np.arange(-TRAIL, TARGET + STEP, STEP); R_GRID = np.arange(STEP, TRAIL + STEP, STEP); BEST = np.arange(0, 3001, 250)
    nP, nR, nB = len(P_GRID), len(R_GRID), len(BEST)
    ip = lambda x: np.clip(np.round((x + TRAIL) / STEP).astype(int), 0, nP - 1)
    ir = lambda x: np.clip(np.round(x / STEP).astype(int) - 1, 0, nR - 1)
    ib = lambda x: np.clip(np.floor(x / 250).astype(int), 0, nB - 1)
    VF = np.zeros((H + 1, ATT + 1, nP, nR, WINS + 1)); VE = np.zeros((H + 1, ATT + 1, nP, nR, nB)); VN = np.zeros((H + 2, ATT + 1))
    PE = np.zeros((H, ATT + 1, nP, nR, nB), dtype=np.int8)
    Pm, Rm, Wm = np.meshgrid(P_GRID, R_GRID, np.arange(WINS + 1), indexing='ij'); Pe, Re, Be = np.meshgrid(P_GRID, R_GRID, BEST, indexing='ij')
    for t in range(H - 1, -1, -1):
        for att in range(ATT + 1):
            v = np.zeros(Pm.shape)
            for pnl, dip, w in zip(*FB):
                breach = (Rm + dip) <= 0
                p2 = Pm + pnl; r2 = np.minimum(TRAIL, Rm + pnl); w2 = np.minimum(WINS, Wm + (pnl >= F['wday']))
                paid = (w2 >= WINS) & (p2 >= 2 * F['pmin'])
                v += w * np.where(breach, VN[t + 1, att], np.where(paid, 1.0, VF[t + 1, att, ip(p2), ir(np.maximum(r2, STEP)), w2]))
            VF[t, att] = v
            best_v = np.full(Pe.shape, -1.0); best_k = np.zeros(Pe.shape, dtype=np.int8)
            for k in KS:
                v = np.zeros(Pe.shape)
                for pnl, dip, w in zip(*EB[k]):
                    breach = (Re + dip) <= 0
                    p2 = Pe + pnl; r2 = np.minimum(TRAIL, Re + pnl); b2 = np.maximum(Be, pnl)
                    passed = (p2 >= TARGET) & (b2 <= F['econs'] * p2)
                    cont = VE[t + 1, att, ip(p2), ir(np.maximum(r2, STEP)), ib(b2)]
                    v += w * np.where(breach, VN[t + 1, att], np.where(passed, VF[t + 1, att, ip(0), ir(TRAIL), 0], cont))
                better = v > best_v + 1e-12; best_v = np.where(better, v, best_v); best_k = np.where(better, k, best_k)
            VE[t, att] = best_v; PE[t, att] = best_k
        VN[t, 0] = 0.0
        for att in range(1, ATT + 1): VN[t, att] = VE[t, att - 1, ip(0), ir(TRAIL), 0]
    def pol(prof, room, t, att, best):
        return int(PE[min(t, H - 1), max(0, min(ATT, att)), ip(np.array(prof)), ir(np.array(room)), ib(np.array(best))])
    pol.name = 'DP table (k 0-6, trained 2016-21)'
    tab = []
    for tt in (0, 30):
        tab.append(f'   DP eval size at day {tt}, 3 attempts left, best day 0: rows profit, cols room $500/1000/1500/2000')
        for p in (-1500, -1000, -500, 0, 500, 1000, 1500, 2000, 2500):
            tab.append(f'     {p:>6}: ' + ' '.join(str(PE[tt, 3, ip(np.array(p)), ir(np.array(c)), 0]) for c in (500, 1000, 1500, 2000)))
    return pol, f'DP i.i.d. value P(paid ≤ {H}) = {100 * VN[0, ATT]:.1f} %', tab

def run(Lg, SES, sidx, pol, cap):
    ev = tolists(Lg.book(M_EVAL)); fu = tolists(Lg.book(M_FUND))
    return outcomes(SES, sidx, ev, fu, cap_date=cap, eq=3, fq=2, policy=pol)

def line(lbl, o, oB=None):
    a, b, c = summ(o); l3, nv = boot(o)
    s = f'  {lbl:52} ≤3mo {a:5.1f} [{l3[0]:4.1f},{l3[1]:4.1f}] never {b:5.1f} [{nv[0]:4.1f},{nv[1]:4.1f}] EV {c:+6.0f}'
    if oB is not None:
        d3, dn = boot(o, oB); s += f' | vs fixed 3 Δ≤3mo {a - summ(oB)[0]:+5.1f} [{d3[0]:+5.1f},{d3[1]:+5.1f}] Δnever {b - summ(oB)[1]:+5.1f} [{dn[0]:+5.1f},{dn[1]:+5.1f}]'
    return s

fixed3 = rule(3, None, 3, None, 3)
for cost in ('edge', 'today'):
    Lg = Legs(load_pool(cost)); SES = Lg.SES; trs = starts(SES, *TR); tes = starts(SES, *TE)
    print(f'\n######## cost view: {cost}', flush=True)
    Lg.shrink(0.5)
    if cost == 'edge':
        G = grid(); res = []
        for pol in G:
            a, b, c = summ(run(Lg, SES, trs, pol, CAP)); res.append((a, -b, pol))
        res.sort(key=lambda x: (x[0], x[1]), reverse=True)
        print(f'  rule grid: {len(G)} policies, training starts {len(trs)} (edge 50 %) — top 8 and fixed sizes:')
        for a, nb, pol in res[:8]: print(f'    {pol.name:56} ≤3mo {a:5.1f} never {-nb:5.1f}')
        for a, nb, pol in res:
            if pol.name in ('base 2', 'base 3', 'base 4'): print(f'    {pol.name:56} ≤3mo {a:5.1f} never {-nb:5.1f}  (rank {res.index((a, nb, pol)) + 1})')
        BEST = res[0][2]
        # best "same speed, less ruin" rule: lowest training never-paid among rules within 1 pt of fixed 3's training speed
        f3 = next(x for x in res if x[2].name == 'base 3')
        SAFE = max((x for x in res if x[0] >= f3[0] - 1.0), key=lambda x: (x[1], x[0]))[2]
        print(f'  SAFE pick (within 1 pt of fixed 3 speed, lowest never): {SAFE.name}')
        DP, dpv, tab = dp_policy(Lg, SES); print('  ' + dpv); print('\n'.join(tab))
        a, b, c = summ(run(Lg, SES, trs, DP, CAP)); print(f'    DP on actual training sequences: ≤3mo {a:5.1f} never {b:5.1f}')
    for keep, kl in ((0.5, 'edge 50 %'), (0.0, 'ZERO edge'), (1.0, 'edge 100 %')):
        Lg.shrink(keep)
        oB = run(Lg, SES, tes, fixed3, None)
        for g, lo, hi in (('2022-25', 20220101, 20251231), ('2025 only', 20250101, 20251231)):
            sel = lambda o: [x for x, i in zip(o, tes) if lo <= SES[i] <= hi]
            print(f' == test {g}, {kl}')
            print(line('fixed 3 MNQ (book M)', sel(oB)))
            for pol in (BEST, SAFE, DP, rule(2, None, 2, None, 2), rule(4, None, 4, None, 4)):
                print(line(pol.name[:52], sel(run(Lg, SES, tes, pol, None)), sel(oB)), flush=True)
