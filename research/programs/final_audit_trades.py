#!/usr/bin/env python3
"""final_audit_trades.py — research/preregistered/2026-11-04_final_audit.md, checks B (trades vs raw bars), C (look-ahead) and
D (cost, two views). Read-only. Independent of edge_lab: it re-implements, from the documented rules only (edge_lab.hpp header +
bars.hpp day facts), the trading days, the prior-14-session ATR, every entry decision and the exit path, straight from the 1-minute
cache CSV, and compares each walk-forward trade the readiness run wrote.

B: per trade — the date is an ok day in the cache; the entry bar exists; the ATR written = our prior-14 RTH-range mean; stop_pts =
   the variant's stop × ATR; re-simulating the exit path from open[entry] (stop first inside a bar, a bar opening through the stop
   / target fills at its open, flat = open of the first bar ≥ 15:55, else the day's last close) gives the same exit bar, gross,
   MAE and MFE; the exit price (entry ± gross) lies inside the exit bar's range.
C: per trade — the variant's entry rule, evaluated on bars TRUNCATED at the entry bar (later bars do not exist for the code: price =
   open of the entry bar, everything else from earlier bars / prior days), fires at that bar with the trade's direction, and no
   earlier decision point of that day fires (the trade is the day's first). All trades, not a 200 sample (a superset).
D: net per trade (a) as scored = gross × ATR_today / atr − cost − stop slip; (b) at the trade's own price = gross − cost − stop slip
   (points and bps of the entry price), by era.
Run from the repo root:  python3 research/programs/final_audit_trades.py > research/programs/out/final_audit_trades.txt
"""
import bisect, csv, datetime as dt, json, math, sys
import numpy as np, pandas as pd

ROOT = '.'
LEGS = [  # name, market, wf_trades, spec, kind
    ('pdm_mom', 'NQ', 'data/readiness/all/reports/pdm_mom__full.wf_trades.csv', 'data/readiness/all/specs/pdm_mom.json', 'pdm_mom'),
    ('pdm_gap', 'NQ', 'data/readiness/all/reports/pdm_gap__full.wf_trades.csv', 'data/readiness/all/specs/pdm_gap.json', 'pdm_gap'),
    ('so_cascade', 'NQ', 'data/readiness/reports/so_cascade__full.wf_trades.csv', 'data/readiness/specs/so_cascade.json', 'cascade'),
    ('weak_day_long', 'NQ', 'data/readiness/reports/weak_day_long__full.wf_trades.csv', 'data/readiness/specs/weak_day_long.json', 'weak'),
    ('gap_retest_0.75R', 'NQ', 'data/readiness/all/reports/hw_gap_or_retest_rr075_s1__full.wf_trades.csv',
     'data/readiness/all/specs/hw_gap_or_retest_rr075_s1.json', 'gor'),
    ('monday_long', 'NQ', 'data/readiness/reports/monday_long__full.wf_trades.csv', 'data/readiness/specs/monday_long.json', 'monday'),
    ('es_cascade', 'ES', 'data/readiness/reports/es_cascade__full.wf_trades.csv', 'data/readiness/specs/es_cascade.json', 'cascade'),
]
COST = {'NQ': dict(today=307.0, cost=1.36, slip=0.5), 'ES': dict(today=55.4, cost=0.5, slip=0.0)}   # prereg D; ES = readiness flat 0.5

def tday(wall_min): return (wall_min - 1080 + 1440) % 1440
RTH_OPEN, RTH_CLOSE, DAY_END = 930, 1320, 1380

