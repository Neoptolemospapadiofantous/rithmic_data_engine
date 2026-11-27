#!/usr/bin/env python3
"""mbo_flag_break_score.py — research/preregistered/2026-11-06_mbo_flag_break.md. Read-only.
Joins mbo_flag_break.cpp feature rows (FEAT csv, argv[1]) to arm D trades (out/flag_pullback/nq_break.csv), net R at today's cost
(flag_pullback_score.py formula, ATR inputs_20261106/nq_atr_edge_lab.csv), tercile test per feature: discovery 2023-03..2024-09
(cuts + BH-FDR q 0.05), confirmation 2024-10..2026-03 (same cuts, same sign, p <= 0.05), kept total R >= all trades' total."""
import csv, math, statistics as st, sys
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT = '/home/theone/Desktop/rithmic_engine'; P = f'{ROOT}/research/programs'
ATR = {int(a[0]): float(a[1]) for a in csv.reader(open(f'{P}/inputs_20261106/nq_atr_edge_lab.csv'))}; NOW = ATR[max(ATR)]
NY, UTC = ZoneInfo('America/New_York'), ZoneInfo('UTC')
def key(d, hhmm, di):
    t = datetime(d // 10000, d // 100 % 100, d % 100, int(hhmm[:2]), int(hhmm[3:]), tzinfo=NY)
    return (d, di, int(t.timestamp() * 1_000_000))
TR = {}
for a in csv.reader(open(f'{P}/out/flag_pullback/nq_break.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if not (20230301 <= d <= 20260319) or d not in ATR or R <= 0: continue
    c = 1.36 + (0.5 if a[11] == 'stop' else 0.0)
    TR[key(d, a[3], 1 if a[2] == 'LONG' else -1)] = dict(r=float(a[9]) / R - c / (R * NOW / ATR[d]), tgt=a[11] == 'target', why=a[11])
NAMES = ['SIZE_AT_TRIG', 'SIZE_BEST', 'SIZE_TRIG_30S_AGO', 'CANCEL_SHARE', 'AGG10', 'AGG60', 'IMB5', 'IMB10', 'ICEBERG', 'SPEED']
rows, nobrk, nomatch = [], 0, 0
for a in csv.reader(open(sys.argv[1])):
    k = (int(a[0]), int(a[1]), int(a[2])); t = TR.get(k)
    if t is None: nomatch += 1; continue
    if a[3] != '1': nobrk += 1; continue
    f = lambda i: float(a[i]) if a[i] not in ('', 'nan') else float('nan')
    br = [f(5 + i) for i in range(10)]; ct = [f(15 + i) for i in range(10)]
    if br[0] == br[0] and br[2] == br[2]: br.append(br[0] - br[2])            # PULL30 = size now − 30 s ago (prereg (b))
    else: br.append(float('nan'))
    rows.append(dict(t, d=k[0], br=br, ct=ct, lag=int(a[4]) / 1e6))
NAMES.append('PULL30')
print(f'trades in MBO period {len(TR)}; feature rows matched {len(rows)}; no break print in the window {nobrk}; unmatched {nomatch}')
print(f'break offset into the entry minute: median {st.median(r["lag"] for r in rows):.1f} s, max {max(r["lag"] for r in rows):.1f} s')
DIS = [r for r in rows if r['d'] <= 20240930]; CON = [r for r in rows if r['d'] >= 20241001]
def welch(x, y):
    if len(x) < 3 or len(y) < 3: return float('nan'), float('nan')
    m = st.mean(x) - st.mean(y); se = math.sqrt(st.variance(x) / len(x) + st.variance(y) / len(y))
    if se == 0: return m, float('nan')
    z = m / se; return m, math.erfc(abs(z) / math.sqrt(2))                    # normal approx of the Welch t (n ≥ ~30 per arm)
for nm, S in (('DISCOVERY 2023-03..2024-09', DIS), ('CONFIRMATION 2024-10..2026-03', CON)):
    print(f'{nm}: {len(S)} trades, R/trade {st.mean(r["r"] for r in S):+.3f}, total {sum(r["r"] for r in S):+.1f} R, target-hit '
          f'{100 * st.mean(float(r["tgt"]) for r in S):.0f} %')
if min(len(DIS), len(CON)) < 100: print('NOTE: a period holds fewer than 100 trades — the prereg verdict for this sample is "too small to conclude".')
res = []
for i, nm in enumerate(NAMES):
    xs = sorted(r['br'][i] for r in DIS if r['br'][i] == r['br'][i])
    if len(xs) < 30 or len(set(xs)) < 3: res.append((nm, None)); continue
    lo, hi = xs[len(xs) // 3], xs[2 * len(xs) // 3]
    if lo == hi: res.append((nm, None)); continue
    def split(S):
        top = [r for r in S if r['br'][i] == r['br'][i] and r['br'][i] > hi]; bot = [r for r in S if r['br'][i] == r['br'][i] and r['br'][i] <= lo]
        return top, bot
    out = {}
    for tag, S in (('d', DIS), ('c', CON)):
        top, bot = split(S); m, p = welch([r['r'] for r in top], [r['r'] for r in bot])
        out[tag] = (len(top), len(bot), st.mean(r['r'] for r in top) if top else float('nan'), st.mean(r['r'] for r in bot) if bot else float('nan'),
                    m, p, st.mean(float(r['tgt']) for r in top) if top else float('nan'), st.mean(float(r['tgt']) for r in bot) if bot else float('nan'), top, bot)
    res.append((nm, dict(lo=lo, hi=hi, **out)))
ps = sorted((v['d'][5], nm) for nm, v in res if v and v['d'][5] == v['d'][5]); m_ = len(ps); bh = set()
for j in range(m_, 0, -1):
    if ps[j - 1][0] <= 0.05 * j / m_: bh = {nm for _, nm in ps[:j]}; break
print(f'\n{"feature":18} {"cuts (disc. terciles)":>22} | DISCOVERY top/bottom R (n) diff p  tgt% | CONFIRMATION top/bottom R (n) diff p  tgt% | verdict')
for nm, v in res:
    if v is None: print(f'{nm:18} degenerate (fewer than 3 distinct tercile values) — not tested'); continue
    d, c = v['d'], v['c']; sg = 1 if d[4] > 0 else -1
    kept = (c[8] if sg > 0 else c[9]) + (d[8] if sg > 0 else d[9])
    kept_ok = sum(r['r'] for r in kept) >= sum(r['r'] for r in rows)
    ok = nm in bh and c[4] * sg > 0 and c[5] <= 0.05 and kept_ok
    print(f'{nm:18} {v["lo"]:>10.3f} / {v["hi"]:<10.3f} | {d[2]:+.3f}/{d[3]:+.3f} ({d[0]}/{d[1]}) {d[4]:+.3f} {d[5]:.3f}{"*" if nm in bh else " "} '
          f'{100 * d[6]:3.0f}/{100 * d[7]:3.0f} | {c[2]:+.3f}/{c[3]:+.3f} ({c[0]}/{c[1]}) {c[4]:+.3f} {c[5]:.3f} {100 * c[6]:3.0f}/{100 * c[7]:3.0f} | '
          f'{"PASS" if ok else "fail"}')
print('  * = BH-FDR q 0.05 in discovery')
print('\nBook at the break, target vs stop (all periods, medians) — and the CONTROL moment (2 ticks inside the flag, same features):')
for i, nm in enumerate(NAMES[:10]):
    g = [r['br'][i] for r in rows if r['tgt'] and r['br'][i] == r['br'][i]]; b = [r['br'][i] for r in rows if r['why'] == 'stop' and r['br'][i] == r['br'][i]]
    cc = [r['ct'][i] for r in rows if r['ct'][i] == r['ct'][i]]
    print(f'  {nm:18} target {st.median(g) if g else float("nan"):8.3f}   stop {st.median(b) if b else float("nan"):8.3f}   control {st.median(cc) if cc else float("nan"):8.3f}')
