#!/usr/bin/env python3
"""eval_group_d.py — research/preregistered/2026-11-30_eval_group_d.md. Read-only research.
Group D of the 2026-11-30 list: the recent market and ATR on the live evaluation's flags (D39 +75 hits in ATR units, D40 ATR thirds,
D41 a target that scales with ATR, D42 rolling pass rate). Runs the shared code of eval_abc.py unchanged. → out/eval_group_d.txt"""
import os, copy
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_abc.py').read()
src = src[:src.index("say(); say('A — ACCOUNT LEVEL')")]
for a, b in (("out/eval_abc.txt'", "out/eval_group_d.txt'"), ("out/eval_abc'", "out/eval_group_d'"),
             ("EVALUATION PASS RATE — GROUPS A, B, C", "EVALUATION — GROUP D: THE RECENT MARKET AND ATR")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(src)                                                     # stops with VERDICT: INVALID (written to this program's output) when LIVE is not reproduced

ATR = np.array([SN.atr.get(r.date, np.nan) for r in LV.rows]); N = len(LV.rows)
def hit(i, lim):
    p = LV.P[i]; return np.nan if p is None else float(walk(p, LV.rows[i].fs, lim)[1] == 'target')
H75 = np.array([hit(i, 75.0) for i in range(N)])
H20 = np.array([hit(i, 0.20 * ATR[i]) if ATR[i] == ATR[i] else np.nan for i in range(N)])
H30 = np.array([hit(i, 0.30 * ATR[i]) if ATR[i] == ATR[i] else np.nan for i in range(N)])
D = LV.F[['date', 'risk', 'pts', 'reason']].copy(); D['atr'] = ATR; D['h75'] = H75; D['h20'] = H20; D['h30'] = H30
D['net'] = D.pts - COST - STOPSLIP * (D.reason == 'stop'); D['y'] = D.date // 10000

say(); say('D39 — by year: is the rise in +75-point hits only the larger ATR? (all flags of the live list; hits = reached before the stop)')
say('year | flags | mean ATR | mean stop pts | stop ÷ ATR | skipped by the 30-pt cap | +75 pts | +0.20 ATR | +0.30 ATR')
for y, g in D.groupby('y'):
    say(f"{y} | {len(g):5d} | {g.atr.mean():7.0f} | {g.risk.mean():6.1f} | {(g.risk / g.atr).mean():5.3f} | {100*(g.risk > 30).mean():4.0f} % | "
        f"{100*g.h75.mean():4.1f} % | {100*g.h20.mean():4.1f} % | {100*g.h30.mean():4.1f} %")

SN['a33'] = SN.atr.rolling(250).quantile(1 / 3).shift(1); SN['a67'] = SN.atr.rolling(250).quantile(2 / 3).shift(1)
FD = sorted(LV.byday); G = SN.reindex(FD)
THIRD = {'low': set(G.index[(G.atr <= G.a33).values].tolist()), 'middle': set(G.index[((G.atr > G.a33) & (G.atr <= G.a67)).values].tolist()),
         'high': set(G.index[(G.atr > G.a67).values].tolist())}
say(); say('D40 — by ATR third (thirds of the prior 250 sessions, known before the open); flags with a stop ≤ 30 pts')
T = D[D.risk <= 30]
for nm, (lo, hi) in PER.items():
    X = T[(T.date >= lo) & (T.date <= (20261127 if nm == 'RECENT' else hi))]
    say(f'  {nm}: ' + ' · '.join(f"{k} third {len(g)} flags, +75 hit {100*g.h75.mean():.0f} %, net {g.net.mean():+.1f} pts a flag"
                                 for k in THIRD for g in [X[X.date.isin(THIRD[k])]] if len(g)))

say(); say('D42 — the live rule in consecutive blocks of 60 starts (pass rate of the attempts that finished)')
R = BASE['R']; blocks = []
for j in range(0, len(STARTS) - 59, 60):
    ss = STARTS[j:j + 60]; x = [R[s][0] for s in ss if R[s][0] is not None]
    if len(x) >= 40: blocks.append((ss[0], ss[-1], 100 * sum(x) / len(x)))
v = np.array([b[2] for b in blocks])
say(f"  {len(blocks)} blocks: lowest {v.min():.0f} % · median {np.median(v):.0f} % · highest {v.max():.0f} % · blocks under 40 %: {int((v < 40).sum())} · over 60 %: {int((v > 60).sum())}")
say('  in order: ' + ' · '.join(f'{b[0] // 100}: {b[2]:.0f} %' for b in blocks))
if len(v) > 3: say(f"  correlation between one block and the next: {np.corrcoef(v[:-1], v[1:])[0, 1]:+.2f} ({len(v) - 1} pairs)")

say(); say(HDR)
for k in ('low', 'middle', 'high'): judge(f'D40 only {k}-ATR-third days', LV, {'days': THIRD[k]}, twin=('days', THIRD[k]))
LOWS = [s for s in STARTS if s in THIRD['low']]
def low_rate(r):
    out = []
    for lo, hi in PER.values():
        x = [r['R'][s][0] for s in LOWS if lo <= s <= hi and r['R'][s][0] is not None]; out.append(f"{100*sum(x)/len(x):.0f} % ({len(x)})" if x else 'none')
    return ' / '.join(out)
notes = [f'LIVE on starts in the low ATR third: {low_rate(BASE)}']
for k in (0.15, 0.25, 0.35, 0.50):
    FLk = copy.copy(LV); FLk.rows = [r._replace(ft=k * a) if a == a else r for r, a in zip(LV.rows, ATR)]
    judge(f'D41 target {k:.2f} ATR', FLk, {}); notes.append(f'target {k:.2f} ATR on starts in the low ATR third: {low_rate(run(FLk, {}))}')
say(); say('D41 — pass rate of the starts that fall on low-ATR-third days, MAIN / RECENT (starts counted):')
for x in notes: say('  ' + x)
say()
say(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of ' + str(NJ) + ' — ' + '; '.join(WIN) if WIN else 'FAIL 0 of ' + str(NJ)} "
    f"(bar: +5 points on MAIN and RECENT, median sessions ≤ LIVE + 5, ≥ LIVE in 4 of 5 start years, filters ≥ 95th pct of random)")
open(OUT, 'w').write('\n'.join(L) + '\n')
