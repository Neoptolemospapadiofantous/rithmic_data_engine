#!/usr/bin/env python3
"""step_ablation.py — research/preregistered/2026-12-07_step_ablation.md. Read-only research.
The live flag rule with ONE step removed at a time, on the evaluation's pass rate from the live account's state (balance −$220.00,
level −$1,182.20, room $962.20). Lists come from build-exp/wick_flag_replay_gate on config/abk_flags_config.json with one key changed.
Shared code of eval_from_962.py unchanged. → out/step_ablation.txt (+ out/step_ablation/*.csv, the variant lists)"""
import os, json, subprocess, calendar, datetime as dt, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__))
src3 = open(f'{PR}/eval_from_962.py').read()
src3 = src3[:src3.index("say('THE EVALUATION FROM $962")]
assert src3.count('eval_from_962.txt') >= 2
exec(src3.replace('eval_from_962.txt', 'step_ablation.txt'))
L.clear(); OUT = f'{PR}/out/step_ablation.txt'; OD = f'{PR}/out/step_ablation'; os.makedirs(OD, exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(PR)); BIN = f'{ROOT}/build-exp/wick_flag_replay_gate'
EARN, CPI, FOMC, OPEX = ('research/programs/inputs_earnings/megacap_earnings_edgar.txt', 'config/skip_days/cpi.txt', 'config/skip_days/fomc.txt',
                         'config/skip_days/opex_week.txt')
def done(v): say(); say(v); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit

def ev4(start, FL, v, bal0=BAL0, floor0=FLOOR0):
    """ev3 of eval_from_962.py with two more options: maxn (flags a day) and freeskip (a flag skipped for its stop uses no slot)"""
    bal = bal0; floor = floor0; i0 = AIDX[start]; cap = v.get('cap', 40.0); days = v.get('days'); maxn = v.get('maxn', 2); free = v.get('freeskip', False); lost = 0
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0; n = 0
        if days is None or d in days:
            for i in FL.byday.get(d, ()):
                if n >= maxn: break
                r = FL.rows[i]; p = FL.P[i]
                if cap is not None and r.risk > cap:
                    if not free: n += 1
                    continue
                n += 1; usd = 40.0
                if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
                else:
                    need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP; lim = min(r.ft, need)
                    f, why = one(FL, i, None, lim, liq, need)
                    pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and f <= liq + 1e-9 and liq > r.fs
                day += pnl
                if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1, 0
                if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
        if day < 0: lost += 1
        bal += day
        if bal <= floor: return 0, k - i0 + 1, int(lost == 1)
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None, 0
def run4(FL, v):
    Rr = {s: ev4(s, FL, v) for s in STARTS}
    def stat(lo, hi):
        x = [Rr[s] for s in STARTS if lo <= s <= hi]; ps = [a[1] for a in x if a[0] == 1 and a[1] <= H]
        dead = sum(1 for a in x if a[0] == 0 and a[1] <= H); n = max(1, len(x))
        return (len(ps) / n, S.median(ps) if ps else float('nan'), sum(a[2] for a in x) / n, dead / n, 1 - (len(ps) + dead) / n)
    o = {k: stat(*w) for k, w in PER.items()}; o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; return o

say('THE LIVE FLAG RULE WITH ONE STEP REMOVED AT A TIME — pass rate from the live state (balance −$220.00, room $962.20; 20 MNQ; 1-minute paths)')
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv'); say(f'live list: {LV.parity()}')
def fresh(lo, hi):
    x = [ev3(s, LV, dict(cap=30.0), 0.0, -ROOM)[0] for s in STARTS if lo <= s <= hi]; x = [a for a in x if a is not None]; return 100 * sum(x) / max(1, len(x))
F0 = {k: fresh(*w) for k, w in PER.items()}; say(f"check 1, fresh start, 30-point rule, finished attempts: MAIN {F0['MAIN']:.1f} % · RECENT {F0['RECENT']:.1f} % — must be 52 % / 48 %")
if not LV.valid or abs(F0['MAIN'] - 52) > 1.5 or abs(F0['RECENT'] - 48) > 1.5: done('VERDICT: INVALID — check 1: the program does not reproduce the live rule from a fresh start (52 % / 48 %); nothing is judged')

