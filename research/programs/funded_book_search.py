#!/usr/bin/env python3
"""funded_book_search.py — research/preregistered/2026-12-08_funded_book_search.md. Read-only research.
Which mix of the seven passing trades (0/1/2 micros each) gives the most cash from a Lucid Pro 50K: chosen on early starts, judged on later ones."""
import itertools, datetime as dt, numpy as np
from collections import Counter
from prop_pipeline import LUCID_PRO_50K as P, lists, flag_days, book_days, run_pipeline, D, PO
OUT = f'{PO}/funded_book_search.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)
LEGS = ['flags', 'hold', 'cascade', 'weak', 'gapretest', 'es_hold', 'es_gapretest']; FEE = 103.2
L = lists(live=True); last = max(int(L[k].date.max()) for k in LEGS[:5])
sess = sorted(d for d in set().union(*[set(L[k].date.astype(int)) for k in LEGS]) if 20211126 <= d <= last); idx = {d: i for i, d in enumerate(sess)}; N = len(sess)
DT = [D(d) for d in sess]; ENDI = []
j = 0
for i in range(N):                                   # last session index within 12 months of session i
    e = DT[i] + dt.timedelta(days=365)
    while j < N and DT[j] <= e: j += 1
    ENDI.append(j)
cut = int((D(last) - dt.timedelta(days=365)).strftime('%Y%m%d'))
CH = [d for d in sess if d <= 20221231]; JU = [d for d in sess if 20240101 <= d <= cut]


def prep(slip):
    fl = flag_days(L, slip); EV = [None] * N          # evaluation started at session i → (passed, index of the last evaluation session)
    for i in range(N):
        bal = 0.0; floor = -P['room']; k = i; res = None
        while k < N:
            day = 0.0; hit = False
            for p in fl.get(sess[k], ()):
                day += p * 40.0
                if day <= -P['dll']: day = -P['dll']; break
                if bal + day >= P['target']: hit = True; break
            bal += day
            if hit: res = (True, k); break
            if bal <= floor: res = (False, k); break
            floor = max(floor, min(bal - P['room'], P['lock'])); k += 1
        EV[i] = res if res else (None, N)
    leg = {}
    for g in LEGS:
        b = book_days(L, {g: 1}, slip); leg[g] = np.array([b.get(d, 0.0) for d in sess])
    return EV, leg


def fast(si, EV, book):
    end = ENDI[si]; i = si; spent = cash = 0.0; first = None; pays = 0
    while i < end:
        spent += FEE; ok, k = EV[i]
        if k >= end or ok is None: break
        i = k + 1
        if not ok: continue
        bal = 0.0; floor = -P['room']; prof = 0.0; best = 0.0; npay = 0
        while i < end:
            u = book[i]; u = u if u > -P['dll'] else -P['dll']; i += 1
            bal += u; prof += u; best = u if u > best else best
            if bal <= floor: break
            floor = max(floor, min(bal - P['room'], P['lock']))
            if bal > P['buffer'] and prof >= P['min_profit'] and best <= P['cons'] * prof:
                amt = min(P['cap1'] if npay == 0 else P['capn'], bal - P['buffer'])
                if amt >= P['min_pay']:
                    bal -= amt; npay += 1; pays += 1; prof = 0.0; best = 0.0; cash += P['split'] * amt
                    if first is None: first = (DT[i - 1] - DT[si]).days / 30.4
                    if npay >= P['max_payouts']: break
    return cash - spent, first


def stats(starts, EV, book):
    r = [fast(idx[s], EV, book) for s in starts]; net = np.array([x[0] for x in r]); n = len(r)
    return dict(med=float(np.median(net)), mean=float(net.mean()), p10=float(np.quantile(net, .1)), p6=sum(1 for x in r if x[1] is not None and x[1] <= 6) / n, neg=float((net < 0).mean()))