def ymd_of(ep): d = dt.datetime.utcfromtimestamp(int(ep)); return d.year * 10000 + d.month * 100 + d.day
def to_date(y): return dt.date(y // 10000, y // 100 % 100, y % 100)
def dow(y): return (to_date(y).weekday() + 1) % 7          # 0 = Sunday … 1 = Monday

def roll_dates():
    out = []
    for y in range(2009, 2029):
        for m in (3, 6, 9, 12):
            d = dt.date(y, m, 15)
            while d.weekday() != 4: d += dt.timedelta(days=1)
            out.append(d - dt.timedelta(days=8))
    return out
ROLLS = roll_dates()
def rollwin(y):
    d = to_date(y)
    return any(r - dt.timedelta(days=3) <= d <= r + dt.timedelta(days=6) for r in ROLLS)

class Mkt:
    def __init__(self, sym):
        a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(float)
        self.t = a[:, 0].astype(np.int64); self.o, self.h, self.l, self.c, self.v = a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5]
        assert np.all(np.diff(self.t) > 0), 'cache not strictly increasing'
        self.idx = {int(x): i for i, x in enumerate(self.t)}
        self.tm = tday((self.t % 86400) // 60).astype(np.int64)
        keep = self.tm < DAY_END
        date = pd.to_datetime(self.t + 6 * 3600, unit='s'); dnum = (date.year * 10000 + date.month * 100 + date.day).to_numpy()
        self.days = {}            # date → dict
        order = []
        kept = np.nonzero(keep)[0]
        # consecutive kept bars with the same date form one trading day (b0 … b1 exclusive over the full array)
        brk = np.nonzero(np.diff(dnum[kept]) != 0)[0]
        starts = np.r_[0, brk + 1]; ends = np.r_[brk + 1, len(kept)]
        for s_, e_ in zip(starts, ends):
            b0, b1 = int(kept[s_]), int(kept[e_ - 1]) + 1
            dd = int(dnum[b0])
            seg = np.arange(b0, b1); seg = seg[keep[seg]]
            tms = self.tm[seg]
            r0 = seg[np.argmax(tms >= RTH_OPEN)] if np.any(tms >= RTH_OPEN) else -1
            r1 = seg[np.argmax(tms >= RTH_CLOSE)] if np.any(tms >= RTH_CLOSE) else b1
            D = dict(date=dd, b0=b0, b1=b1, rth0=int(r0), rth1=int(r1), ok=False)
            if r0 >= 0:
                n = r1 - r0
                D['ok'] = n >= 350 and self.tm[r0] == RTH_OPEN
                D.update(ro=self.o[r0], rh=self.h[r0:r1].max(), rl=self.l[r0:r1].min(), rc=self.c[r1 - 1])
            self.days[dd] = D; order.append(dd)
        ranges, prev = [], None
        for dd in order:
            D = self.days[dd]
            if prev is not None:
                if (to_date(dd) - to_date(prev)).days > 7: ranges = []
                else:
                    P = self.days[prev]; D['pc'] = P['rc']
                    D['pibs'] = (P['rc'] - P['rl']) / (P['rh'] - P['rl']) if P['rh'] > P['rl'] else float('nan')
            D['atr'] = sum(ranges[-14:]) / 14 if len(ranges) >= 14 else float('nan')
            if D['ok']: ranges.append(D['rh'] - D['rl']); prev = dd
        self.order = order

    def first_bar_at(self, D, tmin, frm=None):
        lo = D['b0'] if frm is None else max(frm, D['b0'])
        seg = np.arange(lo, D['b1'])
        hit = np.nonzero((self.tm[seg] >= tmin) & (self.tm[seg] < DAY_END))[0]
        return int(seg[hit[0]]) if len(hit) else D['b1']

VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    m, d, y = r['DATE'].split('/'); VIX[to_date(int(y + m + d))] = float(r['CLOSE'])
VKEYS = sorted(VIX)
def vix_before(y):
    d = to_date(y); k = bisect.bisect_left(VKEYS, d) - 1
    if k < 0 or (d - VKEYS[k]).days > 5: return float('nan')
    return VIX[VKEYS[k]]

def grid(params):            # nlohmann::json objects iterate keys sorted; the first key is the outer loop
    keys = sorted(params); out = [{}]
    for k in keys: out = [dict(b, **{k: v}) for b in out for v in params[k]]
    return out

def simulate(M, e, d, stop, tgt, flat, b1):
    o, h, l, c = M.o, M.h, M.l, M.c; P = o[e]
    sp = P - d * stop if stop > 0 else None; tp = P + d * tgt if tgt > 0 else None
    mae = mfe = 0.0
    for k in range(e, flat):
        adv = (l[k] - P) if d > 0 else (P - h[k]); fav = (h[k] - P) if d > 0 else (P - l[k])
        if sp is not None:
            if k > e and (o[k] <= sp if d > 0 else o[k] >= sp): x = d * (o[k] - P); return k, x, min(mae, x), mfe
            if (l[k] <= sp if d > 0 else h[k] >= sp): return k, -stop, -stop, max(mfe, fav)
        if tp is not None:
            if k > e and (o[k] >= tp if d > 0 else o[k] <= tp): x = d * (o[k] - P); return k, x, mae, max(mfe, x)
            if (h[k] >= tp if d > 0 else l[k] <= tp): return k, tgt, min(mae, adv), tgt
        mae = min(mae, adv); mfe = max(mfe, fav)
    if flat < b1: return flat, d * (o[flat] - P), mae, mfe
    return b1 - 1, d * (c[b1 - 1] - P), mae, mfe

# ── decision rules on TRUNCATED data: every function below receives only arrays [0 … i] (i = entry bar; price = open[i]) ──
def band_of(px, ro, hod, lod):
    r = abs(px - ro) / max(hod - lod, 1.0)
    return 0 if r < 0.30 else (1 if r < 0.55 else 2)

def pdm_decide(kind, T, o, h, l, c, v, t, D, i):
    if (t[i] % 86400) // 60 != T: return 0
    r0 = D['rth0']; ro = D['ro']; px = o[i]
    if i <= r0: return 0
    hod, lod = h[r0:i].max(), l[r0:i].min()
    tpx = (h[r0:i] + l[r0:i] + c[r0:i]) / 3; vv = v[r0:i]
    vwap = (tpx * vv).sum() / vv.sum() if vv.sum() > 0 else float('nan')
    if kind == 'pdm_mom':
        if i < 46: return 0
        cc = c[i - 46:i]                                      # closes of bars i-46 … i-1
        path = np.abs(np.diff(cc)).sum(); er = abs(cc[-1] - cc[0]) / path if path > 0 else 0.0
        m = cc[-1] - cc[0]
        dr = (1 if er >= 0.3 else 0) * np.sign(m) * (1 if m * (px - vwap) > 0 else 0) * (1 if m * (px - ro) > 0 else 0)
    else:
        if rollwin(D['date']) or not (D['atr'] > 0): return 0
        g = (ro - D['pc']) / D['atr']
        dr = np.sign(g) if abs(g) >= 0.1 else 0
    return int(dr), band_of(px, ro, hod, lod), int(np.sign(px - ro))

def last5(t, o, h, l, c, i):        # the last 5-minute bucket COMPLETED before bar i (bar i opens a new bucket)
    b = t[i - 1] // 300; j = i - 1
    while j - 1 >= 0 and t[j - 1] // 300 == b: j -= 1
    return h[j:i].max(), l[j:i].min(), c[i - 1]

def main():
    mk = {}
    rows_d = []
    print('# final_audit_trades — checks B / C / D (research/preregistered/2026-11-04_final_audit.md)\n')
    for name, sym, path, spath, kind in LEGS:
        if sym not in mk: mk[sym] = Mkt(sym)
        M = mk[sym]; spec = json.load(open(spath)); G = grid(spec['params'])
        flat_t = tday(int(spec['flat'][:2]) * 60 + int(spec['flat'][3:]))
        T = list(csv.DictReader(open(path)))
        cnt = dict(n=len(T), date_ok=0, entry_bar=0, atr=0, stop=0, path=0, exit_in_bar=0, B_all=0, C_ok=0)
        bad = {}
        def flag(cls, r):
            bad.setdefault(cls, []).append(r['date'])
        Dview = []
        for r in T:
            y = int(r['date']); D = M.days.get(y); okB = True
            if D is None or not D['ok'] or not (D['atr'] > 0): flag('date not an ok day with ATR', r); okB = False; continue
            cnt['date_ok'] += 1
            e = M.idx.get(int(r['entry_epoch'])); x = M.idx.get(int(r['exit_epoch']))
            if e is None or x is None or not (D['b0'] <= e < D['b1']): flag('entry/exit bar missing', r); continue
            cnt['entry_bar'] += 1
            atr_f = float(r['atr'])
            if abs(atr_f - D['atr']) <= 1e-4 * max(1, D['atr']): cnt['atr'] += 1
            else: flag(f'ATR differs', r); okB = False
            p = G[int(r['var'])]; d = int(r['dir'])
            atr = D['atr']
            if kind in ('pdm_mom', 'pdm_gap'): stop, rr = 0.25 * atr, 2.0
            elif kind == 'cascade': stop, rr = p['stopk'] * atr, p['rr']
            elif kind == 'gor': stop, rr = p['stopk'] * atr, 0.75
            elif kind == 'weak': stop, rr = 0.0, 0.0
            else: stop, rr = p['stopk'] * atr, 0.0
            tgt = rr * stop if stop > 0 else 0.0
            if abs(float(r['stop_pts']) - stop) <= 1e-3 * max(1, stop): cnt['stop'] += 1
            else: flag('stop_pts ≠ variant stop × ATR', r); okB = False
            fl = M.first_bar_at(D, flat_t)
            xk, g, mae, mfe = simulate(M, e, d, stop, tgt, fl, D['b1'])
            gf, maef, mfef = float(r['gross_pts']), float(r['mae']), float(r['mfe'])
            tol = lambda a, b: abs(a - b) <= 2e-3 * max(1.0, abs(b))
            if xk == x and tol(g, gf) and tol(mae, maef) and tol(mfe, mfef): cnt['path'] += 1
            else: flag('exit path differs', r); okB = False
            xp = M.o[e] + d * gf
            if M.l[x] - 1e-6 <= xp <= M.h[x] + 1e-6 or (x == D['b1'] - 1 and abs(xp - M.c[x]) < 1e-6): cnt['exit_in_bar'] += 1
            else: flag('exit price outside the exit bar', r); okB = False
            if okB: cnt['B_all'] += 1
            # ── C: decision on data truncated at bar e
            o, h, l, c, v, t = M.o[:e + 1], M.h[:e + 1], M.l[:e + 1], M.c[:e + 1], M.v[:e + 1], M.t[:e + 1]
            fires = False
            if kind in ('pdm_mom', 'pdm_gap'):
                res = pdm_decide(kind, p['T'], o, h, l, c, v, t, D, e)
                if res:
                    dr, b, sgn = res
                    fires = dr != 0 and b == p['b'] and sgn == p['s'] * dr and dr == d
                ok_first = True     # t == T admits one bar per day
            elif kind == 'cascade':
                ats = [tday(590), tday(630), tday(660), tday(690)]; ks = [p['k1'], p['k2'], p['k2'], p['k2']]
                ok_first = True; fires = False
                for a_, k_ in zip(ats, ks):
                    i = M.first_bar_at(D, a_)
                    if i >= D['b1'] or M.tm[i] > a_ + 5: continue
                    if i > e: break
                    px = M.o[i]; hit = abs(px - D['ro']) > k_ * atr and np.sign(px - D['ro']) != 0
                    if i < e and hit: ok_first = False
                    if i == e: fires = hit and int(np.sign(px - D['ro'])) == d
            elif kind == 'weak':
                i = M.first_bar_at(D, RTH_OPEN); vx = vix_before(y)
                fires = i == e and D.get('pibs', float('nan')) <= p['x'] and (vx >= p['v']) and d == 1; ok_first = True
            elif kind == 'monday':
                i = M.first_bar_at(D, RTH_OPEN)
                fires = i == e and dow(y) == 1 and not rollwin(y) and d == 1; ok_first = True
            elif kind == 'gor':
                w0 = M.first_bar_at(D, tday(575)); ok_first = True; fires = False
                gap = (D['ro'] - D['pc']) / atr
                rng = slice(D['rth0'], D['rth0']); r0 = D['rth0']
                end15 = RTH_OPEN + 15
                orb = np.nonzero((M.tm[r0:e + 1] >= RTH_OPEN) & (M.tm[r0:e + 1] < end15))[0] + r0
                for i in range(w0, e + 1):
                    if M.tm[i] > tday(840): break
                    if (M.t[i] // 60) % 5 != 0: continue
                    if M.tm[i] < end15 or len(orb) == 0: hit = False
                    else:
                        hi15, lo15 = M.h[orb].max(), M.l[orb].min()
                        H5, L5, C5 = last5(t, o, h, l, c, i)
                        hit = (not rollwin(y)) and abs(gap) >= 0.1 and ((gap > 0 and L5 <= hi15 and C5 > hi15) or (gap < 0 and H5 >= lo15 and C5 < lo15))
                    if i < e and hit: ok_first = False
                    if i == e: fires = hit and int(np.sign(gap)) == d
            if fires and ok_first: cnt['C_ok'] += 1
            else: flag('C: decision does not hold on truncated data' if not fires else 'C: an earlier decision point fired', r)
            # ── D
            cc = COST[sym]; stopped = stop > 0 and gf <= -0.98 * float(r['stop_pts'])
            sl = cc['slip'] if stopped else 0.0
            a_ = gf * cc['today'] / atr - cc['cost'] - sl
            b_ = gf - cc['cost'] - sl
            Dview.append((y, a_, b_, 1e4 * b_ / M.o[e]))
        n = cnt['n']
        print(f"== {name} ({sym})  n {n}")
        print(f"   B: ok day {cnt['date_ok']}  bars found {cnt['entry_bar']}  ATR match {cnt['atr']}  stop match {cnt['stop']}  "
              f"exit path match {cnt['path']}  exit px in bar {cnt['exit_in_bar']}  → all-B consistent {cnt['B_all']} ({100*cnt['B_all']/max(1,n):.2f} %)")
        print(f"   C: decision holds on truncated data and is the day's first: {cnt['C_ok']} / {n}")
        for k, ds in bad.items(): print(f"   mismatch [{k}]: {len(ds)}  e.g. {', '.join(sorted(set(ds))[:6])}")
        for era, lo, hi in (('2011-18', 0, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20991231)):
            S = [z for z in Dview if lo <= z[0] <= hi]
            if not S: continue
            def st(col):
                x = np.array([z[col] for z in S]); m = x.mean(); s = x.std(ddof=1) if len(x) > 1 else 0
                return m, (m / (s / math.sqrt(len(x))) if s > 0 else 0)
            (am, at_), (bm, bt), (pm, pt) = st(1), st(2), st(3)
            print(f"   D {era}: n {len(S):4d}  (a) as scored {am:+7.2f} pts t {at_:+5.2f} | (b) own price {bm:+7.2f} pts t {bt:+5.2f} = {pm:+6.2f} bps")
            rows_d.append((name, era, len(S), am, at_, bm, bt, pm))
        print(flush=True)
    return rows_d

if __name__ == '__main__':
    main()
