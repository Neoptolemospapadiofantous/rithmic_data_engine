#!/usr/bin/env python3
"""lucid_add_legs.py — research/preregistered/2026-11-29_lucid_add_legs.md. Read-only research.
Lucid Pro 50K, evaluation on NY flags at 2 NQ (unchanged); funded book with the gap retest and the S4 short added? The account code of
pass_big_fund_small.py is executed unchanged. → out/lucid_add_legs.txt"""
import os, json, subprocess, statistics as S, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR)); PO = f'{PR}/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
ODIR = f'{PO}/lucid_add_legs'; OUT = f'{PO}/lucid_add_legs.txt'
L = []
def say(s=''): print(s, flush=True); L.append(s)

# ---------- the 2026-11-27 account code, unchanged (everything before its book list) ----------
src = open(f'{PR}/pass_big_fund_small.py').read().split('BOOKS = {')[0]
ns = {'__file__': f'{PR}/pass_big_fund_small.py'}
exec(compile(src, 'pass_big_fund_small.py[account code]', 'exec'), ns)

# ---------- S4 with a stop, full-history walk-forward trades on the same cache ----------
os.makedirs(ODIR, exist_ok=True)
spec = json.load(open(f'{ROOT}/research/ideas/s4_short_stop.json')); spec.pop('to', None); spec['id'] = 's4_short_stop_full'
json.dump(spec, open(f'{ODIR}/s4_short_stop_full.json', 'w'))
r = subprocess.run([f'{ROOT}/build-exp/edge_lab', 'run', f'{ODIR}/s4_short_stop_full.json', '--data', f'{C}/cache', '--out', ODIR, '--threads', '8', '--trades'],
                   capture_output=True, text=True)
open(f'{ODIR}/edge_lab.log', 'w').write(r.stdout + r.stderr)
ns['OTH']['gap'] = ns['wf'](f'{C}/out_filled/reports/gap_or_retest__full.wf_trades.csv')
ns['OTH']['s4'] = ns['wf'](f'{ODIR}/reports/s4_short_stop_full.wf_trades.csv')

F, OTH, flag_pts, oth_pts = ns['F'], ns['OTH'], ns['flag_pts'], ns['oth_pts']
def book_days(sz, slip):                     # the 2026-11-27 book_days, extended to every list in OTH
    tot = pd.Series(dtype=float)
    if 'flags' in sz: tot = tot.add((flag_pts(slip) * 2 * sz['flags']).groupby(F.date.astype(int)).sum(), fill_value=0)
    for k in OTH:
        if k in sz: tot = tot.add((oth_pts(k, slip) * 2 * sz[k]).groupby(OTH[k].date).sum(), fill_value=0)
    return {int(d): float(u) for d, u in tot.items()}
SESS = sorted(set(F.date.astype(int)) | set().union(*[set(o.date) for o in OTH.values()]))
SESS = [d for d in SESS if 20200101 <= d <= 20261105]; ns['SESS'] = SESS; ns['IDX'] = {d: i for i, d in enumerate(SESS)}
pipeline, flag_days = ns['pipeline'], ns['flag_days']

