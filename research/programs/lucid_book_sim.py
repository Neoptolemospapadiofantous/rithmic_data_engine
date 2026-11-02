#!/usr/bin/env python3
"""lucid_book_sim.py — 2026-10-31 (founder: "it will take many months for each to pass"): ALL live-set strategies in ONE Lucid Pro 50K.
Trades: walk-forward lists of gap retest, ORB15 gap side, 10:00 gap, 10:00 momentum (edge_lab wf_trades: net_pts, mae, stop_pts at that
day's price) + the VWAP book (ny_e2e DUMP, today's-ATR points; sized 1 unit of the same $ risk via its stop_pts × 307/ATR is unavailable,
so it is scaled to the same $ risk per its own stop). Each trade sized to risk R dollars (MNQ $2/pt, floor, min 1). A day's worst point =
the sum of each trade's MAE (conservative: all dips at once). Lucid Pro 50K rules as in lucid_gor_sim.py. Starts every 5th session 2015+.
usage: lucid_book_sim.py SCRATCH SESSIONS.txt"""
import csv, sys, collections, statistics as st
S, sesf = sys.argv[1], sys.argv[2]
SES = [int(x) for x in open(sesf) if 20150101 <= int(x) <= 20260305]
legs = {}
for n in ('gap_retest', 'orbx15_gap', 'pdm_gap', 'pdm_mom'):
    L = collections.defaultdict(list)
    for r in csv.DictReader(open(f'{S}/rank/out/reports/{n}.wf_trades.csv')):
        L[int(r['date'])].append((float(r['net_pts']), min(0.0, float(r['mae'])), float(r['stop_pts'])))
    legs[n] = L
V = collections.defaultdict(list)          # VWAP book: pts already at today's ATR; risk unit = its stop_pts (also today's scale)
for r in csv.DictReader(open(f'{S}/combo/vwap_dump.csv')):
    p = float(r['pts_net']); sp = max(float(r['stop_pts']), 2.0)
    V[int(r['date'])].append((p, min(0.0, p), sp))
legs['vwap'] = V
def day(d, names, risk):
    pnl = dip = 0.0
    for n in names:
        for net, mae, sp in legs[n].get(d, []):
            q = max(1, round(risk / 300)) if n == 'vwap' else max(1, int(risk / (sp * 2)))   # VWAP: 1 MNQ per $300 (its day cap is 150 pts = $300/MNQ)
            pnl += net * 2 * q; dip += mae * 2 * q
    return pnl, dip
def run(i0, names, er, fr):
    bal, peak, i = 50000.0, 50000.0, i0
    while i < len(SES) and i - i0 < 250:
        pnl, dip = day(SES[i], names, er)
        if pnl < -1200: pnl = max(pnl, -1200.0)                 # DLL flatten (soft)
        if bal + dip <= peak - 2000: return ('fail', i - i0, None, 0)
        bal += pnl; peak = max(peak, bal); i += 1
        if bal >= 53000: break
    if bal < 53000: return ('open', i - i0, None, 0)
    p = i - i0; bal, peak, locked, best, j = 50000.0, 50000.0, False, 0.0, i
    while j < len(SES) and j - i < 250:
        pnl, dip = day(SES[j], names, fr)
        floor = 50100 if locked else peak - 2000
        if bal + dip <= floor: return ('blown', p, j - i0, 0)
        bal += pnl; best = max(best, pnl); peak = max(peak, bal); locked = locked or bal >= 52100; j += 1
        if bal >= 52600 and best <= 0.4 * (bal - 50000): return ('paid', p, j - i0, min(bal - 52100, 2000) * 0.9)
    return ('nopay', p, None, 0)
books = {'gap retest alone': ['gap_retest'],
         'all 5 in one account': ['gap_retest', 'orbx15_gap', 'pdm_gap', 'pdm_mom', 'vwap'],
         '4 distinct (ORB15 gap, 10:00 gap, 10:00 mom, VWAP)': ['orbx15_gap', 'pdm_gap', 'pdm_mom', 'vwap']}
print(f"{'book':48} {'risk/trade':>11} {'pass%':>6} {'days to pass':>12} {'paid%':>6} {'days to 1st pay (med, p25-p75)':>30} {'$/eval':>7}")
for b, names in books.items():
    for er, fr in ((300, 200), (500, 300), (800, 400)):
        R = [run(k, names, er, fr) for k in range(20, len(SES) - 60, 5)]
        R = [r for r in R if r[0] != 'open']
        ps = [r for r in R if r[0] in ('paid', 'blown', 'nopay')]; pd = sorted(r[2] for r in R if r[0] == 'paid')
        q = lambda f: pd[int(f * (len(pd) - 1))] if pd else float('nan')
        print(f"{b:48} ${er:>4}/${fr:<4} {100*len(ps)/len(R):6.0f} {st.median([r[1] for r in ps]) if ps else float('nan'):12.0f} "
              f"{100*len(pd)/len(R):6.0f} {q(.5):>12.0f} ({q(.25):.0f}-{q(.75):.0f}){'':10} {sum(r[3] for r in R)/len(R):7.0f}")
