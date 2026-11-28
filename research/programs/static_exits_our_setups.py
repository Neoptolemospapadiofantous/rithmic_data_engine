#!/usr/bin/env python3
"""static_exits_our_setups.py — research/preregistered/2026-11-27_static_exits_our_setups.md. Read-only. → out/static_exits_our_setups.txt
Our entries (flags, 10:00 hold, cascade, weak day, gap retest) with the video's exit: static stop f × ATR, target 1 R / 2 R / none, no break-even.
Part 1 trade level vs each leg's own exit; part 2 the Lucid Pro 50K evaluation on static flags at a fixed $ risk a trade."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prop_pipeline import LUCID_PRO_50K, lists, flag_days, book_days, run_pipeline, summarize, net_pts, PO, FILLED
OUT = f'{PO}/static_exits_our_setups.txt'; L = []
def say(s=''): L.append(s); print(s, flush=True)
FS = [0.05, 0.10, 0.20]; KS = [1.0, 2.0, None]; PRIM = (0.10, 2.0)

B = pd.read_csv(f'{FILLED}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
T = B.t.values.astype(np.int64); O, H, Lo, Cl = B.o.values, B.h.values, B.l.values, B.c.values; M = ((T % 86400) // 60).astype(int)
dk = pd.to_datetime(T // 86400, unit='D'); Dt = (dk.year * 10000 + dk.month * 100 + dk.day).values
rth = np.where((M >= 570) & (M < 960) & (dk.weekday.values < 5))[0]; dd = Dt[rth]; cut = np.r_[0, np.where(np.diff(dd) != 0)[0] + 1, len(dd)]
days = [(int(dd[a]), H[rth[a]:rth[b - 1] + 1].max() - Lo[rth[a]:rth[b - 1] + 1].min()) for a, b in zip(cut[:-1], cut[1:]) if b - a >= 350]
ATR = {d: float(a) for (d, _), a in zip(days, pd.Series([r for _, r in days]).rolling(14).mean().shift(1).values) if np.isfinite(a)}

def load():
    F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    ep = (pd.to_datetime(F.date.astype(str) + ' ' + F.hhmm).astype('int64') // 10 ** 9).values
    E = {'flags': pd.DataFrame({'date': F.date.astype(int), 'ep': ep, 'side': np.where(F.side == 'LONG', 1, -1), 'px': F.entry.values, 'inbar': True})}
    R = f'{FILLED}/out_filled/reports'
    for k, p in (('hold', f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), ('cascade', f'{R}/so_cascade__full.wf_trades.csv'), ('weak', f'{R}/weak_day_long__full.wf_trades.csv'), ('gapretest', f'{R}/gap_or_retest__full.wf_trades.csv')):
        X = pd.read_csv(p); E[k] = pd.DataFrame({'date': X.date.astype(int), 'ep': X.entry_epoch.values, 'side': X.dir.values, 'px': np.nan, 'inbar': False})
    return E

def sim(i, E, side, R, k, inbar, strict=False):
    """→ (gross points, exit index, kind stop|target|time). Bars i..15:55 of the day; inbar: the entry happened inside bar i."""
    e2 = i + int(np.searchsorted(M[i:i + 500], 956)); h, l = H[i:e2].copy(), Lo[i:e2].copy(); n = len(h)
    if n == 0: return None
    if inbar and not strict: h[0] = l[0] = Cl[i]
    elif inbar and strict:                                         # the bar's whole adverse range counts; its favourable side only through the close
        if side > 0: h[0] = Cl[i]
        else: l[0] = Cl[i]
    adv = (l <= E - R) if side > 0 else (h >= E + R); a = int(np.argmax(adv)) if adv.any() else n
    if k is not None:
        fav = (h >= E + k * R) if side > 0 else (l <= E - k * R); b = int(np.argmax(fav)) if fav.any() else n
    else: b = n
    if a < n and a <= b: return -R, i + a, 'stop'
    if b < n: return k * R, i + b, 'target'
    return side * (Cl[e2 - 1] - E), e2 - 1, 'time'

def static(Eg, f, k, strict=False):
    """→ DataFrame(date, net pts, stop pts, atr) for a leg; one position at a time"""
    out = []; cur = -1; skipped = 0
    for d, ep, side, px, inbar in zip(Eg.date.values, Eg.ep.values, Eg.side.values, Eg.px.values, Eg.inbar.values):
        a = ATR.get(int(d)); i = int(np.searchsorted(T, ep))
        if a is None or i >= len(T) or T[i] != ep: continue
        if i <= cur and not (inbar and i == cur): skipped += 1; continue
        if inbar and i == cur: skipped += 1; continue
        R = max(1.0, round(f * a / 0.25) * 0.25); E = px if inbar else O[i]; r = sim(i, E, int(side), R, k, bool(inbar), strict)
        if r is None: continue
        g, cur, kind = r; out.append((int(d), g - 0.50 - (0.25 if kind != 'target' else 0.0), R, a))
    X = pd.DataFrame(out, columns=['date', 'net', 'R', 'atr']); X.attrs['skipped'] = skipped; return X

def st(x):
    n = len(x); m = x.mean() if n else np.nan; sd = x.std(ddof=1) if n > 2 else 0; return n, m, (m / sd * np.sqrt(n) if sd > 0 else np.nan)
def row(lbl, X):
    u = (X.net / X.atr).values * 100; a, b = u[X.date.values <= 20191231], u[X.date.values >= 20200101]; s = f'{lbl:<22}| {len(X):>5} {100 * (X.net > 0).mean():>3.0f}% |'
    for x in (a, b, u): n, m, t = st(x); s += f' {m:>+6.2f} {t:>+5.1f} |'
    return s + f' {X.net[X.date >= 20200101].mean():>+7.2f}', st(u)[2], st(a)[1], st(b)[1]
HDR = 'exit                  | trades win | 2010-19 %ATR  t | 2020-26 %ATR  t |  all  %ATR   t | pts 2020-26'

say(__doc__.strip().splitlines()[0]); E = load(); LL = lists(live=False); STAT = {}; V1 = {}
say(); say('=== PART 1 — trade level: each leg with its own exit vs static exits (net of $5 + slippage; % of ATR a trade)')
for leg in ('flags', 'hold', 'cascade', 'weak', 'gapretest'):
    base = pd.DataFrame({'date': LL[leg].date.values, 'net': net_pts(LL, leg, 1).values}); base['atr'] = base.date.map(ATR); base = base.dropna()
    say(); say(f'--- {leg}'); say(HDR); s, tb, _, _ = row('OWN EXIT (baseline)', base); say(s)
    for f in FS:
        for k in KS:
            X = static(E[leg], f, k); STAT[(leg, f, k)] = X; s, t, m1, m2 = row(f'stop {f:.2f} ' + ('hold' if k is None else f'{k:.0f}R') + (' *' if (f, k) == PRIM else ''), X); say(s)
            if (f, k) == PRIM: V1[leg] = (m1 > 0 and m2 > 0 and t > tb, t, tb, X.attrs['skipped'])
    if leg == 'flags':
        s, *_ = row('strict entry bar .10 2R', static(E[leg], 0.10, 2.0, strict=True)); say(s)
say(); say('trade-level verdicts (primary = stop 0.10 ATR, 2 R): ' + ' · '.join(f'{leg} {"STATIC BETTER" if v[0] else "own exit stays"} (t {v[1]:+.1f} vs {v[2]:+.1f}, {v[3]} skipped)' for leg, v in V1.items()))

say(); say('=== PART 2 — Lucid Pro 50K: evaluation on the flags, funded book B (all four at 1 MNQ, own exits), $300 budget, first payout, 12 months')
fl = flag_days(LL, 1); sess = sorted(d for d in set(LL['flags'].date) | set(LL['hold'].date) | set(LL['cascade'].date) | set(LL['weak'].date) if 20211126 <= d <= 20261105)
idx = {d: i for i, d in enumerate(sess)}; starts = [d for d in sess if d <= 20251105]; bookB = book_days(LL, {'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1}, 1)
def usd_days(X, Q):
    out = {}
    for d, net, R in zip(X.date.values, X.net.values, X.R.values): out.setdefault(int(d), []).append(float(net * 2.0 * min(40, max(1, int(Q // (R * 2.0))))))
    return out
def pipe(ev, upp, book, fee): return summarize([run_pipeline(s_, sess, idx, ev, upp, book, fee=fee, budget=300.0, months=12, stop_at_first=True) for s_ in starts])
def prow(lbl, ev, upp, book=bookB):
    a, b = pipe(ev, upp, book, 50.0), pipe(ev, upp, book, 103.2)
    say(f'{lbl:<34}| {100 * a["p3"]:>4.0f}% {100 * a["p6"]:>4.0f}% {100 * (1 - a["never"]):>4.0f}% {a["med"]:>5.1f} {a["evals"]:>4.1f} {a["net"]:>+7.0f} | {100 * b["p6"]:>4.0f}% {100 * (1 - b["never"]):>4.0f}% {b["net"]:>+7.0f}'); return a
say(f'{len(starts)} starts'); say('evaluation                        | fee $50: ≤3mo ≤6mo ≤12mo  med evals    net | fee $103.20: ≤6mo ≤12mo net')
base = prow('flags own exits at 2 NQ (baseline)', fl, 40.0); res = {}
for Q in (500, 1000):
    for f in FS:
        for k in (1.0, 2.0):
            res[(Q, f, k)] = prow(f'static ${Q} risk, stop {f:.2f}, {k:.0f}R' + (' *' if (Q, f, k) == (1000, 0.10, 2.0) else ''), usd_days(STAT[('flags', f, k)], Q), 1.0)
tot = pd.Series(dtype=float)
for leg in ('flags', 'hold', 'cascade', 'weak'): X = STAT[(leg,) + PRIM]; tot = tot.add((X.net * 2.0).groupby(X.date).sum(), fill_value=0)
say('no verdict:'); prow('baseline eval, funded book static', fl, 40.0, {int(d): float(u) for d, u in tot.items()})
p = res[(1000, 0.10, 2.0)]; ok = 100 * (p['p6'] - base['p6']) >= 5 and p['net'] > base['net']
leads = [k for k, v in res.items() if k != (1000, 0.10, 2.0) and 100 * (v['p6'] - base['p6']) >= 5 and v['net'] > base['net']]
say(); say(f'part 2 primary: paid ≤ 6 months {100 * p["p6"]:.0f}% vs baseline {100 * base["p6"]:.0f}% · net ${p["net"]:+,.0f} vs ${base["net"]:+,.0f} · other cells beating the baseline by the same rule: {leads if leads else "none"}')
nb = [leg for leg, v in V1.items() if v[0]]
say(); say(f'VERDICT: trade level — static better on {nb if nb else "no leg"} of 5 · evaluation on static flags {"PASS" if ok else "FAIL"} — static stop / target on our own setups, NQ, $5 + 1 tick slippage')
open(OUT, 'w').write('\n'.join(L) + '\n')
