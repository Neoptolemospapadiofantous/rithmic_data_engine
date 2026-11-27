#!/usr/bin/env python3
"""flags_1nq_smooth.py — research/preregistered/2026-11-19_flags_1nq_smooth.md. Read-only. → out/flags_1nq_smooth.txt"""
import sys, io, contextlib, numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; OUTF = f'{ROOTP}/out/flags_1nq_smooth.txt'
fb = {}; exec(open(f'{ROOTP}/flag_be_levels.py').read().split("if len(sys.argv) > 2:")[0], fb)       # sim(), F (3,178 flags)
hp = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(f'{ROOTP}/hand_prop_firms.py').read().split("P = (('2020-23'")[0], hp)                    # GA, PL, SES
GA, PL = hp['GA'], hp['PL']; SES = [d for d in hp['SES'] if d <= 20261105]
LP = list(next(q for q in PL if q[0].startswith('Lucid Pro'))); LP[22] = 50.0; LP = tuple(LP)
FL = fb['F'][fb['F'].date >= 20200101]
EXITS = [('BASE stop + target', None, 0), ('breakeven at +3 R', 3, 0), ('breakeven at +5 R', 5, 0), ('lock +1 R at +3 R', 3, 1), ('lock +2 R at +5 R', 5, 2)]
def book(k, lock, pv, q):
    """per session (closed $, worst running $) with q contracts at pv $/pt; cost $5 per NQ, $2.32 per MNQ"""
    cost = 5.0 if pv == 20 else 2.32; ev = {}
    for r in FL.itertuples():
        a = fb['sim'](r, k, lock, 955, True)
        if a: ev.setdefault(r.date, []).append((r.hhmm, a[0] * pv * q - cost * q, abs(r.entry - r.stop) * pv * q))
    out = {}; tr = []
    for d in SES:
        c = 0.0; w = 0.0
        for _, u, rk in sorted(ev.get(d, [])): w = min(w, c - rk); c += u; w = min(w, c); tr.append(u)
        out[d] = (c, w)
    return out, np.array(tr)
def one(seq, EV, FV):
    """one account at a time, replaced the next session → rows (payout, fee), plus the list of evaluation outcomes"""
    a = None; rows = []; evals = []; age = 0
    for d in seq:
        fee = 0.0; pay = 0.0
        if a is None: a = GA(LP); fee = LP[22]; age = 0
        ph = a.ph; age += 1; v, w = (EV if ph == 'eval' else FV)[d]; p_, f2, st = a.step(d, v, w); pay += p_; fee += f2
        if ph == 'eval' and a.ph == 'funded': evals.append((True, age))
        if st != 'alive':
            if ph == 'eval': evals.append((False, age))
            a = None
        elif a.ph == 'funded' and a.npay >= 5: a = None
        rows.append((d, pay, fee))
    return pd.DataFrame(rows, columns=['d', 'pay', 'fee']), evals
starts = list(range(0, len(SES) - 252, 10)); late = np.array([SES[s] >= 20240101 for s in starts]); L = []
def say(s=''): L.append(s); print(s, flush=True)
say(__doc__.strip().splitlines()[0]); say(f'{len(FL)} flags 2020-01 → 2026-11-05 · 1 NQ a flag · ONE Lucid Pro 50K at a time, $50 each, replaced the next session · pessimistic bound'); say('')
say('OWN-ACCOUNT VIEW, 1 NQ a flag (no account rules):')
BK = {}
for name, k, lock in EXITS:
    E1, tr = book(k, lock, 20, 1); E5, _ = book(k, lock, 2, 5); BK[name] = (E1, E5)
    s = pd.Series({d: E1[d][0] for d in SES}); eq = s.cumsum(); m = s.groupby(s.index // 100).sum(); run = max(len(x) for x in ''.join('L' if v <= 0 else 'W' for v in tr).split('W'))
    worst_run = min(np.convolve(tr, np.ones(1))) if False else None
    cum = np.cumsum(tr); dd_tr = (np.maximum.accumulate(cum) - cum).max()
    say(f'  {name:20s} {s.sum()/(len(SES)/252):+8,.0f} $/yr · winners {100*np.mean(tr>0):4.1f} % · avg win ${tr[tr>0].mean():,.0f} · avg loss ${tr[tr<0].mean():,.0f} · longest run without a winner {run} flags · deepest drawdown ${(eq.cummax()-eq).max():,.0f} · worst day ${s.min():,.0f} · green months {100*(m>0).mean():.0f} % · worst month ${m.min():,.0f}')
say(''); RES = {}
for fname, fi in (('funded 1 NQ', 0), ('funded 5 MNQ (half)', 1)):
    say(f'ON THE ACCOUNT — evaluation 1 NQ → {fname}:')
    for name, k, lock in EXITS:
        EV = BK[name][0]; FV = BK[name][fi]
        X, evals = one(SES, EV, FV); m = X.groupby(X.d // 100).apply(lambda g: g.pay.sum() - g.fee.sum())
        per = lambda lo, hi: (lambda z: (z.pay.sum() - z.fee.sum()) / (len(z) / 252))(X[(X.d >= lo) & (X.d <= hi)])
        ps = [a for ok, a in evals if ok]; fs = [a for ok, a in evals if not ok]
        fp = []; net = []
        for s0 in starts:
            Y, _ = one(SES[s0:s0 + 252], EV, FV); kx = np.flatnonzero(Y.pay.values > 0); fp.append(kx[0] + 1 if len(kx) else 9999); net.append(Y.pay.sum() - Y.fee.sum())
        fp = np.array(fp); net = np.array(net); RES[(fi, name)] = (100 * np.mean(net > 0), np.median(net[~late]), np.median(net[late]))
        say(f'  {name:20s} eval passes {100*len(ps)/max(1,len(evals)):3.0f} % (pass in {np.median(ps) if ps else 0:.0f} sessions, fail in {np.median(fs) if fs else 0:.0f}) · accounts/yr {X.fee.gt(0).sum()/(len(X)/252):4.1f} · first payout median {np.median(fp):4.0f} sessions · within 2 / 3 months {100*np.mean(fp<=42):2.0f} / {100*np.mean(fp<=63):2.0f} % · none in a year {100*np.mean(fp>252):2.0f} % · net/yr {per(20200101,20231231):+7,.0f} / {per(20240101,20261231):+7,.0f} · months positive {100*(m>0).mean():2.0f} % · 12-month net median {np.median(net):+7,.0f} (before 2024 {np.median(net[~late]):+7,.0f} · from 2024 {np.median(net[late]):+7,.0f}) · worst tenth {np.percentile(net,10):+6,.0f} · net > 0 in {100*np.mean(net>0):3.0f} %')
    b = RES[(fi, EXITS[0][0])]
    for name, _, _ in EXITS[1:]:
        r = RES[(fi, name)]; say(f'    {name}: ' + ('SMOOTHER AND NOT WORSE than BASE' if r[0] > b[0] and r[1] >= b[1] and r[2] >= b[2] else 'a trade-off, not a free improvement'))
    say('')
open(OUTF, 'w').write('\n'.join(L) + '\n')
