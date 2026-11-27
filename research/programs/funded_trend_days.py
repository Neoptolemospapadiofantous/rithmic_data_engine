#!/usr/bin/env python3
"""funded_trend_days.py — research/preregistered/2026-11-04_funded_trend_days.md. Read-only.
Founder 2026-11-04: "if we have a funded account, only trade it on days where we are trending, and trade it with strategies that would
generate us the most." Trend-day filters known at the trade's decision time (the rule at the entry bar, the founder's 10:30 rule, the
walk-forward logistic trend-day model) × candidate funded strategies (+ first-signal books) × 1-3 MNQ, through a fresh Lucid Flex 50K
FUNDED account (funded_payout_legs.py model, DLL flatten fixed). Walk-forward choice 2017-24 (training from 2014-03), random-filter
controls, quarter-block bootstrap, sealed holdout 2025 starts.
Inputs: out/ftd/ftd_{days.csv,bars.f32,trades.csv} from funded_trend_days.cpp. Output: out/funded_trend_days.txt."""
import csv, random, statistics as st, bisect, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
COST, STOPX, REF = 1.36, 0.5, 307.0
HOLD_END = 20260305
F = dict(start=50000, dd=2000, dll=1200, lock_at=2100, wday=150, cap=2000, pmin=500, split=0.9)

# ---- day state
DAYS = list(csv.DictReader(open(f'{OUT}/ftd/ftd_days.csv')))
DI = {int(r['date']): i for i, r in enumerate(DAYS)}
BARS = np.fromfile(f'{OUT}/ftd/ftd_bars.f32', dtype=np.float32).reshape(len(DAYS), 390, 3)
def fnum(x):
    try: return float(x)
    except ValueError: return float('nan')
ATR = [float(r['atr']) for r in DAYS]; O930 = [float(r['o930']) for r in DAYS]
P1 = [fnum(r['p1030']) for r in DAYS]; C1 = [fnum(r['cut1030']) for r in DAYS]; P0 = [fnum(r['p0930']) for r in DAYS]; C0 = [fnum(r['cut0930']) for r in DAYS]
SES = sorted(d for d in DI if d <= HOLD_END); IDX = {d: i for i, d in enumerate(SES)}; NS = len(SES)

def state(d, kb):
    """(path, move) at completed bar kb (0 = the 09:30 bar) or None."""
    i = DI.get(d)
    if i is None or kb < 0: return None
    c, h, l = (float(v) for v in BARS[i, min(kb, 389)])
    if c != c or h <= l: return None
    mv = c - O930[i]; return abs(mv) / (h - l), mv

def flags(d, ent, dr):
    """filter → bool for one trade (date, entry epoch [NY wall clock as UTC], direction)."""
    k = (ent % 86400) // 60 - 570; kb = k - 1; i = DI.get(d); atr = ATR[i] if i is not None else float('nan')
    s = state(d, kb) if kb >= 4 else None
    out = {'none': True}
    for nm, (pp, mm) in (('mod', (0.55, 0.25)), ('str', (0.70, 0.50))):
        ok = s is not None and s[0] >= pp and abs(s[1]) >= mm * atr
        out[f'E_{nm}'] = ok; out[f'E_{nm}_al'] = ok and (s[1] > 0) == (dr > 0)
    s10 = state(d, 59); ok10 = k >= 60 and s10 is not None and s10[0] >= 0.55 and abs(s10[1]) >= 0.25 * atr
    out['G1030'] = ok10; out['G1030_al'] = ok10 and (s10[1] > 0) == (dr > 0)
    if i is None: m = False
    elif k >= 60: m = P1[i] == P1[i] and P1[i] >= C1[i]
    else: m = P0[i] == P0[i] and P0[i] >= C0[i]
    sa = state(d, kb)
    out['M'] = m; out['M_al'] = m and sa is not None and sa[1] != 0 and (sa[1] > 0) == (dr > 0)
    return out
