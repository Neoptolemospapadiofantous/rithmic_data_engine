#!/usr/bin/env python3
"""flag_skip_filter.py — 2026-11-10 (founder: "test all" → which arm F gap-side flags to skip). Research only.
Pre-registered: research/preregistered/2026-11-10_flag_skip_filter.md. Ten entry-time features, terciles cut on NQ 2010-19, the worst
2010-19 tercile skipped; checked on NQ 2020-26, 2025-26, ES and the share of top-decile winners lost.
Trades: config/abk_flags_config.json replayed by data/flags_forward/wick_flag_replay (FEAT=1) on NQ and ES (ES.csv linked as NQ.csv).
"""
import os, subprocess, tempfile, numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'; OUT = f'{R}/research/programs/out'; CACHE = f'{R}/data/edge_lab/cache'
BIN = f'{R}/data/flags_forward/wick_flag_replay'; CFG = f'{R}/config/abk_flags_config.json'
FC = ['tf', 'mm', 'pole_bars', 'flag_bars', 'pole_x_bar', 'pull', 'flag_range', 'wick', 'close_pos', 'pole_up', 'straight', 'vwap_dist', 'risk_x_bar']
COLS = ['date', 'why', 'dir', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason'] + FC
SPEC = {'NQ': (20.0, 0.25), 'ES': (50.0, 0.10)}

def trades(sym):
    out = f'{OUT}/flag_skip_feat_{sym.lower()}.csv'
    with tempfile.TemporaryDirectory() as d:
        os.symlink(f'{CACHE}/{sym}.csv', f'{d}/NQ.csv')
        with open(out, 'w') as f:
            subprocess.run([BIN, CFG, d, '20100701', '20261110'], stdout=f, stderr=subprocess.DEVNULL, env={**os.environ, 'FEAT': '1'}, cwd=R, check=True)
    t = pd.read_csv(out, header=None, names=COLS)
    pv, _ = SPEC[sym]; t['net'] = t.pts * pv - 5.0; t['d'] = np.where(t.dir == 'LONG', 1, -1)
    t['emin'] = t.hhmm.str[:2].astype(int) * 60 + t.hhmm.str[3:].astype(int)
    return t

def day_context(sym):
    b = pd.read_csv(f'{CACHE}/{sym}.csv', header=None, names=['ep', 'o', 'h', 'l', 'c', 'v', 'bv'])
    m = (b.ep % 86400) // 60; b = b[(m >= 570) & (m < 960)].copy(); b['m'] = (b.ep % 86400) // 60
    b['date'] = pd.to_datetime(b.ep, unit='s').dt.strftime('%Y%m%d').astype(int)
    g = b.groupby('date'); D = pd.DataFrame({'o': g.o.first(), 'c': g.c.last(), 'rng': g.h.max() - g.l.min()})
    D['atr'] = D.rng.shift(1).rolling(14).mean(); D['pc'] = D.c.shift(1)
    return b, D

def features(t, sym):
    b, D = day_context(sym); f = {k: np.full(len(t), np.nan) for k in ('POLE', 'PULL', 'FLAGB', 'MINS', 'RANGE', 'MOVE', 'GAP', 'VIX', 'NTH', 'VWAP')}
    bars = {d: x for d, x in b.groupby('date')}
    vix = pd.read_csv(f'{R}/data/regime/VIX_History.csv'); vix['date'] = pd.to_datetime(vix.DATE, format='%m/%d/%Y').dt.strftime('%Y%m%d').astype(int)
    vd, vc = vix.date.values, vix.CLOSE.values
    t = t.reset_index(drop=True); nth = t.groupby('date').cumcount() + 1
    for i, r in t.iterrows():
        if r.date not in D.index or r.date not in bars: continue
        a = D.at[r.date, 'atr']; o = D.at[r.date, 'o']; pc = D.at[r.date, 'pc']
        x = bars[r.date]; x = x[x.m < r.emin]
        f['POLE'][i] = abs(r.tgt - r.entry) / 2 / a; f['PULL'][i] = r.pull; f['FLAGB'][i] = r.flag_bars; f['MINS'][i] = r.emin - 570
        f['NTH'][i] = nth[i]; f['GAP'][i] = abs(o - pc) / a; f['MOVE'][i] = (r.entry - o) * r.d / a
        if len(x):
            f['RANGE'][i] = (x.h.max() - x.l.min()) / a
            tp = (x.h + x.l + x.c) / 3; vol = x.v.replace(0, np.nan)
            vw = (tp * vol).sum() / vol.sum() if vol.notna().any() else tp.mean()
            f['VWAP'][i] = (r.entry - vw) * r.d / a
        k = np.searchsorted(vd, r.date) - 1
        if k >= 0: f['VIX'][i] = vc[k]
    for k, v in f.items(): t[k] = v
    return t

def welch(a, b):
    if len(a) < 3 or len(b) < 3: return np.nan
    return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))

