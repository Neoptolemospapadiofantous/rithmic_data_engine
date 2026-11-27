#!/usr/bin/env python3
"""globex_mr.py — research/preregistered/2026-11-06_globex_mean_reversion.md. Read-only.
Overnight mean reversion on NQ (decides) and ES (confirms), 2010-26: MR1 VWAP ±2 SD fade, MR2 opening-range fade, MR3 prior-session
extreme fade, in ASIA (18:00-01:59) and LONDON (02:00-09:29). 1-minute simulation, real cost two ways, 200 random other-day twins."""
import csv, datetime as dt, math, statistics as st, time
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; TICK = 0.25; COST, SLIP = 1.36, 0.5; NTWIN = 200; PCRIT = 0.0083
rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
SESS = {'ASIA': (1080, 480), 'LONDON': (120, 450)}   # start minute, length

def trade_day(ep, m):
    g = time.gmtime(ep); d = dt.date(g.tm_year, g.tm_mon, g.tm_mday)
    if m >= 1080: d += dt.timedelta(days=1)
    while d.weekday() >= 5: d += dt.timedelta(days=1)
    return d.year * 10000 + d.month * 100 + d.day

def load(sym):
    """→ {(day, 'ASIA'|'LONDON'|'RTH'): dict(arrays o,h,l,c,v indexed by minute into the session)}"""
    raw = {}
    for line in open(f'{ROOT}/data/edge_lab/cache/{sym}.csv'):
        p = line.split(','); ep = int(p[0]); m = (ep % 86400) // 60
        if m >= 1080 or m < 120: s, k = 'ASIA', (m - 1080) % 1440
        elif m < 570: s, k = 'LONDON', m - 120
        elif m < 960: s, k = 'RTH', m - 570
        else: continue
        raw.setdefault((trade_day(ep, m), s), []).append((k, float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
    out = {}
    for key, bs in raw.items():
        n = (480 if key[1] == 'ASIA' else 450 if key[1] == 'LONDON' else 390)
        a = {f: np.full(n, np.nan) for f in 'ohlcv'}
        for k, o, h, l, c, v in bs:
            if 0 <= k < n: a['o'][k], a['h'][k], a['l'][k], a['c'][k], a['v'][k] = o, h, l, c, v
        # forward-fill missing minutes (no trade that minute): price flat, volume 0
        last = np.nan
        for k in range(n):
            if np.isnan(a['c'][k]):
                if not np.isnan(last): a['o'][k] = a['h'][k] = a['l'][k] = a['c'][k] = last; a['v'][k] = 0.0
            else: last = a['c'][k]
        a['n_real'] = len(bs); out[key] = a
    return out

def atr_series(D):   # edge_lab rule: mean of the 14 prior FULL RTH ranges (≥ 350 bars), reset after a > 7-day hole
    days = sorted(d for d, s in D if s == 'RTH'); out = {}; ranges = []; prev = None
    toord = lambda d: dt.date(d // 10000, d // 100 % 100, d % 100).toordinal()
    for d in days:
        a = D[(d, 'RTH')]
        if a['n_real'] < 350 or np.isnan(a['o'][0]): continue
        if prev and toord(d) - toord(prev) > 7: ranges = []
        if len(ranges) >= 14: out[d] = sum(ranges[-14:]) / 14
        ranges.append(np.nanmax(a['h']) - np.nanmin(a['l'])); prev = d
    return out

def sim(a, k, di, stop, tgt):
    """enter at a['o'][k]; → (exit price, reason). Stop wins a bar that touches both."""
    h, l, c = a['h'][k:], a['l'][k:], a['c'][k:]
    if di > 0: s_hit = np.nonzero(l <= stop)[0]; t_hit = np.nonzero(h >= tgt)[0]
    else: s_hit = np.nonzero(h >= stop)[0]; t_hit = np.nonzero(l <= tgt)[0]
    si = s_hit[0] if len(s_hit) else 10 ** 9; ti = t_hit[0] if len(t_hit) else 10 ** 9
    if si == ti == 10 ** 9: return c[~np.isnan(c)][-1], 'time'
    return (stop, 'stop') if si <= ti else (tgt, 'target')

def signals(D, day, sname, rule, prior_key):
    """first signal of the session for the rule → (k entry minute, dir, stop, tgt) or None"""
    a = D.get((day, sname))
    if a is None or a['n_real'] < 0.6 * len(a['c']) or np.isnan(a['o'][0]): return None
    n = len(a['c']); nb = n // 5
    h5 = a['h'][:nb * 5].reshape(nb, 5).max(1); l5 = a['l'][:nb * 5].reshape(nb, 5).min(1); c5 = a['c'][:nb * 5].reshape(nb, 5)[:, -1]
    if rule == 'MR1':
        tp = (a['h'] + a['l'] + a['c']) / 3; v = a['v']; cv = np.cumsum(v); cpv = np.cumsum(tp * v); cpv2 = np.cumsum(tp * tp * v)
        for b in range(12, nb):
            k = b * 5 + 4
            if cv[k] <= 0: continue
            vw = cpv[k] / cv[k]; sd = math.sqrt(max(0.0, cpv2[k] / cv[k] - vw * vw))
            if sd <= 0 or b * 5 + 5 >= n: continue
            di = -1 if c5[b] > vw + 2 * sd else 1 if c5[b] < vw - 2 * sd else 0
            if di:
                e = a['o'][b * 5 + 5]; dist = abs(e - vw)
                if dist < TICK or (vw - e) * di <= 0: return None
                return b * 5 + 5, di, e - di * dist, vw
        return None
    if rule == 'MR2':
        orh, orl = np.nanmax(a['h'][:60]), np.nanmin(a['l'][:60]); mid = (orh + orl) / 2
        for b in range(12, nb - 12):
            k1 = b * 5 + 5
            if c5[b] < orh and h5[b] > orh:
                e = a['o'][k1]; stop = np.nanmax(a['h'][60:k1]) + TICK
                return (k1, -1, stop, mid) if mid < e < stop else None
            if c5[b] > orl and l5[b] < orl:
                e = a['o'][k1]; stop = np.nanmin(a['l'][60:k1]) - TICK
                return (k1, 1, stop, mid) if stop < e < mid else None
        return None
    if rule == 'MR3':
        p = D.get(prior_key)
        if p is None or p['n_real'] < 0.6 * len(p['c']): return None
        ph, pl = np.nanmax(p['h']), np.nanmin(p['l']); pmid = (ph + pl) / 2
        up = np.nonzero(a['h'] > ph)[0]; dn = np.nonzero(a['l'] < pl)[0]
        cands = []
        for first, di, lvl in ((up[0] if len(up) else None, -1, ph), (dn[0] if len(dn) else None, 1, pl)):
            if first is None: continue
            for b in range(first // 5, min(nb, (first + 30) // 5 + 1)):
                if b * 5 + 5 >= n: break
                if (di < 0 and c5[b] < lvl) or (di > 0 and c5[b] > lvl):
                    k1 = b * 5 + 5; e = a['o'][k1]
                    stop = (np.nanmax(a['h'][first:k1]) + TICK) if di < 0 else (np.nanmin(a['l'][first:k1]) - TICK)
                    if (di < 0 and pmid < e < stop) or (di > 0 and stop < e < pmid): cands.append((k1, di, stop, pmid))
                    break
        return min(cands) if cands else None

def run(sym, D, ATR):
    days = sorted({d for d, s in D if s == 'ASIA' or s == 'LONDON'})
    by_year = {}
    for d in days: by_year.setdefault(d // 10000, []).append(d)
    res = {}
    for sname in ('ASIA', 'LONDON'):
        for rule in ('MR1', 'MR2', 'MR3'):
            T = []
            for i, d in enumerate(days):
                if d < 20100701 or d not in ATR: continue
                if rule == 'MR3':
                    if sname == 'ASIA':
                        pr = [x for x in days[max(0, i - 3):i]]; prior = (pr[-1], 'RTH') if pr else None
                    else: prior = (d, 'ASIA')
                    if prior is None: continue
                else: prior = None
                sg = signals(D, d, sname, rule, prior)
                if not sg: continue
                k, di, stop, tgt = sg; a = D[(d, sname)]; e = a['o'][k]
                x, why = sim(a, k, di, stop, tgt); sp = abs(e - stop)
                if sp < TICK: continue
                g = (x - e) * di; cst = COST + (SLIP if why == 'stop' else 0.0)
                T.append(dict(d=d, k=k, di=di, sp=sp, tp=abs(tgt - e), atr=ATR[d],
                              r_real=(g - cst) / sp, r_today=g / sp - cst / (sp * 307.0 / ATR[d]), why=why))
            # twins: a random OTHER session of the same year, same minute, direction, stop / target in ATR units (real-cost view)
            tw = np.zeros((NTWIN, len(T)))
            for j, t in enumerate(T):
                pool = [x for x in by_year[t['d'] // 10000] if x != t['d'] and x in ATR and (x, sname) in D and not np.isnan(D[(x, sname)]['o'][t['k']])]
                if not pool: tw[:, j] = np.nan; continue
                for z in range(NTWIN):
                    x = pool[rng.integers(len(pool))]; a = D[(x, sname)]; e = a['o'][t['k']]
                    sp = t['sp'] / t['atr'] * ATR[x]; tpd = t['tp'] / t['atr'] * ATR[x]
                    xp, why = sim(a, t['k'], t['di'], e - t['di'] * sp, e + t['di'] * tpd)
                    tw[z, j] = ((xp - e) * t['di'] - COST - (SLIP if why == 'stop' else 0.0)) / sp
            res[(sname, rule)] = (T, tw)
    return res

def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')
if __name__ == '__main__':
    OUT = {}
    for sym in ('NQ', 'ES'):
        D = load(sym); ATR = atr_series(D); OUT[sym] = run(sym, D, ATR)
        print(f'##### {sym}')
        for (sname, rule), (T, tw) in OUT[sym].items():
            print(f'== {sname} {rule}: {len(T)} trades, {sum(t["why"] == "target" for t in T)} targets / {sum(t["why"] == "stop" for t in T)} stops / '
                  f'{sum(t["why"] == "time" for t in T)} time exits')
            for g, lo, hi in ERAS:
                a = [t['r_real'] for t in T if lo <= t['d'] <= hi]; b = [t['r_today'] for t in T if lo <= t['d'] <= hi]
                if a: print(f'   {g}: real cost {st.mean(a):+.3f} R (t {tstat(a):+.1f})  today scale {st.mean(b):+.3f} R  n {len(a)}')
            a = [t['r_real'] for t in T]; b = [t['r_today'] for t in T]
            twm = np.nanmean(tw, axis=1); ok = ~np.isnan(tw).all(axis=0)
            rule_mean = st.mean(np.array(a)[ok]) if ok.any() else float('nan')
            p = float(np.mean(twm >= rule_mean)); diff = rule_mean - float(np.mean(twm))
            print(f'   pooled: real {st.mean(a):+.3f} (t {tstat(a):+.1f})  today {st.mean(b):+.3f} (t {tstat(b):+.1f})  | random twins mean {np.mean(twm):+.3f} '
                  f'→ rule − twin {diff:+.3f} R, one-sided p {p:.4f}')
            OUT[sym][(sname, rule)] = (T, tw, diff, p)
    print('\nVERDICTS (NQ decides; ES must have the same sign 2019-26, real cost)')
    for key in OUT['NQ']:
        T, tw, diff, p = OUT['NQ'][key]
        eras_ok = all((lambda a, b: a and b and st.mean(a) > 0 and st.mean(b) > 0)(
            [t['r_real'] for t in T if lo <= t['d'] <= hi], [t['r_today'] for t in T if lo <= t['d'] <= hi]) for _, lo, hi in ERAS)
        tt = min(tstat([t['r_real'] for t in T]), tstat([t['r_today'] for t in T]))
        TE = OUT['ES'][key][0]; es = [t['r_real'] for t in TE if t['d'] >= 20190101]
        ok = eras_ok and tt >= 3 and diff >= 0.10 and p <= PCRIT and es and st.mean(es) > 0
        print(f'  {key[0]:6} {key[1]}: eras>0 both costs {eras_ok}, pooled t (stricter) {tt:+.1f}, rule−twin {diff:+.3f} p {p:.4f}, '
              f'ES 2019-26 {st.mean(es) if es else float("nan"):+.3f} → {"PASS" if ok else "FAIL"}')
