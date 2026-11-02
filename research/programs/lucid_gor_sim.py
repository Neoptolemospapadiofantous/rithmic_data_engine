#!/usr/bin/env python3
"""lucid_gor_sim.py — 2026-10-31: the gap retest's walk-forward trades through Lucid Pro 50K, risk-sized in MNQ.

usage: lucid_gor_sim.py SESSIONS.txt [EVAL_RISK FUNDED_RISK ...pairs]
Trades: data/readiness/reports/<IDEA>__full.wf_trades.csv (IDEA env, default gap_or_retest; net_pts incl. cost at that day's price,
mae/mfe in pts, stop_pts). Size = floor(risk / (stop_pts × $2)) MNQ, min 1. Lucid Pro 50K (rulebook, memory 2026-10-23):
 eval: target balance $53,000, EOD trailing $2,000 (floor = highest end-of-day balance − 2,000; breach if equity at the trade's
       worst point (MAE) touches the floor), daily loss limit $1,200 (flatten, not a breach — one trade/day, never binds at ≤ $600 risk).
 funded: same trail; once an end-of-day balance reaches $52,100 the floor locks at $50,100. First payout when balance ≥ $52,600 and the
       best day ≤ 40 % of profit since funding; payout = min(balance − 52,100, 2,000) × 0.9.
Starts every 5th session; eval capped at 250 sessions, funded at 250. Read-only.
"""
FIXQ = int(__import__('os').environ.get('FIXQTY', '0')); FIXQE = int(__import__('os').environ.get('FIXQTY_EVAL', '0')) or FIXQ; FIXQF = int(__import__('os').environ.get('FIXQTY_FUNDED', '0')) or FIXQ
import csv, os, sys, statistics as st
ROOT = '/home/theone/Desktop/rithmic_engine'; IDEA = os.environ.get('IDEA', 'gap_or_retest'); VAR = os.environ.get('VAR')
SES = [int(x) for x in open(sys.argv[1])]
pairs = [(float(sys.argv[i]), float(sys.argv[i + 1])) for i in range(2, len(sys.argv), 2)] or [(400, 250)]
T = {}
for r in csv.DictReader(open(os.environ.get('TRADES') or f'{ROOT}/data/readiness/reports/{IDEA}__full.wf_trades.csv')):
    if VAR is not None and r['var'] != VAR: continue
    T[int(r['date'])] = (float(r['net_pts']), float(r['mae']), float(r['stop_pts']))
idx = {d: i for i, d in enumerate(SES)}
first_trade = min(T)

def run(start, er, fr):
    bal, peak_eod, i = 50000.0, 50000.0, start
    # eval
    while i < len(SES) and i - start < int(os.environ.get('EVALCAP', '250')):
        t = T.get(SES[i])
        if t:
            net, mae, stp = t; q = FIXQE or max(1, int(er // (stp * 2)))
            floor = peak_eod - 2000
            if bal + min(mae, 0) * 2 * q <= floor: return ('fail_eval', i - start, 0, 0)
            bal += net * 2 * q
        peak_eod = max(peak_eod, bal)
        i += 1
        if bal >= 53000: break
    else:
        return ('eval_open' if i >= len(SES) else 'eval_timeout', i - start, 0, 0)
    if bal < 53000: return ('eval_open', i - start, 0, 0)
    pass_s = i - start
    # funded (fresh $50,000 account)
    bal, peak_eod, locked, best, j = 50000.0, 50000.0, False, 0.0, i
    while j < len(SES) and j - i < 250:
        t = T.get(SES[j]); day = 0.0
        if t:
            net, mae, stp = t; q = FIXQF or max(1, int(fr // (stp * 2)))
            floor = 50100 if locked else peak_eod - 2000
            if bal + min(mae, 0) * 2 * q <= floor: return ('blown', pass_s, j - start, 0)
            day = net * 2 * q; bal += day
        best = max(best, day); peak_eod = max(peak_eod, bal); locked = locked or bal >= 52100
        j += 1
        if bal >= 52600 and best <= 0.4 * (bal - 50000):
            return ('paid', pass_s, j - start, min(bal - 52100, 2000) * 0.9)
    return ('funded_open' if j >= len(SES) else 'funded_timeout', pass_s, j - start, 0)

def era(d): y = d // 10000; return '2011-18' if y <= 2018 else '2019-24' if y <= 2024 else '2025-26'
print(f'{IDEA}{" var " + VAR if VAR else ""}: {len(T)} trades {min(T)}–{max(T)}; sessions to {SES[-1]}')
print(f"{'eval$/funded$':14} {'era':8} {'starts':>6} {'pass%':>6} {'med pass':>8} {'paid%':>6} {'med 1st pay':>11} {'p25-p75':>9} {'$/payout':>8} {'$/eval bought':>13}")
for er, fr in pairs:
    for E in ('2011-18', '2019-24', '2025-26', 'all'):
        starts = [k for k in range(idx.get(first_trade, 0) + 20, len(SES), 5) if E == 'all' or era(SES[k]) == E]
        R = [run(k, er, fr) for k in starts]
        done = [r for r in R if r[0] not in ('eval_open', 'funded_open')]
        if not done: continue
        passed = [r for r in done if r[0] in ('paid', 'blown', 'funded_timeout', 'funded_open')]
        paid = [r for r in done if r[0] == 'paid']
        tp = sorted(r[2] for r in paid)
        q = lambda p: tp[int(p * (len(tp) - 1))] if tp else float('nan')
        print(f"{int(er):>5}/{int(fr):<8} {E:8} {len(done):>6} {100*len(passed)/len(done):6.0f} "
              f"{st.median([r[1] for r in passed]) if passed else float('nan'):8.0f} {100*len(paid)/len(done):6.0f} "
              f"{q(0.5):11.0f} {q(0.25):>4.0f}-{q(0.75):<4.0f} {st.mean([r[3] for r in paid]) if paid else 0:8.0f} "
              f"{sum(r[3] for r in paid)/len(done):13.0f}")
