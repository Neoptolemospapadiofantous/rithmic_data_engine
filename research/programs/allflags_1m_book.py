#!/usr/bin/env python3
"""allflags_1m_book.py — research/preregistered/2026-11-10_allflags_1m_book.md (+ addendum: first hour). Read-only research.
Founder: "check all flags on the 1m with the book" (+ "first 1h as well"). Every /flags "all flags" 1m flag (detect_all from
allflags_after10.py, unchanged), both sides, MBO era, split by the order book in the minute before the break (book_1m, signed to
the flag side), arm F's quintile edges; break-bar stop judged on the open→low/high→close path. → out/allflags_1m_book.txt"""
import io, subprocess, sys, numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from allflags_after10 import sessions, detect_all   # noqa: E402

ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/allflags_1m_book.txt'
PG = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/039d825f-4de9-426e-a02d-3302dad006b3/scratchpad/pg.sh'
PV, COST = 20.0, 0.25
LO, HI = 20230301, 20260319
P = {'P1 2023-03→2024-12': (20230301, 20241231), 'P2 2025-01→2026-03': (20250101, 20260319)}
EDGES = np.array([-0.0127, -0.0041, 0.0019, 0.0091])
LAB = ['strongly against', 'against', 'neutral', 'with', 'strongly with']
UNIV = {'full day 09:40-15:30': (5, 360), 'first hour 09:40-10:30': (10, 60)}   # break minute since 09:30, [lo, hi]
SEEDS = 200


@njit(cache=True)
def exit_from(o, h, l, c, mm, k0, stop, tgt):
    n = len(o)
    for k in range(k0, n):
        if l[k] <= stop:
            return k, min(stop, o[k])
        if h[k] >= tgt:
            return k, tgt
        if mm[k] >= 384:
            return k, c[k]
    return n - 1, c[n - 1]


@njit(cache=True)
def flag_trade(o, h, l, c, mm, j, top, stop, tgt):
    """Long (mirrored) stop entry at `top` on bar j. Break bar judged on its path (o, l, h, c if up bar; o, h, l, c if down)."""
    fill = max(top, o[j])
    a = l[j] if c[j] >= o[j] else h[j]
    b = h[j] if c[j] >= o[j] else l[j]
    path = np.array([o[j], a, b, c[j]])
    e = 0
    if o[j] < top:
        e = -1
        for i in range(1, 4):
            if path[i] >= top:
                e = i
                break
        if e < 0:
            return -1, 0.0, fill
    for i in range(e, 4):
        if path[i] >= tgt:
            return j, tgt, fill
        if path[i] <= stop:
            return j, stop, fill
    k, px = exit_from(o, h, l, c, mm, j + 1, stop, tgt)
    return k, px, fill


@njit(cache=True)
def rand_ctrl(O, H, L, C, MM, ds, de, fday, fside, frisk, ftd, mlo, mhi, seed, cost):
    np.random.seed(seed)
    tot = 0.0; n = 0
    for f in range(len(fday)):
        d = fday[f]; s0 = ds[d]; s1 = de[d]
        sg = fside[f]
        cnt = 0
        for k in range(s0, s1):
            if MM[k] >= mlo and MM[k] <= mhi:
                cnt += 1
        if cnt == 0:
            continue
        pick = np.random.randint(cnt); m = -1; jj = -1
        for k in range(s0, s1):
            if MM[k] >= mlo and MM[k] <= mhi:
                m += 1
                if m == pick:
                    jj = k
                    break
        o = O[s0:s1] * sg; c = C[s0:s1] * sg
        if sg > 0:
            h = H[s0:s1]; l = L[s0:s1]
        else:
            h = -L[s0:s1]; l = -H[s0:s1]
        mm = MM[s0:s1]; j = jj - s0
        fill = c[j]; stop = fill - frisk[f]; tgt = fill + ftd[f]
        k, px = exit_from(o, h, l, c, mm, j + 1, stop, tgt)
        tot += (px - fill - cost) / frisk[f]; n += 1
    return tot / max(n, 1)


