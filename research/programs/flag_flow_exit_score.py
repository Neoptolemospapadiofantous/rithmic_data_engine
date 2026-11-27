#!/usr/bin/env python3
"""flag_flow_exit_score.py — research/preregistered/2026-11-08_flag_flow_exit.md. Read-only.
Joins mbo_flag_flowexit.cpp rows (out/flag_flow_exit/features.csv) to arm D trades (out/flag_pullback/nq_break.csv), net R at today's cost
(mbo_flag_break_score.py formula), and scores three early-exit rules (E1 flow, E2 top-of-book, E3 price control) at 30 s and 60 s:
Δ per trade = R with the rule − R without; discovery 2023-03..2024-09 (Holm over 6), confirmation 2024-10..2026-03."""
import csv, math, statistics as st
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT = '/home/theone/Desktop/rithmic_engine'; P = f'{ROOT}/research/programs'
ATR = {int(a[0]): float(a[1]) for a in csv.reader(open(f'{P}/inputs_20261106/nq_atr_edge_lab.csv'))}; NOW = ATR[max(ATR)]
NY = ZoneInfo('America/New_York')
TR = {}
for a in csv.reader(open(f'{P}/out/flag_pullback/nq_break.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if not (20230301 <= d <= 20260319) or d not in ATR or R <= 0: continue
    t = datetime(d // 10000, d // 100 % 100, d % 100, int(a[3][:2]), int(a[3][3:]), tzinfo=NY)
    di = 1 if a[2] == 'LONG' else -1; c = 1.36 + (0.5 if a[11] == 'stop' else 0.0)
    TR[(d, di, int(t.timestamp() * 1_000_000))] = dict(d=d, di=di, ent=float(a[4]), R=R, why=a[11], r=float(a[9]) / R - c / (R * NOW / ATR[d]))
rows, nofill, nomatch = [], 0, 0
for a in csv.reader(open(f'{P}/out/flag_flow_exit/features.csv')):
    k = (int(a[0]), int(a[1]), int(a[2])); t = TR.get(k)
    if t is None: nomatch += 1; continue
    if a[3] != '1': nofill += 1; continue
    f = lambda x: float(x) if x not in ('', 'nan') else float('nan')
    rows.append(dict(t, lag=f(a[4]), done=[a[5] == '1', a[6] == '1'], agg=[f(a[7]), f(a[8])], imb=[f(a[9]), f(a[10])], px=[f(a[11]), f(a[12])]))
print(f'arm-D trades in the MBO period {len(TR)}; scored {len(rows)}; no fill within 120 s {nofill}; unmatched rows {nomatch}; today ATR {NOW:.0f}')
print(f'fill offset into the entry minute: median {st.median(r["lag"] for r in rows):.1f} s, max {max(r["lag"] for r in rows):.1f} s')
DIS = [r for r in rows if r['d'] <= 20240930]; CON = [r for r in rows if r['d'] >= 20241001]
for nm, L in (('discovery 2023-03 → 2024-09', DIS), ('confirmation 2024-10 → 2026-03', CON)):
    print(f'{nm}: {len(L)} trades, base R/trade {st.mean(r["r"] for r in L):+.3f}, target {100 * st.mean(r["why"] == "target" for r in L):.0f} %'
          + ('  — TOO SMALL TO CONCLUDE (< 100)' if len(L) < 100 else ''))
def acts(r, rule, w):
    if r['done'][w] or r['px'][w] != r['px'][w]: return False
    if rule == 'E1': return r['agg'][w] == r['agg'][w] and r['agg'][w] < 0.45
    if rule == 'E2': return r['imb'][w] == r['imb'][w] and r['imb'][w] < -0.20
    return r['di'] * (r['px'][w] - r['ent']) < 0
def delta(r, rule, w):
    if not acts(r, rule, w): return 0.0, None
    pts = r['di'] * (r['px'][w] - r['ent']) - 0.25
    rx = pts / r['R'] - 1.36 / (r['R'] * NOW / ATR[r['d']]); return rx - r['r'], rx
def onesided(v):
    if len(v) < 3 or st.pstdev(v) == 0: return float('nan'), float('nan')
    m = st.mean(v); z = m / (st.stdev(v) / math.sqrt(len(v))); return m, 0.5 * math.erfc(z / math.sqrt(2))
CELLS = [(rule, w) for rule in ('E1', 'E2', 'E3') for w in (0, 1)]
NAME = {'E1': 'E1 flow (agg < 0.45)', 'E2': 'E2 book (imb < −0.20)', 'E3': 'E3 price (losing at W)'}
res = {}
for rule, w in CELLS:
    out = {}
    for per, L in (('dis', DIS), ('con', CON)):
        dv = [delta(r, rule, w)[0] for r in L]; m, p = onesided(dv)
        ex = [(r['r'], delta(r, rule, w)[1]) for r in L if acts(r, rule, w)]
        out[per] = dict(m=m, p=p, share=100 * len(ex) / len(L) if L else float('nan'),
                        held=st.mean(h for h, _ in ex) if ex else float('nan'), early=st.mean(e for _, e in ex) if ex else float('nan'))
    res[(rule, w)] = out
order = sorted(CELLS, key=lambda c: res[c]['dis']['p'] if res[c]['dis']['p'] == res[c]['dis']['p'] else 9)
holm = {}; prev = 0.0
for i, c in enumerate(order):
    p = res[c]['dis']['p']; adj = min(1.0, max(prev, (len(order) - i) * p)) if p == p else float('nan'); holm[c] = adj; prev = adj if adj == adj else prev
print('\nper cell — Δ = R per trade with the rule − without (0 when it does not act); exited trades: R had they been held → R at the early exit')
for rule, w in CELLS:
    o = res[(rule, w)]; W = (30, 60)[w]
    beat = True
    if rule != 'E3':
        e3 = res[('E3', w)]; beat = o['dis']['m'] > e3['dis']['m'] and o['con']['m'] > e3['con']['m']
    ok = o['dis']['m'] > 0 and holm[(rule, w)] <= 0.05 and o['con']['m'] > 0 and o['con']['p'] <= 0.05 and beat and len(DIS) >= 100 and len(CON) >= 100
    print(f'  {NAME[rule]:24} W {W:2d}s | dis Δ {o["dis"]["m"]:+.3f} (Holm p {holm[(rule, w)]:.3f}) exits {o["dis"]["share"]:4.1f}% '
          f'held {o["dis"]["held"]:+.2f} → early {o["dis"]["early"]:+.2f} | con Δ {o["con"]["m"]:+.3f} (p {o["con"]["p"]:.3f}) exits {o["con"]["share"]:4.1f}% '
          f'held {o["con"]["held"]:+.2f} → early {o["con"]["early"]:+.2f}' + ('' if rule == 'E3' else f' | beats E3 both: {"yes" if beat else "no"}')
          + f' → {"PASS" if ok else ("control" if rule == "E3" else "FAIL")}')
print('\nmedians, target-hit vs stopped trades (all scored)')
T = [r for r in rows if r['why'] == 'target']; Sx = [r for r in rows if r['why'] == 'stop']
med = lambda L, k, w: st.median(x for x in (r[k][w] for r in L) if x == x)
for k in ('agg', 'imb'):
    for w in (0, 1):
        print(f'  {k.upper()}({(30, 60)[w]}s)  target {med(T, k, w):+.4f}  stop {med(Sx, k, w):+.4f}  (n {len(T)} / {len(Sx)})')
print(f'  stop or target already printed by 30 s: {100 * st.mean(r["done"][0] for r in rows):.0f} %, by 60 s: {100 * st.mean(r["done"][1] for r in rows):.0f} %')
