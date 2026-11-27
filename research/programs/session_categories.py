#!/usr/bin/env python3
"""session_categories.py — DESCRIPTION (no rule, no P&L). Founder 2026-11-11: "what are all the categories for all the sessions".
The session_stories day-type rules applied to Asia (18:00-02:00), London (02:00-09:30) and NY (09:30-16:00) separately, NQ 1m
2010-26 (ET epochs): share of each type per period, and whether the night's type changes the odds of NY's type (lift vs NY base
rate, chi-square, FIT 2010-19 and JUDGE 2020-26 separately). → out/session_categories.txt"""
import sys, numpy as np
from collections import Counter
from scipy.stats import chi2_contingency
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import session_stories as S
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/session_categories.txt'
TYPES = ['TREND UP', 'TREND DOWN', 'DRIFT UP', 'DRIFT DOWN', 'RANGE', 'REVERSAL UP', 'REVERSAL DOWN']


def label(O, H, Lo, C, ii, mod):
    if len(ii) < 60: return None
    o, h, l, c = O[ii], H[ii], Lo[ii], C[ii]
    hi, lo = h.max(), l.min(); rng = hi - lo; net = c[-1] - o[0]
    f60 = c[min(59, len(c) - 1)] - o[0]; cl = (c[-1] - lo) / rng if rng > 0 else .5
    return S.day_type(0, f60, rng, net, cl, 0)


def main():
    mod, key, O, H, Lo, C, V = S.load()
    rth = np.flatnonzero((mod >= 570) & (mod < 960))
    b = np.flatnonzero(np.diff(key[rth])) + 1; st = np.r_[0, b]; en = np.r_[b, len(rth)]
    rows = []; prev = None
    for s, e in zip(st, en):
        a, z = rth[s], rth[e - 1]
        if e - s < 200 or mod[a] != 570: continue
        if prev is not None:
            on = np.arange(prev + 1, a); tm = mod[on]
            asia = on[(tm >= 1080) | (tm < 120)]; ldn = on[(tm >= 120) & (tm < 570)]
            rows.append((int(key[a]), label(O, H, Lo, C, asia, mod), label(O, H, Lo, C, ldn, mod), label(O, H, Lo, C, np.arange(a, z + 1), mod)))
        prev = z
    L = ['SESSION CATEGORIES — the same fixed rules per session (TREND: |net| ≥ 0.6 range + close in the outer 20 %; REVERSAL: first hour',
         '≥ 0.25 range one way, close the other side of the session open; RANGE: |net| < 0.25 range; DRIFT: the rest). Description only.', '']
    for si, nm in ((1, 'ASIA 18:00-02:00'), (2, 'LONDON 02:00-09:30'), (3, 'NY 09:30-16:00')):
        L.append(f'== {nm}')
        for lab, a0, z0 in (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)):
            v = [r[si] for r in rows if a0 <= r[0] <= z0 and r[si]]; cnt = Counter(v)
            L.append(f'  {lab} ({len(v)}): ' + ' · '.join(f'{t} {100 * cnt[t] / len(v):.0f}%' for t in TYPES))
        L.append('')
    L.append('== Does the night\'s type change NY\'s type? P(NY type | night type) − P(NY type), percentage points; chi-square p')
    for si, nm in ((1, 'Asia'), (2, 'London')):
        for lab, a0, z0 in (('FIT 2010-19', 20100101, 20191231), ('JUDGE 2020-26', 20200101, 20261231)):
            rr = [r for r in rows if a0 <= r[0] <= z0 and r[si] and r[3]]
            tab = np.array([[sum(1 for r in rr if r[si] == x and r[3] == y) for y in TYPES] for x in TYPES])
            keep = tab.sum(1) > 0; chi, p, _, _ = chi2_contingency(tab[keep][:, tab.sum(0) > 0])
            base = tab.sum(0) / tab.sum()
            L.append(f'  {nm} → NY, {lab}: n {len(rr)}, chi-square p {p:.3f}')
            for i, x in enumerate(TYPES):
                if tab[i].sum() < 30: continue
                lift = 100 * (tab[i] / tab[i].sum() - base)
                big = [f'{TYPES[j]} {lift[j]:+.0f}' for j in range(len(TYPES)) if abs(lift[j]) >= 4]
                L.append(f'    after {nm} {x:13s} (n {tab[i].sum():4d}): ' + (', '.join(big) if big else 'no NY type moves ≥ 4 pp'))
        L.append('')
    open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
