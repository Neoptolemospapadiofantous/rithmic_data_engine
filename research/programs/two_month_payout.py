#!/usr/bin/env python3
"""two_month_payout.py — research/preregistered/2026-11-19_two_month_payout.md. Read-only. → out/two_month_payout.txt"""
import sys, datetime as dt, itertools, io, contextlib
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(f'{ROOTP}/book_add_trades.py').read().split("starts = list(range")[0])
D = [dt.datetime.strptime(str(d), '%Y%m%d').date() for d in SES]; bym = {}
for d in D: bym.setdefault((d.year, d.month), []).append(d)
NEWS = set()
for (y, m), ds in bym.items():
    for k in (0, 2, 3):
        if k < len(ds): NEWS.add(ds[k])
    fr = [d for d in ds if d.weekday() == 4]; tu = [d for d in ds if d.weekday() == 1]
    for k in (1, 3):
        if k < len(fr): NEWS.add(fr[k])
    if tu: NEWS.add(tu[-1])
NEWS = {int(d.strftime('%Y%m%d')) for d in NEWS}
FOMC = set(int(x.strip().split(',')[0].replace('-', '')) for x in open('/home/theone/Desktop/rithmic_engine/data/edge_lab/cache/fomc.txt') if x.strip()[:1].isdigit())
def vwm(mult, book, news=False):
    w, k, x = book; out = {}
    for d in SES:
        c = 0.0; wv = 0.0
        if not (news and d in FOMC):
            for tm, u, r, _ in ev_of(d, 130 * mult, 600 * mult, w * mult, k * mult, {l: q * mult for l, q in x.items()}):
                if news and d in NEWS and tm < 601: continue
                wv = min(wv, c - r); c += u; wv = min(wv, c)
        out[d] = (c, wv)
    return out
def opsp(p, seq, EV, FV, maxpay, total=5):
    acc = []; pay_ = []; fee_ = []
    for kk, d in enumerate(seq):
        fee = 0.0; pay = 0.0; hit = False
        if kk % 5 == 0 and len(acc) < total: acc.append(GA(p)); fee += p[22]
        keep = []
        for a_ in acc:
            v, w = (EV if a_.ph == 'eval' else FV)[d]; p_, f2, st = a_.step(d, v, w); pay += p_; fee += f2
            if a_.ph == 'funded' and a_.npay >= maxpay: hit = True; continue
            if st == 'alive': keep.append(a_)
        acc = [] if hit else keep; pay_.append(pay); fee_.append(fee)
    return np.array(pay_), np.array(fee_)
LD = ("LucidDaily 50K EOD", 50000, 2000, 100, 0, 0, 0, 0, 0, 0, [99999], False, 0, 0, 500, 4, 3000, 0.40, 1, 0, 0.9, 52100, 185.0, 0)
PLANS = [(next(q for q in PL if q[0].startswith('Lucid Pro')), 5, False), (next(q for q in PL if q[0] == 'Lucid Flex 50K'), 5, False),
         (next(q for q in PL if q[0] == 'Tradeify Select Flex 50K'), 3, False), (LD, 5, True)]
BK = {'REF1': (1, 2, {}), 'B': (1, 2, {'gor': 2, 'es_gor': 2})}
starts = list(range(0, len(SES) - 252, 10)); late = np.array([SES[s] >= 20240101 for s in starts]); L = []
def say(s=''): L.append(s); print(s, flush=True)
say(__doc__.strip().splitlines()[0]); say(f'{len(starts)} starts ({late.sum()} from 2024) · 5 accounts · one evaluation a week · pessimistic bound · columns: early = starts before 2024, late = from 2024'); say('')
rows = []
for (p, mp, news), (bn, book) in itertools.product(PLANS, BK.items()):
    EVc = {me: vwm(me, book) for me in (1, 1.5, 2, 3)}; FVc = {mf: vwm(mf, book, news) for mf in (0.5, 1, 1.5)}
    for me, mf in itertools.product((1, 1.5, 2, 3), (0.5, 1, 1.5)):
        fp = []; net = []
        for s0 in starts:
            pay, fee = opsp(p, SES[s0:s0 + 252], EVc[me], FVc[mf], mp); kx = np.flatnonzero(pay > 0); fp.append(kx[0] + 1 if len(kx) else 9999); net.append(pay.sum() - fee.sum())
        fp = np.array(fp); net = np.array(net)
        rows.append(dict(plan=p[0][:26], book=bn, me=me, mf=mf,
                         e42=100 * np.mean(fp[~late] <= 42), l42=100 * np.mean(fp[late] <= 42), e63=100 * np.mean(fp[~late] <= 63), l63=100 * np.mean(fp[late] <= 63),
                         emed=np.median(fp[~late]), lmed=np.median(fp[late]), lnone=100 * np.mean(fp[late] > 252),
                         enet=np.median(net[~late]), lnet=np.median(net[late]), lpos=100 * np.mean(net[late] > 0), l10=np.percentile(net[late], 10)))
R = pd.DataFrame(rows)
fmt = lambda r: (f"{r.plan:26s} {r.book:4s} eval ×{r.me:<3g} funded ×{r.mf:<3g} | within 2 months: early {r.e42:3.0f} % · late {r.l42:3.0f} % | within 3: {r.e63:3.0f} / {r.l63:3.0f} % | "
                 f"median first payout {r.emed:4.0f} / {r.lmed:4.0f} | late: none in a year {r.lnone:3.0f} % · 12-month net median {r.lnet:+8,.0f} (early {r.enet:+8,.0f}) · worst tenth {r.l10:+8,.0f} · net > 0 in {r.lpos:3.0f} %")
ok = R[R.enet > 0].sort_values('e42', ascending=False)
say('CHOSEN on starts before 2024 (highest 2-month share with a 12-month median net > 0), top 8:')
for r in ok.head(8).itertuples(): say('  ' + fmt(r))
c = ok.iloc[0]
say(''); say(f'THE PICK read on starts from 2024: paid within 2 months on {c.l42:.0f} % of starts, within 3 on {c.l63:.0f} %, 12-month net median {c.lnet:+,.0f}')
say('REACHABLE (≥ 50 % within 42 sessions from 2024, net median > 0): ' + ('YES' if c.l42 >= 50 and c.lnet > 0 else 'NO'))
say(''); say('For reference — the best LATE 2-month share anywhere in the grid (hindsight, not a pick):')
for r in R.sort_values('l42', ascending=False).head(5).itertuples(): say('  ' + fmt(r))
say(''); say('Per plan, the pick-rule winner:')
for pl, g in R.groupby('plan'):
    g = g[g.enet > 0].sort_values('e42', ascending=False)
    if len(g): say('  ' + fmt(g.iloc[0]))
open(f'{ROOTP}/out/two_month_payout.txt', 'w').write('\n'.join(L) + '\n')
