#!/usr/bin/env python3
"""m10_gor_select25k.py — research/preregistered/2026-11-19_m10_gor_select25k.md. Read-only. → out/m10_gor_select25k.txt"""
import sys, io, contextlib, itertools
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(f'{ROOTP}/book_add_trades.py').read().split("starts = list(range")[0])
PLANS = [("Tradeify Select Flex 25K", 25000, 1000, 100, 0, 100, 5, 0, 0, 0.5, [1250], False, 0, 0, 0, 1, 1500, 0.40, 3, 0, 1.0, 0, 50.0, 0),
         ("Tradeify Select Daily 25K", 25000, 1000, 100, 500, 0, 0, 0, 0, 0, [600], False, 1100, 2, 250, 1, 1500, 0.40, 3, 0, 1.0, 0, 50.0, 0)]
BOOKS = {'M  10:00 only': (1, {}), 'G  gap retest NQ': (0, {'gor': 1}), 'GE gap retest NQ + ES': (0, {'gor': 1, 'es_gor': 1}),
         'MG 10:00 + retest NQ': (1, {'gor': 1}), 'MGE 10:00 + retest NQ + ES': (1, {'gor': 1, 'es_gor': 1})}
VW = {}
def bk(name, mult):
    if (name, mult) not in VW:
        m, x = BOOKS[name]; VW[(name, mult)] = vw(0, 200 * mult * m, 0, 0, {l: q * mult for l, q in x.items()})
    return VW[(name, mult)]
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
def cell(p, name, me, mf):
    EV, FV = bk(name, me), bk(name, mf); fp = []; net = []; ev = []; nb = []
    for s0 in starts:
        pay, fee, e = one(p, SES[s0:s0 + 252], EV, FV); kx = np.flatnonzero(pay > 0); fp.append(kx[0] + 1 if len(kx) else 9999); net.append(pay.sum() - fee.sum()); ev += e; nb.append((fee > 0).sum())
    fp = np.array(fp); net = np.array(net)
    return dict(b=name, me=me, mf=mf, passr=100 * np.mean(ev) if ev else 0, med=np.median(fp), w42=100 * np.mean(fp <= 42), w63=100 * np.mean(fp <= 63), none=100 * np.mean(fp > 252), nb=np.mean(nb),
                net=np.median(net), p10=np.percentile(net, 10), pos=100 * np.mean(net > 0), epos=100 * np.mean(net[~late] > 0), enet=np.median(net[~late]), lpos=100 * np.mean(net[late] > 0), lnet=np.median(net[late]),
                l42=100 * np.mean(fp[late] <= 42), l63=100 * np.mean(fp[late] <= 63), lmed=np.median(fp[late]))
fmt = lambda r: (f"{r['b']:27s} eval ×{r['me']} → funded ×{r['mf']}: eval passes {r['passr']:3.0f} % · first payout median {r['med']:4.0f} (from 2024 {r['lmed']:4.0f}) · within 2 / 3 months {r['w42']:2.0f} / {r['w63']:2.0f} % (from 2024 {r['l42']:2.0f} / {r['l63']:2.0f} %) · none in a year {r['none']:2.0f} % · "
                 f"accounts/yr {r['nb']:4.1f} · 12-month net median {r['net']:+6,.0f} (before 2024 {r['enet']:+6,.0f} · from 2024 {r['lnet']:+6,.0f}) · worst tenth {r['p10']:+6,.0f} · net > 0 in {r['pos']:3.0f} % ({r['epos']:.0f} / {r['lpos']:.0f} %)")
say(__doc__.strip().splitlines()[0]); say('ONE 25K account at a time, $50 each, ends at a 3rd payout · pessimistic bound · 150 starts · unit: 10:00 trade $200 of risk (≥ 2 micros), retest 1 MNQ / 1 MES'); say('')
yrs = len(SES) / 252
for name in BOOKS:
    E = bk(name, 1); s = pd.Series({d: E[d][0] for d in SES}); t = s[s != 0]; eq = s.cumsum()
    say(f'  unit book {name:27s} {s.sum()/yrs:+7,.0f} $/yr · {len(t)/yrs:4.0f} trade days/yr · green days {100*(t>0).mean():3.0f} % · avg green ${t[t>0].mean():,.0f} · avg red ${t[t<0].mean():,.0f} · deepest drawdown ${(eq.cummax()-eq).max():,.0f} · worst day ${s.min():,.0f}')
say('')
for p in PLANS:
    say(p[0]); rows = [cell(p, n, me, mf) for n in BOOKS for me, mf in itertools.product((1, 2, 3), (1, 2)) if mf <= me]
    for r in sorted(rows, key=lambda r: (-r['epos'], -r['enet']))[:8]: say('  ' + fmt(r))
    c = sorted(rows, key=lambda r: (-r['epos'], -r['enet']))[0]
    say(f"  PICK (chosen before 2024) read from 2024: paid within 2 months {c['l42']:.0f} %, within 3 {c['l63']:.0f} %, net > 0 in {c['lpos']:.0f} %, median {c['lnet']:+,.0f} → fits the 2-month limit: {'YES' if c['l42'] >= 50 and c['lnet'] > 0 else 'NO'}")
    f = sorted(rows, key=lambda r: -r['w42'])[0]; say('  fastest cell anywhere (hindsight): ' + fmt(f)); say('')
open(f'{ROOTP}/out/m10_gor_select25k.txt', 'w').write('\n'.join(L) + '\n')
