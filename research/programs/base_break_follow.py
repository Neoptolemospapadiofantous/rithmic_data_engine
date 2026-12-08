#!/usr/bin/env python3
"""base_break_follow.py — research/preregistered/2026-12-08_base_break_follow.md. Read-only research.
Part 1: the clean-impulse trades by entry time. Part 2: entering at the break of the flat base, 09:45-11:00. → out/base_break_follow.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/clean_impulse_follow.py').read()
exec(src[:src.index("say('# Follow price only inside")])          # frame, ATR, PREV, signals, run_trade, study
OUT = f'{ROOT}/research/programs/out/base_break_follow.txt'; LN.clear()
c1, c4 = COMM + 2 * TICK, COMM + 8 * TICK
def line(lab, x, r=None):
    if len(x) < 5: return f'  {lab}: n {len(x)}'
    t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))
    return f'  {lab}: n {len(x)} · mean {x.mean():+.2f} pts' + (f' ({(x/r).mean():+.3f} R)' if r is not None else '') + f' · win {100*(x>0).mean():.0f}% · t {t:+.2f}'

say('# The break of the base, and the perfect move by time of day — research/preregistered/2026-12-08_base_break_follow.md')
say('\n## Part 1 (descriptive): the clean-impulse trades by entry time, net at 1 tick')
SIG = {tf: signals(R1 if tf == 1 else frame(tf), tf) for tf in (1, 5)}
for tf in (1, 5):
    for ex in (9, 20):
        T, tw, fwd = study(tf, ex); net = T.pts - c1; am = T.m < 660; yr = (pd.Timestamp('1970-01-01') + pd.to_timedelta(T.day, unit='D')).dt.year
        say(f' {tf}m · exit under EMA {ex}')
        say(line('entries before 11:00', net[am], T.r[am]) + f' · 2010-19 {net[am & (yr <= 2019)].mean():+.2f} / 2020-26 {net[am & (yr >= 2020)].mean():+.2f} · at 4 ticks {(T.pts[am] - c4).mean():+.2f}')
        say(line('entries 11:00-15:00 ', net[~am], T.r[~am]) + f' · 2010-19 {net[~am & (yr <= 2019)].mean():+.2f} / 2020-26 {net[~am & (yr >= 2020)].mean():+.2f}')

B = 15
def base_signals(X):
    out = {}
    for d, D in X.groupby('day'):
        if d not in ATR or len(D) < 3 * B: continue
        o, h, l, c, e9, e20, m = (D[k].values for k in ('o', 'h', 'l', 'c', 'e9', 'e20', 'm')); atr = ATR[d]; n = len(c); sig = []; last = -10 ** 9
        close_av = np.abs(e9 - e20) <= 0.02 * atr; rng = h - l
        for i in range(B, n - 1):
            if i - last <= B: continue
            w = slice(i - B, i); bh = h[w].max(); bl = l[w].min()
            if bh - bl > 0.15 * atr or not close_av[w].all(): continue
            mr = rng[w].mean()
            if rng[i] < 1.5 * mr: continue
            s = 1 if (c[i] > bh and c[i] > o[i]) else -1 if (c[i] < bl and c[i] < o[i]) else 0
            if s == 0: continue
            sig.append((i, s, bl if s > 0 else bh)); last = i
        out[d] = (o, h, l, c, e9, e20, m, sig)
    return out

BS = base_signals(R1); say(f'\n## Part 2: break of a 15-bar base on the 1-minute chart — sessions {len(BS)}, breaks {sum(len(v[7]) for v in BS.values())} ({sum(len(v[7]) for v in BS.values())/max(1,len(BS)):.2f} a session)')
npass = 0
for ex in (9, 20):
    rows = []; tw = []
    for d in sorted(BS):
        day = BS[d]; o, m = day[0], day[6]; busy = -1; nday = 0
        for i, s, lvl in day[7]:
            if i <= busy or nday >= 3 or m[i] < 585 or m[i] > 900: continue
            sd = s * (o[i + 1] - lvl)
            if sd < 2.0: continue
            r = run_trade(day, i, s, sd, ex, 1)
            if r is None: continue
            rows.append((d, s, r[0], sd, int(m[i]))); busy = r[2]; nday += 1
            p = PREV.get(d)
            if p in BS and m[i] < 660:
                P = BS[p]; j = int(np.searchsorted(P[6], m[i]))
                if j < len(P[3]) - 1 and P[6][j] == m[i]:
                    t = run_trade(P, j, s, sd, ex, 1)
                    if t is not None: tw.append(t[0])
    T = pd.DataFrame(rows, columns=['day', 'side', 'pts', 'r', 'm']); net = T.pts - c1; am = T.m < 660; yr = (pd.Timestamp('1970-01-01') + pd.to_timedelta(T.day, unit='D')).dt.year
    x = net[am]; a = net[am & (yr <= 2019)]; b = net[am & (yr >= 2020)]; twn = np.array(tw) - c1
    t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 else 0.0; p = float(stats.t.sf(t, len(x) - 1)) if len(x) > 2 else 1.0
    pw = float(stats.ttest_ind(x, twn, equal_var=False, alternative='greater').pvalue) if len(twn) > 2 and len(x) > 2 else float('nan')
    ok = len(a) >= 150 and len(b) >= 150 and a.mean() > 0 and b.mean() > 0 and t >= 2.5 and p <= 0.025 and pw < 0.05; npass += ok
    say(f' exit under EMA {ex}')
    say(line('entries 09:45-11:00 (judged)', x, T.r[am]) + f' · 2010-19 n {len(a)} {a.mean() if len(a) else float("nan"):+.2f} / 2020-26 n {len(b)} {b.mean() if len(b) else float("nan"):+.2f} · p {p:.4f} · '
        f'twin n {len(twn)} mean {twn.mean() if len(twn) else float("nan"):+.2f}, better p {pw:.4f} · at 4 ticks {(T.pts[am] - c4).mean() if am.any() else float("nan"):+.2f} · mean stop {T.r[am].mean() if am.any() else float("nan"):.1f} pts → {"PASS" if ok else "FAIL"}')
    say(line('entries 11:00-15:00 (printed)', net[~am], T.r[~am]))
say(f'\nVERDICT: {"PASS" if npass else "FAIL"} {npass} of 2 — entering at the break of a flat base, 09:45-11:00, with an average as the exit')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
