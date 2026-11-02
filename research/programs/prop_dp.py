#!/usr/bin/env python3
"""prop_dp.py — 2026-11-01 (preregistered/2026-11-01_flex_policy_search.md amendment 5). Optimal state-dependent sizing for the fastest
first payout on Lucid Flex 50K, by backward induction on the empirical daily outcomes of the one-position-a-day book.
usage: prop_dp.py SCRATCH_FULL_REPORTS_DIR"""
import sys, statistics as st, numpy as np
src = open('/home/theone/Desktop/rithmic_engine/research/programs/flex_payout.py').read().split("\ndef day_pnl(d, book):")[0]
exec(src)
L = {'pair': pair, 'gor': gor, 'eu': eu, 'flag': flag, 'weak': weak}; ORDER = ['weak', 'gor', 'pair', 'eu', 'flag']
def day1(d):
    """(P&L $, worst dip $) of the one-position-a-day book at 1 MNQ/leg (pair 2)."""
    for nm in ORDER:
        q = 2 if nm == 'pair' else 1
        if L[nm].get(d): net, mae = L[nm][d][0]; return net * PV * q, mae * PV * q
    return 0.0, 0.0
DAYS = {d: day1(d) for d in SES}
train = [DAYS[d] for d in SES if 20190101 <= d <= 20241231]
# ---- quantise outcomes: 50 bins by P&L, each bin = (mean pnl, mean dip, prob)
tr = sorted(train); B = 50; bins = []
for b in range(B):
    chunk = tr[b * len(tr) // B:(b + 1) * len(tr) // B]
    if chunk: bins.append((st.mean(x[0] for x in chunk), st.mean(x[1] for x in chunk), len(chunk) / len(tr)))
bp = np.array([x[0] for x in bins]); bd = np.array([x[1] for x in bins]); bw = np.array([x[2] for x in bins])
# ---- state grids
STEP = 50; TARGET = 3000; TRAIL = 2000; CONS = 0.5; WINS = 5; WIN_DAY = 150; MIN_PAY_PROFIT = 1000   # 50 % of profit >= $500
P_GRID = np.arange(-TRAIL, TARGET + STEP, STEP)                    # eval profit (funded profit uses the same grid)
R_GRID = np.arange(STEP, TRAIL + STEP, STEP)                       # room to the trailing floor (> 0)
BEST = np.arange(0, 3001, 250)                                     # largest day so far (eval consistency)
H = 63; KS = list(range(0, 7)); ATT = 4
nP, nR, nB = len(P_GRID), len(R_GRID), len(BEST)
def idx_p(x): return np.clip(np.round((x + TRAIL) / STEP).astype(int), 0, nP - 1)
def idx_r(x): return np.clip(np.round(x / STEP).astype(int) - 1, 0, nR - 1)
def idx_b(x): return np.clip(np.floor(x / 250).astype(int), 0, nB - 1)
# value arrays: VF[t, att, p, r, w] funded; VE[t, att, p, r, b] eval; VN[t, att] = value of a fresh account started at day t with `att` attempts left
VF = np.zeros((H + 1, ATT + 1, nP, nR, WINS + 1)); VE = np.zeros((H + 1, ATT + 1, nP, nR, nB)); VN = np.zeros((H + 2, ATT + 1))
PF = np.zeros((H, ATT + 1, nP, nR, WINS + 1), dtype=np.int8); PE = np.zeros((H, ATT + 1, nP, nR, nB), dtype=np.int8)
Pm, Rm, Wm = np.meshgrid(P_GRID, R_GRID, np.arange(WINS + 1), indexing='ij'); Pe, Re, Be = np.meshgrid(P_GRID, R_GRID, BEST, indexing='ij')
for t in range(H - 1, -1, -1):
    for att in range(ATT + 1):
        # ---- funded phase at day t
        best_v = np.full(Pm.shape, -1.0); best_k = np.zeros(Pm.shape, dtype=np.int8)
        for k in KS:
            v = np.zeros(Pm.shape)
            for pnl, dip, w in zip(bp, bd, bw):
                if k == 0: pnl_k = dip_k = 0.0
                else: pnl_k, dip_k = k * pnl, k * dip
                breach = (Rm + dip_k) <= 0                                   # intraday dip through the EOD floor → account gone
                p2 = Pm + pnl_k; r2 = np.minimum(TRAIL, Rm + pnl_k); w2 = np.minimum(WINS, Wm + (pnl_k >= WIN_DAY))
                paid = (w2 >= WINS) & (p2 >= MIN_PAY_PROFIT)
                cont = VF[t + 1, att, idx_p(p2), idx_r(np.maximum(r2, STEP)), w2]
                nxt = np.where(paid, 1.0, cont)
                val = np.where(breach, VN[t + 1, att], nxt)                  # breach → start a new account (if attempts left)
                v += w * val
            better = v > best_v + 1e-12; best_v = np.where(better, v, best_v); best_k = np.where(better, k, best_k)
        VF[t, att] = best_v; PF[t, att] = best_k
        # ---- eval phase at day t
        best_v = np.full(Pe.shape, -1.0); best_k = np.zeros(Pe.shape, dtype=np.int8)
        for k in KS:
            v = np.zeros(Pe.shape)
            for pnl, dip, w in zip(bp, bd, bw):
                pnl_k, dip_k = (k * pnl, k * dip) if k else (0.0, 0.0)
                breach = (Re + dip_k) <= 0
                p2 = Pe + pnl_k; r2 = np.minimum(TRAIL, Re + pnl_k); b2 = np.maximum(Be, pnl_k)
                passed = (p2 >= TARGET) & (b2 <= CONS * p2)
                cont = VE[t + 1, att, idx_p(p2), idx_r(np.maximum(r2, STEP)), idx_b(b2)]
                fund = VF[t + 1, att, idx_p(np.zeros_like(p2)), idx_r(np.full_like(p2, TRAIL)), 0]
                nxt = np.where(passed, fund, cont)
                val = np.where(breach, VN[t + 1, att], nxt)
                v += w * val
            better = v > best_v + 1e-12; best_v = np.where(better, v, best_v); best_k = np.where(better, k, best_k)
        VE[t, att] = best_v; PE[t, att] = best_k
        VN[t, att] = VE[t, att, idx_p(0), idx_r(TRAIL), 0] if att > 0 else 0.0
    # a fresh account with `att` attempts started at day t uses VE[t, att-1 ...]: attempts are consumed at purchase
    for att in range(1, ATT + 1): VN[t, att] = VE[t, att - 1, idx_p(0), idx_r(TRAIL), 0]
print(f'DP on {len(train)} training sessions (2019-24), {B} outcome bins; mean day ${st.mean(x[0] for x in train):+.0f}')
print(f'P(first payout <= {H} sessions), $400 = 4 attempts, optimal sizing: {100 * VN[0, ATT]:.1f} %   (i.i.d. model value)')
for att in (1, 2, 3): print(f'   with {att} attempt(s): {100 * VN[0, att]:.1f} %')
# ---- the shape of the eval policy at day 0 and day 30
for t in (0, 30):
    print(f'\nEval-phase size at day {t} (attempts left after this one: 3), rows = profit so far, cols = room to the trailing floor ($):')
    cols = [500, 1000, 1500, 2000]; print('   profit \\ room ' + ''.join(f'{c:>6}' for c in cols))
    for p in (-1500, -1000, -500, 0, 500, 1000, 1500, 2000, 2500):
        print(f'   {p:>8}       ' + ''.join(f"{PE[t, 3, idx_p(p), idx_r(c), 0]:>6}" for c in cols))
print('\nFunded-phase size at day 30 (profit rows × room cols), wins so far = 0 / 4:')
for w in (0, 4):
    print(f'   wins {w}: ' + ' | '.join(f"p{p:+5}: " + ''.join(f"{PF[30, 3, idx_p(p), idx_r(c), w]}" for c in (500, 1000, 1500, 2000)) for p in (-1000, 0, 1000, 2000)))
# ---- run the DP policy on the ACTUAL day sequences vs fixed plans
def run_policy(i0, policy, H=H):
    att = ATT; t = 0; paid_at = None
    while att > 0 and t < H:
        att -= 1; p = 0.0; room = float(TRAIL); best = 0.0; phase = 'eval'; wins = 0; alive = True
        while t < H and alive:
            d = SES[i0 + t]; pnl1, dip1 = DAYS[d]
            k = policy(t, att, phase, p, room, best, wins)
            pnl, dip = k * pnl1, k * dip1
            if room + dip <= 0: alive = False; t += 1; break
            p += pnl; room = min(TRAIL, room + pnl); best = max(best, pnl); t += 1
            if phase == 'eval':
                if p >= TARGET and best <= CONS * p: phase = 'funded'; p = 0.0; room = float(TRAIL); wins = 0
            else:
                wins = min(WINS, wins + (pnl >= WIN_DAY))
                if wins >= WINS and p >= MIN_PAY_PROFIT: return ('paid', t)
        if alive: return ('open', H)
    return ('none', H) if att == 0 else ('open', H)
def dp_policy(t, att, phase, p, room, best, wins):
    if phase == 'eval': return int(PE[min(t, H - 1), att, idx_p(p), idx_r(room), idx_b(best)])
    return int(PF[min(t, H - 1), att, idx_p(p), idx_r(room), wins])
def fixed(ke, kf): return lambda t, att, phase, p, room, best, wins: ke if phase == 'eval' else kf
def report(name, policy):
    out = []
    for lo, hi in ((20190101, 20241231), (20250101, 20991231)):
        starts = [i for i in range(20, len(SES) - H - 1, 5) if lo <= SES[i] <= hi]; Rs = [run_policy(i, policy) for i in starts]; n = len(Rs)
        paid = [r[1] for r in Rs if r[0] == 'paid']; w = lambda D: 100 * sum(1 for x in paid if x <= D) / n
        out.append(f"<=1mo {w(21):3.0f} <=2mo {w(42):3.0f} <=3mo {w(63):3.0f} | all 4 gone {100*sum(r[0]=='none' for r in Rs)/n:3.0f}")
    print(f"{name:34} | 2019-24 (fit): {out[0]} | 2025-26: {out[1]}")
print('\nON THE ACTUAL DAY SEQUENCES (one position a day, 4 attempts, 63-session horizon):')
report('DP optimal sizing', dp_policy)
for ke, kf in ((2, 1), (3, 1), (4, 1), (4, 2), (6, 1)): report(f'fixed eval {ke} / funded {kf}', fixed(ke, kf))
