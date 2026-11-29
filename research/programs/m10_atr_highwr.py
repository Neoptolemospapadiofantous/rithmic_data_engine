#!/usr/bin/env python3
"""m10_atr_highwr.py — research/preregistered/2026-11-28_m10_atr_highwr.md. Read-only research.
The 10:00 momentum trade (side from m10_validate) with target T x ATR and stop S x ATR: can one trade a day win 80 %+ AND beat its geometry?
→ out/m10_atr_highwr.txt"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m10_validate import days_of, side, trade
from prop_pipeline import run_pipeline, summarize

ROOT = '/home/theone/Desktop/rithmic_engine'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache/NQ.csv'
OUT = f'{ROOT}/research/programs/out/m10_atr_highwr.txt'
TS = (0.10, 0.15, 0.20); SS = (0.30, 0.45, 0.60)
FIT = (20100701, 20191231); CHK = (20200101, 20241231); SEEN = (20250101, 20991231); FWD = 20261111
NDRAW = 3000; SEED = 20261128
L = []
def say(s=''): L.append(s); print(s, flush=True)


def stats(x):
    x = np.asarray(x, float)
    if len(x) < 2: return dict(n=len(x), m=float('nan'), t=float('nan'), win=float('nan'))
    return dict(n=len(x), m=x.mean(), t=x.mean() / (x.std(ddof=1) / np.sqrt(len(x))), win=100 * (x > 0).mean())


def streak(x):
    b = c = 0
    for v in x:
        c = c + 1 if v <= 0 else 0; b = max(b, c)
    return b


def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj


def main():
    D = days_of(CACHE, 'NQ')
    sig = [(d, side(d)[0]) for d in D]; sig = [(d, s) for d, s in sig if s]
    last = D[-1]['day']
    say(f'# 10:00 momentum, ATR-scaled target / stop — {len(D)} sessions {D[0]["day"]} → {last}, {len(sig)} signal days')
    say('cost 0.25 pt + 1 tick on entry and stop/time exits; stop first on a shared bar; stop gapped through fills at the open')
    say('')
    rng = np.random.default_rng(SEED)
    rows = []
    for T in TS:
        for S in SS:
            res = []
            for d, s in sig:
                a = d['atr']; f = lambda sd: trade(d, sd, T * a, S * a, slip=1, pv=1.0, cost=0.25, tick=0.25)
                p, q = f(s), f(-s)
                if p is None or q is None: continue
                res.append((d['day'], a, p, q))
            day = np.array([r[0] for r in res]); atr = np.array([r[1] for r in res]); P = np.array([r[2] for r in res]); Q = np.array([r[3] for r in res])
            def sel(lo, hi): return (day >= lo) & (day <= hi)
            fit, chk, seen, fw = stats(P[sel(*FIT)]), stats(P[sel(*CHK)]), stats(P[sel(*SEEN)]), stats(P[day >= FWD])
            ins = sel(FIT[0], CHK[1]); real = P[ins].mean()
            pick = rng.random((NDRAW, ins.sum())) < 0.5                   # True = the real side, False = the other side
            draws = np.where(pick, P[ins], Q[ins]).mean(axis=1)
            p_rand = (1 + (draws >= real).sum()) / (NDRAW + 1)
            rwin = 100 * ((P[ins] > 0).mean() + (Q[ins] > 0).mean()) / 2
            win, los = P[ins][P[ins] > 0], P[ins][P[ins] <= 0]
            yrs = (len(D) / 252)
            rows.append(dict(T=T, S=S, fit=fit, chk=chk, seen=seen, fw=fw, p=p_rand, rwin=rwin, real=real, day=day, P=P, atr=atr,
                             streak=streak(P[ins]), aw=win.mean() if len(win) else 0, al=los.mean() if len(los) else 0,
                             awa=(P[ins] / atr[ins])[P[ins] > 0].mean() if len(win) else 0, ala=(P[ins] / atr[ins])[P[ins] <= 0].mean() if len(los) else 0,
                             peryr=len(P) / yrs))
    adj = holm(np.array([r['p'] for r in rows]))
    f = lambda s: f"{s['n']:4d} {s['win']:5.1f}% {s['m']:+7.2f} t{s['t']:+5.2f}" if s['n'] >= 2 else f"{s['n']:4d}      –"
    say('cell        | FIT 2010-19: n win% pts/trade t     | CHECK 2020-24                  | SEEN 2025-26                   | random side: win% p  p_holm | pass')
    passed = []
    for r, ph in zip(rows, adj):
        ok = (r['fit']['n'] >= 30 and r['chk']['n'] >= 30 and r['fit']['win'] >= 80 and r['chk']['win'] >= 80
              and r['fit']['m'] > 0 and r['chk']['m'] > 0 and r['seen']['n'] >= 2 and r['seen']['m'] > 0 and ph <= 0.05)
        r['ok'] = ok; r['ph'] = ph
        if ok: passed.append(f"T{r['T']:.2f}/S{r['S']:.2f}")
        say(f"T{r['T']:.2f} S{r['S']:.2f} | {f(r['fit'])} | {f(r['chk'])} | {f(r['seen'])} | {r['rwin']:5.1f}% {r['p']:.4f} {ph:.4f} | {'PASS' if ok else '—'}")
    say('')
    say('cell        | trades/yr | avg win pts (ATR) | avg loss pts (ATR) | worst losing run 2010-24 | forward since 11-11: n win% pts')
    for r in rows:
        say(f"T{r['T']:.2f} S{r['S']:.2f} | {r['peryr']:5.1f}     | {r['aw']:+7.2f} ({r['awa']:+.3f}) | {r['al']:+8.2f} ({r['ala']:+.3f}) | {r['streak']:3d}"
            f"                      | {f(r['fw'])}")
    say('')
    # Lucid Pro 50K, the same trade in eval and funded, micros sized to ~$400 at the stop
    say('Lucid Pro 50K — same trade both stages, ~$400 risk at the stop (1-40 MNQ), starts every 5th session 2020-01 → 2025-11, 12 months')
    sessions = sorted(d['day'] for d in D); index = {d: i for i, d in enumerate(sessions)}
    starts = [d for d in sessions if 20200101 <= d <= 20251130][::5]
    for r in rows:
        tr = {}; book = {}
        for dday, a, p in zip(r['day'], r['atr'], r['P']):
            mic = int(min(40, max(1, round(400 / (r['S'] * a * 2.0)))))
            tr[int(dday)] = [p * mic]; book[int(dday)] = p * mic * 2.0
        sm = summarize([run_pipeline(s, sessions, index, tr, 2.0, book) for s in starts])
        say(f"T{r['T']:.2f} S{r['S']:.2f} | first cash ≤3 mo {100*sm['p3']:4.0f}% ≤6 mo {100*sm['p6']:4.0f}% never {100*sm['never']:4.0f}% | net ${sm['net']:+7.0f} | evals {sm['evals']:.1f}")
    say('')
    say(f"VERDICT: {'PASS (cells ' + ', '.join(passed) + ')' if passed else 'FAIL'} — 10:00 momentum at 80 %+ win rate with ATR-scaled target/stop "
        f"({len(passed)} of {len(rows)} cells pass all four conditions)")
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
