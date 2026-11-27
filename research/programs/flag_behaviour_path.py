#!/usr/bin/env python3
"""flag_behaviour_path.py — how gap-side flags move after the fill (descriptive, 1-min bars, 2010-26). Read-only.
For each flag: path in R from the bar after the fill to target / stop / 15:55 — MAE, MFE, time to exit, time to the best price,
milestones (reached 1/2/3/5 R) and what happened after each."""
import os, io, runpy, contextlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(HERE, 'flag_step_ideas.py'))
T, D = G['T'], G['D']
rows = []
for t in T:
    O, H, L, C = D[t['d']]; i, dr, e, s, M = t['i'], t['dr'], t['e'], t['s'], t['M']
    hh, ll = H[i + 1:386], L[i + 1:386]
    fav = ((hh - e) if dr > 0 else (e - ll)) / s; adv = ((e - ll) if dr > 0 else (hh - e)) / s
    hs = np.nonzero(adv >= 1)[0]; ht = np.nonzero(fav >= M / s)[0]
    a = hs[0] if len(hs) else 10 ** 9; b = ht[0] if len(ht) else 10 ** 9
    end = min(a, b, len(fav) - 1); out = 'stop' if a <= b and a < 10 ** 9 else ('target' if b < 10 ** 9 else 'eod')
    f, ad = fav[:end + 1], adv[:end + 1]
    # milestones: first bar reaching k R, and the worst adverse move AFTER that bar
    ms = {}
    for k in (1, 2, 3, 5):
        z = np.nonzero(f >= k)[0]
        ms[k] = (z[0], ad[z[0]:].max() if len(z) else None) if len(z) else None
    rows.append(dict(t=t, out=out, mae=ad.max(), mfe=f.max(), tR=M / s, end=end + 1, tbest=int(np.argmax(f)) + 1, ms=ms,
                     early_mae=ad[:5].max(), aday=t['aday'] and t['i'] >= 30, pre10=t['i'] < 30, tf=t['tf'], era=t['era']))
def pct(x, q): return np.percentile(x, q) if len(x) else np.nan
def show(name, R):
    if not R: return
    st = [r for r in R if r['out'] == 'stop']; tg = [r for r in R if r['out'] == 'target']; eo = [r for r in R if r['out'] == 'eod']
    print(f'\n=== {name}: {len(R)} flags · target {len(tg) / len(R) * 100:.0f}% · stop {len(st) / len(R) * 100:.0f}% · still open at 15:55 {len(eo) / len(R) * 100:.0f}%')
    print(f'  minutes to the stop: median {pct([r["end"] for r in st], 50):.0f} (p25 {pct([r["end"] for r in st], 25):.0f}, p75 {pct([r["end"] for r in st], 75):.0f}); stopped within 5 min {np.mean([r["end"] <= 5 for r in st]) * 100 if st else 0:.0f}% of stops')
    print(f'  minutes to the target: median {pct([r["end"] for r in tg], 50):.0f} (p25 {pct([r["end"] for r in tg], 25):.0f}, p75 {pct([r["end"] for r in tg], 75):.0f}); target size median {pct([r["tR"] for r in tg], 50):.1f}R')
    print(f'  WINNERS (target): heat before the target — median {pct([r["mae"] for r in tg], 50):.2f}R, p75 {pct([r["mae"] for r in tg], 75):.2f}R, p90 {pct([r["mae"] for r in tg], 90):.2f}R; went ≥ 0.5R against first {np.mean([r["mae"] >= 0.5 for r in tg]) * 100:.0f}%')
    print(f'  LOSERS (stop): best before the stop — median {pct([r["mfe"] for r in st], 50):.2f}R, p75 {pct([r["mfe"] for r in st], 75):.2f}R; were ≥ +1R before stopping {np.mean([r["mfe"] >= 1 for r in st]) * 100:.0f}%, ≥ +2R {np.mean([r["mfe"] >= 2 for r in st]) * 100:.0f}%')
    print(f'  first 5 minutes: flags that went ≥ 0.5R against in 5 min → target {np.mean([r["out"] == "target" for r in R if r["early_mae"] >= 0.5]) * 100:.0f}% vs {np.mean([r["out"] == "target" for r in R if r["early_mae"] < 0.5]) * 100:.0f}% for the rest')
    for k in (1, 2, 3, 5):
        Rk = [r for r in R if r['ms'][k] is not None]
        if not Rk: continue
        tgk = np.mean([r['out'] == 'target' for r in Rk]); stk = np.mean([r['out'] == 'stop' for r in Rk])
        back0 = np.mean([r['ms'][k][1] >= 0 for r in Rk])        # came back to entry after reaching kR (adv ≥ 0 means price ≤ entry)
        print(f'  reached +{k}R: {len(Rk) / len(R) * 100:3.0f}% of flags (median minute {pct([r["ms"][k][0] + 1 for r in Rk], 50):.0f}) → then target {tgk * 100:3.0f}%, stop {stk * 100:3.0f}%, came back to entry {back0 * 100:3.0f}%')
show('ALL gap-side flags 2010-26', rows)
show('A-day flags after 10:00', [r for r in rows if r['aday']])
show('flags before 10:00', [r for r in rows if r['pre10']])
show('non-A-day flags after 10:00', [r for r in rows if not r['aday'] and not r['pre10']])
for tf in (1, 2, 3, 5):
    show(f'{tf}-minute chart flags', [r for r in rows if r['tf'] == tf])
show('2025-26 only', [r for r in rows if r['era'] == '2025-26'])
