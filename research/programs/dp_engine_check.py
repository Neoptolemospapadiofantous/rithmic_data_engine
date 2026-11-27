#!/usr/bin/env python3
"""dp_engine_check.py — 2026-11-02 (chain_gaps E2). Does the DP sizing table hold when the day outcomes come from the ENGINE
(TrendStrategy replayed bar by bar by the other session's e2e harness: e2e_gor.csv gap retest 2011-26 at the multi config —
entries to 11:25, 0.25 ATR stop, 2R, NO take/skip model; e2e_eval.csv hold = weak-day, path_dir = the 10:00 pair, 2020-26) instead of
the edge_lab walk-forward trades? Three books, three-leg precedence weak → gap retest → pair (pair 2 MNQ, others 1), era-actual points,
cost 1 pt: research 3-leg, engine 3-leg, and the DP solved on research bins but RUN on engine sequences. Read-only.
usage: dp_engine_check.py SCRATCH_FULL_REPORTS_DIR OTHER_SESSION_SCRATCH"""
import sys, io, csv, collections, contextlib, statistics as st, numpy as np
SRC = open('/home/theone/Desktop/rithmic_engine/research/programs/prop_dp.py').read()
head, rest = SRC.split('DAYS = {d: day1(d) for d in SES}')
dp_part, run_part = rest.split('# ---- run the DP policy on the ACTUAL day sequences vs fixed plans')
run_part = run_part.split("print('\\nON THE ACTUAL")[0]
OTHER = sys.argv[2]; sys.argv = [sys.argv[0], sys.argv[1]]
G = {}
exec(head, G)                                   # SES, L (pair/gor/eu/flag/weak), PV, ORDER, day1
SES, L, PV = G['SES'], G['L'], G['PV']
def day3_research(d):
    for nm in ('weak', 'gor', 'pair'):
        q = 2 if nm == 'pair' else 1
        if L[nm].get(d): net, mae = L[nm][d][0]; return net * PV * q, mae * PV * q
    return 0.0, 0.0
def load_engine(path, legs):
    out = collections.defaultdict(list)
    for r in csv.reader(open(path)):
        if r[1] in legs: out[int(r[0])].append((r[1], float(r[6]) - 1.0, min(0.0, float(r[8]))))   # pts gross − 1 pt cost, mae pts
    return out
def main(other):
    EV = load_engine(f'{other}/e2e_eval.csv', {'hold', 'path_dir'}); GOR = load_engine(f'{other}/e2e_gor.csv', {'gap_or_retest'})
    def day3_engine(d):
        for nm, src, q in (('hold', EV, 1), ('gap_or_retest', GOR, 1), ('path_dir', EV, 2)):
            v = [x for x in src.get(d, []) if x[0] == nm]
            if v: _, net, mae = v[0]; return net * PV * q, mae * PV * q
        return 0.0, 0.0
    books = {'research 3-leg (weak, gor+model, pair)': {d: day3_research(d) for d in SES}, 'engine 3-leg (hold, gor no model, path_dir)': {d: day3_engine(d) for d in SES}}
    for nm, D in books.items():
        tr = [D[d] for d in SES if 20190101 <= d <= 20241231]; ho = [D[d] for d in SES if d >= 20250101]
        print(f'{nm}: 2019-24 mean day ${st.mean(x[0] for x in tr):+.0f}, days traded {sum(1 for x in tr if x[0] != 0)}/{len(tr)}; 2025-26 mean ${st.mean(x[0] for x in ho):+.0f}, traded {sum(1 for x in ho if x[0] != 0)}/{len(ho)}')
    policies = {}
    for nm, D in books.items():
        G['DAYS'] = D
        with contextlib.redirect_stdout(io.StringIO()): exec(dp_part, G); exec(run_part, G)
        policies[nm] = (G['PE'].copy(), G['PF'].copy())
        print(f'\n== DP solved on {nm} (2019-24 bins), run on the same book\'s actual sequences')
        G['report']('  DP optimal sizing', G['dp_policy'])
        for ke, kf in ((4, 1), (4, 2)): G['report'](f'  fixed eval {ke} / funded {kf}', G['fixed'](ke, kf))
    # cross: research-solved policy on engine sequences
    G['DAYS'] = books['engine 3-leg (hold, gor no model, path_dir)']; G['PE'], G['PF'] = policies['research 3-leg (weak, gor+model, pair)']
    exec(run_part, G)
    print('\n== DP solved on RESEARCH bins, run on ENGINE sequences (the transfer test)')
    G['report']('  research DP on engine days', G['dp_policy'])
main(OTHER)
