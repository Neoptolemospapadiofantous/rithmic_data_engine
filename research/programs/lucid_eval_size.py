#!/usr/bin/env python3
"""lucid_eval_size.py — research/preregistered/2026-11-29_lucid_eval_size.md. Read-only research.
Lucid Pro 50K evaluation on the 1-minute flags: 2 NQ vs 1 NQ vs sizes that fit the $1,200 daily limit, modelled and pessimistic fills.
→ out/lucid_eval_size.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); PO = f'{PR}/out'; OUT = f'{PO}/lucid_eval_size.txt'
ROOM, LOCK, TARGET, DLL = 2000.0, 100.0, 3000.0, 1200.0
L = []
def say(s=''): print(s, flush=True); L.append(s)

F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['date'] = F.date.astype(int); F['net'] = F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop'); F['risk'] = (F.entry - F.stop).abs()
def usd_per_pt(variant, risk):          # $ per point for this flag, 0 = skipped
    if variant == 'A': return 40.0
    if variant == 'B': return 20.0
    if variant == 'C': return 40.0 if risk <= 30 else 20.0
    if variant == 'D': return 2.0 * float(np.clip(round(750.0 / (risk * 2.0)), 5, 20))
    if variant == 'E': return 40.0 if risk <= 30 else 0.0
NAMES = {'A': 'A 2 NQ every flag (plan)', 'B': 'B 1 NQ every flag', 'C': 'C 2 NQ if stop ≤ 30 pts else 1 NQ', 'D': 'D fixed $750 risk (5-20 MNQ)', 'E': 'E 2 NQ, skip stop > 30 pts'}
SESS = sorted(set(F.date)); IDX = {d: i for i, d in enumerate(SESS)}        # flag days; an evaluation only moves on those
ALLS = sorted(set(pd.read_csv('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/out_filled/reports/so_cascade__full.wf_trades.csv').date.astype(int)) | set(SESS))
AIDX = {d: i for i, d in enumerate(ALLS)}                                   # every session, for counting sessions to pass
def days_for(variant):
    out = {}
    for d, n, r in zip(F.date, F.net, F.risk):
        u = usd_per_pt(variant, r)
        if u > 0: out.setdefault(d, []).append((n * u, r * u))
    return out
def evaluation(start, days, pess):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for d in ALLS[i0:]:
        day = 0.0
        for pnl, risk in days.get(d, ()):
            room = DLL + day
            if pess and risk > room + 1e-9: day = -DLL; break
            day += pnl
            if day <= -DLL: day = -DLL; break
            if bal + day >= TARGET: return 1, AIDX[d] - i0 + 1
        bal += day
        if bal <= floor: return 0, None
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
def run(starts, days, pess):
    r = [evaluation(s, days, pess) for s in starts]; done = [x for x in r if x[0] is not None]; ps = [x[1] for x in done if x[0] == 1]
    p = len(ps) / len(done) if done else float('nan')
    return dict(p=p, med=S.median(ps) if ps else float('nan'), q75=float(np.percentile(ps, 75)) if ps else float('nan'), n=len(done))
MAIN = [d for d in ALLS if 20211126 <= d <= 20251105]; RECENT = [d for d in ALLS if 20250102 <= d <= 20260930]

say('LUCID PRO 50K EVALUATION — SIZE OF THE FLAGS (1 tick slip; target $3,000, floor −$2,000 trailing, daily limit $1,200)')
say(f'starts: MAIN {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}) · RECENT {len(RECENT)} ({RECENT[0]} → {RECENT[-1]}; roughly 4-6 independent windows)')
rec = F[F.date >= 20250102]
say(f'flags since 2025-01: {len(rec)} · mean stop {rec.risk.mean():.1f} pts · stop > 30 pts {100*(rec.risk > 30).mean():.0f} % (2026 only: {100*(F[F.date >= 20260101].risk > 30).mean():.0f} %)')
say(); say('size                              | RECENT modelled  pessimistic | median / p75 sessions | evals per pass (mod / pess) | MAIN modelled  pessimistic | median | flags at reduced size or skipped (since 2025)')
R = {}
for v in 'ABCDE':
    days = days_for(v); R[v] = dict(rm=run(RECENT, days, False), rp=run(RECENT, days, True), mm=run(MAIN, days, False), mp=run(MAIN, days, True), days=days)
    x = R[v]; red = 100 * np.mean([usd_per_pt(v, r) < 40.0 for r in rec.risk])
    say(f"{NAMES[v]:<33} | {100*x['rm']['p']:5.0f}%      {100*x['rp']['p']:5.0f}%       | {x['rm']['med']:4.0f} / {x['rm']['q75']:4.0f}           | {1/x['rm']['p']:.2f} / {1/x['rp']['p']:.2f}                | "
        f"{100*x['mm']['p']:5.0f}%      {100*x['mp']['p']:5.0f}%      | {x['mm']['med']:4.0f}   | {red:3.0f} %")
say(); say('pass rate by start year, modelled / pessimistic')
for y in range(2021, 2027):
    st = [d for d in ALLS if d // 10000 == y and 20211126 <= d <= 20260930]
    if not st: continue
    say(f'  {y} ({len(st):3d} starts): ' + ' · '.join(f"{v} {100*run(st, R[v]['days'], False)['p']:3.0f}/{100*run(st, R[v]['days'], True)['p']:3.0f}%" for v in 'ABCDE'))
say(); a = R['A']; ok = []
for v in 'BCDE':
    x = R[v]; c1 = x['rm']['p'] - a['rm']['p'] >= 0.03 and x['rp']['p'] - a['rp']['p'] >= 0.03; c2 = x['mm']['p'] - a['mm']['p'] >= -0.03; c3 = x['rm']['med'] <= a['rm']['med'] + 5
    if c1 and c2 and c3: ok.append(NAMES[v])
    say(f"  {NAMES[v]:<33} 1 RECENT +≥3 pts both fills ({100*(x['rm']['p']-a['rm']['p']):+.0f} / {100*(x['rp']['p']-a['rp']['p']):+.0f}) {'ok' if c1 else 'NO'} · "
        f"2 MAIN not −>3 ({100*(x['mm']['p']-a['mm']['p']):+.0f}) {'ok' if c2 else 'NO'} · 3 speed {'ok' if c3 else 'NO'} → {'PASS' if c1 and c2 and c3 else 'FAIL'}")
say(); say(f"VERDICT: {'PASS (' + '; '.join(ok) + ')' if ok else 'FAIL'} — {len(ok)} of 4 alternative sizes beat 2 NQ on every flag for the Lucid Pro 50K evaluation")
open(OUT, 'w').write('\n'.join(L) + '\n')