def q(sql):
    return subprocess.run([PG, '-F', ',', '-c', sql], capture_output=True, text=True, check=True).stdout


def main():
    book = pd.read_csv(io.StringIO(q("""SELECT extract(epoch FROM (minute AT TIME ZONE 'America/New_York'))::bigint, avg_imbalance
      FROM book_1m WHERE symbol='NQ' AND minute >= '2023-03-01' AND minute < '2026-03-21' AND avg_imbalance IS NOT NULL""")),
                       header=None, names=['t', 'imb'])
    bk = dict(zip(book.t.values.tolist(), (book.imb.values - 0.5).tolist()))
    S = sessions('NQ')
    O, H, L, C, MM, ds, de, days = [], [], [], [], [], [], [], []
    rows = []; rng_hist = []; prev_close = None; off = 0
    for ii in S['days']:
        o, h, l, c = S['o'][ii], S['h'][ii], S['l'][ii], S['c'][ii]
        mm = (S['mod'][ii] - 570).astype(np.int64); t = S['t'][ii]
        dk = int(S['dkey'][ii[0]])
        if LO <= dk <= HI and prev_close is not None and len(rng_hist) >= 14:
            atr = float(np.mean(rng_hist[-14:]))
            gap = o[0] - prev_close
            gs = int(np.sign(gap)) if abs(gap) >= 0.1 * atr else 0
            di = len(days); days.append(dk)
            O.append(o); H.append(h); L.append(l); C.append(c); MM.append(mm); ds.append(off); off += len(o); de.append(off)
            for side in (1, -1):
                mo, mh, ml, mc = (o, h, l, c) if side > 0 else (-o, -l, -h, -c)
                rb, re, rs, rM, rH = detect_all(mo, mh, ml, mc, mm, 1, 0.05 * atr, 361)
                for k in range(len(rb)):
                    j = int(rb[k]); et = int(mm[j])
                    if et < 5 or et > 360:
                        continue
                    top = re[k]; stop = rs[k]; fill = max(top, mo[j])
                    if fill - stop <= 0:
                        continue
                    tgt = fill + 2.0 * rM[k]
                    xj, xp, fill = flag_trade(mo, mh, ml, mc, mm, j, top, stop, tgt)
                    if xj < 0:
                        continue
                    risk = fill - stop; net = xp - fill - COST
                    b = bk.get(int(t[j]) - 60)
                    rows.append((dk, di, side, et, risk, tgt - fill, net / risk, net * PV, net > 0, gs == side,
                                 np.nan if b is None else side * b, int(mm[xj])))
        rng_hist.append(h.max() - l.min()); prev_close = c[-1]
    df = pd.DataFrame(rows, columns=['d', 'di', 'side', 'et', 'risk', 'td', 'R', 'usd', 'win', 'gapside', 'book', 'xt'])
    O = np.concatenate(O); H = np.concatenate(H); L = np.concatenate(L); C = np.concatenate(C); MM = np.concatenate(MM)
    ds = np.array(ds, np.int64); de = np.array(de, np.int64)
    Lg = [__doc__.strip().splitlines()[0], '',
          f'{len(days)} sessions {days[0]}→{days[-1]}; {len(df)} triggered 1m all-flags (both sides); book coverage {df.book.notna().mean():.1%}', '']
    df = df.dropna(subset=['book'])
    df['b'] = np.searchsorted(EDGES, df.book.values)
    verdict = {}

    def one_at_a_time(x):
        keep = []; busy = {}
        for dk, g in x.sort_values(['d', 'et']).groupby('d'):
            b = -1
            for idx, r in g.iterrows():
                if r.et >= b:
                    keep.append(idx); b = r.xt + 1
        return x.loc[keep]

    def ptab(x, title):
        Lg.append(f'  {title}')
        for pn, (lo, hi) in P.items():
            p = x[(x.d >= lo) & (x.d <= hi)]
            cells = ' | '.join(f'{LAB[i]:>16s} n {int((p.b == i).sum()):5d} {p[p.b == i].R.mean():+.3f}R' for i in range(5))
            Lg.append(f'    {pn}: all n {len(p):5d} {p.R.mean():+.3f}R {p.usd.mean():+7.1f}$/tr win {100 * p.win.mean():4.1f}% || {cells}')

    for un, (mlo, mhi) in UNIV.items():
        for sub in ('all flags', 'gap-side flags'):
            x = df[(df.et >= mlo) & (df.et <= mhi)]
            if sub == 'gap-side flags':
                x = x[x.gapside]
            Lg.append(f'== {un} · {sub} ({len(x)} flags with a book reading)')
            ptab(x, 'every flag independently (primary) — R/trade by book bucket')
            ptab(one_at_a_time(x), 'one position at a time (secondary)')
            ok = {}
            for split, wmask, amask in (('bucket with vs against', x.b == 3, x.b == 1), ('> 0 vs < 0', x.book > 0, x.book < 0)):
                diffs = []; posw = []; ctl_ok = []
                for pn, (lo, hi) in P.items():
                    pm = (x.d >= lo) & (x.d <= hi)
                    w = x[pm & wmask]; a = x[pm & amask]
                    diffs.append(w.R.mean() - a.R.mean()); posw.append(w.R.mean() > 0)
                    cr = np.array([rand_ctrl(O, H, L, C, MM, ds, de, w.di.values.astype(np.int64), w.side.values.astype(np.int64),
                                             w.risk.values.astype(np.float64), w.td.values.astype(np.float64), mlo, mhi, 7000 + s, COST)
                                   for s in range(SEEDS)])
                    beat = (cr < w.R.mean()).mean()
                    ctl_ok.append(beat >= 0.9)
                    Lg.append(f'  {split} · {pn}: with n {len(w)} {w.R.mean():+.3f}R ({w.usd.mean():+.1f}$/tr) vs against n {len(a)} '
                              f'{a.R.mean():+.3f}R → diff {diffs[-1]:+.3f}R | random same-side median {np.median(cr):+.3f}R, '
                              f'90th {np.percentile(cr, 90):+.3f}R, with beats {100 * beat:.0f}% of runs')
                wa = x[wmask].R.values; aa = x[amask].R.values
                se = np.sqrt(wa.var(ddof=1) / len(wa) + aa.var(ddof=1) / len(aa)); tt = (wa.mean() - aa.mean()) / se
                from math import erf, sqrt
                p1 = 0.5 * (1 - erf(tt / sqrt(2)))
                Lg.append(f'  {split} · pooled: diff {wa.mean() - aa.mean():+.3f}R Welch t {tt:+.2f} one-sided p {p1:.4f}')
                ok[split] = all(d >= 0.10 for d in diffs) and p1 < 0.05 and all(posw) and all(ctl_ok)
            mono = []
            for pn, (lo, hi) in P.items():
                p = x[(x.d >= lo) & (x.d <= hi)]
                m = pd.Series([p[p.b == i].R.mean() for i in range(5)])
                mono.append(pd.Series(range(5)).corr(m, method='spearman'))
            Lg.append(f'  monotonic: Spearman bucket rank vs R = {mono[0]:+.2f} (P1), {mono[1]:+.2f} (P2) — needs ≥ 0.6 both')
            v = any(ok.values()) and all(s >= 0.6 for s in mono)
            verdict[(un, sub)] = v
            Lg.append(f'  VERDICT {un} · {sub}: {"PASS" if v else "FAIL"} (with-vs-against criteria {ok}, monotonic {[round(s, 2) for s in mono]})')
            Lg.append('')
    Lg.append('PASS rules apply to "all flags" (primary) per universe; gap-side rows are question 4 (reported, same rules shown).')
    Lg.append('VERDICTS: ' + '; '.join(f'{k[0]} / {k[1]}: {"PASS" if v else "FAIL"}' for k, v in verdict.items()))
    open(OUT, 'w').write('\n'.join(Lg) + '\n'); print('\n'.join(Lg))


if __name__ == '__main__':
    main()
