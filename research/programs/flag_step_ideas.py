#!/usr/bin/env python3
"""flag_step_ideas.py — research/preregistered/2026-11-05_flag_step_ideas.md. Read-only."""
import os, io, csv, math, runpy, contextlib, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(HERE, 'flag_packages.py'))
sim = G['G']['sim']
T, D, INFO, ATR, cpts, YR, path, trade, keep, SES, PL = (G[k] for k in ('T', 'D', 'INFO', 'ATR', 'cpts', 'YR', 'path', 'trade', 'keep', 'SES', 'PL'))
ERAS = ('2010-18', '2019-24', '2025-26'); rng = np.random.default_rng(20261105)
out = []
def P(s=''): print(s); out.append(s)
# extra per-trade fields
TF = {}
for a in csv.reader(open(f'{HERE}/out/wick_flag_replay_A_feat.csv')):
    d = pd.Timestamp(a[0]).value // 10 ** 9 // 86400; hh, mm = map(int, a[3].split(':')); TF[(d, hh * 60 + mm - 570, float(a[4]))] = int(a[12])
dl = sorted(D); EFF = {}
for k, d in enumerate(dl):
    if k >= 11:
        cl = [D[dl[j]][3][-1] for j in range(k - 11, k)]; mv = np.abs(np.diff(cl)).sum(); EFF[d] = abs(cl[-1] - cl[0]) / mv if mv else 0
for t in T:
    d = t['d']; O, H, L, C = D[d]; I = INFO[d]
    t['tf'] = TF.get((d, t['i'], t['e']), 1)
    t['drive'] = I['gd'] * (C[30] - O[0]) / t['atr']
    t['eff10'] = EFF.get(d, np.nan)
    rs = (H[:t['i'] + 1] - L[:t['i'] + 1]).mean(); t['avgbar'] = rs; t['fillbar'] = H[t['i']] - L[t['i']]
    t['mom30'] = t['dr'] * (C[t['i']] - C[max(t['i'] - 30, 0)])
    t['rng_sofar'] = H[:t['i'] + 1].max() - L[:t['i'] + 1].min()
base = np.array([sim(t)[0] for t in T]); era = np.array([t['era'] for t in T]); yr = np.array([t['y'] for t in T]); YRS = sorted(set(yr))
def yb(v, mask=None):
    mask = np.ones(len(T), bool) if mask is None else mask
    return sum(v[(yr == y) & mask].mean() > base[yr == y].mean() for y in YRS if ((yr == y) & mask).any())
def filt(name, keepm):
    keepm = np.asarray(keepm); row = [f'  {name:44}']; ok = True
    for E in ERAS:
        m = era == E; k = base[m & keepm]; ctrl = []
        for _ in range(300):
            kk = np.zeros(len(T), bool)
            for y in set(yr[m]):
                idx = np.nonzero((yr == y) & m)[0]; nk = int(keepm[idx].sum())
                if nk: kk[rng.choice(idx, nk, replace=False)] = True
            ctrl.append(base[kk].mean())
        pct = np.mean(np.array(ctrl) < k.mean()) * 100 if len(k) else 0; dd = k.mean() - base[m].mean() if len(k) else np.nan
        row.append(f'{E}: {k.mean() if len(k) else np.nan:+.3f} n{len(k):4d} Δ{dd:+.3f} rnd{pct:3.0f}%')
        if E != '2025-26': ok &= (dd >= 0.05 and pct >= 90)
    y = yb(base, keepm); ok &= y >= 10
    P(' | '.join(row) + f' | yrs {y}/17 {"PASS" if ok else "fail"}')
def alt(name, v):
    v = np.asarray(v); row = [f'  {name:44}']; ok = True
    for E in ERAS:
        m = era == E; dd = v[m].mean() - base[m].mean(); x = (v - base)[m]; t_ = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if x.std() > 0 else 0
        row.append(f'{E}: {v[m].mean():+.3f} Δ{dd:+.3f} (t{t_:+.1f}) win{(v[m] > 0).mean() * 100:3.0f}%')
        if E != '2025-26': ok &= dd >= 0.05
    y = yb(v); ok &= y >= 10
    P(' | '.join(row) + f' | yrs {y}/17 {"PASS" if ok else "fail"}')
