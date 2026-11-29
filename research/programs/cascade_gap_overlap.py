#!/usr/bin/env python3
"""cascade_gap_overlap.py — research/preregistered/2026-11-29_cascade_gap_overlap.md. Read-only research.
The cascade and the gap retest in the Lucid Pro funded book: how much they overlap, and one trade instead of two when they do.
Account code of pass_big_fund_small.py executed unchanged. → out/cascade_gap_overlap.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); PO = f'{PR}/out'; OUT = f'{PO}/cascade_gap_overlap.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
L = []
def say(s=''): print(s, flush=True); L.append(s)

def leg(name):
    T = pd.read_csv(f'{C}/out_filled/reports/{name}__full.wf_trades.csv')
    return pd.DataFrame({'date': T.date.astype(int), 'm': (T.entry_epoch.astype(np.int64) % 86400) // 60, 'dir': T.dir.astype(int),
                         'usd': (T.gross_pts - 0.25 - 0.50) * 2.0})
CA, GA = leg('so_cascade'), leg('gap_or_retest')
assert CA.date.is_unique and GA.date.is_unique, 'one trade a day expected in both lists'
M = CA.merge(GA, on='date', how='outer', suffixes=('_c', '_g')).sort_values('date').reset_index(drop=True)
both = M.usd_c.notna() & M.usd_g.notna(); same = both & (M.dir_c == M.dir_g); cfirst = both & (M.m_c < M.m_g)

src = open(f'{PR}/pass_big_fund_small.py').read().split('BOOKS = {')[0]
ns = {'__file__': f'{PR}/pass_big_fund_small.py'}
exec(compile(src, 'pass_big_fund_small.py[account code]', 'exec'), ns)
F, OTH, flag_pts, oth_pts, pipeline, flag_days = ns['F'], ns['OTH'], ns['flag_pts'], ns['oth_pts'], ns['pipeline'], ns['flag_days']
SESS = sorted(set(F.date.astype(int)) | set().union(*[set(o.date) for o in OTH.values()]) | set(GA.date))
SESS = [d for d in SESS if 20200101 <= d <= 20261105]; ns['SESS'] = SESS; ns['IDX'] = {d: i for i, d in enumerate(SESS)}
MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
fixed = (flag_pts(1) * 2 * 1).groupby(F.date.astype(int)).sum()
fixed = fixed.add((oth_pts('hold', 1) * 2 * 2).groupby(OTH['hold'].date).sum(), fill_value=0).add((oth_pts('weak', 1) * 2 * 1).groupby(OTH['weak'].date).sum(), fill_value=0)

uc, ug = M.usd_c.fillna(0).values, M.usd_g.fillna(0).values
def pair(kind):                                    # $ of the cascade + gap-retest pair per day under each rule
    if kind == 'P0': return uc + ug
    if kind == 'P1': return np.where(both, np.where(cfirst, uc, ug), uc + ug)
    if kind == 'P2': return np.where(same, np.where(cfirst, uc, ug), uc + ug)
    if kind == 'P3': return ug
    if kind == 'P4': return uc
NAMES = {'P0': 'P0 plan: cascade + gap retest', 'P1': 'P1 first signal owns the pair', 'P2': 'P2 one trade when same side', 'P3': 'P3 gap retest only', 'P4': 'P4 cascade only'}
def book(kind): return fixed.add(pd.Series(pair(kind), index=M.date.values), fill_value=0)
def acct(starts, fund):
    ev = flag_days(1); rr = [pipeline(s, ev, 40.0, None, fund, 50.0) for s in starts]; n = len(rr); mo = [x[1] for x in rr if x[0]]
    return dict(p6=sum(1 for x in rr if x[0] and x[1] <= 6) / n, med=S.median(mo) if mo else float('nan'), ev=sum(x[3] for x in rr) / n)

say('CASCADE × GAP RETEST IN THE LUCID PRO FUNDED BOOK (1 MNQ each; S1; flags 1 · hold 2 · weak 1 always)')
w = M[M.date >= 20211126]; b = both[M.date >= 20211126]; sm = same[M.date >= 20211126]
B = w[b]; win_c, win_g = B.usd_c > 0, B.usd_g > 0
say(f'since 2021-11: cascade days {int(w.usd_c.notna().sum())} · gap-retest days {int(w.usd_g.notna().sum())} · BOTH {int(b.sum())} '
    f'({100*b.sum()/w.usd_g.notna().sum():.0f} % of gap-retest days) · same side {100*sm.sum()/max(1,b.sum()):.0f} % · same entry minute {100*(B.m_c == B.m_g).mean():.0f} % · '
    f'cascade first {100*(B.m_c < B.m_g).mean():.0f} %')
say(f'on both-trade days: both win {100*(win_c & win_g).mean():.0f} % · both lose {100*(~win_c & ~win_g).mean():.0f} % · split {100*(win_c ^ win_g).mean():.0f} % · '
    f'correlation of the two $ results {np.corrcoef(B.usd_c, B.usd_g)[0,1]:+.2f} (all days, zeros for no trade: {np.corrcoef(w.usd_c.fillna(0), w.usd_g.fillna(0))[0,1]:+.2f})')
say(f'mean $ a trade: cascade {w.usd_c.mean():+.0f} (alone-days {w.usd_c[~b].mean():+.0f}, both-days {B.usd_c.mean():+.0f}) · gap retest {w.usd_g.mean():+.0f} (alone-days {w.usd_g[~b].mean():+.0f}, both-days {B.usd_g.mean():+.0f})')
say(); say('book                              | paid ≤6 mo main / 2021-23 / 2024-25 | median mo | evals | funded day mean | worst day | days < −$600 | days < −$1,200 | verdict')
R = {}
for k in NAMES:
    bk = book(k); fund = {int(d): float(u) for d, u in bk.items()}; v = bk[bk.index >= 20211126]
    R[k] = dict(m=acct(MAIN, fund), e1=acct(ERA1, fund), e2=acct(ERA2, fund), mean=v.mean(), worst=v.min(), n600=int((v < -600).sum()), n1200=int((v < -1200).sum()))
ok = []
for k in NAMES:
    x = R[k]; a = R['P0']; verdict = 'baseline'
    if k != 'P0':
        dm, d1, d2 = x['m']['p6'] - a['m']['p6'], x['e1']['p6'] - a['e1']['p6'], x['e2']['p6'] - a['e2']['p6']
        ca = dm >= 0.03 and d1 >= -0.03 and d2 >= -0.03
        cb = dm >= -0.02 and d1 >= -0.03 and d2 >= -0.03 and x['n600'] <= 0.75 * a['n600']
        verdict = 'PASS (a)' if ca else 'PASS (b)' if cb else 'FAIL'
        if ca or cb: ok.append(NAMES[k])
    say(f"{NAMES[k]:<33} | {100*x['m']['p6']:3.0f}% / {100*x['e1']['p6']:3.0f}% / {100*x['e2']['p6']:3.0f}%                | {x['m']['med']:4.1f}      | {x['m']['ev']:.2f}  | ${x['mean']:+5.0f}          | ${x['worst']:+6.0f}   | {x['n600']:4d}         | {x['n1200']:3d}            | {verdict}")
say(); say(f"VERDICT: {'PASS (' + '; '.join(ok) + ')' if ok else 'FAIL'} — {len(ok)} of 4 ways of trading the cascade / gap-retest overlap beat the plan's funded book")
open(OUT, 'w').write('\n'.join(L) + '\n')
