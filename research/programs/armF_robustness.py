#!/usr/bin/env python3
"""armF_robustness.py — research/preregistered/2026-11-10_armF_robustness.md. Read-only research.
Eight attacks on the arm F gap-side 1m flag edge (C1 random entries, C2 winner concentration, C3 years + bootstrap, C4 reality
check over the 48-cell grid, C5 parameter plateau, C6 other markets, C7 cost / fill stress, C8 time stability)."""
import os, io, json, subprocess, math, sys
import numpy as np, pandas as pd

R = '/home/theone/Desktop/rithmic_engine'
BIN = f'{R}/data/flags_forward/wick_flag_replay'
CFG = f'{R}/config/abk_flags_config.json'
OUT = f'{R}/research/programs/out/armF_robustness.txt'
SCR = '/media/theone/381C48C51C48803C/databento_20261110/scratch_armF'
RTYF = '/media/theone/381C48C51C48803C/databento_20261110/rty_1m/glbx-mdp3-20170710-20261109.ohlcv-1m.csv.zst'
os.makedirs(SCR, exist_ok=True)
COLS = ['date', 'why', 'dir', 'hm', 'entry', 'stop', 'target', 'units', 'exit', 'pts', 'usd', 'reason']
PER = {'2010-19': (20100701, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
rng = np.random.default_rng(20261110)
L = [__doc__.strip().splitlines()[0], '']
VERD = {}
def say(s=''): L.append(s); print(s, flush=True)

def prep(d, cost=0.25, pv=20.0):
    d = d.copy(); d['risk'] = (d.entry - d.stop).abs().clip(lower=0.25); d['net'] = d.pts - cost
    d['R'] = d.net / d.risk; d['usd1'] = d.net * pv; d['sg'] = np.where(d.dir == 'LONG', 1, -1); return d
def replay(cfg=CFG, cache=f'{R}/data/edge_lab/cache', env=None):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('EXIT_', 'TRAIL_', 'SPLIT_', 'TGT_', 'STOP_'))}; e.update(env or {})
    r = subprocess.run([BIN, cfg, cache, '20100701', '20261231'], capture_output=True, text=True, env=e, cwd=R, check=True)
    return pd.read_csv(io.StringIO(r.stdout), header=None, names=COLS, usecols=range(12))
def cfg_with(name, **kw):
    c = json.load(open(CFG)); c.update(kw); p = f'{SCR}/{name}.json'; json.dump(c, open(p, 'w')); return p
def years(lo, hi, last):
    a = pd.Timestamp(str(max(lo, 20100701))); b = min(pd.Timestamp(str(hi)), pd.Timestamp(str(int(last))))
    return max(1, len(pd.bdate_range(a, b))) / 252
def per(d, k): lo, hi = PER[k]; return d[(d.date >= lo) & (d.date <= hi)]
def tstat(x): x = np.asarray(x, float); return 0.0 if len(x) < 3 or x.std(ddof=1) == 0 else x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))
def row(d, last):
    return ' | '.join(f'{k}: n {len(per(d, k)):4d} R {per(d, k).R.mean():+.3f} ${per(d, k).usd1.mean():+7.1f}/tr ${per(d, k).usd1.sum() / years(*PER[k], last):+8.0f}/yr'
                      for k in PER)

base = prep(replay()); LAST = base.date.max()
ref = pd.read_csv(f'{R}/research/programs/out/flags_abkcfg_trades.csv', header=None, names=COLS, usecols=range(12))
say(f'== Base: arm F replay now {len(base)} trades (saved list {len(ref)}; identical rows: {len(base) == len(ref) and np.allclose(base.pts.values, ref.pts.values)})')
say('   ' + row(base, LAST)); say()