P('TRADE-LEVEL (base = all gap-side flags, wick stop, measured move: ' + ' / '.join(f'{base[era == E].mean():+.3f}' for E in ERAS) + ')')
P('-- filters (kept trades; rnd = share of random same-size drops they beat)')
filt('C1 A-day flags: keep only STRONG A-days (drive ≥ 0.25 ATR)', [not (t['i'] >= 30 and t['aday']) or t['drive'] >= 0.25 for t in T])
filt('C2 prior 10 sessions not a straight trend', [t['eff10'] < 0.429 for t in T])
filt('C3 opening drive ≥ 0.25 ATR on the gap side (whole day)', [t['drive'] >= 0.25 for t in T])
filt('W1 non-A days stop at 10:00 (= drop non-A after 10)', [not (t['i'] >= 30 and not t['aday']) for t in T])
filt('S1 pole ≥ 0.5 ATR', [t['M'] >= 0.5 * t['atr'] for t in T])
filt('S2 pole ≥ 0.75 ATR', [t['M'] >= 0.75 * t['atr'] for t in T])
filt('S3 1-min flags only with 30-min momentum', [t['tf'] != 1 or t['mom30'] > 0 for t in T])
first_i = {}
for t in T: first_i.setdefault(t['d'], t['i'])
filt('S4a later flags (re-entries) only on A-days', [t['i'] == first_i[t['d']] or t['aday'] for t in T])
filt('E1 skip fill bar > 3 × average bar', [t['fillbar'] <= 3 * t['avgbar'] for t in T])
P('-- rule changes (same trades)')
alt('ST1 stop = max(wick, 1.5 × average 1-min bar)', [sim(t, s=max(t['s'], 1.5 * t['avgbar']))[0] for t in T])
def x1(t):
    left = max(t['atr'] - t['rng_sofar'], t['s']); return sim(t, k=left / t['M'])[0]
alt('X1 target = ATR left in the day (≥ 1 stop)', [x1(t) for t in T])
def x2(t):
    if t['aday'] or t['i'] >= 120: return sim(t)[0]
    O, H, L, C = D[t['d']]; j = 120; s = t['s']
    p, st, m, x = path(t['d'], t['i'], t['dr'], t['e'], s, t['M'])
    if x <= j: return (p - cpts(t['d'], s, st)) / s
    return (t['dr'] * (C[j] - t['e']) - cpts(t['d'], s, False)) / s
alt('X2 non-A days: exit at 11:30', [x2(t) for t in T])
# D1 day stop at -2R: drop trades after the day's running R ≤ -2
v = []; run = {}
for t, b in zip(T, base):
    r0 = run.get(t['d'], 0.0); v.append(b if r0 > -2 else np.nan); run[t['d']] = r0 + (b if r0 > -2 else 0)
v = np.array(v); P(f'  D1 day stop −2 R: trades cut {np.isnan(v).sum()} of {len(v)} (the replay already stops after the first winner)')
filt('D1 day stop at −2 R', ~np.isnan(v))
# ---------- ACCOUNT LEVEL
P('\nACCOUNT-LEVEL (package P3: 0.10 ATR floor + drop non-A after 10:00 + skip earnings, measured move; base risk $165)')
TR = []
for t in T:
    if not keep(t, True, True): continue
    a = trade(t, 0.10, 1.0); b = trade(t, 0.10, 0)
    TR.append(dict(d=t['d'], mm=a['r'], mm_mae=a['mae'], run=b['r'], run_mae=b['mae'], strong=(t['i'] >= 30 and t['aday'] and t['drive'] >= 0.25)))
