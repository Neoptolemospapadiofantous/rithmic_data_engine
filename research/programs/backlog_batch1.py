#!/usr/bin/env python3
"""backlog_batch1.py — research/preregistered/2026-11-22_backlog_batch1.md. Read-only. → out/backlog_batch1.txt
Usage: python3 backlog_batch1.py <dir with flags_filled.csv>"""
import sys, numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; SC = sys.argv[1]
FILLED = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
B = pd.read_csv(f'{FILLED}/cache/NQ.csv', header=None, usecols=range(7), names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
days = [(d, g[['m', 'h', 'l', 'c', 'o', 'v', 'bv', 't']].values) for d, g in B.groupby('d') if len(g) >= 350]
BK = pd.read_csv(f'{FILLED}/cache/NQ.book.csv', header=None, names=['t', 'imb', 'c2a', 'bq', 'aq']); BOOK = {int(a): (b, c) for a, b, c in zip(BK.t, BK.imb, BK.c2a)}
PN = ['2010-19', '2020-24', '2025-26']; P = lambda d: 0 if d < 20200101 else 1 if d < 20250101 else 2
NM = ['TREND', 'SLOW CONT', 'RANGE', 'CHOPPY']; COST = 0.25
def ages(g, w):
    n = len(g); age = np.zeros(n, int); j = 0
    for i in range(n):
        while j < i and g[j:i + 1, 1].max() - g[j:i + 1, 2].min() > w: j += 1
        age[i] = i - j + 1
    return age
def sofar(g, k, A):
    """Markov Step-0 rules on bars 0..k-1 (range so far; RANGE vs CHOPPY at 0.5 ATR)"""
    o = g[0, 4]; c = g[k - 1, 3]; hi = g[:k, 1].max(); lo = g[:k, 2].min(); rng = hi - lo; net = c - o
    if rng <= 0: return 2, 0
    cl = (c - lo) / rng; x = g[:k][g[:k, 0] <= 629]; f60 = x[-1, 3] - o
    if abs(net) >= 0.6 * rng and ((net > 0 and cl >= 0.8) or (net < 0 and cl <= 0.2)): return 0, np.sign(net)
    if abs(f60) >= 0.25 * rng and np.sign(f60) != np.sign(net) and net != 0: return 3, np.sign(net)
    if abs(net) < 0.25 * rng: return (3 if rng >= 0.5 * A else 2), np.sign(net)
    return 1, np.sign(net)
def run_exit(g, i, s, entry, stop, tgt):
    """position opened on bar i (entry bar: stop only); later bars: stop first, then target; flat at 15:55"""
    if (s > 0 and g[i, 2] <= stop) or (s < 0 and g[i, 1] >= stop): return i, s * (stop - entry) - COST
    for k in range(i + 1, len(g)):
        if g[k, 0] >= 955: return k, s * (g[k, 3] - entry) - COST
        if (s > 0 and g[k, 2] <= stop) or (s < 0 and g[k, 1] >= stop): return k, s * (stop - entry) - COST
        if (s > 0 and g[k, 1] >= tgt) or (s < 0 and g[k, 2] <= tgt): return k, s * (tgt - entry) - COST
    return len(g) - 1, s * (g[-1, 3] - entry) - COST
rng = []; DAY = {}; AGE = {}; ATR = {}; BRK = {}; fadeA = []; fadeB = []; retest = []; of = []; vhist = []
for d, g in days:
    A = np.mean(rng[-14:]) if len(rng) >= 14 else None; rng.append(g[:, 1].max() - g[:, 2].min())
    vm = dict(zip(g[:, 0].astype(int), g[:, 5])); vh = vhist[-20:]; vhist.append(vm)
    if not A: continue
    n = len(g); a = ages(g, 0.20 * A); DAY[d] = g; AGE[d] = a; ATR[d] = A; p = P(d); brks = []
    box = lambda i: (g[i - a[i - 1]:i, 1].max(), g[i - a[i - 1]:i, 2].min())
    # breaks + order flow at the break
    for i in range(1, n - 30):
        if a[i - 1] >= 20 and a[i] < a[i - 1]:
            hi, lo = box(i); c = g[i, 3]
            if c > hi or c < lo:
                s = 1 if c > hi else -1; fwd = s * (g[i + 30, 3] - c) / A; brks.append((i, s, hi if s > 0 else lo))
                if 20230301 <= d < 20260320 and g[i, 6] > 0 and g[i, 5] > 0:
                    m = int(g[i, 0]); ref = [x[m] for x in vh if m in x]; bk = BOOK.get(int(g[i - 1, 7]))
                    of.append((d, fwd, s * (2 * g[i, 6] - g[i, 5]) / g[i, 5], g[i, 5] / np.mean(ref) if len(ref) >= 10 and np.mean(ref) > 0 else np.nan, s * bk[0] if bk else np.nan, bk[1] if bk else np.nan))
    BRK[d] = brks
    # T9 fade the edges (two targets, each its own one-position stream)
    for var, out in ((0, fadeA), (1, fadeB)):
        i = 1
        while i < n:
            if a[i - 1] >= 20 and g[i, 0] < 930:
                hi, lo = box(i)
                if hi - lo >= 0.05 * A and lo < g[i, 4] < hi and ((g[i, 1] >= hi) != (g[i, 2] <= lo)):
                    s = -1 if g[i, 1] >= hi else 1; e = hi if s < 0 else lo; stop = e - s * 0.10 * A; tgt = (hi + lo) / 2 if var == 0 else (lo if s < 0 else hi)
                    k, pts = run_exit(g, i, s, e, stop, tgt); out.append((d, pts / A, pts)); i = k + 1; continue
            i += 1
    # T42 break then retest
    busy = -1
    for i, s, edge in brks:
        if i <= busy: continue
        for k in range(i + 1, min(i + 16, n - 1)):
            if g[k, 0] >= 930: break
            if s * (g[k, 3] - edge) < -0.10 * A: break
            if ((s > 0 and g[k, 2] <= edge) or (s < 0 and g[k, 1] >= edge)) and s * (g[k, 3] - edge) > 0:
                e = g[k, 3]; stop = edge - s * 0.10 * A; R = abs(e - stop); k2, pts = run_exit(g, k + 1, s, e, stop, e + s * 2 * R) if k + 1 < n else (k, -COST)
                retest.append((d, pts / A, pts)); busy = k2; break
L = []
def say(s=''): L.append(s); print(s, flush=True)
def st(x): x = np.asarray(x, float); return (x.mean(), len(x), x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else 0.0) if len(x) else (np.nan, 0, 0.0)
say(__doc__.strip().splitlines()[0]); say('periods ' + ' | '.join(PN) + ' · cost 0.25 pt per trade'); say()
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F = pd.read_csv(f'{SC}/flags_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1)
F['R'] = (F.pts - 0.25) / (F.entry - F.stop).abs(); F['m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int); F['s'] = np.where(F.side == 'LONG', 1, -1); F = F[F.date.isin(DAY)].copy(); F['p'] = F.date.map(P)
MINN = [40, 40, 20]; VER = {}
def groups(F, col, names, tag):
    res = []
    for k, nm in names:
        x = F[F[col] == k]; o = F[F[col] != k]; per = [x[x.p == p].R.mean() for p in range(3)]; oth = [o[o.p == p].R.mean() for p in range(3)]; n = [int((x.p == p).sum()) for p in range(3)]
        enough = all(a >= b for a, b in zip(n, MINN)); filt = enough and all(v < 0 for v in per); hint = enough and all(a <= b - 0.15 for a, b in zip(per, oth))
        v = 'FILTER' if filt else 'SIZE HINT' if hint else 'read only' if enough else 'too few'; res.append(v)
        say(f'   {nm:26s} ' + ' | '.join(f'{v_:+.2f} ({k_})' for v_, k_ in zip(per, n)) + ' · the other flags ' + ' | '.join(f'{v_:+.2f}' for v_ in oth) + f'   → {v}')
    VER[tag] = 'PASS' if any(v in ('FILTER', 'SIZE HINT') for v in res) else 'FAIL'
# T2
ty = []; ag = []
for d, m, s in zip(F.date, F.m, F.s):
    g = DAY[d]; k = int(np.searchsorted(g[:, 0], m));
    if m < 630 or k < 5: ty.append(-1); ag.append(0); continue
    a_, sg = sofar(g, k, ATR[d]); ty.append(a_); ag.append(1 if sg == s else -1 if sg == -s else 0)
F['ty'] = ty; F['ag'] = ag; T = F[F.ty >= 0]
say(f'T2. DAY TYPE SO FAR AT THE FLAG\'S ENTRY (flags at 10:30 or later: {len(T)}): R per flag (n)'); groups(T, 'ty', list(enumerate(NM)), 'T2 type so far')
say('   flag side vs the net move so far:'); groups(T, 'ag', [(1, 'WITH the move so far'), (-1, 'AGAINST the move so far')], 'T2 with/against')
# T9, T42
def trade_report(name, rows, tag):
    X = pd.DataFrame(rows, columns=['d', 'atr', 'pts']); X['p'] = X.d.map(P); s_ = [st(X[X.p == p].pts) for p in range(3)]
    ok = all(m > 0 and tt >= 2 for m, n, tt in s_); VER[tag] = 'PASS' if ok else 'FAIL'
    say(f'   {name:34s} ' + ' | '.join(f'{m:+.2f} pt (n {n}, t {tt:+.1f}, win {100*np.mean(X[X.p==p].pts>0):.0f} %)' for p, (m, n, tt) in enumerate(s_)) + f'   → {VER[tag]}')
say(); say('T9. FADE THE EDGES OF A 20+ BOX: net points per trade'); trade_report('target the middle', fadeA, 'T9 fade to middle'); trade_report('target the far edge', fadeB, 'T9 fade to far edge')
say(); say('T42. BREAK, THEN RETEST THAT HOLDS OUTSIDE: net points per trade'); trade_report('retest entry, 2 R target', retest, 'T42 break-retest')
# T6 / T7
O = pd.DataFrame(of, columns=['d', 'fwd', 'delta', 'relvol', 'imb', 'c2a']); O['g'] = O.d.map(lambda d: 0 if d < 20240101 else 1 if d < 20250101 else 2)
say(); say(f'T6/T7. ORDER FLOW AT THE BREAK OF A 20+ BOX ({len(O)} breaks 2023-03 → 2026-03; groups 2023 | 2024 | 2025-26): next 30 min, ATR — top tercile − bottom tercile (t)')
for col, nm in (('delta', 'delta share of the break bar'), ('relvol', 'relative volume of the break bar'), ('imb', 'book imbalance, minute before'), ('c2a', 'cancel-to-add, minute before')):
    out = [];
    for gI in range(3):
        x = O[(O.g == gI)].dropna(subset=[col])
        if len(x) < 90: out.append((np.nan, 0, 0)); continue
        q1, q2 = x[col].quantile([1 / 3, 2 / 3]); hi_ = x[x[col] >= q2].fwd; lo_ = x[x[col] <= q1].fwd; se = np.sqrt(hi_.var(ddof=1) / len(hi_) + lo_.var(ddof=1) / len(lo_)); out.append((hi_.mean() - lo_.mean(), len(x), (hi_.mean() - lo_.mean()) / se))
    ok = all(abs(tt) >= 2 for _, _, tt in out) and len({np.sign(m) for m, _, _ in out}) == 1; VER[f'T6 {nm}'] = 'PASS' if ok else 'FAIL'
    say(f'   {nm:34s} ' + ' | '.join(f'{m:+.4f} (n {n}, t {tt:+.1f})' for m, n, tt in out) + f'   → {VER[f"T6 {nm}"]}')
# T10 / T12
bk = []; ins = []; pulled = 0
for d, m, s, e in zip(F.date, F.m, F.s, F.entry):
    g = DAY[d]; a = AGE[d]; k = int(np.searchsorted(g[:, 0], m)); r = 0
    for i, bs, edge in BRK[d]:
        if k - 15 <= i <= k - 1:
            r = 1 if bs == s else -1
            if bs == s and ((s > 0 and g[i + 1:k + 1, 2].min(initial=1e12) <= edge) or (s < 0 and g[i + 1:k + 1, 1].max(initial=-1e12) >= edge)): pulled += 1
    bk.append(r)
    if 1 <= k < len(g) and a[k - 1] >= 20:
        hi = g[k - a[k - 1]:k, 1].max(); lo = g[k - a[k - 1]:k, 2].min(); ins.append(1 if lo < e < hi else 2)
    else: ins.append(0)
F['bk'] = bk; F['ins'] = ins
say(); say('T10. A 20+ BOX WAS BROKEN IN THE 15 MINUTES BEFORE THE FLAG\'S ENTRY: R per flag (n)'); groups(F, 'bk', [(1, 'break WITH the flag'), (-1, 'break AGAINST the flag'), (0, 'no break')], 'T10 box break before flag')
say(f'   (#11) flags after a break WITH them where price came back to the broken edge before the entry: {pulled}')
say('T12. FLAG ENTERS WHILE IN A 20+ BOX: R per flag (n)'); groups(F, 'ins', [(1, 'entry INSIDE the box'), (2, 'entry OUTSIDE the box'), (0, 'not in a box')], 'T12 flag into the edge')
# T21 / T22
say(); say('T21/T22. CORRELATION MAP (daily result, 0 on days without a trade; all sessions with ATR)')
alld = sorted(DAY); fl = F.groupby('date').R.sum().reindex(alld).fillna(0); fdays = F.groupby('date').R.sum(); worst = fdays[fdays <= fdays.quantile(0.10)].index
say(f'   flags: {len(fdays)} flag days, worst 10 % = {len(worst)} days (mean {fdays[worst].mean():+.2f} R)')
for nm in ('scalp_m1_1000', 'gap_or_retest', 'gap_breakout', 'weak_day_long', 'cascade_noon'):
    W = pd.read_csv(f'{FILLED}/out_filled/reports/{nm}__full.wf_trades.csv'); s_ = W.groupby('date').net_pts.sum(); x = s_.reindex(alld).fillna(0); lo, hi = s_.index.min(), s_.index.max(); m = (np.array(alld) >= lo) & (np.array(alld) <= hi)
    r = np.corrcoef(fl.values[m], x.values[m])[0, 1]; both = s_.index.intersection(fdays.index); r2 = np.corrcoef(fdays[both], s_[both])[0, 1] if len(both) > 30 else np.nan
    w = x.reindex(worst).values; w = w[(np.array(worst) >= lo) & (np.array(worst) <= hi)]; adds = abs(r) <= 0.20 and w.mean() >= 0
    say(f'   {nm:16s} corr with flags {r:+.2f} (days both traded: {r2:+.2f}, n {len(both)}) · on the flags\' worst days: {w.mean():+.2f} pt/day ({int((w!=0).sum())} traded of {len(w)}) · all days {x.values[m].mean():+.2f} pt/day   → {"ADDS" if adds else "does not add"}')
say(); say('VERDICTS: ' + ' · '.join(f'{k} {v}' for k, v in VER.items()))
open(f'{ROOTP}/out/backlog_batch1.txt', 'w').write('\n'.join(L) + '\n')
