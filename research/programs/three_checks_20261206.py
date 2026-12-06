#!/usr/bin/env python3
"""three_checks_20261206.py — research/preregistered/2026-12-06_three_checks.md. Read-only.
1 the Fed-day skip through the pass-rate model · 2 last entry 11:00 from the current room · 3 the funded book inside the day."""
import os, sys, statistics as St
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; PR = f'{ROOT}/research/programs'; OUTF = f'{PR}/out/three_checks_20261206.txt'; LL = []
def out(s=''): print(s, flush=True); LL.append(s)

# ───────── check 1 ─────────
src = open(f'{PR}/day_filter_oos.py').read(); src = src[:src.index("say('# The day filter on years")]
ns = {}; exec(src.replace('day_filter_oos.txt', 'three_checks_tmp.txt'), ns)
K, FD, BY, PLAN, USD = ns['K'], ns['FD'], ns['BY'], ns['PLAN'], ns['USD']
fomc = {int(l[:10].replace('-', '')) for l in open(f'{ROOT}/config/skip_days/fomc.txt') if l[:4].isdigit()}
def ev(i, skip):
    bal = 0.0; floor = -PLAN['room']
    for d in FD[i:]:
        if d in skip: continue
        day = 0.0; hit = False
        for p in BY[d]:
            day += p * USD
            if day <= -PLAN['dll']: day = -PLAN['dll']; break
            if bal + day >= PLAN['target']: hit = True; break
        bal += day
        if hit: return 1
        if bal <= floor: return 0
        floor = max(floor, min(bal - PLAN['room'], PLAN['lock']))
    return None
def rate(lo, hi, skip):
    x = [ev(i, skip) for i, d in enumerate(FD) if lo <= d <= hi]; x = [a for a in x if a is not None]; return 100 * sum(x) / max(1, len(x))
out('# Three checks on decisions already made — research/preregistered/2026-12-06_three_checks.md'); out()
out('## Check 1 — the Fed-day skip through the pass-rate model')
rng = np.random.default_rng(20261206); ok1 = True
for lo, hi, nm in ((20110801, 20161231, '2011-16'), (20170101, 20211031, '2017-21'), (20211126, 20260930, '2021-26')):
    a = rate(lo, hi, set()); b = rate(lo, hi, fomc); fd_in = [d for d in FD if lo <= d]; nf = sum(d in fomc for d in fd_in)
    rnd = [rate(lo, hi, set(rng.choice(fd_in, nf, replace=False).tolist())) for _ in range(200)]
    q = K[(K.date >= lo) & (K.date <= hi) & K.date.isin(fomc)]; usd = q.net.sum() * USD
    ok1 = ok1 and b >= a - 1e-9 and usd < 0
    out(f'  {nm}: every day {a:.1f} % | Fed days skipped {b:.1f} % ({b - a:+.1f}) | better than {100 * np.mean(np.array(rnd) <= b):.0f} % of random skips | Fed-day flags: {len(q)}, ${usd:,.0f}, {100 * (q.net > 0).mean() if len(q) else 0:.0f} % winners')
out(f"  → {'SUPPORTED' if ok1 else 'NOT SUPPORTED'}"); out()

# ───────── check 2 ─────────
os.chdir(PR)
src = open(f'{PR}/eval_from_962.py').read(); src = src[:src.index("BASE = run3(LV, {})")].replace("open(OUT, 'w')", "open('/dev/null', 'w')").replace("PR = os.path.dirname(os.path.abspath(__file__))", f"PR = '{PR}'")
g2 = {'__file__': f'{PR}/eval_from_962.py', '__name__': 'x'}; exec(src, g2)
LV, run3, small, noex, LIVE, FlagList = g2['LV'], g2['run3'], g2['small'], g2['noex'], g2['LIVE'], g2['FlagList']
raw = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None); t = raw[3].str[:2].astype(int) * 60 + raw[3].str[3:].astype(int)
os.makedirs(f'{PR}/out/three_checks_20261206', exist_ok=True); cut = f'{PR}/out/three_checks_20261206/flags_before_1100.csv'
raw[t < 660].to_csv(cut, header=False, index=False); L11 = FlagList(cut)
out('## Check 2 — last entry at 11:00, from $962 of room (passed within 40 sessions / dead on the first losing day; older starts · recent starts)')
out(f'  flags entered at or after 11:00: {int((t >= 660).sum())} of {len(raw)} · cut list: {L11.parity()}')
ok2 = True
for nm, days in (('with the day filter (live)', small & noex), ('every day', None)):
    v = {} if days is None else {'days': days}; a = run3(LV, v); b = run3(L11, v)
    f = lambda r: f"{100 * r['MAIN'][0]:.0f} % / {100 * r['MAIN'][2]:.0f} % · {100 * r['RECENT'][0]:.0f} % / {100 * r['RECENT'][2]:.0f} %"
    out(f'  {nm}: to 11:30 {f(a)} | to 11:00 {f(b)}')
    if days is not None: ok2 = all(b[k][0] >= a[k][0] - 1e-9 and b[k][2] <= a[k][2] + 1e-9 for k in ('MAIN', 'RECENT'))
