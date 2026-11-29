#!/usr/bin/env python3
"""gap_retest_highwr.py — research/preregistered/2026-11-29_gap_retest_highwr.md. Read-only research.
The gap retest (edge_lab gap_or_retest side and entry) with target T x ATR and stop S x ATR: 80 %+ wins AND beats its geometry?
Also: how many more days it covers next to the 10:00 momentum trade. → out/gap_retest_highwr.txt"""
import os, sys, datetime as dt, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m10_validate import days_of, side, trade
from prop_pipeline import run_pipeline, summarize

ROOT = '/home/theone/Desktop/rithmic_engine'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache/NQ.csv'
OUT = f'{ROOT}/research/programs/out/gap_retest_highwr.txt'
TS = (0.10, 0.15, 0.20); SS = (0.30, 0.45, 0.60)
FIT = (20100701, 20191231); CHK = (20200101, 20241231); SEEN = (20250101, 20991231); FWD = 20261111
NDRAW = 3000; SEED = 20261129
L = []
def say(s=''): L.append(s); print(s, flush=True)
DT = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100)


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


def rollwin(day):
    """edge_lab rollwin: roll Thursday (3rd Friday of Mar/Jun/Sep/Dec − 8 days) − 3 … + 6 calendar days."""
    x = DT(day)
    for y in (x.year - 1, x.year, x.year + 1):
        for m in (3, 6, 9, 12):
            f = dt.date(y, m, 15); f += dt.timedelta(days=(4 - f.weekday()) % 7)
            r = f - dt.timedelta(days=8)
            if r - dt.timedelta(days=3) <= x <= r + dt.timedelta(days=6): return True
    return False


def gap_signal(prev, d):
    """(side, entry minute since 09:30) or None. Gap vs the prior RTH close, then the first 5m retest-and-close of the 15m range."""
    if rollwin(d['day']): return None
    if prev is None or (DT(d['day']) - DT(prev['day'])).days > 4: return None      # a dropped session: no honest prior close
    a = d['atr']; gap = d['o'][0] - prev['c'][-1]
    s = 1 if gap >= 0.1 * a else -1 if gap <= -0.1 * a else 0
    if not s: return None
    mm = d['mm']; orx = mm < 15
    if orx.sum() < 10: return None
    orh, orl = d['h'][orx].max(), d['l'][orx].min()
    for end in range(20, 271, 5):                                 # 5m bar [end-5, end) completed at end (09:50 … 14:00)
        b = (mm >= end - 5) & (mm < end)
        if not b.any(): continue
        lo, hi, cl = d['l'][b].min(), d['h'][b].max(), d['c'][b][-1]
        if (s > 0 and lo <= orh and cl > orh) or (s < 0 and hi >= orl and cl < orl):
            return (s, end) if (mm == end).any() else None
    return None


