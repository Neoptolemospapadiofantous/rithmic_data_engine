#!/usr/bin/env python3
"""clean_impulse_10pt.py — descriptive addendum to research/preregistered/2026-12-08_clean_impulse_follow.md (founder: "so we cant get 10
points on the move?"). The same perfect-move entries (1-minute), a fixed 10-point target against fixed stops. → out/clean_impulse_10pt.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/clean_impulse_follow.py').read()
exec(src[:src.index("say('# Follow price only inside")])
OUT = f'{ROOT}/research/programs/out/clean_impulse_10pt.txt'; LN.clear()
S = signals(R1, 1)
def fixed(day, i, s, tgt, stop):
    o, h, l, c, e9, e20, m, _ = day; n = len(c)
    if i + 1 >= n: return None
    e = o[i + 1]
    for k in range(i + 1, n):
        if (l[k] <= e - stop) if s > 0 else (h[k] >= e + stop): return -stop, k        # the stop first inside a bar
        if (h[k] >= e + tgt) if s > 0 else (l[k] <= e - tgt): return tgt, k
        if m[k] >= 954: return s * (c[k] - e), k
    return s * (c[n - 1] - e), n - 1
say('# The perfect move with a fixed 10-point target — descriptive (run after the registered reads)')
say('entries = the same 1-minute perfect-move signals, next open; cost 0.75 pts at 1 tick a side, 2.25 at the 4 ticks the bot pays\n')
for win, lab in (((578, 660), 'entries 09:38-11:00'), ((660, 900), 'entries 11:00-15:00')):
    say(f'## {lab}')
    for tgt, stop in ((10, 10), (10, 15), (10, 20), (10, 30), (5, 10), (20, 20)):
        rows = []; tw = []
        for d in sorted(S):
            day = S[d]; busy = -1; nd = 0
            for i, s in day[7]:
                if i <= busy or nd >= 3 or not (win[0] <= day[6][i] < win[1]): continue
                r = fixed(day, i, s, tgt, stop)
                if r is None: continue
                rows.append((d, r[0])); busy = r[1]; nd += 1
                p = PREV.get(d)
                if p in S:
                    P = S[p]; j = int(np.searchsorted(P[6], day[6][i]))
                    if j < len(P[3]) - 1 and P[6][j] == day[6][i]:
                        t = fixed(P, j, s, tgt, stop)
                        if t is not None: tw.append(t[0])
        x = np.array([r[1] for r in rows]); dd = np.array([r[0] for r in rows]); yr = (pd.Timestamp('1970-01-01') + pd.to_timedelta(dd, unit='D')).year
        hit = (x >= tgt - 1e-9).mean(); need = (stop + 0.75) / (tgt + stop); need4 = (stop + 2.25) / (tgt + stop); twx = np.array(tw)
        say(f'  target {tgt:>2} / stop {stop:>2}: n {len(x)} · reaches the target {100*hit:4.1f}% (needs {100*need:4.1f}% to break even, {100*need4:4.1f}% at 4 ticks) · same time previous session {100*(twx >= tgt - 1e-9).mean():4.1f}% · '
            f'net {x.mean()-0.75:+.2f} pts (2010-19 {x[yr<=2019].mean()-0.75:+.2f}, 2020-26 {x[yr>=2020].mean()-0.75:+.2f}) · at 4 ticks {x.mean()-2.25:+.2f}')
open(OUT, 'w').write('\n'.join(LN) + '\n')
