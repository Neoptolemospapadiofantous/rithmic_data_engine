#!/usr/bin/env python3
"""flagimp_days.py (2026-11-08) — which-days filters for the 1m gap-side wick flag (arm D, wf_tfs "1").
Pre-registration: research/preregistered/2026-11-08_flagimp_days.md (written before this ran).
Inputs: research/programs/out/flagimp_days/base_trades.csv (wick_flag_replay of the scratch cft1.json, 2010-07-01 → 2026-11-07),
data/edge_lab/cache/NQ.csv (1m bars, ET wall-clock epochs), research/programs/inputs_20261106/nq_atr_edge_lab.csv.
Output: research/programs/out/flagimp_days/{report.txt,days.csv,trades_enriched.csv}.
"""
import bisect, math, os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'research/programs/out/flagimp_days')
COST, PV = 0.25, 20.0
DISC_END, CONF_START = 20191231, 20200101

bars = pd.read_csv(os.path.join(ROOT, 'data/edge_lab/cache/NQ.csv'), header=None, names=['ep', 'o', 'h', 'l', 'c', 'v', 'bv'])
ep = bars.ep.values
hm = ((ep % 86400) // 60).astype(int)
date = pd.to_datetime(ep, unit='s')
bars['d'] = (date.year * 10000 + date.month * 100 + date.day).values
tdt = pd.to_datetime(ep + 6 * 3600, unit='s')
bars['td'] = (tdt.year * 10000 + tdt.month * 100 + tdt.day).values
bars['hm'] = hm

rth = bars[(bars.hm >= 570) & (bars.hm < 960)]
g = rth.groupby('d')
days = pd.DataFrame({'rth_o': g.o.first(), 'rth_h': g.h.max(), 'rth_l': g.l.min(), 'rth_c': g.c.last()})
f15 = rth[rth.hm < 585].groupby('d')
days['or_h'] = f15.h.max(); days['or_l'] = f15.l.min(); days['c944'] = f15.c.last()
on = bars[(bars.hm < 570) | (bars.hm >= 1080)]
gon = on[~((on.hm < 570) & (on.d != on.td))].groupby('td')   # pre-09:30 bars keep their own date; evening bars roll forward
days['on_h'] = gon.h.max(); days['on_l'] = gon.l.min()
days = days.dropna(subset=['rth_o'])
days = days[days.index.isin(rth.groupby('d').size()[lambda s: s > 300].index)]   # full sessions only as "prior" days
idx = list(days.index)
prev = {idx[i]: idx[i - 1] for i in range(1, len(idx))}

atr = pd.read_csv(os.path.join(ROOT, 'research/programs/inputs_20261106/nq_atr_edge_lab.csv'), header=None, names=['d', 'atr'])
atr_d, atr_v = atr.d.tolist(), atr.atr.tolist()
def atr_before(d):
    i = bisect.bisect_left(atr_d, d) - 1
    return atr_v[i] if i >= 0 else float('nan')

# day features for every session with a prior full session (also trade days that are short sessions)
allrth = rth.groupby('d')
dd = pd.DataFrame({'o930': allrth.o.first(), 'or_h': allrth.apply(lambda x: x[x.hm < 585].h.max()),
                   'or_l': allrth.apply(lambda x: x[x.hm < 585].l.min()), 'c944': allrth.apply(lambda x: x[x.hm < 585].c.iloc[-1] if (x.hm < 585).any() else np.nan),
                   'first_hm': allrth.hm.min()})
dd = dd[dd.first_hm == 570]
rows = []
for d, r in dd.iterrows():
    i = bisect.bisect_left(idx, d) - 1
    if i < 0: continue
    p = idx[i]; P = days.loc[p]
    a = atr_before(d)
    if not (a > 0): continue
    gap = r.o930 - P.rth_c
    side = 1 if gap > 0 else (-1 if gap < 0 else 0)
    onh, onl = days.on_h.get(d, np.nan), days.on_l.get(d, np.nan)
    if np.isnan(onh):
        x = on[(on.td == d)]; onh, onl = (x.h.max(), x.l.min()) if len(x) else (np.nan, np.nan)
    pr = P.rth_h - P.rth_l
    rows.append(dict(d=d, atr=a, gap=gap, side=side, onr_atr=(onh - onl) / a, or15_atr=(r.or_h - r.or_l) / a,
                     drive15=(r.c944 - r.o930) * side, ibs=(P.rth_c - P.rth_l) / pr if pr > 0 else 0.5, prng_atr=pr / a))
D = pd.DataFrame(rows).set_index('d')
disc_days = D[D.index <= DISC_END]
q_onr = disc_days.onr_atr.quantile(2 / 3)
q_or15 = disc_days.or15_atr.quantile(1 / 3)
D['skip1'] = D.onr_atr >= q_onr
D['skip2'] = (-D.drive15) >= 0.5 * D.gap.abs()
D['skip3'] = ((D.side > 0) & (D.ibs < 0.5)) | ((D.side < 0) & (D.ibs > 0.5))
D['skip4'] = D.prng_atr > 1.5
D['skip5'] = D.or15_atr <= q_or15
D.to_csv(os.path.join(OUT, 'days.csv'))

T = pd.read_csv(os.path.join(OUT, 'base_trades.csv'), header=None,
                names=['d', 'why', 'side', 'hhmm', 'entry', 'stop', 'target', 'units', 'exit', 'pts', 'usd', 'reason'])
T['net'] = T.pts - COST
T['risk'] = (T.entry - T.stop).abs()
T['R'] = T.net / T.risk
T['usd1'] = T.net * PV
T['win'] = T.pts > 0
miss = ~T.d.isin(D.index)
print(f'trades {len(T)}, without day features {miss.sum()} (dropped: {sorted(T.d[miss].unique())[:10]})', file=sys.stderr)
T = T[~miss].copy()
sgn = np.where(T.side == 'LONG', 1, -1)
chk = (sgn == D.loc[T.d, 'side'].values).mean()
print(f'trade side == gap side on {chk:.1%} of trades', file=sys.stderr)

# control: both directions at the same minute/price with the flag's stop and target distances
rth_by_d = {d: x for d, x in rth[rth.hm < 955].groupby('d')}
def sim(d, hhmm, entry, sd, td, dirn):
    hh, mm = map(int, hhmm.split(':')); t0 = hh * 60 + mm
    x = rth_by_d[d]; x = x[x.hm > t0]
    stop = entry - dirn * sd; tgt = entry + dirn * td
    for o, h, l, c in zip(x.o.values, x.h.values, x.l.values, x.c.values):
        path = (o, l, h, c) if c >= o else (o, h, l, c)
        for p in path:
            if dirn * (p - stop) <= 0: return -sd
            if dirn * (p - tgt) >= 0: return td
    return dirn * ((x.c.values[-1] if len(x) else entry) - entry)
ctrl = []
for r in T.itertuples():
    sd = abs(r.entry - r.stop); td = abs(r.target - r.entry)
    ctrl.append(0.5 * (sim(r.d, r.hhmm, r.entry, sd, td, 1) + sim(r.d, r.hhmm, r.entry, sd, td, -1)) - COST)
T['ctrl_usd'] = np.array(ctrl) * PV
for k in range(1, 6): T[f'skip{k}'] = D.loc[T.d, f'skip{k}'].values
T.to_csv(os.path.join(OUT, 'trades_enriched.csv'), index=False)

def norm_sf(z): return 0.5 * math.erfc(z / math.sqrt(2))
def tstat(v):
    v = np.asarray(v, float); n = len(v)
    return v.mean() / (v.std(ddof=1) / math.sqrt(n)) if n > 2 and v.std(ddof=1) > 0 else 0.0
def years(sub): return (sub.d.max() // 10000 - sub.d.min() // 10000) + ((sub.d.max() % 10000) - (sub.d.min() % 10000)) / 10000 if len(sub) else 1
def stats(sub):
    return f'{len(sub):4d} tr  win {sub.win.mean() * 100:4.1f}%  ${sub.usd1.sum():9.0f}  R/tr {sub.R.mean():+.3f}' if len(sub) else '   0 tr'

L = []
L.append('flagimp_days — which-days filters for the 1m gap-side wick flag (arm D, wf_tfs "1", 09:45-11:00 registrations)')
L.append(f'pre-registration research/preregistered/2026-11-08_flagimp_days.md; 1 NQ, cost 0.25 pts/trade; trade side == gap side on {chk:.1%}')
L.append(f'frozen discovery thresholds: ONR/ATR top tercile ≥ {q_onr:.3f}; OR15/ATR bottom tercile ≤ {q_or15:.3f}')
L.append(f'skip share of all sessions disc/conf: ' + ', '.join(f'V{k} {D.loc[D.index <= DISC_END, f"skip{k}"].mean():.0%}/{D.loc[D.index > DISC_END, f"skip{k}"].mean():.0%}' for k in range(1, 6)))
names = {1: 'V1 skip wide overnight range (top tercile ONR/ATR)', 2: 'V2 skip gap half-filled by 09:45',
         3: 'V3 skip prior IBS against the gap', 4: 'V4 skip after a big day (prior range > 1.5 ATR)',
         5: 'V5 skip quiet open (bottom tercile OR15/ATR)'}
periods = {'disc 2010-07..2019-12': T.d <= DISC_END, 'conf 2020-01..2026-11': T.d > DISC_END}
L.append('')
for pn, m in periods.items():
    sub = T[m]; ny = {'disc': 9.5, 'conf': 6.85}[pn[:4]]
    L.append(f'BASE {pn}: {stats(sub)}  $/yr {sub.usd1.sum() / ny:7.0f}  control ${sub.ctrl_usd.sum():8.0f}')
res = {}
for k in range(1, 6):
    L.append(''); L.append(names[k])
    res[k] = {}
    for pn, m in periods.items():
        sub = T[m]; ny = {'disc': 9.5, 'conf': 6.85}[pn[:4]]
        kept = sub[~sub[f'skip{k}']]; skipped = sub[sub[f'skip{k}']]
        day = sub.groupby('d').agg(usd=('usd1', 'sum'), ctrl=('ctrl_usd', 'sum'), sk=(f'skip{k}', 'first'))
        delta = np.where(day.sk, -day.usd, 0.0); cdelta = np.where(day.sk, -day.ctrl, 0.0)
        t = tstat(delta); tc = tstat(cdelta)
        res[k][pn[:4]] = dict(d=delta.sum(), t=t, c=cdelta.sum(), tc=tc)
        L.append(f'  {pn}: kept {stats(kept)}  $/yr {kept.usd1.sum() / ny:7.0f} | skipped {stats(skipped)}')
        L.append(f'      Δ vs base ${delta.sum():+8.0f} ({delta.sum() / ny:+6.0f}/yr)  t {t:+.2f} | control Δ ${cdelta.sum():+8.0f} t {tc:+.2f}')
# Holm on confirmation one-sided p
ps = sorted(((norm_sf(res[k]['conf']['t']), k) for k in res))
holm = {}; run = 0
for i, (p, k) in enumerate(ps):
    run = max(run, min(1.0, (len(ps) - i) * p)); holm[k] = run
L.append(''); L.append('VERDICTS (pass = Δ>0 both periods AND (conf t ≥ 2 OR Holm p < 0.05) AND conf control Δ < ½ real Δ)')
verd = {}
for k in res:
    dsc, cnf = res[k]['disc'], res[k]['conf']
    ok = dsc['d'] > 0 and cnf['d'] > 0 and (cnf['t'] >= 2 or holm[k] < 0.05)
    rangesel = cnf['c'] >= 0.5 * cnf['d'] if cnf['d'] > 0 else False
    v = 'PASS' if ok and not rangesel else ('FAIL (range selection)' if ok else 'FAIL')
    verd[k] = v
    L.append(f'  {names[k]}: disc Δ ${dsc["d"]:+.0f} (t {dsc["t"]:+.2f}), conf Δ ${cnf["d"]:+.0f} (t {cnf["t"]:+.2f}, Holm p {holm[k]:.3f}), conf control Δ ${cnf["c"]:+.0f} → {v}')
open(os.path.join(OUT, 'report.txt'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
