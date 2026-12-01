#!/usr/bin/env python3
"""eval_todo_round.py — research/preregistered/2026-11-30_eval_todo_round.md. Read-only research.
The to-do round of 2026-11-30 on the live evaluation's pass rate: both day filters together, account shape, entry buffer, target as a
pole multiple, side after 10:00, jobs-report days late, day-limit overshoot, start filters. Shared code of eval_abc.py.
→ out/eval_todo_round.txt, out/eval_todo_round/"""
import os, copy
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_abc.py').read()
src = src[:src.index("say(); say('A — ACCOUNT LEVEL')")]
for a, b in (("out/eval_abc.txt'", "out/eval_todo_round.txt'"), ("out/eval_abc'", "out/eval_todo_round'"),
             ("EVALUATION PASS RATE — GROUPS A, B, C", "EVALUATION — THE TO-DO ROUND OF 2026-11-30"),
             ("day = min(day, -dll) if liqd else day", "day = (min(day, -dll) - pol.get('over', 0.0)) if liqd else day")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(src)                                                     # stops with VERDICT: INVALID (written to this program's output) when LIVE is not reproduced

FD = sorted(LV.byday); G = SN.reindex(FD)
def dayset(mask): return set(G.index[np.asarray(pd.Series(np.asarray(mask)).fillna(False), dtype=bool)].tolist())
ow = np.array([opex_week(d) for d in FD]); small = (G.gapx < G.gapx_med).values
SN['a67'] = SN.atr.rolling(250).quantile(2 / 3).shift(1)

say(); say('PART 1 — both day filters together'); say(HDR)
for nm, m in (('1 small gap (control 62 / 61)', small), ('1 skip expiry week (control 59 / 55)', ~ow), ('1 small gap AND not expiry week', small & ~ow)):
    ds = dayset(m)
    if 'control' in nm:
        r = run(LV, {'days': ds}); say(f"{nm:<34} | {100*r['MAIN'][0]:4.0f}% {r['MAIN'][1]:5.1f} | {100*r['RECENT'][0]:4.0f}% {r['RECENT'][1]:5.1f} | not judged again · trades {100*np.mean(np.asarray(pd.Series(m).fillna(False), dtype=bool)):.0f} % of flag days")
    else: judge(nm, LV, {'days': ds}, twin=('days', ds), note=f'trades {100*np.mean(np.asarray(pd.Series(m).fillna(False), dtype=bool)):.0f} % of flag days')

say(); say('PART 2 — account shape, a map (target $3,000; day flatten 55 % of the room; pass rate MAIN / RECENT in %, median sessions MAIN). Live: room $2,000, 20 MNQ')
N = len(LV.rows); say(f"{'room':<10}" + ''.join(f'{str(q) + " MNQ":>20}' for q in (10, 20, 30)))
for room in (1500.0, 1750.0, 2000.0, 2500.0, 3000.0):
    ROOM = room; cells = []
    for q in (10, 20, 30):
        r = run(LV, {'dll': 0.55 * room, 'qv': np.full(N, q)}); cells.append(f"{100*r['MAIN'][0]:3.0f} / {100*r['RECENT'][0]:3.0f}  ({r['MAIN'][1]:.0f})")
    say(f"${int(room):<9,}" + ''.join(f'{c:>20}' for c in cells))
ROOM = 2000.0

say(); say('PART 4 — entry buffer (the order N ticks farther; stop and target prices unchanged; an unfilled order uses no slot)')
ALL = FlagList(replay('all99', {'max_daily_trades': 99, 'daily_loss_limit': -1e9, 'daily_loss_flatten': -1e9})); say(f'  list with no daily cap: {ALL.parity()}')
r2 = run(ALL, {}); say(f"  buffer 0, first two a day: MAIN {100*r2['MAIN'][0]:.0f} % · RECENT {100*r2['RECENT'][0]:.0f} % — should match LIVE"); say(HDR)
def buffered(FL, buf):
    X = copy.copy(FL); rows = []; P = []; keep = np.zeros(len(FL.rows), dtype=bool)
    for i, (r, p) in enumerate(zip(FL.rows, FL.P)):
        rows.append(r); P.append(p)
        if p is None: keep[i] = True; continue                # no path: the list's own result, as live
        w = p[:9]; hit = np.flatnonzero(w >= buf - 1e-9); dead = np.flatnonzero(w <= r.fs + 1e-9)
        if not hit.size or (dead.size and dead[0] < hit[0]): continue
        j = int(hit[0]); keep[i] = True
        rows[-1] = r._replace(fs=r.fs - buf, ft=r.ft - buf, risk=r.risk + buf); P[-1] = np.r_[0.0, p[j:] - buf]
    X.rows = rows; X.P = P; return X, keep
for nt in (2, 4, 6, 8):
    if not ALL.valid: say(f'4 entry buffer {nt} ticks | INVALID list'); continue
    X, keep = buffered(ALL, nt * 0.25); judge(f'4 entry buffer +{nt} ticks', X, {'keep': keep}, note=f'{100*(1 - keep.mean()):.0f} % of orders not filled')

say(); say('PART 5 — target = k × the pole (engine replay; live k = 2.0)'); say(HDR)
for k in (0.75, 1.0, 1.25, 1.5, 3.0):
    try: X = FlagList(replay(f'tgt_{int(k*100)}', {'wf_tgt_k': k}))
    except Exception as ex: say(f'5 target {k} × pole | replay failed: {ex}'); continue
    judge(f'5 target {k:.2f} × pole', X, {}, note=f'{len(X.rows)} flags')

say(); say('PART 6 — side after 10:00'); say(HDR)
def side10(d):
    a = DAYS[d]; i = np.searchsorted(a[:, 0], 600); 
    if i >= len(a) or a[i, 0] != 600: return 0
    return int(np.sign(a[i, 4] - SN.open.get(d, np.nan))) if SN.open.get(d, np.nan) == SN.open.get(d, np.nan) else 0
S10 = {d: side10(d) for d in DAYS}
k6 = np.array([r.m0 <= 600 or r.s == S10.get(r.date, 0) for r in LV.rows])
judge('6a after 10:00 only with the 10:00 side', LV, {'keep': k6}, twin=('flags', k6), note=f'keeps {100*k6.mean():.0f} % of flags')
try:
    BS = FlagList(replay('bothsides', {'wf_gap': False, 'max_daily_trades': 99, 'daily_loss_limit': -1e9, 'daily_loss_flatten': -1e9}))
    gs = {d: int(np.sign(SN.gap.get(d, 0.0))) if SN.gap.get(d, np.nan) == SN.gap.get(d, np.nan) else 0 for d in DAYS}
    kb = np.array([(r.s == gs.get(r.date, 0)) if r.m0 <= 600 else (r.s == S10.get(r.date, 0)) for r in BS.rows])
    rg = run(BS, {'keep': np.array([r.s == gs.get(r.date, 0) for r in BS.rows])})
    say(f"  (both-sides replay, gap side only, first two: MAIN {100*rg['MAIN'][0]:.0f} % · RECENT {100*rg['RECENT'][0]:.0f} % — should be near LIVE; {BS.parity()})")
    judge('6b gap side to 10:00, then the 10:00 side', BS, {'keep': kb}, note=f'{int(kb.sum())} flags qualify')
except Exception as ex: say(f'6b | replay failed: {ex}')

say(); say('PART 7 — jobs-report days: flags only later'); say(HDR)
for t, lab in ((600, '10:00'), (630, '10:30')):
    k7 = np.array([(r.date not in NFP) or r.m0 >= t for r in LV.rows]); judge(f'7 NFP days: flags from {lab} only', LV, {'keep': k7}, twin=('flags', k7), note=f'removes {int((~k7).sum())} flags')

say(); say('PART 8 — day-limit overshoot (a measurement; a day ended by the flatten closes this much past −$1,100)')
for o in (0.0, 40.0, 65.0, 100.0):
    r = run(LV, {'over': o}); say(f"  overshoot ${o:>3.0f}: MAIN {100*r['MAIN'][0]:.1f} % · RECENT {100*r['RECENT'][0]:.1f} %")

say(); say('PART 9 — start filters (pass rate of the starts in the subset; percentile of 1,000 random start sets; not judged)')
def start_subsets(label, sub):
    for nm, (lo, hi) in PER.items():
        allr = [(s, BASE['R'][s][0]) for s in STARTS if lo <= s <= hi and BASE['R'][s][0] is not None]; res = np.array([x[1] for x in allr]); m = np.array([bool(sub(x[0])) for x in allr])
        if m.sum() < 10: say(f'  {label}, {nm}: {int(m.sum())} starts — too few'); continue
        p = res[m].mean(); tw = [res[RNG.choice(len(res), int(m.sum()), replace=False)].mean() for _ in range(1000)]
        say(f'  {label}, {nm}: {100*p:.0f} % of {int(m.sum())} starts (all starts {100*res.mean():.0f} %; {100*np.mean(np.array(tw) <= p):.0f}th pct of random start sets)')
start_subsets('start on a small-gap day', lambda s: SN.gapx.get(s, np.nan) < SN.gapx_med.get(s, np.nan))
start_subsets('start outside expiry week', lambda s: not opex_week(s))
start_subsets('start on a high-ATR-third day', lambda s: SN.atr.get(s, np.nan) > SN.a67.get(s, np.nan))
say()
say(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of ' + str(NJ) + ' — ' + '; '.join(WIN) if WIN else 'FAIL 0 of ' + str(NJ)} "
    f"(bar: +5 points on MAIN and RECENT, median sessions ≤ LIVE + 5, ≥ LIVE in 4 of 5 start years, filters ≥ 95th pct of random)")
open(OUT, 'w').write('\n'.join(L) + '\n')