PER = {'2010-19': (20100701, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
nq = features(trades('NQ'), 'NQ'); es = features(trades('ES'), 'ES')
def yrs(x):
    d = pd.to_datetime(x.date.astype(str)); return max((d.max() - d.min()).days / 365.25, 0.5)
top = nq.net >= nq.net.quantile(0.9)
L = [__doc__.strip().splitlines()[0], '',
     f'NQ {len(nq)} trades, net/trade ${nq.net.mean():.1f}; ES {len(es)} trades, net/trade ${es.net.mean():.1f}; $5/contract cost',
     'Δmean / Δtotal = kept vs all, $/trade and $/yr; t = Welch kept vs skipped (2010-19); top10% = share of NQ top-decile winners skipped', '']
L.append(f'{"feature":7s} {"skip":>16s} | ' + ' | '.join(f'{k}: Δmean Δtot/yr' for k in PER) + ' | ES: Δmean Δtot/yr |  t2010 top10% | verdict')
passed = []
for ft in ('POLE', 'PULL', 'FLAGB', 'MINS', 'RANGE', 'MOVE', 'GAP', 'VIX', 'NTH', 'VWAP'):
    lo, hi = PER['2010-19']; ins = nq[(nq.date >= lo) & (nq.date <= hi) & nq[ft].notna()]
    if ft == 'NTH': edges = [-np.inf, 1.5, np.inf]
    else: q = ins[ft].quantile([1 / 3, 2 / 3]).values; edges = [-np.inf, q[0], q[1], np.inf]
    lab = lambda x: pd.cut(x[ft], edges, labels=False)
    worst = int(ins.groupby(lab(ins)).net.mean().idxmin())
    desc = f'{"<" if worst == 0 else ">" if worst == len(edges) - 2 else "mid"} ' + (f'{edges[1]:.2f}' if worst == 0 else f'{edges[-2]:.2f}' if worst == len(edges) - 2 else f'{edges[1]:.2f}-{edges[2]:.2f}')
    row, ok = [], True
    def chg(x, strict):
        x = x[x[ft].notna()]; sk = lab(x) == worst; kept = x[~sk]
        dm = kept.net.mean() - x.net.mean(); dt = -x[sk].net.sum() / yrs(x)
        good = (dm > 0 and dt > 0) if strict else (dm >= 0 and dt >= 0)
        return dm, dt, good, kept, x[sk]
    for k, (a, b) in PER.items():
        dm, dt, good, kept, sk = chg(nq[(nq.date >= a) & (nq.date <= b)], k != '2025-26'); ok &= good; row.append(f'{k}: {dm:+5.1f} {dt:+7.0f}')
        if k == '2010-19': t = welch(kept.net, sk.net)
    dm, dt, good, _, _ = chg(es, True); ok &= good; row.append(f'ES: {dm:+5.1f} {dt:+7.0f}')
    sh = (lab(nq[top & nq[ft].notna()]) == worst).mean()
    ok &= (t >= 3) and (sh <= 0.30)
    if ok: passed.append((ft, edges, worst))
    L.append(f'{ft:7s} {desc:>16s} | ' + ' | '.join(row) + f' | {t:5.2f} {100 * sh:5.0f}% | {"PASS" if ok else "fail"}')
L += ['', f'PASS: {", ".join(p[0] for p in passed) if passed else "none"}']
if passed:   # re-run the launch combo with each passing filter (abk_combo.py, FLAGS_CSV)
    for ft, edges, worst in passed:
        keep = pd.cut(nq[ft], edges, labels=False) != worst
        name = f'flags_skip_{ft.lower()}_trades.csv'; nq[keep][COLS[:12]].to_csv(f'{OUT}/{name}', header=False, index=False)
        r = subprocess.run(['python3', f'{R}/research/programs/abk_combo.py'], env={**os.environ, 'FLAGS_CSV': name}, capture_output=True, text=True)
        L += ['', f'COMBO with {ft} skip (FLAGS_CSV={name}):'] + r.stdout.strip().splitlines()[2:]
open(f'{OUT}/flag_skip_filter.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
