#!/usr/bin/env python3
"""sess_news_skip.py — research/preregistered/2026-11-10_sess_news_skip.md. Read-only.
Session flag books (0.5 R trail, the /flags "Other sessions" rule) split by news day type; should a window skip news mornings?"""
import json, os, subprocess, tempfile, bisect, io
import numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
OUT = f'{R}/research/programs/out'
BIN = f'{R}/data/flags_forward/wick_flag_replay'
BASE = json.load(open(f'{R}/config/lucid50flex_flags_wide_config.json'))
# key, label, start HHMM, day offset, entry min, flat min, rth (wf_from, wf_to) — bot ui/routers/wickflags.py SESSION_WINDOWS
WIN = [('asia', 'Asia 18:00', 1800, -1, 60, 384, None), ('china', 'China/HK 21:30', 2130, -1, 60, 325, None),
       ('london', 'London 03:00', 300, 0, 60, 385, None), ('nypre', 'NY pre-mkt 07:00', 700, 0, 145, 145, None),
       ('ny0830', 'NY 08:30', 830, 0, 55, 55, None), ('midday', 'NY midday', 1130, 0, 210, 265, (120, 330)),
       ('last', 'NY last hour', 1500, 0, 50, 55, (330, 380))]
MK = {'NQ': (20.0, 0.25, f'{R}/data/edge_lab/cache/NQ.csv'), 'ES': (50.0, 0.10, f'{R}/data/edge_lab/cache/ES.csv')}
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']

def ymd(s): return pd.Timestamp(s).date()
cpi = {ymd(l[:10]) for l in open(f'{R}/config/skip_days/cpi.txt') if l[:2] == '20'}
rel = pd.read_csv(f'{R}/data/edge_lab/cache/releases.csv', header=None, names=['d', 'k'])
ppi = {pd.Timestamp(str(d)).date() for d, k in rel.values if k == 'ppi'}
nfp = {pd.Timestamp(str(d)).date() for d, k in rel.values if k == 'nfp'}
fomc = {ymd(l.strip()) for l in open(f'{R}/data/edge_lab/cache/fomc.txt') if l[:2] == '20'}
earn = sorted(pd.Timestamp(l.split(',')[0]) for l in open(f'{R}/research/programs/inputs_earnings/megacap_earnings_edgar.txt') if l[:2] == '20')

def rth_days(path):
    t = pd.read_csv(path, header=None, usecols=[0]).iloc[:, 0].values
    m = (t % 86400) // 60; t = t[(m >= 570) & (m <= 959)]
    return sorted(set(pd.to_datetime(t // 86400, unit='D').date))

def run(win, cache_dir):
    k, label, hhmm, off, ent, flat, rth = win
    cfg = dict(BASE, wf_gap=False, wf_skip_news='', wf_from=rth[0] if rth else 0, wf_to=rth[1] if rth else ent, wf_risk_usd=0.0,
               qty=1, qty_max=1, daily_loss_limit=-1e9)
    env = dict(os.environ, TRAIL_R='0.5', TRAIL_ARM='0', TRAIL_NOTGT='1')
    if not rth: env.update(SESS_START=str(hhmm), SESS_LEN=str(flat))
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f: json.dump(cfg, f); p = f.name
    try:
        r = subprocess.run([BIN, p, cache_dir, '20100701', '20261110'], capture_output=True, text=True, timeout=3000, env=env)
    finally: os.unlink(p)
    T = pd.read_csv(io.StringIO(r.stdout), header=None).iloc[:, :12]; T.columns = COLS
    return T

L = [__doc__.strip().splitlines()[0], '']
res = {}
for mk, (pv, cpts, path) in MK.items():
    days = rth_days(path)
    with tempfile.TemporaryDirectory() as td:
        os.symlink(path, f'{td}/NQ.csv')
        for w in WIN:
            T = run(w, td)
            T['d0'] = pd.to_datetime(T.date.astype(str)).dt.date
            # trading day served: windows starting the evening before serve the next RTH day
            T['td'] = [days[min(bisect.bisect_right(days, d), len(days) - 1)] if w[3] == -1 else d for d in T.d0]
            T['usd'] = T.pts * pv - 5.0; T['risk'] = (T.entry - T.stop).abs(); T = T[T.risk > 0].copy()
            T['R'] = (T.pts - cpts) / T.risk
            def earn_day(d):
                i = days.index(d) if d in days else None
                prev = days[i - 1] if i else None
                if prev is None: return False
                lo, hi = pd.Timestamp(prev) + pd.Timedelta(hours=16), pd.Timestamp(d) + pd.Timedelta(hours=9, minutes=30)
                j = bisect.bisect_right(earn, lo); return j < len(earn) and earn[j] <= hi
            ed = {d: earn_day(d) for d in set(T.td)}
            T['CPI'] = T.td.isin(cpi); T['PPI'] = T.td.isin(ppi); T['NFP'] = T.td.isin(nfp); T['FOMC'] = T.td.isin(fomc)
            T['EARN'] = T.td.map(ed); T['NEWS'] = T[['CPI', 'PPI', 'NFP', 'FOMC', 'EARN']].any(axis=1); T['NONE'] = ~T.NEWS
            T['yr'] = [d.year for d in T.td]
            res[(mk, w[0])] = T

PER = [('2010-19', 2010, 2019), ('2020-26', 2020, 2026), ('2025-26', 2025, 2026)]
YRS = {'2010-19': 9.5, '2020-26': 6.85, '2025-26': 1.85, 'all': 16.35}
TYPES = ['CPI', 'PPI', 'NFP', 'FOMC', 'EARN', 'NEWS', 'NONE']
L.append('per window × day type: n, net $/trade (1 contract, $5), R/trade; "skip $/yr" = window net $/yr change if the type is skipped')
passes = []
for w in WIN:
    T = res[('NQ', w[0])]; E = res[('ES', w[0])]
    L.append(f'\n== {w[1]}  (NQ all days: ' + ' | '.join(f'{p} n {len(T[(T.yr >= a) & (T.yr <= b)])} ${T[(T.yr >= a) & (T.yr <= b)].usd.mean():+.1f}' for p, a, b in PER) + ')')
    L.append(f'  {"type":5s} | ' + ' | '.join(f'{p}: {"n":>4s} {"$/tr":>7s} {"R/tr":>6s} {"skip$/yr":>8s}' for p, _, _ in PER) + f' | ES {"n":>4s} {"$/tr":>7s} | PASS')
    for X in TYPES:
        cells = []; ok = True
        for p, a, b in PER:
            S = T[(T.yr >= a) & (T.yr <= b)]; x = S[S[X]]
            dyr = -x.usd.sum() / YRS[p]
            cells.append(f'{p}: {len(x):4d} {x.usd.mean() if len(x) else float("nan"):+7.1f} {x.R.mean() if len(x) else float("nan"):+6.2f} {dyr:+8.0f}')
            if p != '2025-26': ok &= len(x) > 0 and x.usd.mean() < 0 and dyr > 0
        ex = E[E[X]]; ok &= len(ex) > 0 and ex.usd.mean() < 0
        if X == 'NONE': ok = False
        if ok: passes.append((w[1], X))
        L.append(f'  {X:5s} | ' + ' | '.join(cells) + f' | ES {len(ex):4d} {ex.usd.mean() if len(ex) else float("nan"):+7.1f} | {"PASS" if ok else "-"}')
L += ['', f'PASS cells: {len(passes)} of {len(WIN) * (len(TYPES) - 1)} (≈ 2 expected by chance): ' + (', '.join(f'{a}×{b}' for a, b in passes) or 'none')]
open(f'{OUT}/sess_news_skip.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
