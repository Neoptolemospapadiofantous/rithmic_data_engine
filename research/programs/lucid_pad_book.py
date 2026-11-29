#!/usr/bin/env python3
"""lucid_pad_book.py — research/preregistered/2026-11-29_lucid_pad_book.md. Read-only research.
The Lucid Pro funded book on the FIXED rules the /flags pads trade (10:00 scale-out or hold, gap retest 0.25, cascade pad variant, weak-day
fixed) against the plan's walk-forward lists. Account code of pass_big_fund_small.py executed unchanged. → out/lucid_pad_book.txt"""
import os, json, subprocess, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR)); PO = f'{PR}/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
ODIR = f'{PO}/lucid_pad_book'; OUT = f'{PO}/lucid_pad_book.txt'
L = []
def say(s=''): print(s, flush=True); L.append(s)

# ---------- pad rules as single-variant edge_lab specs ----------
os.makedirs(ODIR, exist_ok=True)
def load(p): return json.load(open(f'{ROOT}/{p}'))
def norm(spec, sid):
    spec = dict(spec); spec['id'] = sid; spec.pop('to', None); spec.pop('from', None); spec['min_trades'] = 30
    return spec
hold = load('research/programs/inputs_hold/hold_m1_1000.json')
chk = json.loads(json.dumps(hold['checks'])); chk[0]['when'] = chk[0]['when'].replace('!rollwin && ', '')
assert '!rollwin' not in chk[0]['when']
m10so = norm({**hold, 'checks': chk, 'params': {'s': [0.15]}, 'stop': 's*atr', 'partial_r': '1'}, 'pad_m10_scaleout'); m10so.pop('be_r', None)
m10h = norm({**hold, 'checks': chk, 'params': {'s': [0.15]}, 'stop': 's*atr'}, 'pad_m10_hold'); m10h.pop('be_r', None)
gor = load('research/ideas/gap_or_retest.json'); gor = norm(gor, 'pad_gap_retest'); gor['params'] = {'stopk': [0.25]}
gor['scan'] = dict(gor['scan']); gor['scan']['when'] = gor['scan']['when'].replace('!rollwin && ', ''); assert '!rollwin' not in gor['scan']['when']
cas = norm(load('research/ideas/so_cascade.json'), 'pad_cascade'); cas['params'] = {'k1': [0.25], 'k2': [0.3], 'stopk': [0.25], 'rr': [2]}
weak = norm(load('research/ideas/weak_day_long.json'), 'pad_weak'); weak['params'] = {'x': [0.3], 'v': [20]}
SPECS = {'pad_m10_scaleout': m10so, 'pad_m10_hold': m10h, 'pad_gap_retest': gor, 'pad_cascade': cas, 'pad_weak': weak}
paths = []
for k, sp in SPECS.items():
    sp.setdefault('why', 'pad rule'); p = f'{ODIR}/{k}.json'; json.dump(sp, open(p, 'w'), indent=1); paths.append(p)
r = subprocess.run([f'{ROOT}/build-exp/edge_lab', 'run', *paths, '--data', f'{C}/cache', '--out', ODIR, '--threads', '8', '--trades'], capture_output=True, text=True)
open(f'{ODIR}/edge_lab.log', 'w').write(r.stdout + r.stderr)
def pad_list(k):
    f = f'{ODIR}/reports/{k}.trades.csv'
    if not os.path.exists(f): f = f'{ODIR}/reports/{k}.wf_trades.csv'
    T = pd.read_csv(f)
    if 'var' in T.columns and T['var'].nunique() > 1: T = T[T['var'] == T['var'].min()]
    return pd.DataFrame({'date': T.date.astype(int), 'pts': T.gross_pts}), os.path.basename(f)

# ---------- the 2026-11-27 account code, unchanged ----------
src = open(f'{PR}/pass_big_fund_small.py').read().split('BOOKS = {')[0]
ns = {'__file__': f'{PR}/pass_big_fund_small.py'}
exec(compile(src, 'pass_big_fund_small.py[account code]', 'exec'), ns)
F, OTH, flag_pts, pipeline, flag_days, wf = ns['F'], ns['OTH'], ns['flag_pts'], ns['pipeline'], ns['flag_days'], ns['wf']
LISTS = {'hold': OTH['hold'], 'cascade': OTH['cascade'], 'weak': OTH['weak'], 'gap': wf(f'{C}/out_filled/reports/gap_or_retest__full.wf_trades.csv')}
PADS = {}; SRCF = {}
for k in SPECS: PADS[k], SRCF[k] = pad_list(k)
alld = set(F.date.astype(int))
for t in list(LISTS.values()) + list(PADS.values()): alld |= set(t.date)
SESS = sorted(d for d in alld if 20200101 <= d <= 20261105); ns['SESS'] = SESS; ns['IDX'] = {d: i for i, d in enumerate(SESS)}
MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
def usd(t, mnq): return ((t.pts - 0.25 - 0.50) * 2.0 * mnq).groupby(t.date).sum()
def book(legs):                              # legs = [(trade list, MNQ)]
    tot = (flag_pts(1) * 2 * 1).groupby(F.date.astype(int)).sum()
    for t, w in legs: tot = tot.add(usd(t, w), fill_value=0)
    return tot
