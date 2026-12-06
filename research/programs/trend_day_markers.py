#!/usr/bin/env python3
"""trend_day_markers.py — research/preregistered/2026-12-06_trend_day_markers.md. Read-only research.
Seven readings known by 09:30 as day filters on the live evaluation's flags. Shared code of eval_abc.py. → out/trend_day_markers.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_abc.py').read()
src = src[:src.index("say(); say('A — ACCOUNT LEVEL')")]
for a, b in (("out/eval_abc.txt'", "out/trend_day_markers.txt'"), ("out/eval_abc'", "out/trend_day_markers'"),
             ("EVALUATION PASS RATE — GROUPS A, B, C", "WHAT MARKS A RUNNER DAY BEFORE 09:30")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(src)                                                     # stops with VERDICT: INVALID when LIVE is not reproduced

X = load('NQ'); P = X[(X.m >= 240) & (X.m < 570)]; g = P.groupby('dd')
PMD = pd.DataFrame({'po': g.o.first(), 'pc_': g.c.last(), 'ph': g.h.max(), 'pl': g.l.min()})
PMD['d'] = [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in PMD.index]; PMD = PMD.set_index('d').reindex(SN.index); del X, P
SN['pm_move'] = PMD.pc_ - PMD.po; SN['pm_rng'] = PMD.ph - PMD.pl; SN['pm_rng_med'] = SN.pm_rng.rolling(20).median().shift(1)
SN['y_body'] = (SN.close - SN.open).shift(1); SN['y_rng'] = (SN.high - SN.low).shift(1)
SN['y_pos'] = ((SN.close - SN.low) / (SN.high - SN.low)).shift(1); SN['m50'] = SN.close.rolling(50).mean().shift(1)
FD = sorted(LV.byday); G = SN.reindex(FD); sg = np.sign(G.gap)
READS = [('T1 pre-market volume above its mean', G.pmx >= 1.0), ('T2 pre-market move on the gap side', np.sign(G.pm_move) == sg),
         ('T3 pre-market range above median', G.pm_rng > G.pm_rng_med), ('T4 gap continues yesterday', np.sign(G.y_body) == sg),
         ('T5 gap with the 50-session trend', np.sign(G.pc - G.m50) == sg),
         ('T6 yesterday closed on the gap side', ((sg > 0) & (G.y_pos >= 2 / 3)) | ((sg < 0) & (G.y_pos <= 1 / 3))),
         ('T7 yesterday narrow (≤ 0.7 ATR)', G.y_rng <= 0.7 * G.atr)]
def dayset(mask): return set(G.index[np.asarray(pd.Series(np.asarray(mask)).fillna(False), dtype=bool)].tolist())
say(); say('SEVEN READS KNOWN BY 09:30 — trade only the days where the read is true'); say(HDR)
n0 = NJ if 'NJ' in globals() else 0
for nm, m in READS:
    mk = np.asarray(pd.Series(np.asarray(m)).fillna(False), dtype=bool)
    judge(nm, LV, {'days': dayset(mk)}, twin=('days', dayset(mk)), note=f'trades {100 * mk.mean():.0f} % of flag days')
F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]; F.columns = COLS
dayw = (F[F.date >= 20211126].assign(w=lambda z: z.pts > 0).groupby('date').w.max())
say(); say('Printed, not judged — share of flag days with a winning flag (true days / the rest), 2021-11 → 2025-10 and 2025-11 → 2026-12')
for nm, m in READS:
    ds = dayset(m); out = []
    for lo, hi in ((20211126, 20251031), (20251103, 20261231)):
        w = dayw[(dayw.index >= lo) & (dayw.index <= hi)]; t = w[[d in ds for d in w.index]]; r = w[[d not in ds for d in w.index]]
        out.append(f'{100 * t.mean():.0f} % of {len(t)} / {100 * r.mean():.0f} % of {len(r)}')
    say(f'{nm:<38} {out[0]:<28} {out[1]}')
txt = '\n'.join(L); wins = [l.split('|')[0].strip() for l in L if 'RECOMMENDED' in l and l.startswith('T')]
say(); say(f"VERDICT: {'PASS ' + str(len(wins)) + ' of 7 — ' + '; '.join(wins) if wins else 'FAIL 0 of 7'} — readings known by 09:30 as day filters on the evaluation's flags")
open(OUT, 'w').write('\n'.join(L) + '\n')
