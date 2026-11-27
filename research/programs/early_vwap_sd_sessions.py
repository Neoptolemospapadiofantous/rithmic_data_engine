#!/usr/bin/env python3
"""early_vwap_sd_sessions.py — 2026-11-19, addendum of research/preregistered/2026-11-19_early_vwap_sd.md. Read-only.
The SD width 15 minutes into EACH session (VWAP anchored at that session's start), classed narrow / middle / wide, against what
the rest of that session does: range, continuation, and the first ±1 SD band break traded with it and against it."""
import math, collections, datetime as dt, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
ERAS = (('2010-18', 0, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 99999999))
# tday_min = minutes since 18:00 ET: 21:30 = 210, 03:00 = 540, 07:00 = 780, 08:30 = 870, 09:30 = 930, 12:00 = 1080, 15:00 = 1260, 15:55 = 1315
SESS = (('Asia 18:00', 0, 540), ('China/HK 21:30', 210, 540), ('London 03:00', 540, 930), ('pre-mkt 07:00', 780, 930),
        ('08:30', 870, 930), ('NY 09:30', 930, 1315), ('midday 12:00', 1080, 1315), ('last hour 15:00', 1260, 1315))

def load(sym):
    f = f'{ROOT}/data/edge_lab/cache/{sym}.csv'
    import pandas as pd
    return pd.read_csv(f, header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(dtype=float)

def tstat(v):
    v = np.asarray(v, float)
    return v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 and v.std(ddof=1) > 0 else float('nan')
mean = lambda v: float(np.mean(v)) if len(v) else float('nan')
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))

def trading_days(sym):
    a = load(sym); t = a[:, 0].astype(np.int64) + 21600          # shift so the trading day starts at 18:00 ET
    day = t // 86400; tm = (t % 86400) // 60
    order = np.lexsort((tm, day)); a, day, tm = a[order], day[order], tm[order]
    cuts = np.nonzero(np.diff(day))[0] + 1
    out = []
    for seg_a, seg_tm, d in zip(np.split(a, cuts), np.split(tm, cuts), np.split(day, cuts)):
        full = np.full((1320, 5), np.nan); ok = seg_tm < 1320
        full[seg_tm[ok]] = seg_a[ok, 1:6]
        out.append((ymd(d[0]), full))                              # labelled by the calendar date the session ENDS on
    return out

def window(full, a, b):
    """One session's bars with the VWAP and SD anchored at its start; None when its first 31 minutes are too thin."""
    w = full[a:b + 1]
    if len(w) < 32 or np.sum(~np.isnan(w[:31, 3])) < 25 or np.isnan(w[0, 3]) or np.isnan(w[15, 3]): return None
    o, h, l, c, v = (w[:, k].copy() for k in range(5))
    for i in range(1, len(c)):                                     # a minute with no print carries the last close, no volume
        if np.isnan(c[i]): c[i] = c[i - 1]; h[i] = c[i]; l[i] = c[i]; o[i] = c[i]; v[i] = 0.0
    tp = (h + l + c) / 3; cv = np.cumsum(v); safe = np.where(cv > 0, cv, 1)
    vwap = np.where(cv > 0, np.cumsum(tp * v) / safe, c)
    sd = np.sqrt(np.clip(np.where(cv > 0, np.cumsum(tp * tp * v) / safe - vwap * vwap, 0), 0, None))
    return dict(o=o, h=h, l=l, c=c, vwap=vwap, sd=sd, rng=float(h.max() - l.min()))

def first_break(S):
    for i in range(16, min(31, len(S['c']) - 2)):   # from minute 16: the class (SD at minute 15) is fixed before any entry
        if S['sd'][i] <= 0: continue
        if S['c'][i] > S['vwap'][i] + S['sd'][i] and S['c'][i - 1] <= S['vwap'][i - 1] + S['sd'][i - 1]: return i, 1
        if S['c'][i] < S['vwap'][i] - S['sd'][i] and S['c'][i - 1] >= S['vwap'][i - 1] - S['sd'][i - 1]: return i, -1
    return None

def trade(S, i, dirn, s, kind):
    """'w' with the break: stop 1.5 s, no target; 'f' fade: stop 1 s, target 1 s. Out 90 minutes after the session start or at its end."""
    entry = S['c'][i]; stop = entry - dirn * s * (1.5 if kind == 'w' else 1.0); tgt = entry + dirn * s
    end = min(90, len(S['c']) - 1); last = entry
    for j in range(i + 1, end + 1):
        h, l = S['h'][j], S['l'][j]; last = S['c'][j]
        if (l <= stop) if dirn > 0 else (h >= stop): return dirn * (stop - entry)
        if kind == 'f' and ((h >= tgt) if dirn > 0 else (l <= tgt)): return dirn * (tgt - entry)
    return dirn * (last - entry)

