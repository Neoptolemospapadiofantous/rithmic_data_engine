#!/usr/bin/env python3
"""five_account_rotation.py — research/preregistered/2026-11-19_five_account_rotation.md. Read-only. → out/five_account_rotation.txt"""
import sys, io, contextlib
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(f'{ROOTP}/book_add_trades.py').read().split("starts = list(range")[0])
X2 = {'gor': 2, 'es_gor': 2}; H = lambda x: {l: q * 0.5 for l, q in x.items()}
E_ALL, F_ALL = vw(130, 600, 0, 2, X2), vw(65, 300, 0, 1, H(X2))
E_A, F_A = vw(130, 600, 0, 0, {}), vw(65, 300, 0, 0, {})            # flags + 10:00
E_B, F_B = vw(0, 0, 0, 2, X2), vw(0, 0, 0, 1, H(X2))                # cascade + gap retests
F_FULL = E_ALL; ZERO = (0.0, 0.0)
def ops(seq, scheme, total=5):
    acc = []; rows = []; nid = 0
    for kk, d in enumerate(seq):
        fee = 0.0; pay = 0.0; n = 0; hit = False
        if kk % 5 == 0 and len(acc) < total: a = GA(LPp); a.id = nid; nid += 1; acc.append(a); fee += LPp[22]
        keep = []
        for a_ in acc:
            ev = a_.ph == 'eval'
            if scheme == 'SPLIT': v, w = ((E_A if ev else F_A) if a_.id % 2 == 0 else (E_B if ev else F_B))[d]
            elif scheme == 'DAYS': v, w = E_ALL[d] if ev else (F_FULL[d] if kk % 2 == a_.id % 2 else ZERO)
            else: v, w = (E_ALL if ev else F_ALL)[d]
            block = False
            if not ev and a_.npay == 4:
                if scheme == 'STOP4': keep.append(a_); continue
                if scheme == 'HOLD5': block = any(b.ph == 'funded' and b is not a_ and b.npay < 2 for b in acc)
            if block: sv = a_.wins; a_.wins = -1
            p_, f2, st = a_.step(d, v, w)
            if block and a_.ph == 'funded' and a_.wins == -1: a_.wins = sv
            pay += p_; fee += f2; n += p_ > 0
            if a_.ph == 'funded' and a_.npay >= 5: hit = True; continue
            if st == 'alive': keep.append(a_)
        acc = [] if hit else keep; rows.append((d, pay, fee, n))
    return pd.DataFrame(rows, columns=['d', 'pay', 'fee', 'n'])
starts = list(range(0, len(SES) - 252, 10)); L = []
def say(s=''): L.append(s); print(s, flush=True)
say(__doc__.strip().splitlines()[0]); say(f'{len(SES)} sessions · Lucid Pro 50K, closes at a 5th payout · one evaluation a week · 5 accounts · pessimistic bound · book: flags + 10:00 + cascade + gap retest NQ, ES'); say('')
RES = {}
for sc in ('COPY', 'SPLIT', 'DAYS', 'HOLD5', 'STOP4'):
    X = ops(SES, sc); m = X.groupby(X.d // 100).apply(lambda g: g.pay.sum() - g.fee.sum()); m2 = m[m.index >= 202401]
    per = lambda lo, hi: (lambda z: (z.pay.sum() - z.fee.sum()) / (len(z) / 252))(X[(X.d >= lo) & (X.d <= hi)])
    fp = []; net = []
    for s0 in starts:
        Y = ops(SES[s0:s0 + 252], sc); kx = np.flatnonzero(Y.pay.values > 0); fp.append(kx[0] + 1 if len(kx) else 9999); net.append(Y.pay.sum() - Y.fee.sum())
    fp = np.array(fp); net = np.array(net); n1, n2 = per(20200101, 20231231), per(20240101, 20261231)
    RES[sc] = (n1, n2, 100 * (m > 0).mean())
    say(f'{sc:6s} first payout median {np.median(fp):4.0f} · within 2 / 3 months {100*np.mean(fp<=42):2.0f} / {100*np.mean(fp<=63):2.0f} % · none in a year {100*np.mean(fp>252):2.0f} % · months positive {100*(m>0).mean():2.0f} % (2024-26 {100*(m2>0).mean():2.0f} %) · longest run without one {streak((m<=0).values)} · net/yr {n1:+8,.0f} / {n2:+8,.0f} · payouts/yr {X.n.sum()/(len(X)/252):4.1f} · 12-month net median {np.median(net):+7,.0f} · worst tenth {np.percentile(net,10):+7,.0f}')
say('')
c = RES['COPY']
for sc in ('SPLIT', 'DAYS', 'HOLD5', 'STOP4'):
    r = RES[sc]; say(f'{sc}: {"BEATS COPY" if r[0] > c[0] and r[1] > c[1] and r[2] >= c[2] else "does not beat COPY"}')
open(f'{ROOTP}/out/five_account_rotation.txt', 'w').write('\n'.join(L) + '\n')
