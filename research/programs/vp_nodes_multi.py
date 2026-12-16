#!/usr/bin/env python3
"""vp_nodes_multi.py — research/preregistered/2026-12-15_vp_nodes_multi.md. Read-only research. → out/vp_nodes_multi.txt
First-touch entries (fade and through) at yesterday's volume-profile nodes and the overnight POC on ES, RTY, ZN, HG, against a placebo level."""
import datetime as dtm, glob, math, os
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{ROOT}/research/programs/out/vp_nodes_multi.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def ymd(days): t = dtm.date(1970, 1, 1) + dtm.timedelta(days=int(days)); return t.year * 10000 + t.month * 100 + t.day
# market: (source, tick, cost in points = $5 per contract)
MK = {'ES': ('cache', 0.25, 0.10), 'RTY': ('rty_1m', 0.10, 0.10), 'ZN': ('zn_1m', 1 / 64, 0.005), 'HG': ('hg_1m', 0.0005, 0.0002)}
PP = ((20110101, 20181231), (20190101, 20241231), (20250101, 20261231))
NAMES = ('POC', 'VAH', 'VAL', 'HVN', 'LVN', 'ONPOC', 'PLACEBO')

def load(mk):
    src = MK[mk][0]
    if src == 'cache':
        A = np.loadtxt(f'{DB}/edge_lab_live/cache/{mk}.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
        return A[:, 0].astype(np.int64), A[:, 1], A[:, 2], A[:, 3], A[:, 4], A[:, 5], np.zeros(len(A), np.int64)
    z = pd.read_csv(glob.glob(f'{DB}/{src}/*.csv.zst')[0], usecols=['ts_event', 'instrument_id', 'open', 'high', 'low', 'close', 'volume'])
    t = pd.to_datetime(z.ts_event, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
    z['ep'] = (t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)
    z = z.sort_values('ep').drop_duplicates('ep')
    return (z.ep.to_numpy(np.int64), z.open.to_numpy(float), z.high.to_numpy(float), z.low.to_numpy(float), z.close.to_numpy(float),
            z.volume.to_numpy(float), z.instrument_id.to_numpy(np.int64))

def run(mk, seed):
    tick, cost = MK[mk][1], MK[mk][2]
    EP, O, H, L, C, V, IID = load(mk); TOD = EP % 86400; DAY = EP // 86400
    def hist(i0, i1, b):
        if i1 - i0 < 30 or V[i0:i1].sum() <= 0: return None
        lo, hi, v = L[i0:i1], H[i0:i1], V[i0:i1]; base = lo.min()
        a = np.floor((lo - base) / b).astype(np.int64); z = np.floor((hi - base) / b).astype(np.int64); n = int(z.max()) + 1
        d = np.zeros(n + 1); per = v / (z - a + 1); np.add.at(d, a, per); np.add.at(d, z + 1, -per)
        return base, np.cumsum(d)[:n]
    def nodes(i0, i1, b, ref):
        r = hist(i0, i1, b)
        if r is None: return None
        base, h = r; n = len(h); p = int(h.argmax()); l = q = p; got = h[p]; need = 0.70 * h.sum()
        while got < need and (l > 0 or q < n - 1):
            left = h[l - 1] if l > 0 else -1.0; right = h[q + 1] if q < n - 1 else -1.0
            if right > left: q += 1; got += right
            else: l -= 1; got += left
        px = lambda k: base + (k + 0.5) * b
        out = dict(POC=px(p), VAL=base + l * b, VAH=base + (q + 1) * b); mean = h[l:q + 1].mean(); hv, lv = [], []
        for k in range(2, n - 2):
            w = h[k - 2:k + 3]
            if h[k] == w.max() and h[k] >= 1.5 * mean and abs(k - p) >= 4: hv.append(px(k))
            if l <= k <= q and h[k] == w.min() and h[k] <= 0.4 * mean: lv.append(px(k))
        if hv: out['HVN'] = min(hv, key=lambda x: abs(x - ref))
        if lv: out['LVN'] = min(lv, key=lambda x: abs(x - ref))
        return out
    rth = (TOD >= 34200) & (TOD < 57600); idx = np.flatnonzero(rth)
    st = np.flatnonzero(np.diff(DAY[idx], prepend=-1) != 0); bounds = list(zip(idx[st], np.append(idx[st[1:] - 1], idx[-1]) + 1))
    S = []
    for i0, i1 in bounds:
        if i1 - i0 < 300 or TOD[i0] != 34200: continue
        S.append(dict(d=ymd(DAY[i0]), eday=int(DAY[i0]), i0=i0, i1=i1, close=C[i1 - 1], rng=H[i0:i1].max() - L[i0:i1].min(), iid=int(IID[i0])))
    rng = np.random.default_rng(seed)
    for j, s in enumerate(S):
        if j < 15 or any(S[k]['eday'] - S[k - 1]['eday'] > 7 for k in range(j - 13, j + 1)): continue
        p = S[j - 1]
        if p['iid'] != s['iid']: continue
        atr = sum(S[k]['rng'] for k in range(j - 14, j)) / 14; s['atr'] = atr; b = max(tick, 0.02 * atr)
        nd = nodes(p['i0'], p['i1'], b, p['close'])
        if nd is None: continue
        o0 = int(np.searchsorted(EP, EP[s['i0']] - 55800)); on = nodes(o0, s['i0'], b, p['close'])
        if on: nd['ONPOC'] = on['POC']
        while True:
            plc = p['close'] + rng.uniform(-1, 1) * atr
            if all(abs(plc - v) >= 0.05 * atr for v in nd.values()): break
        nd['PLACEBO'] = plc; s['lv'] = nd
    def touch(s, level, through):
        """→ points before cost, stop distance"""
        i0, i1 = s['i0'], s['i1']; atr = s['atr']; stop = 0.20 * atr; tgt = 0.40 * atr
        last = i0 + int(np.searchsorted(TOD[i0:i1], 54000)); end = min(i0 + int(np.searchsorted(TOD[i0:i1], 57300)), i1)
        for i in range(i0 + 1, last):
            pcl = C[i - 1]
            if pcl >= level + 0.05 * atr and L[i] <= level - tick: side = 1
            elif pcl <= level - 0.05 * atr and H[i] >= level + tick: side = -1
            else: continue
            if through: side = -side
            for j in range(i, end):
                if side == 1:
                    if L[j] <= level - stop: return -stop, stop
                    if j > i and H[j] >= level + tgt: return tgt, stop
                else:
                    if H[j] >= level + stop: return -stop, stop
                    if j > i and L[j] <= level - tgt: return tgt, stop
            return side * (C[end - 1] - level), stop
        return None
    RES = {}
    for nm in NAMES:
        for thr in (False, True):
            rows = []
            for s in S:
                lv = s.get('lv')
                if not lv or nm not in lv: continue
                r = touch(s, lv[nm], thr)
                if r is not None: rows.append((s['d'], r[0], r[1]))
            RES[(nm, thr)] = rows
    have = [s for s in S if 'lv' in s]
    return RES, have, tick, cost

def pf(x):
    g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')

say(__doc__.strip().splitlines()[0])
say('R = (points − $5 cost) / stop · PF on R, all years · PF+tick = one more tick of slippage · t = pre-2025 pooled')
npass = 0; real_pos = real_n = plc_pos = plc_n = 0; POOL = {}
for mi, mk in enumerate(MK):
    RES, have, tick, cost = run(mk, 20261215 + mi)
    say(); say(f'== {mk} · sessions with a profile: {len(have)} · {have[0]["d"]} → {have[-1]["d"]} · tick {tick:g} · cost {cost:g} pt')
    say('level   trade   | P1 2011-18 n  meanR | P2 2019-24 n  meanR | P3 2025-26 n  meanR |   PF  PF+tick |    t  | vs placebo P1   P2  | verdict')
    def split(rows, extra=0.0):
        d = np.array([r[0] for r in rows]); R = np.array([(r[1] - cost - extra) / r[2] for r in rows])
        return [R[(d >= a) & (d <= b)] for a, b in PP], R
    for nm in NAMES:
        for thr in (False, True):
            x, R = split(RES[(nm, thr)]); _, R2 = split(RES[(nm, thr)], tick); pl, _ = split(RES[('PLACEBO', thr)])
            m = [float(v.mean()) if len(v) else float('nan') for v in x]
            cnt = [len(x[0]) >= 60, len(x[1]) >= 60, len(x[2]) >= 15]
            pool = np.concatenate(x[:2]); t = float(pool.mean() / (pool.std(ddof=1) / math.sqrt(len(pool)))) if len(pool) > 2 else float('nan')
            p1 = pf(R); p2 = pf(R2); judged = nm != 'PLACEBO'
            if judged: real_n += 1; real_pos += p1 > 1; POOL.setdefault((nm, thr), []).append(R)
            else: plc_n += 1; plc_pos += p1 > 1
            ok = (judged and cnt[2] and (cnt[0] or cnt[1]) and all(m[k] > 0 for k in range(3) if cnt[k]) and p1 > 1 and t >= 3.1
                  and all(m[k] > pl[k].mean() for k in range(2) if cnt[k] and len(pl[k])))
            npass += bool(ok)
            vs = ' '.join(f'{m[k]-pl[k].mean():+.3f}' if len(x[k]) and len(pl[k]) else '   —  ' for k in range(2))
            say(f'{nm:7s} {"THROUGH" if thr else "FADE   "} | {len(x[0]):5d} {m[0]:+.3f} | {len(x[1]):5d} {m[1]:+.3f} | {len(x[2]):5d} {m[2]:+.3f} | {p1:5.2f} {p2:5.2f} | {t:+5.2f} | '
                + (vs if judged else '      —     ') + ' | ' + (('PASS' if ok else 'FAIL') if judged else 'reference'))
say(); say('== the four markets pooled (not judged)')
for (nm, thr), v in POOL.items():
    R = np.concatenate(v); say(f'{nm:7s} {"THROUGH" if thr else "FADE   "} | n {len(R):5d} · mean R {R.mean():+.3f} · PF {pf(R):.2f} · win {100*(R>0).mean():.0f} %')
say(); say(f'cells with PF > 1 after cost: {real_pos} of {real_n} real levels · {plc_pos} of {plc_n} placebo levels')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 48 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