BOOKS = {'B0 flags1 hold1 casc1 weak1 (baseline)': {'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1},
         'B1 B0 + gap 1': {'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1, 'gap': 1},
         'B2 B0 + gap 1 + S4 1': {'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1, 'gap': 1, 's4': 1},
         'B3 plan sizes (hold 2) + gap 1': {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1, 'gap': 1}}
MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
UNSEEN = [d for d in SESS if 20200102 <= d <= 20211125]

def run(starts, book, slip, fee, ev_nq=2, control=False):    # the 2026-11-27 run()
    fund = book_days(BOOKS[book], slip)
    rr = [pipeline(s, None if control else flag_days(slip), ev_nq * 20.0, fund if control else None, fund, fee) for s in starts]
    n = len(rr); net = [1800.0 * x[4] / 2000.0 - x[2] if x[0] else -x[2] for x in rr]; mo = [x[1] for x in rr if x[0]]
    return dict(n=n, p6=sum(1 for x in rr if x[0] and x[1] <= 6) / n, p12=sum(1 for x in rr if x[0]) / n, net=sum(net) / n,
                bust=sum(1 for x in rr if not x[0]) / n, med=S.median(mo) if mo else float('nan'), ev=sum(x[3] for x in rr) / n)
def row(lab, x): return (f'  {lab:<34} paid ≤6 mo {100*x["p6"]:3.0f}% · paid ≤12 mo {100*x["p12"]:3.0f}% · not paid {100*x["bust"]:3.0f}% · '
                         f'median months {x["med"]:4.1f} · evaluations {x["ev"]:.2f} · mean net ${x["net"]:+6.0f}')

say('LUCID PRO 50K — ADD THE GAP RETEST / S4 SHORT TO THE FUNDED BOOK (evaluation unchanged: NY flags at 2 NQ, $300 budget, first payout)')
say(f'starts: main {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}; era1 {len(ERA1)}, era2 {len(ERA2)}) · unseen 2020-21 {len(UNSEEN)}')
yrs = (pd.Timestamp(str(MAIN[-1])) - pd.Timestamp(str(MAIN[0]))).days / 365.25
for k, o in list(OTH.items()) + [('flags', pd.DataFrame({'date': F.date.astype(int)}))]:
    w = o[(o.date >= MAIN[0]) & (o.date <= MAIN[-1])]; say(f'  {k:<8} {len(o):5d} trades {int(o.date.min())} → {int(o.date.max())} · {len(w)/yrs:5.1f} a year in the main window')
say('  S4 note: its 2025-26 walk-forward trades fall in its discovery sample (era2 not clean for S4)')

res = {}; base = None
for b in BOOKS:
    say(); say(b)
    m = {(s, f): run(MAIN, b, s, f) for s in (0, 1, 2) for f in (50.0, 103.2)}
    for s in (0, 1, 2):
        for f in (50.0, 103.2): say(row(f'S{s} fee ${f:g}', m[(s, f)]))
    e1 = run(ERA1, b, 1, 50.0); e2 = run(ERA2, b, 1, 50.0); c = run(MAIN, b, 1, 50.0, control=True)
    say(row('S1 $50 starts → 2023', e1)); say(row('S1 $50 starts 2024-25', e2)); say(row('S1 $50 CONTROL eval at funded size', c))
    say(row('no verdict: unseen starts 2020-21', run(UNSEEN, b, 1, 50.0)))
    k5 = (m[(1, 50.0)]['p6'] >= 0.50, m[(1, 50.0)]['net'] > 0 and m[(1, 103.2)]['net'] > 0, min(e1['p6'], e2['p6']) >= 0.35 and min(e1['net'], e2['net']) > 0,
          m[(1, 50.0)]['p6'] - c['p6'] >= 0.10, m[(2, 50.0)]['net'] > 0)
    cur = dict(main=m[(1, 50.0)], e1=e1, e2=e2)
    if base is None:
        base = cur; say(f'  baseline checks (2026-11-27 five): {" ".join("ok" if x else "NO" for x in k5)}'); continue
    beat = all(cur[k]['p6'] - base[k]['p6'] >= 0.05 for k in ('main', 'e1', 'e2')); evok = cur['main']['ev'] <= base['main']['ev'] + 0.3
    ok = all(k5) and beat and evok; res[b] = ok
    say(f'  checks: five {" ".join("ok" if x else "NO" for x in k5)} · beats B0 by ≥ 5 pts paid ≤6 mo (main {100*(cur["main"]["p6"]-base["main"]["p6"]):+.0f} / '
        f'era1 {100*(cur["e1"]["p6"]-base["e1"]["p6"]):+.0f} / era2 {100*(cur["e2"]["p6"]-base["e2"]["p6"]):+.0f}) {"ok" if beat else "NO"} · '
        f'evaluations ≤ B0 + 0.3 ({cur["main"]["ev"]:.2f} vs {base["main"]["ev"]:.2f}) {"ok" if evok else "NO"} → {"PASS" if ok else "FAIL"}')
npass = [k for k, v in res.items() if v]
say(); say(f'VERDICT: {"PASS (" + ", ".join(npass) + ")" if npass else "FAIL"} — {len(npass)} of {len(res)} added books beat the 2026-11-27 funded book on Lucid Pro 50K')
open(OUT, 'w').write('\n'.join(L) + '\n')