out(f"  → {'WORTH DOING' if ok2 else 'NOT WORTH DOING by the rule set before the run'}"); out()

# ───────── check 3 ─────────
sys.path.insert(0, '/home/theone/Desktop/bot'); os.chdir('/home/theone/Desktop/bot')
from ui.routers import stages as SG
d = SG.build(); fdx = pd.DataFrame(d['stages'][1]['rows'], columns=d['cols'])
def book(fq, hq):
    x = fdx[fdx.leg.isin(['flags', 'hold'])].copy(); per1 = x.usd / x.leg.map(SG.FUNDED)
    x['pnl'] = np.where(x.leg == 'flags', per1 * fq, per1 * hq)
    worst = np.where(x.leg == 'flags', (x.stop_pts.fillna(0) + 0.75) * 2.0 * fq, (x.mae.abs().fillna(0) + 0.75) * 2.0 * hq)
    x['worst'] = np.where(x.pnl != 0, worst, 0.0)
    g = x.groupby('date').agg(pnl=('pnl', 'sum'), worst=('worst', 'sum')); g = g[(g.pnl != 0) | (g.worst != 0)]
    return list(zip(g.index, g.pnl, g.worst))
def funded(days, plan=SG.PLAN):
    touch = 0; n = 0; closest = 1e9; fails = 0
    for s in range(len(days)):
        bal = 0.0; floor = -plan['room']; cyc = []; npay = 0; hit = False
        for i in range(s, len(days)):
            _, u, w = days[i]; u = max(u, -plan['dll'])
            closest_i = bal - min(w, plan['dll']) - floor
            if closest_i <= 0: hit = True
            closest = min(closest, closest_i)
            bal += u; cyc.append(u)
            if bal <= floor: fails += 1; break
            if hit: break
            floor = max(floor, min(bal - plan['room'], plan['lock'])); prof = sum(cyc)
            if bal > plan['buffer'] and prof >= plan['min_profit'] and max(max(cyc), 0.0) <= plan['cons'] * prof:
                amt = min(plan['cap1'] if npay == 0 else plan['capn'], bal - plan['buffer'])
                if amt >= plan['min_pay']:
                    bal -= amt; npay += 1; cyc = []
                    if npay >= plan['max_payouts']: break
        n += 1; touch += hit
    return 100 * touch / n, closest, 100 * fails / n, n
out('## Check 3 — the funded book inside the day (every trade of the day at its worst point at once)')
ok3 = None
for nm, fq, hq in (('flags 1 MNQ + hold 1 MNQ (the chosen book)', 1, 1), ('hold 2 MNQ alone', 0, 2), ('flags 1 MNQ alone', 1, 0), ('hold 1 MNQ alone', 0, 1)):
    days = book(fq, hq); t_, c_, f_, n_ = funded(days)
    if ok3 is None: ok3 = t_ == 0
    out(f'  {nm}: {n_} accounts · touched the level inside a day {t_:.1f} % · lost at a close {f_:.1f} % · closest the balance came to the level ${c_:,.0f} · worst single-day bound ${max(w for _, _, w in days):,.0f}')
out(f"  → {'SAFE under the bound' if ok3 else 'NOT SAFE under the bound: some accounts touch the level inside a day'}")
open(OUTF, 'w').write('\n'.join(LL) + '\n')