EV1, LEG1 = prep(1)
PLAN = (1, 2, 1, 1, 1, 0, 0)
def bk(w, leg): return sum(x * leg[g] for x, g in zip(w, LEGS))
def name(w): return ' '.join(f'{g}:{x}' for g, x in zip(LEGS, w) if x) or '-'
say('# The funded book chosen for account cash — research/preregistered/2026-12-08_funded_book_search.md')
say(f'lists end {last}; choosing starts {len(CH)} ({CH[0]} → {CH[-1]}); judging starts {len(JU)} ({JU[0]} → {JU[-1]}); fee ${FEE}; evaluation flags 2 NQ; 1 tick')
# validity: the fast copy against run_pipeline on the current plan
flx = flag_days(L, 1); bdict = book_days(L, dict(zip(LEGS, PLAN)), 1); bad = 0
for s in (CH + JU)[::max(1, len(CH + JU) // 60)]:
    a = run_pipeline(s, sess, idx, flx, 40.0, bdict, fee=FEE)['net']; b = fast(idx[s], EV1, bk(PLAN, LEG1))[0]; bad += abs(a - b) > 0.01
say(f'validity: fast copy against run_pipeline on the current plan — {bad} mismatches')
if bad: say('VERDICT: INVALID'); open(OUT, 'w').write('\n'.join(LN) + '\n'); raise SystemExit

BOOKS = [w for w in itertools.product((0, 1, 2), repeat=7) if any(w)]
SC = {w: stats(CH, EV1, bk(w, LEG1)) for w in BOOKS}; SJ = {w: stats(JU, EV1, bk(w, LEG1)) for w in BOOKS}
rc = sorted(BOOKS, key=lambda w: (-SC[w]['med'], -SC[w]['mean'])); rj = sorted(BOOKS, key=lambda w: (-SJ[w]['med'], -SJ[w]['mean']))
def row(w, s): return f'  {name(w):<70} median ${s["med"]:+7,.0f} mean ${s["mean"]:+7,.0f} 10th pct ${s["p10"]:+7,.0f} cash ≤6 mo {100*s["p6"]:3.0f}% below zero {100*s["neg"]:3.0f}%'
say('\n## Top 10 on the CHOOSING starts (their figures there → on the judging starts)')
for w in rc[:10]: say(row(w, SC[w])); say('      later:' + row(w, SJ[w])[70:] + f' · rank {rj.index(w)+1}')
say('\n## Top 10 on the JUDGING starts (hindsight, not judged)')
for w in rj[:10]: say(row(w, SJ[w]) + f' · choosing rank {rc.index(w)+1}')
say('\n## How often each trade and size is in the choosing period\'s top 50')
for gi, g in enumerate(LEGS):
    c = Counter(w[gi] for w in rc[:50]); say(f'  {g:<13} 0: {c[0]:2d}   1: {c[1]:2d}   2: {c[2]:2d}')
best = rc[0]
say(f'\n## Current plan: choosing rank {rc.index(PLAN)+1} of {len(BOOKS)}, judging rank {rj.index(PLAN)+1}')
say(row(PLAN, SC[PLAN])); say(row(PLAN, SJ[PLAN]))
say(f'\n## CHOSEN: {name(best)} — judging rank {rj.index(best)+1} of {len(BOOKS)}'); say(row(best, SJ[best]))
EV2, LEG2 = prep(2); a2 = stats(JU, EV2, bk(best, LEG2)); p2 = stats(JU, EV2, bk(PLAN, LEG2))
a, p = SJ[best], SJ[PLAN]
ch = [a['med'] - p['med'] >= 1000 and a['mean'] > p['mean'], a['p6'] >= p['p6'], a['p10'] >= p['p10'], a2['mean'] > p2['mean'], rj.index(best) + 1 <= len(BOOKS) / 4]
say(f'  2 ticks: chosen mean ${a2["mean"]:+,.0f} · plan mean ${p2["mean"]:+,.0f}')
say(f'  checks [median +$1,000 and mean | cash ≤6 mo | 10th pct | 2 ticks | top quarter later]: {"".join("Y" if x else "n" for x in ch)}')
say(f'\nVERDICT: {"PASS" if all(ch) else "FAIL"} — the book chosen on early starts against the current plan on later starts')
open(OUT, 'w').write('\n'.join(LN) + '\n')