# day features (eval_from_962.py / eval_abc.py definitions)
X = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c']); X = X[X.t >= 1598918400]
X['m'] = (X.t % 86400) // 60; X['dd'] = X.t // 86400; R = X[(X.m >= 570) & (X.m <= 959)]; g = R.groupby('dd')
SN = pd.DataFrame({'open': g.o.first(), 'high': g.h.max(), 'low': g.l.min(), 'close': g.c.last(), 'n': g.o.size()})
SN['d'] = [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in SN.index]
SN = SN[[dt.date(d // 10000, d // 100 % 100, d % 100).weekday() < 5 for d in SN.d]]; SN = SN[SN.n >= 200].set_index('d')
SN['gap'] = SN.open - SN.close.shift(1); SN['atr'] = (SN.high - SN.low).rolling(14).mean().shift(1)
SN['gapx'] = SN.gap.abs() / SN.atr; SN['gapx_med'] = SN.gapx.rolling(250).median().shift(1)
del X, R
def opex_week(d):
    x = dt.date(d // 10000, d // 100 % 100, d % 100); fr = [w[calendar.FRIDAY] for w in calendar.monthcalendar(x.year, x.month) if w[calendar.FRIDAY]][2]
    f = dt.date(x.year, x.month, fr); return f - dt.timedelta(days=4) <= x <= f
SMALL = {int(d) for d in SN.index if SN.gapx[d] < SN.gapx_med[d]}
FD = sorted(LV.byday); small = {d for d in FD if d in SMALL}; noex = {d for d in FD if not opex_week(d)}
c2 = run3(LV, dict(days=small & noex)); say(f"check 2, the 2026-12-06 filter on the live list: MAIN {100*c2['MAIN'][0]:.1f} % · RECENT {100*c2['RECENT'][0]:.1f} % — must be 43 % / 34 %")
if abs(100 * c2['MAIN'][0] - 43) > 2 or abs(100 * c2['RECENT'][0] - 34) > 2: done('VERDICT: INVALID — check 2: the 2026-12-06 result (43 % / 34 %) is not reproduced; nothing is judged')
c3a = {s: ev3(s, LV, dict(days=small & noex)) for s in STARTS}; c3b = {s: ev4(s, LV, dict(days=small & noex)) for s in STARTS}
say(f"check 3, this program's loop against eval_from_962.py's loop on the same list: {'identical' if c3a == c3b else 'DIFFERENT'}")
if c3a != c3b: done('VERDICT: INVALID — check 3: the evaluation loop of this program differs from eval_from_962.py; nothing is judged')

# variant lists
CFG0 = json.load(open(f'{ROOT}/config/abk_flags_config.json')); LASTD = str(ALLS[-1])
def make(tag, over):
    c = dict(CFG0); c.update({'wf_to': 90, 'wf_skip_news': ','.join([EARN, CPI, FOMC, OPEX])}); c.update(over)
    cf = f'{OD}/{tag}.json'; json.dump(c, open(cf, 'w'), indent=1); out = f'{OD}/{tag}.csv'
    with open(out, 'w') as fo:
        rc = subprocess.run(['nice', '-n', '19', BIN, cf, f'{LIVE}/cache', '20211001', LASTD], cwd=ROOT, stdout=fo, stderr=subprocess.DEVNULL).returncode
    if rc != 0 or os.path.getsize(out) == 0: done(f'VERDICT: INVALID — the replay failed for the list {tag} (exit {rc}); nothing is judged')
    FL = FlagList(out)
    if not FL.valid: done(f'VERDICT: INVALID — check 4: the list {tag} fails its parity check ({FL.parity()}); nothing is judged')
    return FL
def skips(*drop): return {'wf_skip_news': ','.join(f for f in (EARN, CPI, FOMC, OPEX) if f not in drop)}
BL = make('base', {}); say(f'BASE list: {BL.parity()}')
M5 = make('m5', {'max_daily_trades': 5})
same2 = [d for d in BL.byday if [(BL.rows[i].hhmm, BL.rows[i].entry) for i in BL.byday[d][:2]] == [(M5.rows[i].hhmm, M5.rows[i].entry) for i in M5.byday.get(d, [])[:2]]]
say(f"5-a-day list: its first two flags of the day equal BASE's on {100*len(same2)/max(1,len(BL.byday)):.1f} % of BASE's flag days")
if len(same2) < 0.99 * len(BL.byday): done("VERDICT: INVALID — the 5-a-day list's first two flags differ from BASE's on more than 1 % of days; nothing is judged")
E0 = dict(days=SMALL)
VAR = [('D1 no mega-cap earnings skip', skips(EARN), E0), ('D2 no CPI skip', skips(CPI), E0), ('D3 no Fed-day skip', skips(FOMC), E0),
       ('D4 no expiry-week skip', skips(OPEX), E0), ('D5 no gap-size filter', None, dict(days=None)), ('D6 no gap-side rule', {'wf_gap': False}, E0),
       ('W1 entries to 11:30', {'wf_to': 120}, E0), ('W2 entries all day', {'wf_to': 385}, E0),
       ('F1 pole of any size', {'wf_pole_x': 1.0}, E0), ('F2 no share-of-bars rule in the pole', {'wf_pole_up': 0.0}, E0),
       ('F3 any pullback depth', {'wf_pull_lo': 0.0, 'wf_pull_hi': 1.0}, E0), ('F4 no flag-range rule', {'wf_flag_range': 100.0}, E0),
       ('F5 no wick-size rule', {'wf_wick': 0.0}, E0), ('F6 no close-position rule', {'wf_pos': 0.0}, E0),
       ('T1 no stop limit', None, dict(days=SMALL, cap=None)), ('T2 a skipped flag uses no slot (lower bound)', 'm5', dict(days=SMALL, freeskip=True)),
       ('T3 no target', {'wf_tgt_k': 100.0}, E0), ('T4 up to 5 flags a day', 'm5', dict(days=SMALL, maxn=5))]

YRS = (ALLS[-1] // 10000 * 372 + ALLS[-1] // 100 % 100 * 31 - (2021 * 372 + 11 * 31)) / 372.0
def perflag(FL, v):
    """flags the rule would take (day set, stop limit, count a day; no account): a year, net R by period"""
    cap = v.get('cap', 40.0); days = v.get('days'); maxn = v.get('maxn', 2); free = v.get('freeskip', False); a = {'MAIN': [], 'RECENT': []}; n_all = 0
    for d, idx in FL.byday.items():
        if days is not None and d not in days: continue
        n = 0
        for i in idx:
            if n >= maxn: break
            r = FL.rows[i]
            if cap is not None and r.risk > cap:
                if not free: n += 1
                continue
            n += 1; n_all += 1; x = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) / max(r.risk, 0.25)
            a['MAIN' if d <= 20251031 else 'RECENT'].append(x)
    m = lambda z: f'{np.mean(z):+.2f} R' if z else '  n/a'
    return f"{n_all / YRS:4.0f} a yr, {m(a['MAIN'])} / {m(a['RECENT'])}"
BASE = run4(BL, E0); a0, b0 = BASE['MAIN'], BASE['RECENT']
HDR = f"{'variant':<46} | MAIN: passed ≤ 40 sessions, median sessions, dead ≤ 40 | RECENT the same | vs BASE | years ≥ BASE | flags taken, net R MAIN / RECENT | reading"
def line(n, r, tail=''): a, b = r['MAIN'], r['RECENT']; return f"{n:<46} | {100*a[0]:4.0f}% {a[1]:5.1f} {100*a[3]:4.0f}% | {100*b[0]:4.0f}% {b[1]:5.1f} {100*b[3]:4.0f}% | {tail}"
say(); say(HDR); say(line('BASE: the live rule tonight', BASE, f"            |           | {perflag(BL, E0)} |"))
REM, CAR = [], []; cache = {}
for n_, over, opt in VAR:
    if over is None: FL = BL
    elif over == 'm5': FL = M5
    else:
        tag = n_.split()[0]; FL = cache.get(tag) or make(tag, over); cache[tag] = FL
    r = run4(FL, opt); da, db = 100 * (r['MAIN'][0] - a0[0]), 100 * (r['RECENT'][0] - b0[0]); yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027))
    if da >= 5 and db >= 5 and yrs >= 4: tag_ = 'REMOVE (candidate)'; REM.append(n_)
    elif da <= -5 and db <= -5: tag_ = 'CARRIES WEIGHT'; CAR.append(n_)
    else: tag_ = 'no clear effect'
    say(line(n_, r, f"{da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs | {perflag(FL, opt)} | {tag_}"))
say(); say('by start year, passed within 40 sessions: ' + ' · '.join(f"{y} {100*BASE['yr'][y]:.0f} %" for y in range(2022, 2027)) + '  (BASE)')
say('carries weight (removal costs ≥ 5 points on MAIN and on RECENT): ' + ('; '.join(CAR) if CAR else 'none'))
say('18 variants judged at once: a single REMOVE can be luck — a candidate for a forward watch, never a config change from this file.')
done(f"VERDICT: {'PASS ' + str(len(REM)) + ' of ' + str(len(VAR)) + ' — REMOVE candidates: ' + '; '.join(REM) if REM else 'FAIL 0 of ' + str(len(VAR)) + ' — no step should be removed'} "
     f"(bar: the rule without the step ≥ BASE + 5 points on MAIN and on RECENT and ≥ BASE in 4 of 5 start years; {len(CAR)} step(s) carry weight)")
