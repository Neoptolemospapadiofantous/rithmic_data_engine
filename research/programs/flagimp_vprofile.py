#!/usr/bin/env python3
"""flagimp_vprofile.py — research/preregistered/2026-11-08_flagimp_vprofile.md. Read-only.
Volume profile (prior RTH, overnight, developing, LVN, naked POCs) as filters / targets on arm D's 1-minute gap-side wick flag.
Writes research/programs/out/flagimp_vprofile/{report.txt,trades.csv,base.csv,cft1.json}."""
import json, math, os, subprocess, sys
import numpy as np, pandas as pd
from scipy import stats

ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/flagimp_vprofile'
os.makedirs(OUT, exist_ok=True)
TICK = 0.25; COST = 0.25; USD = 20.0
DISC = (20100701, 20191231); CONF = (20200101, 20261231)
LOG = []
def say(s=''):
    print(s); LOG.append(s)

# ---------------------------------------------------------------- baseline trades (arm D, 1m chart only)
cfg = json.load(open(f'{ROOT}/config/lucid50flex_flags_gap_config.json')); cfg['wf_tfs'] = '1'
json.dump(cfg, open(f'{OUT}/cft1.json', 'w'))
env = dict(os.environ, FEAT='1')
for k in ('EXIT_STOP', 'EXIT_TGT', 'EXIT_TIME', 'EXIT_BE', 'SECOND', 'SPLIT_FIRST', 'LADDER', 'ADD'): env.pop(k, None)
csv = subprocess.run([f'{ROOT}/data/flags_forward/wick_flag_replay', f'{OUT}/cft1.json', f'{ROOT}/data/edge_lab/cache', '20100701', '20261107'],
                     env=env, capture_output=True, text=True, check=True).stdout
open(f'{OUT}/base.csv', 'w').write(csv)
COLS = 'date why side hhmm entry stop target units exit pts usd reason tf mm pole_bars flag_bars pole_x_bar pull flag_range wick close_pos pole_up straight vwap_dist risk_x_bar'.split()
T = [dict(zip(COLS, ln.split(','))) for ln in csv.strip().split('\n')]
for t in T:
    t['date'] = int(t['date']); t['dir'] = 1 if t['side'] == 'LONG' else -1
    for k in ('entry', 'stop', 'target', 'exit', 'pts', 'usd'): t[k] = float(t[k])
    for k in ('units', 'mm', 'pole_bars', 'flag_bars'): t[k] = int(t[k])
    hh, mi = t['hhmm'].split(':'); t['emin'] = int(hh) * 60 + int(mi)
    t['R'] = abs(t['entry'] - t['stop']); t['pole'] = abs(t['target'] - t['entry'])
say(f'baseline: {len(T)} trades {T[0]["date"]} → {T[-1]["date"]}')