# ── bars ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
raw = pd.read_csv(f'{R}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
m = (raw.t % 86400) // 60; raw = raw[(m >= 570) & (m < 960)].copy(); raw['m'] = (raw.t % 86400) // 60 - 570
raw['date'] = pd.to_datetime(raw.t // 86400, unit='D').dt.strftime('%Y%m%d').astype(int)
DAY = {}
for dte, g in raw.groupby('date'):
    a = np.full((390, 4), np.nan); a[g.m.values] = g[['o', 'h', 'l', 'c']].values; DAY[dte] = a
del raw

def walk_open(a, k0, sg, stop, tgt):
    """entry at the open of bar k0; stop first then target on o → l/h → h/l → c; flat at the 15:54 bar close. → (exit px, exit bar)"""
    seg = a[k0:385]; o, h, l, c = seg[:, 0], seg[:, 1], seg[:, 2], seg[:, 3]
    ok = ~np.isnan(o)
    if sg > 0: sh = ok & (l <= stop); th = ok & (h >= tgt)
    else: sh = ok & (h >= stop); th = ok & (l <= tgt)
    si = int(np.argmax(sh)) if sh.any() else 10 ** 6; ti = int(np.argmax(th)) if th.any() else 10 ** 6
    if si == 10 ** 6 and ti == 10 ** 6:
        v = np.where(ok)[0]
        if len(v) == 0: return np.nan, k0
        return c[v[-1]], k0 + int(v[-1])
    if si < ti: return stop, k0 + si
    if ti < si: return tgt, k0 + ti
    # same bar: the open decides if it is already beyond a level; else the bar's direction (up bar: low first)
    oo, cc = o[si], c[si]
    if (sg > 0 and oo <= stop) or (sg < 0 and oo >= stop): return stop, k0 + si
    if (sg > 0 and oo >= tgt) or (sg < 0 and oo <= tgt): return tgt, k0 + si
    low_first = cc >= oo
    stop_first = low_first if sg > 0 else not low_first
    return (stop, k0 + si) if stop_first else (tgt, k0 + ti)

def walk_real(a, k0, sg, entry, stop, tgt):
    """the replay's walk for a real trade: within the entry bar start at the first path point that reaches the trigger"""
    k = k0
    while k < 385:
        if np.isnan(a[k, 0]): k += 1; continue
        o, h, l, c = a[k]; path = [o, l if c >= o else h, h if c >= o else l, c]; j0 = 0
        if k == k0:
            j0 = next((j for j, p in enumerate(path) if (p >= entry if sg > 0 else p <= entry)), None)
            if j0 is None: return np.nan, 'nofill'
        for p in path[j0:]:
            if (p <= stop if sg > 0 else p >= stop): return stop, 'stop'
            if (p >= tgt if sg > 0 else p <= tgt): return tgt, 'target'
        k += 1
    v = a[:385, 3]; v = v[~np.isnan(v)]
    return (v[-1] if len(v) else np.nan), 'eod'

# ── C1 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
say('== C1 random-entry control (same days, side, count, stop + target distances; 500 runs)')
base['k0'] = base.hm.str[:2].astype(int) * 60 + base.hm.str[3:].astype(int) - 570
okv = 0; nv = 0
for r_ in base.itertuples():
    a = DAY.get(r_.date)
    if a is None: continue
    px, why = walk_real(a, r_.k0, r_.sg, r_.entry, r_.stop, r_.target); nv += 1
    okv += (why == r_.reason) or (why == 'eod' and r_.reason in ('eod', 'time'))
say(f'   exit-walk validation on the real trades: exit reason matches {okv}/{nv} = {100 * okv / nv:.1f} % (needs ≥ 98 %)')
real = [(dte, g.sg.values, g.risk.values, (g.target - g.entry).abs().values) for dte, g in base.groupby('date') if dte in DAY]
def one_run(wick):
    out = []
    for dte, sgs, risks, tds in real:
        a = DAY[dte]; n = len(sgs); order = rng.permutation(n); free = 7
        ts = np.sort(rng.integers(7, 120, n))
        for i in range(n):
            t = int(ts[i])
            if t < free:
                if free >= 120: break
                t = int(rng.integers(free, 120))
            j = order[i]; sg = int(sgs[j])
            if np.isnan(a[t, 0]): continue
            e = a[t, 0]
            if wick:
                pb = a[t - 1]
                if np.isnan(pb[0]): continue
                rk = max(0.25, (e - (pb[2] - 0.25)) if sg > 0 else ((pb[1] + 0.25) - e))
            else: rk = risks[j]
            px, kx = walk_open(a, t, sg, e - sg * rk, e + sg * tds[j])
            if np.isnan(px): continue
            out.append((dte, (sg * (px - e) - 0.25) * 20.0, (sg * (px - e) - 0.25) / rk)); free = kx + 1
    return np.array(out)
for wick, tag in ((False, 'C1 same stop distance'), (True, 'C1b wick-style stop (prev 1m bar)')):
    runs = [one_run(wick) for _ in range(500)]
    line = []; passes = 0
    for k, (lo, hi) in PER.items():
        f = per(base, k).usd1.mean(); fr = per(base, k).R.mean()
        ctl = np.array([x[(x[:, 0] >= lo) & (x[:, 0] <= hi), 1].mean() for x in runs]); ctr = np.array([x[(x[:, 0] >= lo) & (x[:, 0] <= hi), 2].mean() for x in runs])
        beat = 100 * (f > ctl).mean(); passes += beat >= 95
        line.append(f'{k}: flags ${f:+.1f} ({fr:+.3f} R) vs random median ${np.median(ctl):+.1f} ({np.median(ctr):+.3f} R), 95th ${np.percentile(ctl, 95):+.1f} → flags beat {beat:.0f} %')
    say(f'   {tag}: ' + ' | '.join(line))
    if not wick: VERD['C1'] = ('PASS' if passes == 3 and 100 * okv / nv >= 98 else 'FAIL', f'beats ≥ 95 % of runs in {passes}/3 periods')
    else: VERD['C1b'] = ('info', f'beats ≥ 95 % of runs in {passes}/3 periods')
say(f'   VERDICT C1: {VERD["C1"][0]} ({VERD["C1"][1]}; fail line = not above the 95th percentile in any one of the three periods)'); say()

# ── C2 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
say('== C2 winner concentration ($ per 1 NQ)')
for k in PER:
    x = per(base, k).sort_values('usd1', ascending=False); n = len(x); yrs = years(*PER[k], LAST); parts = []
    for cut in (0, 0.01, 0.02, 0.05):
        y = x.iloc[int(round(cut * n)):]; parts.append(f'−top {int(cut * 100)} %: R {y.R.mean():+.3f} ${y.usd1.sum() / yrs:+.0f}/yr')
    say(f'   {k}: ' + ' | '.join(parts) + f' | top 10 trades = {100 * x.usd1.head(10).sum() / x.usd1.sum():.0f} % of net $ (n {n})')
x = per(base, '2020-26').sort_values('usd1', ascending=False); y = x.iloc[int(round(0.02 * len(x))):]
VERD['C2'] = ('PASS' if y.usd1.sum() > 0 else 'FAIL', f'2020-26 without the top 2 %: ${y.usd1.sum() / years(*PER["2020-26"], LAST):+.0f}/yr, R {y.R.mean():+.3f}')
say(f'   VERDICT C2: {VERD["C2"][0]} ({VERD["C2"][1]})'); say()

# ── C3 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
say('== C3 year table + day-block bootstrap')
base['yr'] = base.date // 10000; yt = base.groupby('yr').agg(n=('R', 'size'), R=('R', 'mean'), usd=('usd1', 'sum'), win=('usd1', lambda v: 100 * (v > 0).mean()))
say('   ' + ' '.join(f'{int(y)}: n{int(r.n)} {r.R:+.2f}R ${r.usd:+.0f}' for y, r in yt.iterrows()))
losing = int((yt.loc[2011:2026].usd < 0).sum())
def boot_ci(d):
    g = d.groupby('date').R.agg(['sum', 'size']); s, c = g['sum'].values, g['size'].values; idx = rng.integers(0, len(g), (5000, len(g)))
    v = s[idx].sum(1) / c[idx].sum(1); return np.percentile(v, 2.5), np.percentile(v, 97.5)
ci = {k: boot_ci(per(base, k)) for k in PER}
say('   bootstrap 95 % CI of R/trade: ' + ' | '.join(f'{k}: {per(base, k).R.mean():+.3f} [{ci[k][0]:+.3f}, {ci[k][1]:+.3f}]' for k in PER))
VERD['C3'] = ('PASS' if ci['2020-26'][0] > 0 and losing <= 6 else 'FAIL', f'2020-26 CI low {ci["2020-26"][0]:+.3f}; losing years 2011-26: {losing}/16')
say(f'   VERDICT C3: {VERD["C3"][0]} ({VERD["C3"][1]})'); say()

# ── C4 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
say('== C4 multiple-testing haircut over the 48-cell loosening grid (daily R sums, 2010-26)')
alld = np.array(sorted(DAY)); alld = alld[alld >= 20100701]; pos = {d: i for i, d in enumerate(alld)}
cells = []; M = []
for st in (0.55, 0.0):
    for pole in (4.0, 3.0, 2.5, 2.0):
        for wk in (0.5, 0.3, 0.0):
            for pl, ph, fr in ((0.15, 0.50, 0.5), (0.05, 0.70, 1.0)):
                nm = f's{st}_p{pole}_w{wk}_pb{pl}-{ph}'
                d = prep(replay(cfg_with('g_' + nm, wf_straight=st, wf_pole_x=pole, wf_wick=wk, wf_pull_lo=pl, wf_pull_hi=ph, wf_flag_range=fr)))
                v = np.zeros(len(alld)); g = d.groupby('date').R.sum()
                for dte, val in g.items():
                    if dte in pos: v[pos[dte]] = val
                cells.append((nm, len(d), d.R.mean(), tstat(v))); M.append(v)
M = np.array(M).T; armi = [i for i, c in enumerate(cells) if c[0] == 's0.0_p3.0_w0.3_pb0.05-0.7'][0]
t_arm = cells[armi][3]; Mc = M - M.mean(0); n = len(alld); mx = np.empty(5000)
for b in range(5000):
    x = Mc[rng.integers(0, n, n)]; sd = x.std(0, ddof=1); sd[sd == 0] = np.inf; mx[b] = (x.mean(0) / (sd / math.sqrt(n))).max()
p_rc = float((mx >= t_arm).mean())
from math import erfc
p_raw = 0.5 * erfc(t_arm / math.sqrt(2)); p_bonf = min(1.0, 48 * p_raw)
ts_ = np.array([c[3] for c in cells]); rs_ = np.array([c[2] for c in cells])
say(f'   48 cells replayed: R/trade min {rs_.min():+.3f} / median {np.median(rs_):+.3f} / max {rs_.max():+.3f}; daily-R t min {ts_.min():.2f} / median {np.median(ts_):.2f} / max {ts_.max():.2f}; cells with t > 2: {(ts_ > 2).sum()}/48')
say(f'   arm F cell: n {cells[armi][1]}, R {cells[armi][2]:+.3f}, t {t_arm:.2f}; reality-check p (max t of 48) {p_rc:.4f}; Bonferroni ×48 p {p_bonf:.4f} (one-sided raw {p_raw:.2e})')
VERD['C4'] = ('PASS' if p_rc <= 0.05 else 'FAIL', f'reality-check p {p_rc:.4f}, Bonferroni p {p_bonf:.4f}')
say(f'   VERDICT C4: {VERD["C4"][0]} ({VERD["C4"][1]})'); say()

# ── C5 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
say('== C5 parameter plateau (one knob, one step)')
NB = {'pole 2.5': dict(wf_pole_x=2.5), 'pole 3.5': dict(wf_pole_x=3.5), 'wick 0.25': dict(wf_wick=0.25), 'wick 0.35': dict(wf_wick=0.35),
      'pullback 5-60': dict(wf_pull_hi=0.60), 'pullback 10-70': dict(wf_pull_lo=0.10), 'target 1.75x': dict(wf_tgt_k=1.75), 'target 2.25x': dict(wf_tgt_k=2.25),
      'window to 11:00': dict(wf_to=90), 'window to 12:00': dict(wf_to=150)}
bad = []; flag25 = []
for nm, kw in NB.items():
    d = prep(replay(cfg_with('n_' + nm.replace(' ', '_').replace(':', ''), **kw))); say(f'   {nm:16s} ' + row(d, LAST))
    if per(d, '2010-19').R.mean() <= 0 or per(d, '2020-26').R.mean() <= 0: bad.append(nm)
    if per(d, '2025-26').R.mean() <= 0: flag25.append(nm)
VERD['C5'] = ('PASS' if not bad else 'FAIL', f'{10 - len(bad)}/10 neighbours positive in 2010-19 and 2020-26' + (f'; 2025-26 ≤ 0 for: {", ".join(flag25)}' if flag25 else '; all positive in 2025-26'))
say(f'   VERDICT C5: {VERD["C5"][0]} ({VERD["C5"][1]})'); say()

# ── C6 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
say('== C6 other markets (report only; binary tick 0.25 in every market; $50/pt, cost 0.10 pt)')
es = prep(pd.read_csv(f'{R}/research/programs/out/flags_abkcfg_trades_ES.csv', header=None, names=COLS, usecols=range(12)), 0.10, 50.0)
say('   ES  ' + row(es, es.date.max()) + f' | 2010-26 t {tstat(es.R):.2f}')
try:
    rc = f'{SCR}/rty_cache'; os.makedirs(rc, exist_ok=True)
    if not os.path.exists(f'{rc}/NQ.csv'):
        d = pd.read_csv(RTYF, usecols=['ts_event', 'open', 'high', 'low', 'close', 'volume'])
        ts = pd.to_datetime(d.ts_event, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
        d['ep'] = (ts - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)
        d[['ep', 'open', 'high', 'low', 'close', 'volume']].to_csv(f'{rc}/NQ.csv', header=False, index=False)
    rty = prep(replay(cache=rc), 0.10, 50.0)
    say('   RTY ' + ' | '.join(f'{k}: n {len(per(rty, k)):4d} R {per(rty, k).R.mean():+.3f} ${per(rty, k).usd1.mean():+7.1f}/tr' for k in ('2020-26', '2025-26'))
        + f' | 2017-19: n {len(rty[rty.date < 20200101])} R {rty[rty.date < 20200101].R.mean():+.3f} | all t {tstat(rty.R):.2f}')
except Exception as e:
    say(f'   RTY not run: {e}')
VERD['C6'] = ('info', 'report only'); say()

# ── C7 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
say('== C7 cost + fill stress (extra ticks on every entry and every stop exit)')
r2 = None
for N in (0, 1, 2, 4):
    d = base.copy(); d['net'] = d.pts - 0.25 - N * 0.25 - (d.reason == 'stop') * N * 0.25; d['R'] = d.net / d.risk; d['usd1'] = d.net * 20
    say(f'   +{N} ticks: ' + row(d, LAST))
    if N == 2: r2 = per(d, '2020-26').R.mean()
thru = []
for r_ in base.itertuples():
    a = DAY.get(r_.date); b = a[r_.k0] if a is not None else None
    thru.append(b is not None and not np.isnan(b[0]) and (b[1] >= r_.entry + 0.25 if r_.sg > 0 else b[2] <= r_.entry - 0.25))
d = base[np.array(thru)]; say(f'   through-fill only ({len(d)}/{len(base)} trades kept): ' + row(d, LAST))
VERD['C7'] = ('PASS' if r2 > 0 else 'FAIL', f'2020-26 at +2 ticks: {r2:+.3f} R')
say(f'   VERDICT C7: {VERD["C7"][0]} ({VERD["C7"][1]})'); say()

# ── C8 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
say('== C8 time stability')
bad8 = []
for k in PER:
    x = per(base, k).sort_values('date'); h = len(x) // 2; a, b = x.iloc[:h], x.iloc[h:]
    say(f'   {k}: first half ({a.date.min()}-{a.date.max()}) n {len(a)} R {a.R.mean():+.3f} | second half ({b.date.min()}-{b.date.max()}) n {len(b)} R {b.R.mean():+.3f}')
    if k != '2025-26' and (a.R.mean() <= 0 or b.R.mean() <= 0): bad8.append(k + ' half')
dl = sorted(DAY); info = {}; rngs = []; pc = np.nan
for dte in dl:
    a = DAY[dte]; v = ~np.isnan(a[:, 0])
    if not v.any(): continue
    o = a[np.where(v)[0][0], 0]; atr = np.mean(rngs[-14:]) if len(rngs) >= 14 else np.nan
    info[dte] = abs(o - pc) / atr if atr and not np.isnan(pc) else np.nan
    rngs.append(np.nanmax(a[:, 1]) - np.nanmin(a[:, 2])); pc = a[np.where(v)[0][-1], 3]
base['gapa'] = base.date.map(info); cuts = per(base, '2010-19').gapa.quantile([1 / 3, 2 / 3]).values
base['gtc'] = np.searchsorted(cuts, base.gapa.fillna(0).values)
neg = {t: 0 for t in range(3)}
for k in PER:
    x = per(base, k); say(f'   {k} gap terciles (cuts {cuts[0]:.2f} / {cuts[1]:.2f} ATR): ' + ' | '.join(f'{["small", "mid", "large"][t]} n {(x.gtc == t).sum()} R {x[x.gtc == t].R.mean():+.3f}' for t in range(3)))
    if k != '2025-26':
        for t in range(3): neg[t] += x[x.gtc == t].R.mean() <= 0
bad8 += [f'gap tercile {["small", "mid", "large"][t]}' for t in range(3) if neg[t] == 2]
VERD['C8'] = ('PASS' if not bad8 else 'FAIL', 'no sign flip' if not bad8 else 'negative: ' + ', '.join(bad8))
say(f'   VERDICT C8: {VERD["C8"][0]} ({VERD["C8"][1]})'); say()

say('== SUMMARY'); [say(f'   {k}: {v[0]} — {v[1]}') for k, v in VERD.items()]
open(OUT, 'w').write('\n'.join(L) + '\n')
