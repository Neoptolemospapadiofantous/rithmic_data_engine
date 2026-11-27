#!/usr/bin/env python3
"""payout_in_a_month.py — research/preregistered/2026-11-11_payout_in_a_month.md. Read-only research.
Eval passed + first payout within 20 / 40 sessions, official rules (src/paper/payout_sim.hpp ported: run_eval + run_account), for the
12-leg P1 mix at eval / funded sizes, 1-5 staggered accounts, re-buying failed evals. Daily resolution: worst-of-day = close (OPT) or
the sum of the legs' worst open losses (CONS). → out/payout_in_a_month.txt"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import path_to_300 as P, m10_validate as V, daily_target_book as B
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/payout_in_a_month.txt'
# name, start, drawdown, lock, daily_loss, win_day_min, win_days, min_profit, consistency, share, cap1, intraday, buffer, payout_mult,
# min_payout, eval_target, eval_consistency, eval_min_days, eval_daily_loss, cash_split, fee   (payout_sim.hpp plans(), 2026-11)
PLANS = [
    ('lucid_flex_50k',   50000, 2000, 100, 0,    150, 5, 0,    0,    0.5, 2000, False, 0,    0,   500, 3000, 0.50, 2, 0,    0.9, 80),
    ('apex_eod_50k',     50000, 2000, 100, 0,    250, 5, 2600, 0.50, 0.5, 2000, False, 0,    0,   0,   3000, 0,    1, 0,    1.0, 100),
    ('topstep_50k',      50000, 2000, 0,   1000, 150, 5, 0,    0,    0.5, 5000, False, 0,    0,   0,   3000, 0.50, 1, 1000, 0.9, 100),
    ('mff_rapid_50k',    50000, 2000, 100, 0,    0,   0, 0,    0,    0,   2000, True,  2100, 100, 500, 3000, 0.50, 1, 0,    1.0, 100),
    ('select_daily_50k', 50000, 2000, 100, 1000, 0,   0, 0,    0,    0,   1250, False, 2100, 2,   250, 3000, 0.40, 3, 0,    1.0, 100),
    ('select_flex_50k',  50000, 2000, 100, 0,    150, 5, 0,    0,    0.5, 2500, False, 0,    0,   0,   3000, 0.40, 3, 0,    1.0, 100),
]
L = []
def say(s=''): L.append(s); print(s, flush=True)


def series():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ')
    days = [d['day'] for d in D if d['day'] >= 20110101]; idx = {k: i for i, k in enumerate(days)}
    pn, mae = {}, {}
    for leg in P.EL:
        a = pd.read_csv(f'{P.ROOT}/data/readiness/reports/{leg}__full.wf_trades.csv').sort_values(['date', 'entry_epoch']).groupby('date').head(1)
        s = np.zeros(len(days)); m = np.zeros(len(days))
        for r in a.itertuples():
            if int(r.date) in idx:
                s[idx[int(r.date)]] = (r.gross_pts - 0.25) * 20; m[idx[int(r.date)]] = min(r.mae, 0) * 20 - 5
        pn[leg], mae[leg] = s, m
    E = B.entries(D)
    for leg, tp, sp in (('M10', 15.25, 30.0), ('WV', 15.25, 45.75)):
        s = np.zeros(len(days))
        for k, (d, ev) in E.items():
            if k in idx:
                e = next((x for x in ev if x[0] == leg), None)
                if e: s[idx[k]] = B.exit_pnl(d, e[1], e[2], e[3], tp, sp)
        pn[leg], mae[leg] = s, np.minimum(s, 0)      # bracket legs: worst open loss ≈ the stop when stopped (a win's dip is unknown)
    legs = list(pn); X = np.column_stack([pn[k] for k in legs]); Mx = np.column_stack([mae[k] for k in legs])
    dk = np.array(days); fit = dk <= 20191231; jud = (dk >= 20200101) & (dk <= 20241231)
    sd = X[fit].std(axis=0); w = (1 / sd) * sd.mean()
    p = X @ w; k300 = 300 / p[jud].mean()
    return dk, p * k300, (Mx @ w) * k300


def run_eval(pl, pn, mae, s0, H):
    (_, start, dd, lockA, _, _, _, _, _, _, _, _, _, _, _, tgt, econs, emin, edll, _, _) = pl
    bal = peak = start; floor = start - dd; lock = start + lockA; best = 0.0
    for k in range(H):
        i = s0 + k
        if i >= len(pn): return None, k
        dp = pn[i]; worst = min(mae[i], dp)
        if edll > 0 and worst <= -edll: worst = -edll; dp = max(dp, -edll)
        if bal + worst <= floor: return False, k + 1
        bal += dp; best = max(best, dp); peak = max(peak, bal); floor = max(floor, min(peak - dd, lock))
        prof = bal - start
        if prof >= tgt and k + 1 >= emin and (econs <= 0 or best <= econs * prof): return True, k + 1
    return None, H


def run_funded(pl, pn, mae, s0, H):
    (_, start, dd, lockA, dll, wmin, wneed, minp, cons, share, cap, intra, buf, pmult, minpay, _, _, _, _, cash, _) = pl
    bal = peak = start; floor = start - dd; lock = start + lockA; wins = 0; best = cyc = 0.0
    for k in range(H):
        i = s0 + k
        if i >= len(pn): return None, k, 0
        dp = pn[i]; worst = min(mae[i], dp)
        if dll > 0 and worst <= -dll: worst = -dll; dp = max(dp, -dll)
        if bal + worst <= floor: return False, k + 1, 0
        bal += dp
        if intra: peak = max(peak, bal)
        if dp >= wmin and wneed: wins += 1
        cyc += dp; best = max(best, dp); peak = max(peak, bal); floor = max(floor, min(peak - dd, lock))
        prof = bal - start
        okc = cons <= 0 or (cyc > 0 and best <= cons * cyc)
        if wins >= wneed and prof > 0 and okc:
            amt = 0.0
            if pmult > 0:
                if prof > buf and cyc > 0: amt = min(cap, pmult * cyc, prof - buf)
            elif prof >= minp:
                amt = min(cap, share * prof)
            if amt >= max(minpay, 1): return True, k + 1, amt * cash
    return None, H, 0


def first_payout(pl, ev, fu, s0, H):
    """one account slot from s0: re-buy failed evals; → (sessions to first payout or None, evals bought, cash, funded blown)"""
    i = s0; end = s0 + H; evals = 0
    while i < end:
        evals += 1
        res, used = run_eval(pl, *ev, i, end - i); i += used
        if res is True:
            r2, u2, cash = run_funded(pl, *fu, i, end - i)
            if r2 is True: return i + u2 - s0, evals, cash, 0
            if r2 is False: i += u2; continue             # funded account blown → buy a new eval
            return None, evals, 0, 0
        if res is None: return None, evals, 0, 0
    return None, evals, 0, 0


def main():
    dk, p, mx = series()
    sel = np.flatnonzero(dk >= 20200101); s_all = sel[0]
    say(f'eval + first payout, 12-leg P1 mix (size 1.0 = $300/day 2020-24 ≈ 4.2 NQ), starts 2020-01 … 2026-11; OPT / CONS worst-of-day')
    best = {}
    for pl in PLANS:
        for se in (0.15, 0.20, 0.30, 0.40, 0.60):
            for sf in (0.10, 0.15, 0.20, 0.30):
                for N in (1, 3, 5):
                    out = {}
                    for mode in ('OPT', 'CONS'):
                        m_ = mx if mode == 'CONS' else p
                        ev = (p * se, np.minimum(m_ * se, p * se)); fu = (p * sf, np.minimum(m_ * sf, p * sf))
                        r20 = r40 = r20r = n = nr = 0; fees = []
                        for s0 in range(s_all, len(p) - 45, 3):
                            got = []; ev_n = 0
                            for j in range(N):
                                t, e, c, _ = first_payout(pl, ev, fu, s0 + 5 * j, 40 - 5 * j)
                                ev_n += e
                                if t is not None: got.append(t + 5 * j)
                            first = min(got) if got else None
                            n += 1; r20 += first is not None and first <= 20; r40 += first is not None
                            fees.append(ev_n * pl[-1])
                            if dk[s0] >= 20250101: nr += 1; r20r += first is not None and first <= 20
                        out[mode] = (100 * r20 / n, 100 * r40 / n, 100 * r20r / max(nr, 1), np.mean(fees))
                    key = (pl[0], se, sf, N)
                    best[key] = out
        # best per firm by OPT ≤20 and by CONS ≤20
        rows = [(k, v) for k, v in best.items() if k[0] == pl[0]]
        for mode in ('OPT', 'CONS'):
            k, v = max(rows, key=lambda kv: kv[1][mode][0])
            o = v[mode]
            say(f'{pl[0]:17s} best ≤20 ({mode:4s}): eval size {k[1]:.2f} funded {k[2]:.2f} accounts {k[3]} → payout ≤ 20 sessions {o[0]:4.1f}% '
                f'(2025-26 starts {o[2]:4.1f}%) · ≤ 40 {o[1]:4.1f}% · fees ~${o[3]:.0f}')
    say('')
    say('one-account view (N = 1), CONS / OPT payout ≤ 20 | ≤ 40 sessions, best sizes per firm:')
    for pl in PLANS:
        rows = [(k, v) for k, v in best.items() if k[0] == pl[0] and k[3] == 1]
        k, v = max(rows, key=lambda kv: kv[1]['CONS'][0])
        say(f'  {pl[0]:17s} eval {k[1]:.2f} funded {k[2]:.2f}: CONS {v["CONS"][0]:4.1f}% | {v["CONS"][1]:4.1f}%   OPT {v["OPT"][0]:4.1f}% | {v["OPT"][1]:4.1f}%')
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