BYD = {}
for x in TR: BYD.setdefault(x['d'], []).append(x)
def acct(i0, P_, mode, phase, H=252):
    """phase 'full' (eval then funded) or 'funded'. returns (status, sessions)"""
    st = dict(bal=P_['start'], peak=P_['start'], best=0.0, days=0, losses=0, wins=0, cbest=0.0)
    fl = lambda: min(st['peak'] - P_['dd'], P_['start'] + P_['lock'])
    stage = 'eval' if phase == 'full' else 'funded'; i = i0
    while i < len(SES) and i - i0 < H:
        d = SES[i]; pnl = 0.0; dip = 0.0
        for x in BYD.get(d, []):
            risk = 165.0
            if mode == 'A1': risk = min(400, max(60, (st['bal'] - fl()) / 12))
            if mode == 'A3' and x['strong']: risk = 330.0
            if mode == 'A4' and st['losses'] >= 3: risk = 82.5
            cush = 1500 + (P_.get('buffer', 0) if stage == 'funded' else 0)
            use_run = mode == 'A2' and st['bal'] - fl() >= cush
            r, mae = (x['run'], x['run_mae']) if use_run else (x['mm'], x['mm_mae'])
            dip = min(dip, pnl - mae * risk); pnl += r * risk
            st['losses'] = 0 if r > 0 else st['losses'] + 1
            if P_['dll'] and pnl <= -P_['dll']: pnl = -P_['dll']; break
        dip = min(dip, pnl)
        if st['bal'] + dip <= fl(): return ('fail' if stage == 'eval' else 'blown', i - i0)
        st['bal'] += pnl; st['peak'] = max(st['peak'], st['bal']); i += 1; prof = st['bal'] - P_['start']
        if stage == 'eval':
            st['best'] = max(st['best'], pnl); st['days'] += pnl != 0
            if prof >= P_['target'] and (P_['cons'] == 0 or st['best'] <= P_['cons'] * prof) and st['days'] >= P_['min_days']:
                stage = 'funded'; st.update(bal=P_['start'], peak=P_['start'], cbest=0.0, wins=0)
        else:
            st['cbest'] = max(st['cbest'], pnl)
            if 'buffer' in P_:
                if prof - P_['buffer'] >= P_['min_pay'] and st['cbest'] <= P_['fcons'] * prof: return ('paid', i - i0)
            else:
                st['wins'] += pnl >= P_['win_day']
                if st['wins'] >= P_['win_days'] and prof * P_['share'] >= P_['min_pay']: return ('paid', i - i0)
    return ('open', None)
P(f'  {"setting":34} {"mode":6} | {"paid ≤2mo":>9} {"≤3mo":>5} {"≤6mo":>5} {"never":>6} {"blown/fail":>10} {"median":>7}')
res = {}
for pn, phase in (('Tradeify Select Flex 50K', 'funded'), ('Tradeify Select Flex 50K', 'full'), ('Lucid Pro 50K', 'funded')):
    for mode in ('base', 'A1', 'A2', 'A3', 'A4'):
        R = [acct(i0, PL[pn], mode, phase) for i0 in range(0, len(SES) - 30, 2)]; N = len(R); pdd = [x[1] for x in R if x[0] == 'paid']
        f = lambda k: sum(1 for x in pdd if x <= k) / N * 100; nev = (1 - len(pdd) / N) * 100; bl = sum(x[0] in ('blown', 'fail') for x in R) / N * 100
        res[(pn, phase, mode)] = (f(63), nev)
        P(f'  {pn[:24] + " " + phase:34} {mode:6} | {f(42):8.0f}% {f(63):4.0f}% {f(126):4.0f}% {nev:5.0f}% {bl:9.0f}% {np.median(pdd) if pdd else float("nan"):7.0f}')
    P()
for mode in ('A1', 'A2', 'A3', 'A4'):
    ok = all(res[(pn, ph, mode)][0] > res[(pn, ph, 'base')][0] and res[(pn, ph, mode)][1] < res[(pn, ph, 'base')][1]
             for pn, ph in (('Tradeify Select Flex 50K', 'funded'), ('Tradeify Select Flex 50K', 'full')))
    P(f'  {mode}: {"PASS" if ok else "fail"} (needs ≤3mo up AND never down on both Tradeify paths)')
open(f'{HERE}/out/flag_step_ideas.txt', 'w').write('\n'.join(out) + '\n')
