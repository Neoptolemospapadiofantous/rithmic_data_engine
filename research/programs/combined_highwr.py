#!/usr/bin/env python3
"""combined_highwr.py — research/preregistered/2026-11-29_combined_highwr.md. Read-only research.
Gap retest + 10:00 momentum, first signal owns the day, target T x ATR / stop S x ATR: does the side beat a random side? → out/combined_highwr.txt"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m10_validate import days_of, side, trade
from prop_pipeline import run_pipeline, summarize
from gap_retest_highwr import gap_signal, stats, streak, holm

ROOT = '/home/theone/Desktop/rithmic_engine'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache/NQ.csv'
OUT = f'{ROOT}/research/programs/out/combined_highwr.txt'
TS = (0.10, 0.15, 0.20); SS = (0.30, 0.45, 0.60)
FIT = (20100701, 20191231); CHK = (20200101, 20241231); SEEN = (20250101, 20991231); FWD = 20261111
NDRAW = 3000; SEED = 20261130
L = []
def say(s=''): L.append(s); print(s, flush=True)


def p_random(P, Q, rng):
    real = P.mean(); pick = rng.random((NDRAW, len(P))) < 0.5
    draws = np.where(pick, P, Q).mean(axis=1)
    return (1 + (draws >= real).sum()) / (NDRAW + 1)


def lucid(D, day, atr, P, S):
    sessions = sorted(d['day'] for d in D); index = {d: i for i, d in enumerate(sessions)}
    starts = [d for d in sessions if 20200101 <= d <= 20251130][::5]
    tr, book = {}, {}
    for dday, a, p in zip(day, atr, P):
        mic = int(min(40, max(1, round(400 / (S * a * 2.0)))))
        tr[int(dday)] = [p * mic]; book[int(dday)] = p * mic * 2.0
    return summarize([run_pipeline(s, sessions, index, tr, 2.0, book) for s in starts])


def main():
    D = days_of(CACHE, 'NQ')
    plan = []; prev = None                                   # (d, owner, side, entry_m or None)
    for d in D:
        g = gap_signal(prev, d); prev = d
        m = side(d)[0]
        if g and (g[1] < 30 or not m): plan.append((d, 'g', g[0], g[1]))
        elif m: plan.append((d, 'm', m, None))
    yrs = len(D) / 252
    say(f'# combined book (gap retest + 10:00, first signal owns the day) — {len(D)} sessions {D[0]["day"]} → {D[-1]["day"]}, '
        f'{len(plan)} days ({len(plan)/yrs:.1f}/yr): gap retest owns {sum(1 for x in plan if x[1] == "g")}, 10:00 owns {sum(1 for x in plan if x[1] == "m")}')
    say('cost 0.25 pt + 1 tick on entry and stop/time exits; stop first on a shared bar; stop gapped through fills at the open; flat 15:54')
    say('')
    rng = np.random.default_rng(SEED)
    rows = []
    for T in TS:
        for S in SS:
            res = []
            for d, who, s, em in plan:
                a = d['atr']
                kw = dict(slip=1, pv=1.0, cost=0.25, tick=0.25)
                if em is not None: kw['entry_m'] = em
                p = trade(d, s, T * a, S * a, **kw); q = trade(d, -s, T * a, S * a, **kw)
                if p is None or q is None: continue
                res.append((d['day'], a, p, q, who))
            day = np.array([r[0] for r in res]); atr = np.array([r[1] for r in res])
            P = np.array([r[2] for r in res]); Q = np.array([r[3] for r in res]); W = np.array([r[4] for r in res])
            sel = lambda lo, hi: (day >= lo) & (day <= hi)
            ins = sel(FIT[0], CHK[1]); g_ins = ins & (W == 'g'); m_ins = ins & (W == 'm')
            win, los = P[ins][P[ins] > 0], P[ins][P[ins] <= 0]
            rows.append(dict(T=T, S=S, day=day, atr=atr, P=P, W=W,
                             fit=stats(P[sel(*FIT)]), chk=stats(P[sel(*CHK)]), seen=stats(P[sel(*SEEN)]), fw=stats(P[day >= FWD]),
                             p=p_random(P[ins], Q[ins], rng), pg=p_random(P[g_ins], Q[g_ins], rng), pm=p_random(P[m_ins], Q[m_ins], rng),
                             rwin=100 * ((P[ins] > 0).mean() + (Q[ins] > 0).mean()) / 2,
                             g=stats(P[g_ins]), m=stats(P[m_ins]), streak=streak(P[ins]),
                             aw=win.mean() if len(win) else 0, al=los.mean() if len(los) else 0, peryr=len(P) / yrs))
    adj = holm(np.array([r['p'] for r in rows]))
    f = lambda s: f"{s['n']:4d} {s['win']:5.1f}% {s['m']:+7.2f} t{s['t']:+5.2f}" if s['n'] >= 2 else f"{s['n']:4d}      –"
    say('cell        | FIT 2010-19: n win% pts/trade t     | CHECK 2020-24                  | SEEN 2025-26                   | random side: win% p  p_holm | gap-owned p | pass')
    passed = []
    for r, ph in zip(rows, adj):
        ok = (r['fit']['n'] >= 30 and r['chk']['n'] >= 30 and r['fit']['m'] > 0 and r['chk']['m'] > 0
              and r['seen']['n'] >= 2 and r['seen']['m'] > 0 and ph <= 0.05 and r['pg'] <= 0.05)
        if ok: passed.append(f"T{r['T']:.2f}/S{r['S']:.2f}")
        say(f"T{r['T']:.2f} S{r['S']:.2f} | {f(r['fit'])} | {f(r['chk'])} | {f(r['seen'])} | {r['rwin']:5.1f}% {r['p']:.4f} {ph:.4f} | {r['pg']:.4f}      | {'PASS' if ok else '—'}")
    say('')
    say('cell        | trades/yr | 2010-24 gap-owned: n win% pts t (p) | 10:00-owned: n win% pts t (p) | avg win / loss pts | worst run | forward since 11-11')
    for r in rows:
        say(f"T{r['T']:.2f} S{r['S']:.2f} | {r['peryr']:5.1f}     | {f(r['g'])} ({r['pg']:.4f}) | {f(r['m'])} ({r['pm']:.4f}) | "
            f"{r['aw']:+6.2f} / {r['al']:+7.2f} | {r['streak']:3d}       | {f(r['fw'])}")
    say('')
    say('Lucid Pro 50K — same trade both stages, ~$400 risk at the stop (1-40 MNQ), starts every 5th session 2020-01 → 2025-11, 12 months')
    for r in rows:
        sm = lucid(D, r['day'], r['atr'], r['P'], r['S'])
        al = [(d['day'], d['atr'], trade(d, side(d)[0], r['T'] * d['atr'], r['S'] * d['atr'], slip=1, pv=1.0, cost=0.25, tick=0.25))
              for d in D if side(d)[0]]
        al = [x for x in al if x[2] is not None]
        m1 = lucid(D, [x[0] for x in al], [x[1] for x in al], [x[2] for x in al], r['S'])
        say(f"T{r['T']:.2f} S{r['S']:.2f} | combined: ≤3 mo {100*sm['p3']:4.0f}% ≤6 mo {100*sm['p6']:4.0f}% never {100*sm['never']:4.0f}% net ${sm['net']:+7.0f} evals {sm['evals']:.1f}"
            f" | 10:00 alone: ≤6 mo {100*m1['p6']:4.0f}% never {100*m1['never']:4.0f}% net ${m1['net']:+7.0f}")
    say('')
    say(f"VERDICT: {'PASS (cells ' + ', '.join(passed) + ')' if passed else 'FAIL'} — combined gap retest + 10:00 book with ATR-scaled target/stop "
        f"({len(passed)} of {len(rows)} cells pass all four conditions)")
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