# ---------------------------------------------------------------- 1m bars
df = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, names=['ep', 'o', 'h', 'l', 'c', 'v', 'bv'])
EP = df.ep.values.astype(np.int64); O, H, L, C, V = (df[k].values.astype(float) for k in 'ohlcv')
MIN = ((EP % 86400) // 60).astype(np.int32)
def ymd_of(ep):
    d = pd.to_datetime(ep, unit='s'); return (d.year * 10000 + d.month * 100 + d.day).values.astype(np.int64)
CAL = ymd_of(EP); TDAY = ymd_of(EP + 6 * 3600)   # 18:00 belongs to the next trade day
rth = (MIN >= 570) & (MIN < 960)
# RTH day index ranges
rd = CAL[rth]; ridx = np.nonzero(rth)[0]
RTH = {}
chg = np.nonzero(np.diff(rd))[0] + 1; starts = np.r_[0, chg]; ends = np.r_[chg, len(rd)]
for s, e in zip(starts, ends): RTH[int(rd[s])] = (int(ridx[s]), int(ridx[e - 1]) + 1)
RDAYS = sorted(RTH)
FULL = [d for d in RDAYS if RTH[d][1] - RTH[d][0] >= 350]
# trade-day start index (first bar with TDAY == d)
td_first = {}
u, fi = np.unique(TDAY, return_index=True)
for a, b in zip(u, fi): td_first[int(a)] = int(b)

ATR = {}
for ln in open(f'{ROOT}/research/programs/inputs_20261106/nq_atr_edge_lab.csv'):
    a, b = ln.strip().split(','); ATR[int(a)] = float(b)
ATRK = sorted(ATR)
def atr_of(d):
    i = np.searchsorted(ATRK, d, side='right') - 1; return ATR[ATRK[max(i, 0)]]

def profile(i0, i1, lvn_k=None):
    h, l, v = H[i0:i1], L[i0:i1], V[i0:i1]; ok = v > 0
    if ok.sum() < 5: return None
    h, l, v = h[ok], l[ok], v[ok]
    t0 = int(round(l.min() / TICK)); n = int(round(h.max() / TICK)) - t0 + 1
    a = np.rint(l / TICK).astype(np.int64) - t0; b = np.rint(h / TICK).astype(np.int64) - t0
    per = v / (b - a + 1); diff = np.zeros(n + 1)
    np.add.at(diff, a, per); np.add.at(diff, b + 1, -per); vol = np.cumsum(diff)[:n]
    poc = int(np.argmax(vol)); lo = hi = poc; tot = vol.sum(); acc = vol[poc]
    while acc < 0.7 * tot and (lo > 0 or hi < n - 1):
        up = vol[hi + 1] if hi < n - 1 else -1; dn = vol[lo - 1] if lo > 0 else -1
        if up >= dn: hi += 1; acc += up
        else: lo -= 1; acc += dn
    P = dict(poc=(t0 + poc) * TICK, val=(t0 + lo) * TICK, vah=(t0 + hi) * TICK, lvn=[])
    if lvn_k:
        k = max(4, int(round(lvn_k)))
        sm = np.convolve(vol, np.ones(k) / k, mode='same'); thr = 0.25 * sm.max(); low = sm < thr
        j = 0
        while j < n:
            if low[j]:
                e = j
                while e + 1 < n and low[e + 1]: e += 1
                if j > 0 and e < n - 1: P['lvn'].append(((t0 + j) * TICK, (t0 + e) * TICK))
                j = e + 1
            else: j += 1
    return P

PDP = {}   # profile of each full RTH day
def pd_prof(d):
    if d not in PDP:
        i0, i1 = RTH[d]; PDP[d] = profile(i0, i1, lvn_k=0.03 * atr_of(d) / TICK)
    return PDP[d]

# ---------------------------------------------------------------- per-trade context
for t in T:
    d = t['date']; t['atr'] = atr_of(d)
    j = np.searchsorted(FULL, d) - 1; p1 = FULL[j]
    t['PD'] = pd_prof(p1)
    i0 = td_first.get(d); r0 = RTH[d][0]
    t['ON'] = profile(i0, r0) if i0 is not None and r0 - i0 > 30 else None
    # minute → index on the trade day RTH
    rr = range(*RTH[d]); mi = {int(MIN[i]): i for i in rr}; t['mi'] = mi
    reg = 570 + t['mm']; hbar = reg - t['flag_bars']; lbar = hbar - t['pole_bars'] + 1
    ptop = H[mi[hbar]] if t['dir'] > 0 else L[mi[hbar]]
    t['pole_start'] = ptop - t['dir'] * t['pole']; t['pole_start_min'] = lbar
    t['DEV'] = profile(i0, mi[lbar]) if i0 is not None and lbar in mi else None
    eidx = mi[t['emin']]
    # naked POCs of the previous 20 RTH sessions, traded-through test from that session's end to the bar before the entry
    t['naked_src'] = []
    for q in FULL[max(0, j - 19):j + 1]:
        P = pd_prof(q)
        if P: t['naked_src'].append((P['poc'], RTH[q][1], eidx))

def naked(t, shift):
    out = []
    for poc, a, b in t['naked_src']:
        x = poc + shift
        if b <= a or not (L[a:b].min() <= x <= H[a:b].max()): out.append(x)
    return out

def between(t, x, tgt=None):
    tg = t['target'] if tgt is None else tgt
    lo, hi = sorted((t['entry'] + t['dir'] * TICK, tg - t['dir'] * TICK))
    return lo < x < hi

# ---------------------------------------------------------------- exit re-simulation (the replay's path)
def resim(t, tgt):
    mi = t['mi']; D = t['dir']; ent, stp = t['entry'], t['stop']; first = True
    for m in range(t['emin'], 960):
        if m not in mi: continue
        i = mi[m]; o, h, l, c = O[i], H[i], L[i], C[i]
        path = (o, l if c >= o else h, h if c >= o else l, c); j0 = 0
        if first:
            first = False; j0 = None
            for j in range(4):
                if D * (path[j] - ent) >= 0: j0 = j; break
            if j0 is None: j0 = 3
            if D * (path[j0] - stp) <= 0: return stp, 'stop', m * 4 + j0
            j0 += 1
        for j in range(j0, 4):
            px = path[j]
            if D * (px - stp) <= 0: return stp, 'stop', m * 4 + j
            if D * (px - tgt) >= 0: return tgt, 'target', m * 4 + j
        if m >= 954: return c, 'eod', m * 4 + 3
    i = mi[max(mi)]; return C[i], 'eod', 99999

def run_exit(tgt_fn, shift=0.0):
    """re-simulate every trade with target tgt_fn(t, shift); re-sequence each day. → {trade id: pts or None}"""
    res = {}; byday = {}
    for k, t in enumerate(T): byday.setdefault(t['date'], []).append(k)
    for d, ks in byday.items():
        day_usd = 0.0; busy = -1
        for k in ks:
            t = T[k]
            if day_usd > 0 or day_usd <= -300 or t['emin'] * 4 <= busy: res[k] = None; continue
            px, why, tx = resim(t, tgt_fn(t, shift)); pts = t['dir'] * (px - t['entry'])
            res[k] = pts; busy = tx; day_usd += (pts - 0.91) * t['units']
    return res

# validation: pole target must reproduce the replay
val = run_exit(lambda t, s: t['target'])
same = sum(1 for k, t in enumerate(T) if val[k] is not None and abs(val[k] - t['pts']) < 0.01)
drop = sum(1 for v in val.values() if v is None)
VALID = same / len(T) >= 0.98
say(f'exit re-simulation check: {same}/{len(T)} trades reproduce the replay exactly ({100 * same / len(T):.1f} %), {drop} dropped by re-sequencing → '
    + ('VALID' if VALID else 'NOT VALID — exit variants not judged'))

# ---------------------------------------------------------------- variants
def lv_shift(t):
    P = t['PD']; return 0.5 * (P['vah'] - P['val']) if P else 0.0

def f_v1(t, s):
    P = t['PD']
    if not P: return False
    return t['entry'] > P['vah'] + s if t['dir'] > 0 else t['entry'] < P['val'] + s
def f_v2(t, s):
    pocs = [P['poc'] + s for P in (t['PD'], t['ON']) if P]
    return not any(between(t, x) for x in pocs)
def f_v3(t, s):
    P = t['DEV']
    if not P: return False
    return abs(t['pole_start'] - (P['poc'] + s)) <= 0.15 * t['atr']
def f_v6(t, s):
    return not any(between(t, x) for x in naked(t, s))
def levels(t, s):
    xs = []
    for P in (t['PD'], t['ON']):
        if P: xs += [P['poc'] + s, P['vah'] + s, P['val'] + s]
    if t['PD']:
        for a, b in t['PD']['lvn']: xs += [a + s, b + s]
    return xs
def g_v4(t, s):
    D = t['dir']; cand = [x for x in levels(t, s) if D * (x - t['entry']) >= t['R']]
    return min(cand, key=lambda x: D * (x - t['entry'])) if cand else t['target']
def g_v5(t, s):
    if not t['PD']: return t['target']
    for a, b in t['PD']['lvn']:
        a, b = a + s, b + s
        if a <= t['target'] <= b: return b if t['dir'] > 0 else a
    return t['target']

VARS = [('V1', 'accepted outside prior value', 'filter', f_v1, 'pd'), ('V2', 'PD/ON POC in the way → skip', 'filter', f_v2, 'pd'),
        ('V3', 'pole start ≤ 0.15 ATR from DEV POC', 'filter', f_v3, 'dev'), ('V4', 'target = nearest profile level ≥ 1R', 'exit', g_v4, 'pd'),
        ('V5', 'pole target inside PD LVN → far edge', 'exit', g_v5, 'pd'), ('V6', 'naked POC in the way → skip', 'filter', f_v6, 'pd')]

def pts_of(kind, fn, shift_kind):
    """trade id → pts (None = not traded) for real and the two fake shifts"""
    out = []
    for sg in (0, 1, -1):
        def sh(t):
            if sg == 0: return 0.0
            if shift_kind == 'dev': P = t['DEV']; return sg * 0.5 * (P['vah'] - P['val']) if P else 0.0
            return sg * lv_shift(t)
        if kind == 'filter': out.append({k: (t['pts'] if fn(t, sh(t)) else None) for k, t in enumerate(T)})
        else:
            # exits: run_exit takes a scalar shift; give per-trade shift through a closure
            out.append(run_exit(lambda t, _s, fn=fn, sh=sh: fn(t, sh(t))))
    return out

BASE = {k: t['pts'] for k, t in enumerate(T)}
def per(ptsmap, lo, hi):
    ks = [k for k, t in enumerate(T) if lo <= t['date'] <= hi and ptsmap[k] is not None]
    net = [(ptsmap[k] - COST) for k in ks]; Rr = [(ptsmap[k] - COST) / T[k]['R'] for k in ks]
    yrs = (min(hi, 20261107) // 10000 - lo // 10000) + 1 if False else ((pd.Timestamp(str(min(hi, 20261107))) - pd.Timestamp(str(lo))).days / 365.25)
    usd = USD * sum(net)
    return dict(n=len(ks), win=100 * np.mean([x > 0 for x in net]) if ks else 0, usd=usd, usd_y=usd / yrs, r=np.mean(Rr) if ks else 0)
def dayvec(ptsmap, lo, hi):
    dd = {}
    for k, t in enumerate(T):
        if lo <= t['date'] <= hi:
            dd.setdefault(t['date'], 0.0)
            if ptsmap[k] is not None: dd[t['date']] += USD * (ptsmap[k] - COST)
    return dd

say('\nBASELINE (1 NQ, $5 a trade)')
for nm, (lo, hi) in (('discovery 2010-07..2019-12', DISC), ('confirmation 2020-01..2026-11', CONF)):
    b = per(BASE, lo, hi); say(f'  {nm:30} n {b["n"]:4}  win {b["win"]:4.1f} %  ${b["usd"]:+9.0f}  ${b["usd_y"]:+7.0f}/yr  R/trade {b["r"]:+.3f}')

rows = []; pconf = []
tr_out = []
for vid, name, kind, fn, shk in VARS:
    real, fp, fm = pts_of(kind, fn, shk)
    say(f'\n{vid} {name} ({kind})')
    rec = dict(vid=vid)
    for nm, (lo, hi) in (('disc', DISC), ('conf', CONF)):
        v = per(real, lo, hi); bvec = dayvec(BASE, lo, hi); rvec = dayvec(real, lo, hi); pvec = dayvec(fp, lo, hi); mvec = dayvec(fm, lo, hi)
        days = sorted(bvec); dif = np.array([rvec[d] - bvec[d] for d in days]); fdif = np.array([0.5 * (pvec[d] + mvec[d]) - bvec[d] for d in days])
        t_ = dif.mean() / (dif.std(ddof=1) / math.sqrt(len(dif))) if dif.std() > 0 else 0.0
        rf = dif - fdif; trf = rf.mean() / (rf.std(ddof=1) / math.sqrt(len(rf))) if rf.std() > 0 else 0.0
        rec[nm] = dict(v=v, diff=dif.mean(), t=t_, sumdiff=dif.sum(), rf=rf.mean(), trf=trf, fsum=fdif.sum())
        say(f'  {nm}: n {v["n"]:4}  win {v["win"]:4.1f} %  ${v["usd"]:+9.0f}  ${v["usd_y"]:+7.0f}/yr  R/trade {v["r"]:+.3f}  | DIFF vs base ${dif.sum():+8.0f} '
            f'(${dif.mean():+6.1f}/session, t {t_:+.2f}, {len(days)} sessions) | fake-level DIFF ${fdif.sum():+8.0f} | real−fake ${rf.mean():+6.1f}/session t {trf:+.2f}')
    if kind == 'exit' and not VALID: rec['invalid'] = True
    rows.append(rec); pconf.append(stats.t.sf(rec['conf']['t'], df=len(dayvec(BASE, *CONF)) - 1))
    for k, t in enumerate(T):
        tr_out.append((vid, t['date'], t['hhmm'], t['side'], t['entry'], t['stop'], t['target'], t['pts'], '' if real[k] is None else f'{real[k]:.2f}'))

# Holm on confirmation one-sided p
order = np.argsort(pconf); m = len(pconf); holm = np.ones(m); run = 0
for r_, i in enumerate(order):
    run = max(run, min(1.0, (m - r_) * pconf[i])); holm[i] = run
say('\nVERDICTS (pass = DIFF > 0 both periods; conf t ≥ 2 or Holm p < 0.05; real − fake > 0 both periods)')
VER = []
for rec, hp, p in zip(rows, holm, pconf):
    c1 = rec['disc']['diff'] > 0 and rec['conf']['diff'] > 0
    c2 = rec['conf']['t'] >= 2 or hp < 0.05
    c4 = rec['disc']['rf'] > 0 and rec['conf']['rf'] > 0
    ok = c1 and c2 and c4 and not rec.get('invalid')
    VER.append(ok)
    say(f'  {rec["vid"]}: {"PASS" if ok else "FAIL"}  (diff>0 both {c1}; conf t {rec["conf"]["t"]:+.2f}, one-sided p {p:.3f}, Holm {hp:.3f}; real>fake both {c4}'
        + ('; exit re-sim invalid' if rec.get('invalid') else '') + ')')

with open(f'{OUT}/trades.csv', 'w') as f:
    f.write('variant,date,hhmm,side,entry,stop,target,base_pts,variant_pts\n')
    for r in tr_out: f.write(','.join(str(x) for x in r) + '\n')
open(f'{OUT}/report.txt', 'w').write('\n'.join(LOG) + '\n')
json.dump([dict(vid=r['vid'], disc=dict(n=r['disc']['v']['n'], win=r['disc']['v']['win'], usd=r['disc']['v']['usd'], r=r['disc']['v']['r'], diff=r['disc']['sumdiff'], t=r['disc']['t'], rf=r['disc']['rf']),
                conf=dict(n=r['conf']['v']['n'], win=r['conf']['v']['win'], usd=r['conf']['v']['usd'], usd_y=r['conf']['v']['usd_y'], r=r['conf']['v']['r'], diff=r['conf']['sumdiff'], t=r['conf']['t'], rf=r['conf']['rf']),
                passes=v) for r, v in zip(rows, VER)], open(f'{OUT}/summary.json', 'w'), indent=1, default=float)
