#!/usr/bin/env python3
"""book_clean.py — research/preregistered/2026-11-12_book_clean.md. Read-only research.
Book C (the audit's KEEP set, M10 + HOLD as one scale-out leg) vs book O (the 12-leg mix) at equal risk, then the account sims.
→ out/book_clean.txt"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V, payout_in_a_month as PM, account_size_sim as AS, hold_checks as HC
ROOT = '/home/theone/Desktop/rithmic_engine'; REP = f'{ROOT}/data/readiness/reports'
OUT = f'{ROOT}/research/programs/out/book_clean.txt'
LEGS = ['gap_or_retest', 'cascade_noon', 'so_cascade', 'gap_breakout', 'es_cascade', 'es_gap_or_retest']
L = []
def say(s=''): L.append(s); print(s, flush=True)


def book_c():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); days = [d['day'] for d in D if d['day'] >= 20110101]; idx = {k: i for i, k in enumerate(days)}
    pn, mae = {}, {}
    for leg in LEGS:
        a = pd.read_csv(f'{REP}/{leg}__full.wf_trades.csv').sort_values(['date', 'entry_epoch']).groupby('date').head(1)
        pv, c = (50.0, 0.10) if leg.startswith('es_') else (20.0, 0.25)
        s = np.zeros(len(days)); m = np.zeros(len(days))
        for r in a.itertuples():
            if int(r.date) in idx: s[idx[int(r.date)]] = (r.gross_pts - c) * pv; m[idx[int(r.date)]] = min(r.mae, 0) * pv - c * pv
        pn[leg], mae[leg] = s, m
    s = np.zeros(len(days)); m = np.zeros(len(days))
    for d in D:
        if d['day'] not in idx: continue
        sd = V.side(d)[0]
        if not sd or not (d['mm'] == 30).any(): continue
        s[idx[d['day']]], m[idx[d['day']]] = HC.sim(d, sd, [15.25, None], 0.15 * d['atr'], False, True)
    pn['m10_scaleout'], mae['m10_scaleout'] = s, m
    legs = list(pn); X = np.column_stack([pn[k] for k in legs]); Mx = np.column_stack([mae[k] for k in legs])
    return np.array(days), legs, X, Mx


def stats(dk, p, lab):
    out = []
    for nm, a, z in (('2011-19', 20110101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)):
        m = (dk >= a) & (dk <= z); v = p[m]; eq = np.cumsum(v); dd = float((np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max())
        mo = pd.Series(v, index=pd.to_datetime([str(x) for x in dk[m]])).resample('ME').sum()
        out.append(f'{nm} {v.mean():+6.0f}/day Sharpe {v.mean() / v.std() * np.sqrt(252):4.2f} maxDD {dd:7,.0f} worst {v.min():+6,.0f} losing months {100 * (mo < 0).mean():3.0f}%')
    say(f'  {lab}:'); [say('     ' + o) for o in out]


def accounts(name, dk, p, mx):
    say(f'  {name}: per account slot, 12 months, 2020-26 starts (funded size 0.15 × trail / 2,000, eval 2×)')
    s_all = np.flatnonzero(dk >= 20200101)[0]
    for pl in AS.PLANS:
        sf = 0.15 * pl[2] / 2000; se = 2 * sf; ev = (p * se, mx * se); fu = (p * sf, mx * sf)
        r60 = n = 0; E = B = C = 0.0
        for s0 in range(s_all, len(p) - 260, 3):
            t, _, _, _ = PM.first_payout(pl, ev, fu, s0, 60); n += 1; r60 += t is not None
            e, b, c, _, _ = AS.year_run(pl, ev, fu, s0); E += e; B += b; C += c
        E /= n; B /= n; C /= n; slots = 300 * 21 / (C / 12) if C > 0 else float('inf')
        say(f'     {pl[0]:16s} first payout ≤ 60 sessions {100 * r60 / n:4.1f}% · evals {E:3.1f} · blow-ups {B:4.2f} · cash ${C:7,.0f}/yr · slots for $300/day {slots:4.1f}')


def main():
    dk, legs, X, Mx = book_c(); fit = dk <= 20191231; jud = (dk >= 20200101) & (dk <= 20241231)
    say('Book C (audit KEEP set) vs book O (12-leg mix) — research/preregistered/2026-11-12_book_clean.md'); say()
    say('== 1. Book C legs ($/day per unit, 2011-19 / 2020-24 / 2025-26) and weights (equal risk on 2011-19)')
    sd = X[fit].std(0); w = (1 / sd) * sd.mean()
    for j, k in enumerate(legs):
        say(f'  {k:16s} {X[fit, j].mean():+6.1f} / {X[jud, j].mean():+6.1f} / {X[dk >= 20250101, j].mean():+6.1f}   weight {w[j]:.2f}')
    C = np.corrcoef(X[fit].T); off = C[~np.eye(len(legs), dtype=bool)]
    say(f'  daily correlation (2011-19): median {np.median(off):+.2f}, max {off.max():+.2f}'); say()
    pc = X @ w; mc = Mx @ w
    dko, po, mo = PM.series()                                    # book O at its $300/day (2020-24) size
    assert (dko == dk).all(), 'day axes differ'
    k = po.std() / pc.std(); pc_eq, mc_eq = pc * k, mc * k
    say(f'== 2. Equal risk (book C scaled ×{k:.2f} to book O\'s 2011-26 daily sd ${po.std():,.0f})')
    stats(dk, po, 'book O (12 legs, $300/day 2020-24)'); stats(dk, pc_eq, 'book C (7 legs, same risk)')
    k3 = 300 / pc[jud].mean()
    say(f'  book C at its own $300/day (2020-24): ×{k3:.2f} of the unit weights = {k3 * w.sum():.1f} unit-legs in total; risk ×{(pc * k3).std() / po.std():.2f} of book O')
    stats(dk, pc * k3, 'book C at $300/day'); say()
    say('== 3. Accounts (same size rule; book C at equal risk to book O)')
    accounts('book O', dk, po, mo); accounts('book C', dk, pc_eq, mc_eq)
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