def run(sym, cost, floor):
    days = trading_days(sym); rng = np.random.default_rng(20261119); res = {}
    print(f'\n################ {sym}: {len(days)} trading days {days[0][0]} → {days[-1][0]}; trades after {cost} pt cost ################')
    for name, a, b in SESS:
        W = [(y, window(full, a, b)) for y, full in days]
        W = [(y, S) for y, S in W if S]
        rows = []
        for n, (y, S) in enumerate(W):
            if n < 264: continue
            norm = np.mean([W[m][1]['rng'] for m in range(n - 14, n)])
            w = S['sd'][15] / norm if norm > 0 else np.nan
            rows.append([y, n, w, norm])
        ws = np.array([r[2] for r in rows])
        cls = {}
        for k, (y, n, w, norm) in enumerate(rows):
            if k < 250 or np.isnan(w): continue
            r = np.mean(ws[k - 250:k] < w); cls[n] = (0 if r < 1 / 3 else 2 if r > 2 / 3 else 1, norm)
        pool = {t: [n for n, (c, _) in cls.items() if c == t] for t in range(3)}
        out = []
        for n, (ter, norm) in cls.items():
            y, S = W[n]; c15, o, close = S['c'][15], S['o'][0], S['c'][-1]
            rest = (S['h'][16:].max() - S['l'][16:].min()) / norm
            cont = np.sign(c15 - o) * (close - c15)
            tw = tf = dw = df = np.nan
            fb = first_break(S)
            if fb:
                i, br = fb; s = max(S['sd'][i], floor)
                tw = trade(S, i, br, s, 'w') - cost; tf = trade(S, i, -br, s, 'f') - cost
                tws, tfs = [], []
                for m in rng.choice(pool[ter], min(8, len(pool[ter])), replace=False):
                    if m == n or len(tws) == 5: continue
                    T = W[int(m)][1]
                    if i + 1 >= len(T['c']): continue
                    st = max(T['sd'][i], floor); tws.append(trade(T, i, br, st, 'w') - cost); tfs.append(trade(T, i, -br, st, 'f') - cost)
                if tws: dw = tw - mean(tws); df = tf - mean(tfs)
            out.append((y, ter, rest, cont, tw, tf, dw, df))
        print(f'\n--- {name} ({len(out)} sessions classed) ---')
        names = ('narrow', 'middle', 'wide')
        for label, col, dcol in (('range ÷ normal', 2, None), ('continuation pts', 3, None), ('WITH break pts', 4, 6), ('FADE break pts', 5, 7)):
            for ter in range(3):
                cells = []
                for _, lo, hi in ERAS:
                    v = [r[col] for r in out if r[1] == ter and lo <= r[0] <= hi and not np.isnan(r[col])]
                    cells.append(f'n{len(v):5d} {mean(v):+7.2f} t{tstat(v):+5.1f}')
                fit = [r[col] for r in out if r[1] == ter and r[0] <= 20241231 and not np.isnan(r[col])]
                extra = ''
                if dcol is not None:
                    d = [r[dcol] for r in out if r[1] == ter and r[0] <= 20241231 and not np.isnan(r[dcol])]
                    extra = f' | vs twins {mean(d):+6.2f} t{tstat(d):+5.1f}'
                print(f'{label:16} {names[ter]:7} | ' + ' | '.join(cells) + f' | 2010-24 {mean(fit):+7.2f} t{tstat(fit):+5.1f}{extra}')
                if col != 2:
                    e = [mean([r[col] for r in out if r[1] == ter and lo <= r[0] <= hi and not np.isnan(r[col])]) for _, lo, hi in ERAS]
                    d = [r[dcol] for r in out if r[1] == ter and r[0] <= 20241231 and not np.isnan(r[dcol])] if dcol is not None else None
                    res[(name, label, names[ter])] = dict(n=len(fit), m=mean(fit), t=tstat(fit), eras=e, td=tstat(d) if d else None)
    return res

if __name__ == '__main__':
    R = {'NQ': run('NQ', 0.25, 2.0), 'ES': run('ES', 0.10, 2.0)}
    print('\n=== Verdict (n ≥ 150, |t| ≥ 3 over 2010-24, same sign in both fit eras, in 2025-26 and on ES; trades also beat twins, t ≥ 2) ===')
    hits = 0
    for key, r in R['NQ'].items():
        e = R['ES'].get(key)
        if not e or r['n'] < 150 or math.isnan(r['t']) or abs(r['t']) < 3: continue
        sg = np.sign(r['m'])
        same = all(np.sign(x) == sg for x in r['eras']) and np.sign(e['m']) == sg and all(np.sign(x) == sg for x in e['eras'][:2])
        twin = r['td'] is None or (r['td'] * sg >= 2)
        trade_ok = key[1] == 'continuation pts' or sg > 0          # a trade cell must be net positive to be a candidate
        tag = 'CANDIDATE' if same and twin and trade_ok else ('consistent loser (do the opposite is NOT implied: costs are paid twice)' if same and sg < 0 else 'no')
        if tag == 'CANDIDATE': hits += 1
        print(f"{key[0]:16} {key[1]:16} {key[2]:7} NQ {r['m']:+.2f} t{r['t']:+.1f} eras {'/'.join(f'{x:+.2f}' for x in r['eras'])} ES {e['m']:+.2f} t{e['t']:+.1f} twins t {r['td'] if r['td'] is None else round(r['td'], 1)} → {tag}")
    print(f'candidates: {hits}')
