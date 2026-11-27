#!/usr/bin/env python3
"""flags_select25k.py — research/preregistered/2026-11-19_flags_select25k.md. Read-only. → out/flags_select25k.txt"""
import sys, io, contextlib, itertools
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(f'{ROOTP}/flags_1nq_smooth.py').read().split("starts = list(range")[0])
PLANS = [("Tradeify Select Flex 25K", 25000, 1000, 100, 0, 100, 5, 0, 0, 0.5, [1250], False, 0, 0, 0, 1, 1500, 0.40, 3, 0, 1.0, 0, 50.0, 0),
         ("Tradeify Select Daily 25K", 25000, 1000, 100, 500, 0, 0, 0, 0, 0, [600], False, 1100, 2, 250, 1, 1500, 0.40, 3, 0, 1.0, 0, 50.0, 0)]
def one(p, seq, EV, FV, maxpay=3):
    a = None; pay_ = []; fee_ = []; evals = []
    for d in seq:
        fee = 0.0
        if a is None: a = GA(p); fee = p[22]
        ph = a.ph; v, w = (EV if ph == 'eval' else FV)[d]; p_, f2, st = a.step(d, v, w); fee += f2
        if ph == 'eval' and a.ph == 'funded': evals.append(True)
        if st != 'alive':
            if ph == 'eval': evals.append(False)
            a = None
        elif a.ph == 'funded' and a.npay >= maxpay: a = None
        pay_.append(p_); fee_.append(fee)
    return np.array(pay_), np.array(fee_), evals
starts = list(range(0, len(SES) - 252, 10)); late = np.array([SES[s] >= 20240101 for s in starts]); L = []
def say(s=''): L.append(s); print(s, flush=True)
BKc = {}
def bk(k, lock, q):
    if (k, lock, q) not in BKc: BKc[(k, lock, q)] = book(k, lock, 2, q)[0]
    return BKc[(k, lock, q)]
def cell(p, k, lock, qe, qf):
    EV, FV = bk(k, lock, qe), bk(k, lock, qf); fp = []; net = []; ev = []; nb = []
    for s0 in starts:
        pay, fee, e = one(p, SES[s0:s0 + 252], EV, FV); kx = np.flatnonzero(pay > 0); fp.append(kx[0] + 1 if len(kx) else 9999); net.append(pay.sum() - fee.sum()); ev += e; nb.append((fee > 0).sum())
    fp = np.array(fp); net = np.array(net)
    return dict(qe=qe, qf=qf, passr=100 * np.mean(ev) if ev else 0, med=np.median(fp), w42=100 * np.mean(fp <= 42), w63=100 * np.mean(fp <= 63), none=100 * np.mean(fp > 252), nb=np.mean(nb),
                net=np.median(net), p10=np.percentile(net, 10), pos=100 * np.mean(net > 0), epos=100 * np.mean(net[~late] > 0), enet=np.median(net[~late]), lpos=100 * np.mean(net[late] > 0), lnet=np.median(net[late]), l63=100 * np.mean(fp[late] <= 63), l42=100 * np.mean(fp[late] <= 42))
fmt = lambda r: (f"eval {r['qe']:2d} MNQ → funded {r['qf']} MNQ: eval passes {r['passr']:3.0f} % · first payout median {r['med']:4.0f} sessions · within 2 / 3 months {r['w42']:2.0f} / {r['w63']:2.0f} % (from 2024: {r['l42']:2.0f} / {r['l63']:2.0f} %) · none in a year {r['none']:2.0f} % · "
                 f"accounts/yr {r['nb']:4.1f} · 12-month net median {r['net']:+6,.0f} (before 2024 {r['enet']:+6,.0f} · from 2024 {r['lnet']:+6,.0f}) · worst tenth {r['p10']:+6,.0f} · net > 0 in {r['pos']:3.0f} % ({r['epos']:.0f} / {r['lpos']:.0f} %)")
say(__doc__.strip().splitlines()[0]); say('flags only, base exit · ONE 25K account at a time, $50 each, ends at a 3rd payout · pessimistic bound · 150 starts'); say('')
for p in PLANS:
    say(p[0]); rows = [cell(p, None, 0, qe, qf) for qe, qf in itertools.product((2, 3, 5, 10), (1, 2, 3, 5)) if qf <= qe]
    for r in rows: say('  ' + fmt(r))
    c = sorted(rows, key=lambda r: (-r['epos'], -r['enet']))[0]
    say(f"  PICK (chosen before 2024): eval {c['qe']} → funded {c['qf']} MNQ · read from 2024: net > 0 in {c['lpos']:.0f} % of starts, median {c['lnet']:+,.0f}, paid within 3 months {c['l63']:.0f} %")
    s = cell(p, 3, 1, c['qe'], c['qf']); say('  same sizes with LOCK +1 R at +3 R: ' + fmt(s)); say('')
open(f'{ROOTP}/out/flags_select25k.txt', 'w').write('\n'.join(L) + '\n')
