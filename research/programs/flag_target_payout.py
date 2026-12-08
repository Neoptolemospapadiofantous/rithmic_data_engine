#!/usr/bin/env python3
"""flag_target_payout.py — research/preregistered/2026-12-08_flag_target_payout.md. Read-only research.
Flags with a 2 R / 2.5 R target through the Lucid Pro 50K account: faster to a payout? → out/flag_target_payout.txt"""
import os, sys, calendar, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, PR)
import prop_pipeline as PP
OUT = f'{PP.PO}/flag_target_payout.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)

F = pd.read_csv(f'{PP.LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
A = pd.read_csv(f'{PP.LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['ep', 'o', 'h', 'l', 'c']).sort_values('ep')
EP, OP, HI, LO, CL = A.ep.values, A.o.values, A.h.values, A.l.values, A.c.values
def epoch(d, hhmm): return calendar.timegm((d // 10000, d // 100 % 100, d % 100, int(hhmm[:2]), int(hhmm[3:]), 0))

def walk(t, k):
    """(points, stop exit?) — k None = the flag's own target, else target at entry + k R."""
    j = int(np.searchsorted(EP, epoch(int(t.date), t.hhmm))); e = int(np.searchsorted(EP, epoch(int(t.date), '15:55')))
    if e <= j: return None
    sg = 1 if t.entry > t.stop else -1; R = abs(t.entry - t.stop)
    tgt = (t.entry + sg * k * R) if k is not None else (t.tgt if (np.isfinite(t.tgt) and sg * (t.tgt - t.entry) > 0) else None)
    for i in range(j, e):
        o, h, l = OP[i], HI[i], LO[i]
        if i > j and sg * (o - t.stop) <= 0: return sg * (o - t.entry), True
        if (l <= t.stop) if sg > 0 else (h >= t.stop): return -R, True
        if i == j: continue
        if tgt is not None and ((h >= tgt) if sg > 0 else (l <= tgt)): return sg * (tgt - t.entry), False
    return sg * (CL[e - 1] - t.entry), False

VARS = {'BASE': None, 'T20': 2.0, 'T25': 2.5}; W = {k: [] for k in VARS}; keep = []
for t in F.itertuples():
    r = {k: walk(t, v) for k, v in VARS.items()}
    if r['BASE'] is None: continue
    keep.append(t.Index)
    for k in VARS: W[k].append(r[k])
G = F.loc[keep].reset_index(drop=True)
FL = {k: pd.DataFrame({'date': G.date.astype(int), 'pts': [x[0] for x in W[k]], 'stop_exit': [x[1] for x in W[k]]}) for k in VARS}
FL['LIST'] = pd.DataFrame({'date': G.date.astype(int), 'pts': G.pts, 'stop_exit': G.reason == 'stop'})

L0 = PP.lists(live=True); BOOK = {'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1}
last = int(min(L0[k].date.max() for k in ('hold', 'cascade', 'weak')))
sess = sorted(d for d in set(G.date.astype(int)) | set(L0['hold'].date) | set(L0['cascade'].date) | set(L0['weak'].date) if 20211126 <= d <= last)
idx = {d: i for i, d in enumerate(sess)}; cut = PP.D(sess[-1]).replace(year=PP.D(sess[-1]).year - 1); starts = [d for d in sess if PP.D(d) <= cut]
H1 = [d for d in starts if d <= 20231231]; H2 = [d for d in starts if d >= 20240101]

def run(flag_eval, flag_fund, slip, st):
    Le = dict(L0, flags=FL[flag_eval]); Lf = dict(L0, flags=FL[flag_fund])
    ev = PP.flag_days(Le, slip); bk = PP.book_days(Lf, BOOK, slip)
    return PP.summarize([PP.run_pipeline(s, sess, idx, ev, 40.0, bk) for s in st])

say('# Flags with a 2 R / 2.5 R target through the Lucid Pro 50K account — research/preregistered/2026-12-08_flag_target_payout.md')
say(f'flags walked {len(G)} of {len(F)} · sessions {sess[0]} → {sess[-1]} · starts {len(starts)} ({len(H1)} to 2023, {len(H2)} from 2024)')
say('\n## The flag itself, all flags walked (gross points)')
for k in ('LIST', 'BASE', 'T20', 'T25'):
    p = FL[k].pts; rr = p / (G.entry - G.stop).abs()
    say(f'  {k:<5} mean {p.mean():+.2f} pts ({rr.mean():+.3f} R) · win {100*(p>0).mean():.0f}% · best {p.max():+.0f} · since 2021-11-26: {p[G.date >= 20211126].mean():+.2f} pts, win {100*(p[G.date >= 20211126]>0).mean():.0f}%')
R = {}
for slip in (1, 2):
    say(f'\n## The account, {slip} tick{"s" if slip > 1 else ""} of slippage (12 months from each start)')
    for lab, fe, ff in (('LIST (the list\'s own exits)', 'LIST', 'LIST'), ('BASE', 'BASE', 'BASE'), ('T20 funded only', 'BASE', 'T20'), ('T20 both stages', 'T20', 'T20'),
                        ('T25 funded only', 'BASE', 'T25'), ('T25 both stages', 'T25', 'T25')):
        s = run(fe, ff, slip, starts); h1 = run(fe, ff, slip, H1)['p6']; h2 = run(fe, ff, slip, H2)['p6']; R[(lab, slip)] = (s, h1, h2)
        say(f'  {lab:<28} first cash ≤3 mo {100*s["p3"]:4.1f}% · ≤6 mo {100*s["p6"]:4.1f}% (to 2023 {100*h1:4.1f}%, from 2024 {100*h2:4.1f}%) · median {s["med"]:4.1f} mo · never {100*s["never"]:4.1f}% · '
            f'payouts {s["payouts"]:.2f} · evaluations {s["evals"]:.1f} · 12-month net ${s["net"]:+,.0f} · below zero {100*s["neg"]:.0f}%')
say('\n## Verdict against BASE')
npass = 0; b1, bh1, bh2 = R[('BASE', 1)]; b2 = R[('BASE', 2)][0]
for lab in ('T20 funded only', 'T20 both stages', 'T25 funded only', 'T25 both stages'):
    s1, h1, h2 = R[(lab, 1)]; s2 = R[(lab, 2)][0]
    ok = (s1['p6'] >= b1['p6'] + 0.05 and s1['net'] >= b1['net'] and s2['p6'] >= b2['p6'] + 0.05 and s2['net'] >= b2['net'] and h1 > bh1 and h2 > bh2); npass += ok
    say(f'  {lab:<17} ≤6 mo {100*(s1["p6"]-b1["p6"]):+5.1f} pts (2 ticks {100*(s2["p6"]-b2["p6"]):+5.1f}) · net ${s1["net"]-b1["net"]:+,.0f} (2 ticks ${s2["net"]-b2["net"]:+,.0f}) · '
        f'halves {100*(h1-bh1):+5.1f} / {100*(h2-bh2):+5.1f} → {"PASS" if ok else "FAIL"}')
say(f'\nVERDICT: {"PASS" if npass else "FAIL"} {npass} of 4 — a 2 R / 2.5 R target on the flags for a faster Lucid Pro 50K payout')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
