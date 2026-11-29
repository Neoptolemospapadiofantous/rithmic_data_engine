#!/usr/bin/env python3
"""lucid_box_volume.py — research/preregistered/2026-11-29_lucid_box_volume.md. Read-only research.
Lucid Pro 50K: add the volume-confirmed small-box break (dry-up then loud break, with the day) to the plan's funded book?
Box code = small_box_volume.py's definitions; account code = pass_big_fund_small.py executed unchanged. → out/lucid_box_volume.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); PO = f'{PR}/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
ODIR = f'{PO}/lucid_box_volume'; OUT = f'{PO}/lucid_box_volume.txt'; os.makedirs(ODIR, exist_ok=True)
L = []
def say(s=''): print(s, flush=True); L.append(s)

# ---------- the box trades (2026-11-20 definitions) ----------
COST = 0.25
B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
days = [(d, g[['m', 'o', 'h', 'l', 'c', 'v']].values.astype(float)) for d, g in B.groupby('d') if len(g) >= 350]; del B
SIZES = {'S': (0.10, 10), 'M': (0.20, 20)}
def ages(h, l, w):
    n = len(h); age = np.zeros(n, int); j = 0
    for i in range(n):
        while j < i and h[j:i + 1].max() - l[j:i + 1].min() > w: j += 1
        age[i] = i - j + 1
    return age
def unit(i0, side, stop, floor, m, o, h, l, c):
    """the /flags bracket from the open of bar i0 → (gross points per contract, R in points, last bar index)"""
    p = o[i0]; R = max(side * (p - stop), floor); ps = side * p; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 954: break
        last = i; a = min(side * h[i], side * l[i]); f = max(side * h[i], side * l[i])
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
        if f >= ps + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = side * c[last] - ps
    return ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2, R, last
CELLS = {'X1': ('M', (1,)), 'X2': ('M', (1, -1)), 'X3': ('S', (1,))}
T = {k: [] for k in CELLS}; rng = []; pc = None
for d, g in days:
    m, o, h, l, c, v = g.T; A = np.mean(rng[-14:]) if len(rng) >= 14 else None; rng.append(h.max() - l.min()); prev_close, pc = pc, c[-1]
    if not A or prev_close is None or m[0] != 570: continue
    n = len(m); gap = int(np.sign(o[0] - prev_close)); hi_s = np.maximum.accumulate(h); lo_s = np.minimum.accumulate(l)
    vw = np.cumsum((h + l + c) / 3 * v) / np.maximum(np.cumsum(v), 1); floor = 0.05 * A
    def ctx(i):
        s = gap; r = hi_s[i] - lo_s[i]
        return s if s != 0 and r > 0 and (c[i] - o[0]) * s > 0 and abs(c[i] - o[0]) / r >= 0.30 and (c[i] - vw[i]) * s > 0 else 0
    ok = lambda i: i < n and 585 <= m[i] <= 900
    for sz, (W, LMIN) in SIZES.items():
        a = ages(h, l, W * A); busy = {k: -1 for k in CELLS}
        for i in range(1, n - 1):
            if not (a[i - 1] >= LMIN and a[i] < a[i - 1]): continue
            j0 = i - a[i - 1]; hi, lo = h[j0:i].max(), l[j0:i].min()
            if not (c[i] > hi or c[i] < lo): continue
            s = 1 if c[i] > hi else -1; edge = lo if s == 1 else hi
            if ctx(i) != s: continue
            mid = (j0 + i) // 2; vb = v[j0:i].mean()
            if not (vb > 0 and v[i] / vb >= 1.5 and v[j0:mid].mean() > 0 and v[mid:i].mean() / v[j0:mid].mean() <= 0.8): continue
            k0 = max(0, j0 - 15); pole = s * (c[j0 - 1] - c[k0]) / A if j0 - k0 >= 15 else 0.0
            if pole <= -W: continue                                  # break against the prior 15-minute move: skipped
            for k, (ksz, sides) in CELLS.items():
                if ksz != sz or s not in sides or not ok(i + 1) or i + 1 <= busy[k]: continue
                gp, R, last = unit(i + 1, s, edge, floor, m, o, h, l, c); busy[k] = last
                T[k].append((d, int(m[i + 1]), s, round(o[i + 1], 2), round(R, 2), round(gp, 3)))
X = {k: pd.DataFrame(v, columns=['date', 'min', 'side', 'entry', 'r_pts', 'pts']) for k, v in T.items()}
pd.concat([x.assign(cell=k) for k, x in X.items()]).to_csv(f'{ODIR}/box_trades.csv', index=False)

# ---------- the 2026-11-27 account code, unchanged (everything before its book list) ----------
src = open(f'{PR}/pass_big_fund_small.py').read().split('BOOKS = {')[0]
ns = {'__file__': f'{PR}/pass_big_fund_small.py'}
exec(compile(src, 'pass_big_fund_small.py[account code]', 'exec'), ns)
ns['OTH']['gap'] = ns['wf'](f'{C}/out_filled/reports/gap_or_retest__full.wf_trades.csv')
for k in CELLS: ns['OTH'][k] = X[k][['date', 'pts']].copy()
F, OTH, flag_pts, oth_pts = ns['F'], ns['OTH'], ns['flag_pts'], ns['oth_pts']
def leg_days(k, slip, q=1):
    p = flag_pts(slip) if k == 'flags' else oth_pts(k, slip); dts = F.date.astype(int) if k == 'flags' else OTH[k].date
    return (p * 2 * q).groupby(dts.values).sum()
def book_days(sz, slip):
    tot = pd.Series(dtype=float)
    for k, q in sz.items(): tot = tot.add(leg_days(k, slip, q), fill_value=0)
    return {int(d): float(u) for d, u in tot.items()}
SESS = sorted(set(F.date.astype(int)) | set().union(*[set(o.date) for o in OTH.values()]))
SESS = [d for d in SESS if 20200101 <= d <= 20261105]; ns['SESS'] = SESS; ns['IDX'] = {d: i for i, d in enumerate(SESS)}
pipeline, flag_days = ns['pipeline'], ns['flag_days']
PLAN = {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1, 'gap': 1}
BOOKS = {'B0 plan book (baseline)': PLAN, 'X1 + M box long, 2 MNQ': {**PLAN, 'X1': 2}, 'X2 + M box both sides, 2 MNQ': {**PLAN, 'X2': 2}, 'X3 + S box long, 2 MNQ': {**PLAN, 'X3': 2}}
MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
UNSEEN = [d for d in SESS if 20200102 <= d <= 20211125]
def run(starts, book, slip, fee, control=False):
    fund = book_days(BOOKS[book], slip)
    rr = [pipeline(s, None if control else flag_days(slip), 40.0, fund if control else None, fund, fee) for s in starts]
    n = len(rr); net = [1800.0 * x[4] / 2000.0 - x[2] if x[0] else -x[2] for x in rr]; mo = [x[1] for x in rr if x[0]]
    return dict(n=n, p6=sum(1 for x in rr if x[0] and x[1] <= 6) / n, p12=sum(1 for x in rr if x[0]) / n, net=sum(net) / n,
                bust=sum(1 for x in rr if not x[0]) / n, med=S.median(mo) if mo else float('nan'), ev=sum(x[3] for x in rr) / n)
def row(lab, x): return (f'  {lab:<34} paid ≤6 mo {100*x["p6"]:3.0f}% · paid ≤12 mo {100*x["p12"]:3.0f}% · not paid {100*x["bust"]:3.0f}% · '
                         f'median months {x["med"]:4.1f} · evaluations {x["ev"]:.2f} · mean net ${x["net"]:+6.0f}')

say('LUCID PRO 50K — ADD THE VOLUME-CONFIRMED SMALL-BOX BREAK TO THE FUNDED BOOK (evaluation unchanged: NY flags at 2 NQ, $300 budget, first payout)')
say(f'starts: main {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}; era1 {len(ERA1)}, era2 {len(ERA2)}) · unseen 2020-21 {len(UNSEEN)}'); say()
say('THE LEG ALONE (no verdict) — net points per contract at $5 + 1 tick each way; R = net ÷ the stop distance')
PER = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}
for k, x in X.items():
    net = x.pts - 0.25 - 0.50; bits = []
    for p, (lo, hi) in PER.items():
        w = (x.date >= lo) & (x.date <= hi); ny = (hi // 10000 - lo // 10000 + 1) - (0.15 if hi // 10000 == 2026 else 0) - (0.5 if lo // 10000 == 2010 else 0)
        bits.append(f'{p} {net[w].mean():+.2f} pts ({(net[w]/x.r_pts[w]).mean():+.3f} R, {w.sum()/ny:.0f}/yr, win {100*(net[w]>0).mean():.0f} %)')
    say(f'  {k} {CELLS[k][0]} box {"long" if len(CELLS[k][1]) == 1 else "both sides"}: ' + ' | '.join(bits) + f' · mean stop {x.r_pts[x.date >= 20240101].mean():.1f} pts since 2024 · entry 09:45-11:30 {100*(x["min"] <= 690).mean():.0f} %')
say(); say('OVERLAP WITH THE PLAN (no verdict) — daily $ at the plan sizes, S1, main window')
lo, hi = MAIN[0], MAIN[-1]; daily = {k: leg_days(k, 1, q) for k, q in {**PLAN, 'X1': 2, 'X2': 2, 'X3': 2}.items()}
for k in CELLS:
    a = daily[k]; a = a[(a.index >= lo) & (a.index <= hi)]; bits = []
    for j in PLAN:
        b = daily[j]; both = a.index.intersection(b.index); u = pd.DataFrame({'a': a, 'b': b}).reindex(MAIN).fillna(0.0)
        bits.append(f'{j} corr {u.a.corr(u.b):+.2f} (same day {100*len(both)/max(len(a), 1):.0f} %)')
    say(f'  {k} ({len(a)} days): ' + ' · '.join(bits))
res = {}; base = None
for b in BOOKS:
    say(); say(b)
    m = {(s, f): run(MAIN, b, s, f) for s in (0, 1, 2) for f in (50.0, 103.2)}
    for s in (0, 1, 2):
        for f in (50.0, 103.2): say(row(f'S{s} fee ${f:g}', m[(s, f)]))
    e1 = run(ERA1, b, 1, 50.0); e2 = run(ERA2, b, 1, 50.0); c = run(MAIN, b, 1, 50.0, control=True)
    say(row('S1 $50 starts → 2023', e1)); say(row('S1 $50 starts 2024-25', e2)); say(row('S1 $50 CONTROL eval at funded size', c))
    say(row('no verdict: unseen starts 2020-21', run(UNSEEN, b, 1, 50.0)))
    fd = pd.Series(book_days(BOOKS[b], 1)); fd = fd[(fd.index >= lo) & (fd.index <= hi)]
    say(f'  funded book by day (S1, before the daily limit): mean ${fd.mean():+.0f} · worst ${fd.min():+.0f} · days below −$600: {100*(fd < -600).mean():.1f} % · days traded {len(fd)}')
    k5 = (m[(1, 50.0)]['p6'] >= 0.50, m[(1, 50.0)]['net'] > 0 and m[(1, 103.2)]['net'] > 0, min(e1['p6'], e2['p6']) >= 0.35 and min(e1['net'], e2['net']) > 0,
          m[(1, 50.0)]['p6'] - c['p6'] >= 0.10, m[(2, 50.0)]['net'] > 0)
    cur = dict(main=m[(1, 50.0)], e1=e1, e2=e2)
    if base is None:
        base = cur; say(f'  baseline checks (2026-11-27 five): {" ".join("ok" if x else "NO" for x in k5)}'); continue
    beat = all(cur[k]['p6'] - base[k]['p6'] >= 0.05 for k in ('main', 'e1', 'e2')); evok = cur['main']['ev'] <= base['main']['ev'] + 0.3
    ok = all(k5) and beat and evok; res[b] = ok
    say(f'  checks: five {" ".join("ok" if x else "NO" for x in k5)} · beats B0 by ≥ 5 pts paid ≤6 mo (main {100*(cur["main"]["p6"]-base["main"]["p6"]):+.0f} / '
        f'era1 {100*(cur["e1"]["p6"]-base["e1"]["p6"]):+.0f} / era2 {100*(cur["e2"]["p6"]-base["e2"]["p6"]):+.0f}) {"ok" if beat else "NO"} · '
        f'evaluations ≤ B0 + 0.3 ({cur["main"]["ev"]:.2f} vs {base["main"]["ev"]:.2f}) {"ok" if evok else "NO"} → {"PASS" if ok else "FAIL"}')
npass = [k for k, v in res.items() if v]
say(); say(f'VERDICT: {"PASS (" + ", ".join(npass) + ")" if npass else "FAIL"} — {len(npass)} of {len(res)} box books beat the plan\'s funded book on Lucid Pro 50K')
open(OUT, 'w').write('\n'.join(L) + '\n')