def acct(starts, bk):
    fund = {int(d): float(u) for d, u in bk.items()}; ev = flag_days(1)
    rr = [pipeline(s, ev, 40.0, None, fund, 50.0) for s in starts]; n = len(rr); mo = [x[1] for x in rr if x[0]]
    return dict(p6=sum(1 for x in rr if x[0] and x[1] <= 6) / n, med=S.median(mo) if mo else float('nan'), ev=sum(x[3] for x in rr) / n)
BOOKS = {'L0 plan on the research lists': [(LISTS['hold'], 2), (LISTS['cascade'], 1), (LISTS['weak'], 1), (LISTS['gap'], 1)],
         'P1 pads as built (10:00 scale-out)': [(PADS['pad_m10_scaleout'], 2), (PADS['pad_cascade'], 1), (PADS['pad_weak'], 1), (PADS['pad_gap_retest'], 1)],
         'P2 pads with the 10:00 HOLD': [(PADS['pad_m10_hold'], 2), (PADS['pad_cascade'], 1), (PADS['pad_weak'], 1), (PADS['pad_gap_retest'], 1)]}

say('LUCID PRO FUNDED BOOK AS THE /flags PADS TRADE IT (evaluation flags 2 NQ; S1; $50; flags 1 MNQ in every book)')
say(f'edge_lab exit {r.returncode}; pad trade files: ' + ', '.join(f'{k} ← {v}' for k, v in SRCF.items()))
yrs = (pd.Timestamp('2026-11-05') - pd.Timestamp('2021-11-26')).days / 365.25
def leg(lab, t, mnq):
    w = t[(t.date >= 20211126) & (t.date <= 20261105)]; u = (w.pts - 0.75) * 2 * mnq
    return f'{lab}: {len(w)/yrs:5.1f}/yr ${u.mean():+6.0f} a trade (${u.sum()/yrs:+7.0f} a year)'
say('legs since 2021-11 (at the book\'s size):')
say('  10:00   ' + leg('list hold ×2', LISTS['hold'], 2) + ' | ' + leg('pad scale-out ×2', PADS['pad_m10_scaleout'], 2) + ' | ' + leg('pad-style hold ×2', PADS['pad_m10_hold'], 2))
say('  gap     ' + leg('list', LISTS['gap'], 1) + ' | ' + leg('pad 0.25, no roll skip', PADS['pad_gap_retest'], 1))
say('  cascade ' + leg('list', LISTS['cascade'], 1) + ' | ' + leg('pad variant', PADS['pad_cascade'], 1))
say('  weak    ' + leg('list', LISTS['weak'], 1) + ' | ' + leg('pad x 0.3 v 20', PADS['pad_weak'], 1))
say(); say('book                                 | paid ≤6 mo main / 2021-23 / 2024-25 | median mo | evals | funded day mean | days < −$600')
R = {}
for k, legs in BOOKS.items():
    bk = book(legs); v = bk[bk.index >= 20211126]
    R[k] = dict(m=acct(MAIN, bk), e1=acct(ERA1, bk), e2=acct(ERA2, bk), mean=v.mean(), n600=int((v < -600).sum()))
    x = R[k]; say(f"{k:<36} | {100*x['m']['p6']:3.0f}% / {100*x['e1']['p6']:3.0f}% / {100*x['e2']['p6']:3.0f}%                | {x['m']['med']:4.1f}      | {x['m']['ev']:.2f}  | ${x['mean']:+5.0f}          | {x['n600']}")
a, p1, p2 = (R[k] for k in BOOKS)
q1 = p1['m']['p6'] >= a['m']['p6'] - 0.05 and p1['e1']['p6'] >= a['e1']['p6'] - 0.08 and p1['e2']['p6'] >= a['e2']['p6'] - 0.08
q2 = p2['m']['p6'] - p1['m']['p6'] >= 0.03 and p2['e1']['p6'] - p1['e1']['p6'] >= -0.03 and p2['e2']['p6'] - p1['e2']['p6'] >= -0.03
say()
say(f"Q1 pad book vs plan: main {100*(p1['m']['p6']-a['m']['p6']):+.0f} pts · 2021-23 {100*(p1['e1']['p6']-a['e1']['p6']):+.0f} · 2024-25 {100*(p1['e2']['p6']-a['e2']['p6']):+.0f} → {'PAD BOOK HOLDS' if q1 else 'SHORTFALL'}")
say(f"Q2 10:00 hold vs scale-out: main {100*(p2['m']['p6']-p1['m']['p6']):+.0f} pts · 2021-23 {100*(p2['e1']['p6']-p1['e1']['p6']):+.0f} · 2024-25 {100*(p2['e2']['p6']-p1['e2']['p6']):+.0f} → {'SWITCH THE 10:00 PAD TO THE HOLD' if q2 else 'KEEP THE SCALE-OUT'}")
say(); say(f"VERDICT: {'PASS' if q1 else 'FAIL'} — the pad book {'holds' if q1 else 'falls short of'} the plan's figures; 10:00 pad: {'switch to the hold' if q2 else 'keep the scale-out'}")
open(OUT, 'w').write('\n'.join(L) + '\n')
