#!/usr/bin/env python3
"""early_vwap_sd.py — 2026-11-19, research/preregistered/2026-11-19_early_vwap_sd.md. Read-only.
The first half hour of the day session, while the 09:30 VWAP's SD bands are still small:
A. trade the first band break 09:35-10:00 (with it / against it), B. the SD width at 09:45 as a read on the day."""
import math, collections, datetime as dt, sys, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'

def load(sym):
    f = f'{ROOT}/data/edge_lab/cache/{sym}.csv'
    try:
        import pandas as pd
        return pd.read_csv(f, header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(dtype=float)
    except ImportError:
        return np.loadtxt(f, delimiter=',', usecols=(0, 1, 2, 3, 4, 5))

ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
ERAS = (('2010-18', 0, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 99999999))
T1100, T1555, FLOOR = 90, 385, 2.0   # bar offsets from 09:30

def tstat(v):
    v = np.asarray(v, float)
    return v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 and v.std(ddof=1) > 0 else float('nan')
mean = lambda v: float(np.mean(v)) if len(v) else float('nan')

def sessions(sym):
    a = load(sym); t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
    idx = collections.defaultdict(list)
    for i in np.nonzero((mod >= 570) & (mod < 960))[0]: idx[int(day[i])].append(i)
    out = []
    for d in sorted(idx):
        ii = np.array(idx[d])
        if len(ii) < 350: continue
        full = np.full((390, 5), np.nan); full[mod[ii] - 570] = a[ii, 1:6]
        o, h, l, c, v = full.T
        if np.isnan(c[:31]).any() or np.isnan(o[0]): continue        # the window under test must be complete
        tp = (h + l + c) / 3; vv = np.nan_to_num(v); cv = np.cumsum(vv)
        pv = np.nancumsum(np.nan_to_num(tp) * vv); pv2 = np.nancumsum(np.nan_to_num(tp) ** 2 * vv)
        safe = np.where(cv > 0, cv, 1)
        vwap = np.where(cv > 0, pv / safe, np.nan)
        sd = np.sqrt(np.clip(np.where(cv > 0, pv2 / safe - vwap * vwap, np.nan), 0, None))
        out.append(dict(ymd=ymd(d), o=o, h=h, l=l, c=c, vwap=vwap, sd=sd, rng=np.nanmax(h) - np.nanmin(l)))
    return out

def exit_trade(S, i, dirn, s, kind):
    """One position from the close of bar i. kind 'a': stop 1 s / target 1 s, out at 11:00; 'b': stop 1.5 s, out at 11:00."""
    entry = S['c'][i]; stop = entry - dirn * s * (1.0 if kind == 'a' else 1.5); tgt = entry + dirn * s
    last = entry
    for j in range(i + 1, T1100 + 1):
        h, l, c = S['h'][j], S['l'][j], S['c'][j]
        if np.isnan(c): continue
        last = c
        if (l <= stop) if dirn > 0 else (h >= stop): return dirn * (stop - entry)
        if kind == 'a' and ((h >= tgt) if dirn > 0 else (l <= tgt)): return dirn * (tgt - entry)
    return dirn * (last - entry)

def first_break(S, k):
    for i in range(5, 31):
        up = S['vwap'][i] + k * S['sd'][i]; dn = S['vwap'][i] - k * S['sd'][i]
        pu = S['vwap'][i - 1] + k * S['sd'][i - 1]; pd_ = S['vwap'][i - 1] - k * S['sd'][i - 1]
        if S['sd'][i] <= 0: continue
        if S['c'][i] > up and S['c'][i - 1] <= pu: return i, 1
        if S['c'][i] < dn and S['c'][i - 1] >= pd_: return i, -1
    return None

def part_a(sym, D, cost, stress):
    rng = np.random.default_rng(20261119)
    print(f'\n=== A. {sym}: first close beyond VWAP ± k SD, 09:35-10:00, one trade a day; pts per trade after {cost} cost ===')
    print(f"{'cell':5} | " + ' | '.join(f'{e[0]:>20}' for e in ERAS) + f" | {'t 10-24':>7} {'win%':>5} {'avg s':>6} | {'twin':>6} {'diff':>6} {'t diff':>6} | stress {stress}")
    res = {}
    for k in (1, 2):
        ev = [(n, first_break(S, k)) for n, S in enumerate(D)]
        ev = [(n, e) for n, e in ev if e]
        for side, tag in ((1, 'F'), (-1, 'R')):
            for kind in ('a', 'b'):
                rows = []   # (ymd, gross, twin mean, s)
                for n, (i, br) in ev:
                    S = D[n]; dirn = br * side; s = max(S['sd'][i], FLOOR)
                    g = exit_trade(S, i, dirn, s, kind)
                    tw = []
                    for m in rng.choice(len(D), 8, replace=False):
                        if m == n or len(tw) == 5: continue
                        T = D[int(m)]; tw.append(exit_trade(T, i, dirn, max(T['sd'][i], FLOOR), kind))
                    rows.append((S['ymd'], g, mean(tw), s))
                cell = f'{tag}{k}{kind}'
                net = lambda lo, hi: [g - cost for y, g, _, _ in rows if lo <= y <= hi]
                fit = net(0, 20241231)
                diff = [g - t for y, g, t, _ in rows if y <= 20241231]
                eras = ' | '.join(f'n{len(net(lo, hi)):5d} {mean(net(lo, hi)):+7.2f} t{tstat(net(lo, hi)):+5.1f}' for _, lo, hi in ERAS)
                st = [g - stress for y, g, _, _ in rows if y <= 20241231]
                print(f'{cell:5} | {eras} | {tstat(fit):+7.2f} {100 * np.mean(np.array(fit) > 0):5.1f} {mean([s for y, _, _, s in rows if y <= 20241231]):6.1f} | '
                      f'{mean([t for y, _, t, _ in rows if y <= 20241231]) - cost:+6.2f} {mean(diff):+6.2f} {tstat(diff):+6.2f} | {mean(st):+.2f}')
                res[cell] = dict(n=len(fit), net=mean(fit), t=tstat(fit), e1=mean(net(0, 20181231)), e2=mean(net(20190101, 20241231)),
                                 ho=mean(net(20250101, 99999999)), diff=mean(diff), tdiff=tstat(diff))
    return res

def part_b(sym, D, cost, stop, tgt):
    print(f'\n=== B. {sym}: SD at 09:45 ÷ 14-session mean range, tercile vs the previous 250 sessions ===')
    W = []
    for n, S in enumerate(D):
        if n < 14: W.append(np.nan); continue
        W.append(S['sd'][15] / np.mean([D[m]['rng'] for m in range(n - 14, n)]))
    rows = []
    for n, S in enumerate(D):
        if n < 264 or np.isnan(W[n]) or np.isnan(S['c'][T1555]): continue
        prev = np.array(W[n - 250:n]); r = np.mean(prev < W[n])
        ter = 0 if r < 1 / 3 else 2 if r > 2 / 3 else 1
        atr = np.mean([D[m]['rng'] for m in range(n - 14, n)])
        c945, c1000, o, close = S['c'][15], S['c'][30], S['o'][0], S['c'][T1555]
        cont = np.sign(c945 - o) * (close - c945)
        rest = (np.nanmax(S['h'][16:T1555 + 1]) - np.nanmin(S['l'][16:T1555 + 1])) / atr
        d = np.sign(c1000 - o); m10 = np.nan
        if d != 0:
            st_px, tg_px = c1000 - d * stop, c1000 + d * tgt; m10 = d * (close - c1000)
            for j in range(31, T1555 + 1):
                h, l = S['h'][j], S['l'][j]
                if np.isnan(h): continue
                if (l <= st_px) if d > 0 else (h >= st_px): m10 = -stop; break
                if (h >= tg_px) if d > 0 else (l <= tg_px): m10 = tgt; break
            m10 -= cost
        rows.append((S['ymd'], ter, cont, rest, m10))
    names = ('narrow', 'middle', 'wide')
    out = {}
    for label, col in (('1. continuation of the first 15 min to 15:55 (pts)', 2), ('2. rest-of-day range ÷ 14-session mean range', 3), ('3. 10:00 momentum PROXY, stop/target, after cost (pts)', 4)):
        print(f'{label}')
        for ter in range(3):
            cells = []
            for _, lo, hi in ERAS:
                v = [r[col] for r in rows if r[1] == ter and lo <= r[0] <= hi and not np.isnan(r[col])]
                cells.append(f'n{len(v):5d} {mean(v):+8.2f} t{tstat(v):+5.1f}')
            print(f'   {names[ter]:7} | ' + ' | '.join(cells))
        gaps = []
        for _, lo, hi in ERAS + (('2010-24', 0, 20241231),):
            w = [r[col] for r in rows if r[1] == 2 and lo <= r[0] <= hi and not np.isnan(r[col])]
            nrw = [r[col] for r in rows if r[1] == 0 and lo <= r[0] <= hi and not np.isnan(r[col])]
            se = math.sqrt(np.var(w, ddof=1) / len(w) + np.var(nrw, ddof=1) / len(nrw)) if len(w) > 2 and len(nrw) > 2 else float('nan')
            gaps.append((mean(w) - mean(nrw), (mean(w) - mean(nrw)) / se if se and se > 0 else float('nan')))
        print('   wide − narrow | ' + ' | '.join(f'{g:+8.2f} t{t:+5.1f}' for g, t in gaps[:3]) + f' | 2010-24 {gaps[3][0]:+.2f} t{gaps[3][1]:+.1f}')
        out[col] = gaps
    return out

if __name__ == '__main__':
    A = {}; B = {}
    for sym, cost, stress, stop, tgt in (('NQ', 0.25, 1.0, 30.0, 15.25), ('ES', 0.10, 0.25, 7.5, 3.75)):
        D = sessions(sym)
        print(f'\n{sym}: {len(D)} complete day sessions {D[0]["ymd"]} → {D[-1]["ymd"]}')
        A[sym] = part_a(sym, D, cost, stress); B[sym] = part_b(sym, D, cost, stop, tgt)
    print('\n=== Verdict against the pre-registered rules ===')
    for cell, r in A['NQ'].items():
        e = A['ES'][cell]
        ok = (r['n'] >= 150 and r['net'] > 0 and r['t'] >= 2 and r['e1'] >= 0 and r['e2'] >= 0 and r['ho'] > 0 and r['diff'] > 0 and r['tdiff'] >= 2 and e['net'] > 0)
        print(f"A {cell}: NQ net {r['net']:+.2f} t {r['t']:+.1f}, eras {r['e1']:+.2f}/{r['e2']:+.2f}, holdout {r['ho']:+.2f}, vs twins {r['diff']:+.2f} t {r['tdiff']:+.1f}, ES net {e['net']:+.2f} → {'CANDIDATE' if ok else 'no'}")
    for col, name in ((2, 'continuation'), (4, '10:00 proxy')):
        n, e = B['NQ'][col], B['ES'][col]
        same = all(np.sign(x[0]) == np.sign(n[3][0]) for x in n[:3]) and all(np.sign(x[0]) == np.sign(n[3][0]) for x in e[:3])
        print(f"B {name}: NQ wide−narrow 2010-24 {n[3][0]:+.2f} t {n[3][1]:+.1f}; same sign in all eras on NQ and ES: {same} → {'FILTER CANDIDATE' if same and abs(n[3][1]) >= 2 else 'no'}")
