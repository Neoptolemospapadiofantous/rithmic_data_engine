#!/usr/bin/env python3
"""flags_on_nodes.py — research/preregistered/2026-12-14_flags_on_nodes.md. Read-only research. → out/flags_on_nodes.txt
Gap-side 1-minute flags kept only when a volume-profile node or gamma strike sits just behind the entry, against the other flags."""
import contextlib, io, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/flags_on_nodes.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def head(name, cut):                      # the level-building part of an earlier registered program, unchanged
    src = open(f'{ROOT}/research/programs/{name}').read().split(cut)[0]; ns = {'__file__': f'{ROOT}/research/programs/{name}'}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, name, 'exec'), ns)
    return ns
VP = head('vp_node_touches.py', 'def touch('); GM = head('gamma_strike_entries.py', 'def touch(')
VS = {s['d']: s for s in VP['S'] if 'lv' in s}; GL = GM['LV']
def skipset(p): return {int(x[:10].replace('-', '')) for x in open(f'{ROOT}/{p}') if x[:1].isdigit()}
SKIP = skipset('config/skip_days/fomc.txt') | skipset('config/skip_days/opex_week.txt')
FAM = {'POC': ('POC',), 'VA edge': ('VAH', 'VAL'), 'HVN': ('HVN',), 'LVN': ('LVN',), 'ONPOC': ('ONPOC',), 'PLACEBO': ('PLACEBO',)}
T = []
for ln in open(f'{LIVE}/flags_abkcfg_trades.csv'):
    c = ln.strip().split(',')
    if len(c) < 12 or not c[0].isdigit(): continue
    y = int(c[0]); m = int(c[3][:2]) * 60 + int(c[3][3:]); e, st = float(c[4]), float(c[5]); sd = abs(e - st)
    if y < 20110701 or m >= 660 or sd > 40 or sd <= 0 or y in SKIP or y not in VS: continue
    s = VS[y]; atr = s['atr']; sg = 1 if c[2] == 'LONG' else -1; lv = dict(s['lv'])
    g = GL.get(y)
    gam = [] if g is None else [v for v in (g['king'], g['putw'] if sg == 1 else g['callw']) if v is not None]
    def on(levels, ahead=False):
        for N in levels:
            d = sg * (e - N) / atr
            if (not ahead and 0 <= d <= 0.15) or (ahead and -0.15 <= d < 0): return True
        return False
    row = dict(y=y, r=(float(c[9]) - 0.25) / sd)
    for k, names in FAM.items():
        ls = [lv[n] for n in names if n in lv]; row[k] = on(ls); row[k + '>'] = on(ls, True)
    row['GAMMA'] = on(gam); row['GAMMA>'] = on(gam, True)
    row['ANY'] = any(row[k] for k in ('POC', 'VA edge', 'HVN', 'LVN', 'ONPOC', 'GAMMA'))
    row['ANY>'] = any(row[k + '>'] for k in ('POC', 'VA edge', 'HVN', 'LVN', 'ONPOC', 'GAMMA'))
    T.append(row)
PP = ((20110101, 20181231), (20190101, 20241231), (20250101, 20261231))
R = np.array([t['r'] for t in T]); Y = np.array([t['y'] for t in T]); PM = [(Y >= a) & (Y <= b) for a, b in PP]
rng = np.random.default_rng(20261214)
def cell(key):
    K = np.array([t[key] for t in T]); out = []
    for pm in PM:
        k, r = R[pm & K], R[pm & ~K]; out.append((len(k), float(k.mean()) if len(k) else float('nan'), float(r.mean()) if len(r) else float('nan')))
    pool = PM[0] | PM[1]; base = R[pool]; n = int((pool & K).sum()); obs = R[pool & K].sum() if n else 0.0
    p = float(np.mean([base[rng.choice(len(base), n, replace=False)].sum() >= obs for _ in range(5000)])) if 0 < n < len(base) else float('nan')
    return out, p
say(__doc__.strip().splitlines()[0])
say(f'flags: {len(T)} · ' + ' · '.join(f'P{i+1} {int(pm.sum())} (mean R {R[pm].mean():+.3f})' for i, pm in enumerate(PM)))
say(); say('flag sits ON the node (node just behind the entry)')
say('node family | P1 kept n  kept R  rest R | P2 kept n  kept R  rest R | P3 kept n  kept R  rest R | P1+P2 p | verdict')
plc, _ = cell('PLACEBO'); npass = 0
for key in ('POC', 'VA edge', 'HVN', 'LVN', 'ONPOC', 'GAMMA', 'ANY', 'PLACEBO'):
    o, p = cell(key); judged = key != 'PLACEBO'
    ok = judged and o[0][0] >= 40 and o[1][0] >= 40 and o[2][0] >= 10 and all(x[1] > x[2] for x in o) and p <= 0.007 \
        and all((o[i][1] - o[i][2]) > (plc[i][1] - plc[i][2]) for i in (0, 1))
    npass += bool(ok)
    say(f'{key:11s} | ' + ' | '.join(f'{x[0]:9d} {x[1]:+.3f} {x[2]:+.3f}' for x in o) + f' | {p:.4f} | ' + (('PASS' if ok else 'FAIL') if judged else 'reference'))
say(); say('node just AHEAD of the entry (obstacle) — reference only')
for key in ('POC', 'VA edge', 'HVN', 'LVN', 'ONPOC', 'GAMMA', 'ANY'):
    o, p = cell(key + '>'); say(f'{key:11s} | ' + ' | '.join(f'{x[0]:9d} {x[1]:+.3f} {x[2]:+.3f}' for x in o) + f' | {p:.4f} |')
say(); say('Gamma = quarterly NQ options only. A pass is a candidate for a dry record, never a live change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 7 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