FILTERS = ['none', 'E_mod', 'E_mod_al', 'E_str', 'E_str_al', 'G1030', 'G1030_al', 'M', 'M_al']

# ---- trades: {date: (ent, net, dip, flags)} — today's size, measured cost (funded_payout_legs.py model)
def conv(d, ent, dr, g, mae, mfe, sp, atr, one_r=False):
    k = REF / atr
    if one_r and sp > 0 and mfe >= sp: g = sp; mae = max(mae, -sp)
    elif one_r and sp > 0: mae = max(mae, -sp)
    stopped = sp > 0 and g <= -sp + 0.01
    net = g * k - COST - (STOPX if stopped else 0.0); dip = min(min(0.0, mae) * k - COST, net)
    return ent, net, dip
dropped = {}
def load_wf(paths, one_r=False, name=''):
    T = {}
    for p in paths:
        for r in csv.DictReader(open(p)):
            d = int(r['date'])
            if d not in IDX or d not in DI: dropped[name] = dropped.get(name, 0) + 1; continue
            ent = int(float(r['entry_epoch'])); dr = int(float(r['dir']))
            x = conv(d, ent, dr, float(r['gross_pts']), float(r['mae']), float(r['mfe']), float(r['stop_pts']), float(r['atr']), one_r)
            if d not in T or ent < T[d][0]: T[d] = (*x, dr)
    return {d: (*v[:3], flags(d, v[0], v[3])) for d, v in T.items()}
