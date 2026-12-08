#!/usr/bin/env python3
"""gap_vs_implied_move.py — research/preregistered/2026-12-07_gap_vs_implied_move.md. Read-only research.
The live flag day filter with the VXN-implied move as its yardstick in place of ATR14. Code of eval_from_962.py unchanged.
→ out/gap_vs_implied_move.txt"""
import os, calendar, datetime as dt, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_from_962.py').read()
i0 = src.index('PR = os.path.dirname'); i1 = src.index("HDR = f\"{'variant'")
assert src.count('eval_from_962.txt') >= 1
exec(src[i0:i1].replace("OUT = f'{PR}/out/eval_from_962.txt'", "OUT = f'{PR}/out/gap_vs_implied_move.txt'"))
ROOT = os.path.dirname(os.path.dirname(PR))
V = pd.read_csv(f'{ROOT}/data/regime/VXN_History.csv'); V['d'] = pd.to_datetime(V.DATE, format='%m/%d/%Y').dt.strftime('%Y%m%d').astype(int)
vx = V.set_index('d').CLOSE.reindex(SN.index).ffill(limit=2)
SN['em'] = SN.close.shift(1) * vx.shift(1) / 100 / np.sqrt(252)
SN['gape'] = SN.gap.abs() / SN.em; SN['gape_med'] = SN.gape.rolling(250).median().shift(1)
ok_e = {d for d in FD if d in SN.index and SN.gape[d] < SN.gape_med[d]}; half = {d for d in FD if d in SN.index and SN.gape[d] < 0.5}
live = small & noex
say(f"implied move EM = prior close × prior VXN ÷ 100 ÷ √252: median {SN.em[SN.index >= 20211126].median():.0f} pts against ATR14 {SN.atr[SN.index >= 20211126].median():.0f} pts; "
    f"median |gap| ÷ EM {SN.gape[SN.index >= 20211126].median():.2f}")
say(f"flag days {len(FD)} · live filter {len(live)} · V1 {len(ok_e & noex)} (shared with live {len(live & ok_e & noex)}) · V2 {len(ok_e)} · V3 {len(half & noex)}")
HDR = f"{'variant':<58} | MAIN: passed ≤ 40 sessions, median sessions, dead ≤ 40, still open, dead on 1st losing day | RECENT the same | vs LIVE | years ≥ BASE | verdict"
def line(n, r, tail=''): a, b = r['MAIN'], r['RECENT']; return f"{n:<58} | {100*a[0]:4.0f}% {a[1]:5.1f} {100*a[3]:4.0f}% {100*a[4]:4.0f}% {100*a[2]:4.0f}% | {100*b[0]:4.0f}% {b[1]:5.1f} {100*b[3]:4.0f}% {100*b[4]:4.0f}% {100*b[2]:4.0f}% | {tail}"
LIVE_R = run3(LV, dict(days=live)); a1, b1 = LIVE_R['MAIN'], LIVE_R['RECENT']
say(); say(HDR); say(line('BASE: no day filter', BASE)); say(line('LIVE: small gap by ATR14 AND not expiry week', LIVE_R))
VAR = [('V1 small gap by implied move AND not expiry week', ok_e & noex), ('V2 small gap by implied move, expiry week allowed', ok_e),
       ('V3 gap under half the implied move AND not expiry week', half & noex)]
rng = np.random.default_rng(20261207); WIN = []
for n_, ds_ in VAR:
    r = run3(LV, dict(days=ds_)); da, db = 100 * (r['MAIN'][0] - a1[0]), 100 * (r['RECENT'][0] - b1[0]); yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027))
    m = []
    for _ in range(200):
        q = run3(LV, dict(days=set(rng.choice(FD, len(ds_), replace=False).tolist()))); m.append((q['MAIN'][0] + q['RECENT'][0]) / 2)
    p95 = float(np.percentile(m, 95)); mine = (r['MAIN'][0] + r['RECENT'][0]) / 2
    ok = da >= 3 and db >= 3 and yrs >= 4 and mine > p95
    if ok: WIN.append(n_)
    say(line(n_, r, f"{da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs | {'REPLACES LIVE' if ok else 'no'} | random day sets: mean {100*np.mean(m):.0f} %, 95th pct {100*p95:.0f} %, this {100*mine:.0f} %"))
say()
say(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of 3 — ' + '; '.join(WIN) if WIN else 'FAIL 0 of 3 — keep the live filter (gap against ATR14)'} "
    f"(bar: +3 points above the LIVE filter on MAIN and RECENT, ≥ BASE in 4 of 5 start years, above random day sets)")
open(OUT, 'w').write('\n'.join(L) + '\n')
