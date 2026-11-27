#!/usr/bin/env python3
"""flag_manage.py — trade-management rules suggested by flag_behaviour_path.txt, on gap-side flags (1-min bars, conservative: inside a
bar the stop is checked before the target / the new level). Read-only. Net R at today's cost."""
import os, io, math, runpy, contextlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(HERE, 'flag_step_ideas.py'))
T, D, cpts = G['T'], G['D'], G['cpts']
def run(t, rule):
    O, H, L, C = D[t['d']]; i, dr, e, s, M = t['i'], t['dr'], t['e'], t['s'], t['M']; tgt = M / s
    stop = -1.0; best = 0.0; parts = []   # parts: (fraction, R)
    left = 1.0
    for j in range(i + 1, 386):
        hi = ((H[j] - e) if dr > 0 else (e - L[j])) / s; lo = ((L[j] - e) if dr > 0 else (e - H[j])) / s
        n = j - i
        if lo <= stop: parts.append((left, stop)); left = 0; break
        if rule == 'cut05' and n <= 5 and lo <= -0.5: parts.append((left, -0.5)); left = 0; break
        if rule == 'third2' and left == 1.0 and hi >= 2: parts.append((1 / 3, 2.0)); left = 2 / 3
        if hi >= tgt: parts.append((left, tgt)); left = 0; break
        best = max(best, hi)
        if rule == 'be3' and best >= 3: stop = max(stop, 0.0)
        if rule == 'be5' and best >= 5: stop = max(stop, 0.0)
        if rule == 'lock2at5' and best >= 5: stop = max(stop, 2.0)
        if rule == 'lock1at3' and best >= 3: stop = max(stop, 1.0)
        if rule == 'trail_half5' and best >= 5: stop = max(stop, best / 2)
    if left > 0: parts.append((left, dr * (C[385] - e) / s))
    R = sum(f * r for f, r in parts); stopped = any(r <= -0.49 for f, r in parts)
    return R - cpts(t['d'], s, stopped) / s
def best_sel(t): return not t['earn'] and not (t['i'] >= 30 and not (t['aday'] and t['drive'] >= 0.25))
ERAS = ('2010-18', '2019-24', '2025-26')
for name, sel in (('ALL gap-side flags', lambda t: True), ('BEST combination', best_sel)):
    S = [t for t in T if sel(t)]; era = np.array([t['era'] for t in S]); yr = np.array([t['y'] for t in S])
    base = np.array([run(t, 'base') for t in S])
    print(f'\n=== {name} (n {len(S)}) — base ' + ' / '.join(f'{base[era == E].mean():+.3f}' for E in ERAS))
    for rule, label in (('cut05', 'cut at −0.5R if it goes there in the first 5 min'), ('be3', 'stop to entry after +3R'),
                        ('be5', 'stop to entry after +5R'), ('lock1at3', 'stop to +1R after +3R'), ('lock2at5', 'stop to +2R after +5R'),
                        ('trail_half5', 'after +5R trail at half the best'), ('third2', 'take 1/3 at +2R, rest to target')):
        v = np.array([run(t, rule) for t in S]); d = v - base; row = []
        for E in ERAS:
            m = era == E; x = d[m]; tt = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if x.std() > 0 else 0
            row.append(f'{E}: {v[m].mean():+.3f} Δ{x.mean():+.3f} (t{tt:+.1f})')
        ybt = sum(v[yr == y].mean() > base[yr == y].mean() for y in sorted(set(yr)))
        L = c = 0
        for x in v: c = c + 1 if x <= 0 else 0; L = max(L, c)
        print(f'  {label:48} | ' + ' | '.join(row) + f' | yrs {ybt}/17 | win {(v > 0).mean() * 100:.0f}% streak {L}')
