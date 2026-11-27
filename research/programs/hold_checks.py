#!/usr/bin/env python3
"""hold_checks.py — research/preregistered/2026-11-12_false_discovery_audit_and_hold.md, Part H (H1 ES, H3 scale-out, H4 prop).
H2 (edge_lab rebuild) runs separately: build-exp/edge_lab run inputs_hold/hold_m1_1000.json → out/hold_edge_lab/. → out/hold_checks.txt"""
import sys, numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V, distance_from_open_tests as DT, payout_in_a_month as PM
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/hold_checks.txt'
PER = [('FIT', 20100101, 20191231), ('JUDGE', 20200101, 20241231), ('RECENT', 20250101, 20261231)]
L = []
def say(s=''): L.append(s); print(s, flush=True)
def tst(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else 0.0


def h1():
    say('== H1 the same hold on ES (own side rule, own ATR; $50/pt, 0.10 pt cost)')
    E = V.days_of(f'{V.FILLED}/ES.csv', 'ES'); ok = True
    for be in (True, False):
        res = [(d['day'], DT.hold(d, s, 30, 0.15 * d['atr'], be)) for d in E if (s := V.side(d)[0])]
        res = [(dd, (r - 0.10) * 50) for dd, r in res if r is not None]; parts = []
        for lab, a, z in PER:
            v = np.array([x for dd, x in res if a <= dd <= z]); parts.append(f'{lab} n {len(v):3d} {v.mean():+7.1f} t {tst(v):+.2f}')
            if be: ok = ok and v.mean() > 0 and (tst(v) >= 2 if lab == 'JUDGE' else True)
        say(f'  0.15 ATR {"+ break-even" if be else "plain       "}  ' + ' | '.join(parts))
    say(f"H1 {'PASS' if ok else 'FAIL'}"); say()


def sim(d, s, targets, stop_pts, be_at_1r, be_after_t1):
    """2-contract position from the 10:00 open; targets per contract (None = hold). → ($ after cost, worst open $) for 2 MNQ."""
    mm = d['mm']; j = int(np.flatnonzero(mm == 30)[0]); E = DT.end_idx(mm)
    o, h, l, c = (d['o'], d['h'], d['l'], d['c']) if s > 0 else (-d['o'], -d['l'], -d['h'], -d['c'])
    f = o[j]; sp = f - stop_pts; openu = [True] * len(targets); real = 0.0; worst = 0.0; pend = False
    for i in range(j, E + 1):
        if pend: sp = max(sp, f)
        n_open = sum(openu)
        worst = min(worst, real + n_open * (min(l[i], sp) - f if l[i] <= sp else l[i] - f))
        if l[i] <= sp:
            px = sp if i == j else min(sp, o[i]); real += n_open * (px - f); openu = [False] * len(targets); break
        for u, t in enumerate(targets):
            if openu[u] and t is not None and h[i] >= f + t:
                real += t; openu[u] = False
                if be_after_t1: pend = True
        if be_at_1r and h[i] >= f + stop_pts: pend = True
        if not any(openu): break
    real += sum(openu) * (c[E] - f)
    return (real - 0.91 * len(targets)) * 2.0, worst * 2.0


def h3_h4():
    say('== H3 scale-out vs plan vs hold, 2 MNQ ($2/pt, 0.91 pt a contract), 10:00 momentum days')
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); days = np.array([d['day'] for d in D])
    forms = {'plan $300/30': lambda d, s: sim(d, s, [15.25, 15.25], 30.0, False, False),
             'hold 0.15+BE': lambda d, s: sim(d, s, [None, None], 0.15 * d['atr'], True, False),
             'scale-out':    lambda d, s: sim(d, s, [15.25, None], 0.15 * d['atr'], False, True)}
    P = {k: np.zeros(len(D)) for k in forms}; M = {k: np.zeros(len(D)) for k in forms}
    for n, d in enumerate(D):
        s = V.side(d)[0]
        if not s or not (d['mm'] == 30).any(): continue
        for k, fn in forms.items(): P[k][n], M[k][n] = fn(d, s)
    stats = {}
    for k in forms:
        parts = []
        for lab, a, z in PER:
            m = (days >= a) & (days <= z); yrs = m.sum() / 252; parts.append(f'{lab} ${P[k][m].sum() / yrs:+6,.0f}/yr')
            stats[(k, lab)] = P[k][m].sum() / yrs
        m = days >= 20200101; eq = np.cumsum(P[k][m]); dd = (np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max(); stats[(k, 'dd')] = dd
        tr = P[k][m][P[k][m] != 0]
        say(f'  {k:13s} ' + ' | '.join(parts) + f' | 2020-26 max DD ${dd:,.0f}, worst day ${P[k][m].min():+,.0f}, win {100 * (tr > 0).mean():.0f}%')
    ok = stats[('scale-out', 'dd')] <= stats[('hold 0.15+BE', 'dd')] and all(stats[('scale-out', p)] >= stats[('plan $300/30', p)] for p in ('JUDGE', 'RECENT'))
    say(f"H3 {'PASS' if ok else 'FAIL'}"); say()
    say('== H4 Lucid Flex 50K evaluation from every 3rd session 2020-26, 60 sessions (information)')
    pl = PM.PLANS[0]; s0s = range(int(np.flatnonzero(days >= 20200101)[0]), len(D) - 60, 3)
    for k in forms:
        r = [PM.run_eval(pl, P[k], M[k], s0, 60) for s0 in s0s]
        ps = [u for res, u in r if res is True]; fl = sum(1 for res, _ in r if res is False)
        say(f'  {k:13s} pass {100 * len(ps) / len(r):5.1f}%  fail {100 * fl / len(r):5.1f}%  open {100 * (len(r) - len(ps) - fl) / len(r):5.1f}%'
            f'  median sessions to pass {np.median(ps) if ps else float("nan"):.0f}')
    say()


def main():
    say('Hold checks — research/preregistered/2026-11-12_false_discovery_audit_and_hold.md (H1, H3, H4; H2 = edge_lab, see out/hold_edge_lab)'); say()
    h1(); h3_h4(); open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