def main():
    D = days_of(CACHE, 'NQ')
    sig = []; prev = None
    for d in D:
        g = gap_signal(prev, d); prev = d
        if g: sig.append((d, g[0], g[1]))
    m10 = {d['day']: side(d)[0] for d in D}
    last = D[-1]['day']
    say(f'# gap retest, ATR-scaled target / stop — {len(D)} sessions {D[0]["day"]} → {last}, {len(sig)} signal days')
    say('cost 0.25 pt + 1 tick on entry and stop/time exits; stop first on a shared bar; stop gapped through fills at the open; flat 15:54')
    say('')
    rng = np.random.default_rng(SEED)
    rows = []
    for T in TS:
        for S in SS:
            res = []
            for d, s, em in sig:
                a = d['atr']; f = lambda sd: trade(d, sd, T * a, S * a, entry_m=em, slip=1, pv=1.0, cost=0.25, tick=0.25)
                p, q = f(s), f(-s)
                if p is None or q is None: continue
                res.append((d['day'], a, p, q, em))
            day = np.array([r[0] for r in res]); atr = np.array([r[1] for r in res]); P = np.array([r[2] for r in res]); Q = np.array([r[3] for r in res])
            EM = np.array([r[4] for r in res])
            def sel(lo, hi): return (day >= lo) & (day <= hi)
            fit, chk, seen, fw = stats(P[sel(*FIT)]), stats(P[sel(*CHK)]), stats(P[sel(*SEEN)]), stats(P[day >= FWD])
            ins = sel(FIT[0], CHK[1]); real = P[ins].mean()
            pick = rng.random((NDRAW, ins.sum())) < 0.5
            draws = np.where(pick, P[ins], Q[ins]).mean(axis=1)
            p_rand = (1 + (draws >= real).sum()) / (NDRAW + 1)
            rwin = 100 * ((P[ins] > 0).mean() + (Q[ins] > 0).mean()) / 2
            win, los = P[ins][P[ins] > 0], P[ins][P[ins] <= 0]
            rows.append(dict(T=T, S=S, fit=fit, chk=chk, seen=seen, fw=fw, p=p_rand, rwin=rwin, day=day, P=P, atr=atr, EM=EM,
                             streak=streak(P[ins]), aw=win.mean() if len(win) else 0, al=los.mean() if len(los) else 0,
                             awa=(P[ins] / atr[ins])[P[ins] > 0].mean() if len(win) else 0,
                             ala=(P[ins] / atr[ins])[P[ins] <= 0].mean() if len(los) else 0, peryr=len(P) / (len(D) / 252)))
    adj = holm(np.array([r['p'] for r in rows]))
    f = lambda s: f"{s['n']:4d} {s['win']:5.1f}% {s['m']:+7.2f} t{s['t']:+5.2f}" if s['n'] >= 2 else f"{s['n']:4d}      –"
    say('cell        | FIT 2010-19: n win% pts/trade t     | CHECK 2020-24                  | SEEN 2025-26                   | random side: win% p  p_holm | pass')
    passed = []
    for r, ph in zip(rows, adj):
        ok = (r['fit']['n'] >= 30 and r['chk']['n'] >= 30 and r['fit']['win'] >= 80 and r['chk']['win'] >= 80
              and r['fit']['m'] > 0 and r['chk']['m'] > 0 and r['seen']['n'] >= 2 and r['seen']['m'] > 0 and ph <= 0.05)
        if ok: passed.append(f"T{r['T']:.2f}/S{r['S']:.2f}")
        say(f"T{r['T']:.2f} S{r['S']:.2f} | {f(r['fit'])} | {f(r['chk'])} | {f(r['seen'])} | {r['rwin']:5.1f}% {r['p']:.4f} {ph:.4f} | {'PASS' if ok else '—'}")
    say('')
    say('cell        | trades/yr | avg win pts (ATR) | avg loss pts (ATR) | worst losing run 2010-24 | forward since 11-11: n win% pts')
    for r in rows:
        say(f"T{r['T']:.2f} S{r['S']:.2f} | {r['peryr']:5.1f}     | {r['aw']:+7.2f} ({r['awa']:+.3f}) | {r['al']:+8.2f} ({r['ala']:+.3f}) | {r['streak']:3d}"
            f"                      | {f(r['fw'])}")
    say('')
    # coverage next to the 10:00 trade
    gdays = {d['day']: (s, em) for d, s, em in sig}; mdays = {k for k, v in m10.items() if v}
    both = set(gdays) & mdays; agree = sum(1 for k in both if gdays[k][0] == m10[k])
    yrs = len(D) / 252
    say(f'coverage: gap-retest days {len(gdays)} ({len(gdays)/yrs:.1f}/yr), 10:00 signal days {len(mdays)} ({len(mdays)/yrs:.1f}/yr), '
        f'both {len(both)} (same side {agree}), union {len(set(gdays) | mdays)} ({len(set(gdays) | mdays)/yrs:.1f}/yr) of {len(D)} sessions '
        f'({100*len(set(gdays) | mdays)/len(D):.0f} %)')
    # combined first-signal-owns-the-day, T0.10 / S0.30 on both (printed only)
    T, S = 0.10, 0.30; comb = []; byd = {d['day']: d for d in D}
    for k in sorted(set(gdays) | mdays):
        if not (FIT[0] <= k <= CHK[1]): continue
        d = byd[k]; a = d['atr']
        if k in gdays and (gdays[k][1] < 30 or k not in mdays):
            p = trade(d, gdays[k][0], T * a, S * a, entry_m=gdays[k][1], slip=1, pv=1.0, cost=0.25, tick=0.25); who = 'g'
        else:
            p = trade(d, m10[k], T * a, S * a, slip=1, pv=1.0, cost=0.25, tick=0.25); who = 'm'
        if p is not None: comb.append((who, p))
    cp = np.array([p for _, p in comb]); cs = stats(cp)
    say(f'combined T0.10/S0.30, first signal owns the day, 2010-24: {cs["n"]} trades ({cs["n"]/(len([d for d in D if d["day"] <= CHK[1]])/252):.1f}/yr), '
        f'win {cs["win"]:.1f} %, {cs["m"]:+.2f} pts/trade t {cs["t"]:+.2f} (gap retest owns {sum(1 for w, _ in comb if w == "g")}, 10:00 owns '
        f'{sum(1 for w, _ in comb if w == "m")}) — printed only, option 3 needs its own registration')
    say('')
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
    say(f"VERDICT: {'PASS (cells ' + ', '.join(passed) + ')' if passed else 'FAIL'} — gap retest at 80 %+ win rate with ATR-scaled target/stop "
        f"({len(passed)} of {len(rows)} cells pass all four conditions)")
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