STRAT = {}
STRAT['gor075'] = load_wf([f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv'], name='gor075')
STRAT['cascade'] = load_wf([f'{RR}/so_cascade__full.wf_trades.csv'], name='cascade')
STRAT['pair'] = load_wf([f'{FULL}/pdm_mom__full.wf_trades.csv', f'{FULL}/pdm_gap__full.wf_trades.csv'], True, 'pair')
STRAT['weak'] = load_wf([f'{RR}/weak_day_long__full.wf_trades.csv'], name='weak')
TT = {}
for r in csv.DictReader(open(f'{OUT}/ftd/ftd_trades.csv')): TT.setdefault(r['strat'], []).append(r)
for nm in ('T1', 'T5', 'T6', 'T7', 'flag'):
    T = {}
    for r in TT[nm]:
        d = int(r['date'])
        if d not in IDX: continue
        ent = int(r['entry_epoch']); dr = int(r['dir'])
        x = conv(d, ent, dr, float(r['gross_pts']), float(r['mae']), float(r['mfe']), float(r['stop_pts']), float(r['atr']))
        if d not in T or ent < T[d][0]: T[d] = (*x, flags(d, ent, dr))
    STRAT[nm] = T
SINGLES = list(STRAT)
BOOKS = {'bookM': ['gor075', 'cascade', 'pair'], 'bookAll': SINGLES}
NAMES = SINGLES + list(BOOKS)

def series(name, filt, keep, keepmask=None):
    """per session: (net, dip) for 1 MNQ or None. keepmask: {(leg, date): bool} random control."""
    legs = BOOKS.get(name, [name]); S = [None] * NS; best = [None] * NS
    for lg in legs:
        T = STRAT[lg]; sel = {d: v for d, v in T.items() if v[3][filt] and (keepmask is None or keepmask.get((lg, d), False))}
        by = {}
        for d, v in sel.items(): by.setdefault(d // 10000, []).append(v[1])
        ym = {y: st.mean(v) for y, v in by.items()}
        for d, (ent, net, dip, _) in sel.items():
            j = IDX[d]; c = (1 - keep) * ym[d // 10000]
            if best[j] is None or ent < best[j]: best[j] = ent; S[j] = (net - c, dip - c)
    return S

def compile_s(S):
    ix = [j for j in range(NS) if S[j] is not None]; return ix, [S[j][0] for j in ix], [S[j][1] for j in ix]

def funded(C, i0, q, capi, H=252):
    """→ (paid $ to the trader, payouts, first payout session offset or None, blown before a first payout)."""
    ix, nets, dips = C; end = min(i0 + H, capi)
    bal = peak = F['start']; locked = False; wins = 0; cyc0 = bal; paid = 0.0; npay = 0; first = None
    p0 = bisect.bisect_left(ix, i0)
    for t in range(p0, len(ix)):
        j = ix[t]
        if j >= end: break
        p = nets[t] * 2 * q; dip = dips[t] * 2 * q
        if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']
        floor = F['start'] + 100 if locked else peak - F['dd']
        if bal + dip <= floor: return paid, npay, first, npay == 0
        bal += p; peak = max(peak, bal); locked = locked or bal - F['start'] > F['lock_at']
        wins += p >= F['wday']
        if wins >= 5 and bal - cyc0 > 0:
            amt = min(F['cap'], 0.5 * (bal - F['start']))
            if amt >= F['pmin']:
                bal -= amt; paid += amt * F['split']; npay += 1; wins = 0; cyc0 = bal; locked = True
                if first is None: first = j + 1 - i0
    return paid, npay, first, False

def starts(lo, hi): return [i for i in range(0, NS, 5) if lo <= SES[i] <= hi]
def capidx(d): return bisect.bisect_right(SES, d)
def run(C, q, ST, capi):
    R = [funded(C, i, q, capi) for i in ST]
    fs = sorted(r[2] for r in R if r[2] is not None)
    return dict(paid=st.mean(r[0] for r in R), pays=st.mean(r[1] for r in R), blow=100 * st.mean(r[3] for r in R),
                le3=100 * st.mean(r[2] is not None and r[2] <= 63 for r in R), paidpct=100 * st.mean(r[1] > 0 for r in R),
                wk=(fs[len(fs) // 2] / 5 if fs else float('nan')), per=[r[0] for r in R], blows=[r[3] for r in R])
def daystats(S, q, lo, hi):
    v = [max(S[j][0] * 2 * q, -F['dll']) if S[j][1] * 2 * q > -F['dll'] else -F['dll'] for j in range(NS) if S[j] and lo <= SES[j] <= hi]
    if not v: return dict(p150=0, ty=0, worst=0, bestshare=0)
    yrs = (hi // 10000 - lo // 10000 + 1); tot = sum(v)
    return dict(p150=100 * sum(x >= 150 for x in v) / len(v), ty=len(v) / yrs, worst=min(v), bestshare=(100 * max(v) / tot if tot > 0 else float('nan')),
                dll=sum(x <= -F['dll'] for x in v))

def qkey(i): return SES[i] // 10000 * 10 + (SES[i] // 100 % 100 - 1) // 3
def boot(a, b, ST, n=2000, seed=7):
    q = [qkey(i) for i in ST]; Q = sorted(set(q)); G = {k: [x - y for x, y, z in zip(a, b, q) if z == k] for k in Q}
    rnd = random.Random(seed); m = []
    for _ in range(n): s = [v for _ in Q for v in G[rnd.choice(Q)]]; m.append(st.mean(s))
    m.sort(); return st.mean(x - y for x, y in zip(a, b)), m[int(0.05 * n)], m[int(0.95 * n)]

out = []
def P(s=''): print(s, flush=True); out.append(s)
P(f'sessions {NS} {SES[0]}..{SES[-1]} · trades per strategy (days with a trade, all years): ' + ', '.join(f'{k} {len(v)}' for k, v in STRAT.items()))
if dropped: P('trade-file days not in the day calendar (dropped): ' + ', '.join(f'{k} {v}' for k, v in dropped.items()))
P('filter pass rate on each strategy\'s trades (2014-03..2024-12):')
for k in SINGLES:
    v = [x[3] for d, x in STRAT[k].items() if 20140301 <= d <= 20241231]
    P(f'  {k:8} n {len(v):5}  ' + ' '.join(f'{f} {100 * sum(z[f] for z in v) / max(1, len(v)):4.0f}%' for f in FILTERS[1:]))

SPECS = [(n, f, q) for n in NAMES for f in FILTERS for q in (1, 2, 3)]
CS = {}
def comp(n, f, keep):
    k = (n, f, keep)
    if k not in CS: S = series(n, f, keep); CS[k] = (S, compile_s(S))
    return CS[k]
INC = ('gor075', 'none', 2)
CH_LO, CH_HI = 20140301, 20241231

# ---- full choice window table (edge 50 %)
ST_CH = starts(CH_LO, CH_HI); CAP_CH = capidx(CH_HI)
RES = {}
for n, f, q in SPECS: RES[(n, f, q)] = run(comp(n, f, 0.5)[1], q, ST_CH, CAP_CH)
P(f'\n== CHOICE window starts {len(ST_CH)} (2014-03 → 2024-12, paths capped 2024-12-31), edge 50 %: payouts $/yr to the trader per funded account')
P('   per strategy: rows = filter, cells = 1 / 2 / 3 MNQ  ($/yr | blown before 1st payout %)')
for n in NAMES:
    P(f'  {n}')
    for f in FILTERS:
        P(f'    {f:9} ' + '   '.join(f'{RES[(n, f, q)]["paid"]:6.0f} | {RES[(n, f, q)]["blow"]:3.0f}%' for q in (1, 2, 3)))
ri = RES[INC]; P(f'  incumbent gor075 none 2 MNQ: ${ri["paid"]:.0f}/yr, blown {ri["blow"]:.0f} %, paid ≤3 mo {ri["le3"]:.0f} %, median first payout {ri["wk"]:.1f} wk')

# ---- walk-forward selection
def choose(lo, hi):
    stx = starts(lo, hi); cap = capidx(hi)
    sc = [(run(comp(n, f, 0.5)[1], q, stx, cap), (n, f, q)) for n, f, q in SPECS]
    best = max(r['paid'] for r, _ in sc); tie = [(r['blow'], -r['paid'], s) for r, s in sc if r['paid'] >= best - 25]; tie.sort()
    return tie[0][2]
P('\n== WALK-FORWARD: each test year traded with the spec chosen on starts 2014-03 → the year before (edge 50 %)')
WF = []
for Y in range(2017, 2025):
    spec = choose(CH_LO, (Y - 1) * 10000 + 1231); WF.append((Y, spec)); P(f'  {Y}: {spec[0]} / {spec[1]} / {spec[2]} MNQ')
for keep in (0.5, 1.0, 0.0):
    per_t = []; per_i = []; bl_t = []; bl_i = []; stall = []; yrs = []
    for Y, (n, f, q) in WF:
        stx = starts(Y * 10000 + 101, Y * 10000 + 1231)
        rt = run(comp(n, f, keep)[1], q, stx, CAP_CH); rc = run(comp(*INC[:2], keep)[1], INC[2], stx, CAP_CH)
        per_t += rt['per']; per_i += rc['per']; bl_t += rt['blows']; bl_i += rc['blows']; stall += stx
        yrs.append((Y, rt['paid'], rc['paid'], rt['blow'], rc['blow']))
    d = boot(per_t, per_i, stall)
    P(f' edge {int(keep * 100):3d} %: track ${st.mean(per_t):6.0f}/yr blown {100 * st.mean(bl_t):3.0f}% · incumbent ${st.mean(per_i):6.0f}/yr blown {100 * st.mean(bl_i):3.0f}% · '
      f'track − incumbent {d[0]:+6.0f} [{d[1]:+5.0f}, {d[2]:+5.0f}]')
    P('   by year (track / incumbent $/yr, blown %): ' + '  '.join(f'{y}: {a:.0f}/{b:.0f} ({c:.0f}/{e:.0f})' for y, a, b, c, e in yrs))
    if keep == 0.5: WF50 = dict(diff=d, blt=100 * st.mean(bl_t), bli=100 * st.mean(bl_i), years=sum(a >= b for _, a, b, _, _ in yrs))

# ---- final spec (choice over all choice starts)
FIN = choose(CH_LO, CH_HI); fr = RES[FIN]
P(f'\n== FINAL spec (all choice starts): {FIN[0]} / {FIN[1]} / {FIN[2]} MNQ — ${fr["paid"]:.0f}/yr, blown {fr["blow"]:.0f} %, paid ≤3 mo {fr["le3"]:.0f} %, median first payout {fr["wk"]:.1f} wk')

# ---- random-filter controls: final spec + every strategy's best filter (at its best size) vs `none`
def rand_ctrl(n, f, q, draws=30):
    legs = BOOKS.get(n, [n]); rate = {}
    for lg in legs:
        v = [x[3][f] for d, x in STRAT[lg].items() if CH_LO <= d <= CH_HI]; rate[lg] = sum(v) / max(1, len(v))
    rnd = random.Random(11); R = []
    for _ in range(draws):
        mask = {(lg, d): rnd.random() < rate[lg] for lg in legs for d in STRAT[lg]}
        S = series(n, 'none', 0.5, mask); R.append(run(compile_s(S), q, ST_CH, CAP_CH)['paid'])
    R.sort(); return st.mean(R), R[int(0.9 * draws)]
P('\n== Does "trend days only" add money? per strategy (choice window, edge 50 %): best size unfiltered vs its best trend filter vs a random filter at the same rate')
P('   strategy   none (best size)            best filter (size)                  random same rate (mean / 90th pct)  verdict')
CTRL = {}
for n in NAMES:
    bn = max((1, 2, 3), key=lambda q: RES[(n, 'none', q)]['paid'])
    bf = max(((f, q) for f in FILTERS[1:] for q in (1, 2, 3)), key=lambda z: RES[(n, z[0], z[1])]['paid'])
    rm, r90 = rand_ctrl(n, bf[0], bf[1]); CTRL[(n, *bf)] = (rm, r90)
    a = RES[(n, 'none', bn)]; b = RES[(n, *bf)]
    v = 'filter adds' if b['paid'] > a['paid'] and b['paid'] > r90 else ('only trades less' if b['paid'] <= r90 else 'filter loses')
    P(f'  {n:8} ${a["paid"]:5.0f} ({bn}) blown {a["blow"]:3.0f}%   {bf[0]:9} ${b["paid"]:5.0f} ({bf[1]}) blown {b["blow"]:3.0f}%   ${rm:5.0f} / ${r90:5.0f}   {v}')
if FIN[1] != 'none' and (FIN[0], FIN[1], FIN[2]) not in CTRL: CTRL[FIN] = rand_ctrl(*FIN)

# ---- the account picture for the final spec, the incumbent and context specs (choice window, edge 50 %)
P('\n== ACCOUNT TABLE, choice window (edge 50 %): $/yr [90 % quarter-block CI] · payouts/yr · paid at all % · paid ≤3 mo % · median weeks to 1st payout · blown before 1st % · P(day≥$150) · trades/yr · worst day $ (DLL hits) · best day % of profit')
ctx = [INC, FIN] + [(n, f, q) for (n, f, q) in CTRL] + [('gor075', 'none', 1), ('gor075', 'E_mod_al', 2), ('gor075', 'M', 2), ('bookM', 'none', 2), ('T1', 'G1030_al', 2)]
seen = set()
for s in ctx:
    if s in seen: continue
    seen.add(s); r = RES[s]; m, lo, hi = boot(r['per'], [0] * len(r['per']), ST_CH)
    ds = daystats(comp(s[0], s[1], 0.5)[0], s[2], CH_LO, CH_HI)
    P(f'  {s[0]:8} {s[1]:9} {s[2]} MNQ  ${r["paid"]:5.0f} [{lo:5.0f}, {hi:5.0f}] · {r["pays"]:.2f} · {r["paidpct"]:3.0f}% · {r["le3"]:3.0f}% · {r["wk"]:5.1f} wk · '
      f'{r["blow"]:3.0f}% · {ds["p150"]:3.0f}% · {ds["ty"]:5.1f} · {ds["worst"]:6.0f} ({ds["dll"]}) · {ds["bestshare"]:4.0f}%')

# ---- sealed holdout, once: final spec and incumbent, 2025-01 → 2025-09 starts, paths to 2026-03-05
ST_H = starts(20250102, 20250930); CAP_H = capidx(HOLD_END)
P(f'\n== SEALED HOLDOUT (looked at once): starts {len(ST_H)} 2025-01-02 → 2025-09-30, paths to {HOLD_END} (truncated: ≤ 14 months, no NQ 2026-03-20 … 09-18)')
for keep in (1.0, 0.5):
    rf = run(comp(FIN[0], FIN[1], keep)[1], FIN[2], ST_H, CAP_H); rc = run(comp(*INC[:2], keep)[1], INC[2], ST_H, CAP_H); d = boot(rf['per'], rc['per'], ST_H)
    P(f' edge {int(keep * 100):3d} %: final ${rf["paid"]:6.0f} blown {rf["blow"]:3.0f}% paid≤3mo {rf["le3"]:3.0f}% · incumbent ${rc["paid"]:6.0f} blown {rc["blow"]:3.0f}% paid≤3mo {rc["le3"]:3.0f}% · diff {d[0]:+6.0f} [{d[1]:+5.0f}, {d[2]:+5.0f}]')
    if keep == 0.5: HO = (rf, rc)

# ---- verdict
c1 = WF50['diff'][1] > 0; c2 = WF50['blt'] <= WF50['bli']; c3 = FIN[1] != 'none' and fr['paid'] > CTRL[FIN][1]; c4 = WF50['years'] >= 5
c5 = HO[0]['paid'] >= HO[1]['paid'] and HO[0]['blow'] <= HO[1]['blow'] + 10
P(f'\n== VERDICT (pre-registered): 1 WF diff CI > 0: {c1} · 2 WF blow-up not higher: {c2} ({WF50["blt"]:.0f} vs {WF50["bli"]:.0f} %) · 3 beats random filter: {c3} · '
  f'4 ≥ 5 of 8 years: {c4} ({WF50["years"]}/8) · 5 holdout: {c5} → {"PASS" if all((c1, c2, c3, c4, c5)) else "FAIL"}')

# ---- context (reported, not a choice): how much of the final spec's lead is edge vs payout shape / size
P('\n== CONTEXT (not a choice): choice window $/yr | blown % at edge 100 / 50 / 0 % (0 % = each year centred to zero = the lottery shape alone)')
for s in [INC, ('gor075', 'none', 3), (FIN[0], FIN[1], 2), FIN, (FIN[0], 'none', FIN[2])]:
    P(f'  {s[0]:8} {s[1]:9} {s[2]} MNQ  ' + '   '.join(f'{run(comp(s[0], s[1], k)[1], s[2], ST_CH, CAP_CH)["paid"]:6.0f} | {run(comp(s[0], s[1], k)[1], s[2], ST_CH, CAP_CH)["blow"]:3.0f}%' for k in (1.0, 0.5, 0.0)))
for s in [(FIN[0], FIN[1]), (FIN[0], 'none'), ('gor075', 'none')]:
    S = comp(s[0], s[1], 1.0)[0]; by = {}
    for j in range(NS):
        if S[j]: by.setdefault(SES[j] // 10000, []).append(S[j][0])
    allv = [v for y in by.values() for v in y]; gw = sum(v for v in allv if v > 0); gl = -sum(v for v in allv if v < 0)
    P(f'  {s[0]} / {s[1]} pts per MNQ per trade (today size, measured cost) by year: ' + ' '.join(f'{y}:{st.mean(v):+.1f}({len(v)})' for y, v in sorted(by.items())) + f' · all {st.mean(allv):+.2f} PF {gw / gl:.2f}')
open(f'{OUT}/funded_trend_days.txt', 'w').write('\n'.join(out) + '\n')
