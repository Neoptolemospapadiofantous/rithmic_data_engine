#!/usr/bin/env python3
"""lock_then_blown.py — research/preregistered/2026-11-18_lock_then_blown.md. Research only (reads the saved replay CSVs, no database).
Gain → floor locks at start + 100 → blown: how often on the launch accounts, and rule R (reduced book while locked with < $1,500 room)."""
import os, random, numpy as np, pandas as pd
os.environ['MODE'] = 'path'; os.environ.setdefault('FLAGS_CSV', 'flags_abkcfg_trades.csv')
DOC = __doc__
exec(open('/home/theone/Desktop/rithmic_engine/research/programs/launch_real_limits.py').read().split("L = [DOC")[0])
START, DD, LOCK = 50000.0, 2000.0, 100.0
ACC = {'lucid_flex_50k': dict(full=(3, 1, 3), small=(2, 1, 2)), 'etf_eod_50k': dict(full=(2, 1, 2), small=(1, 1, 1))}
SER = {n: {k: capped(c, LIM[n]) for k, c in a.items()} for n, a in ACC.items()}        # (closed, worst) per book, deployed flattens
ROOM = 1500.0

def life(name, lo, hi, rule=None, log=None):
    """rule: None | 'R' | set of dates (placebo: reduced book on exactly those days). Returns evals, blows, passes, pays, n_small."""
    p = PLN[name]; etf = name == 'etf_eod_50k'
    (_, start, dd, lock, dl, wmin, wneed, minp, cons, share, caps, intra, buf, mult, minpay, maxm, et, ec, emd, edl, split, exc) = p
    f, s = SER[name]['full'], SER[name]['small']; m = (f[0].index >= lo) & (f[0].index <= hi)
    days = f[0].index.values[m]; FV, FW, SV, SW = f[0].values[m], f[1].values[m], s[0].values[m], s[1].values[m]
    N = len(days); i = 0; evals = blows = passes = nsmall = 0; pays = []
    def pick(i, locked, room):
        nonlocal nsmall
        sm = (rule == 'R' and locked and room < ROOM) or (isinstance(rule, (set, frozenset)) and days[i] in rule)
        if sm: nsmall += 1; return SV[i], min(SW[i], SV[i]), True
        return FV[i], min(FW[i], FV[i]), False
    while i < N:
        evals += 1; bal = peak = start; floor = start - dd; best = 0.0; nd = 0; passed = False; lockday = None
        while i < N:                                                       # evaluation
            locked = floor >= start + lock - 1e-9
            v, w, sm = pick(i, locked, bal - floor); d = days[i]; i += 1; nd += 1
            if etf:
                if w <= -1100.0 or bal + w <= floor: blows += 1; log is not None and log.append(('eval', lockday is not None, nd - (lockday or nd), d, sm)); break
            else:
                if edl > 0 and w <= -edl: v = w = -edl
                if bal + w <= floor: blows += 1; log is not None and log.append(('eval', lockday is not None, nd - (lockday or nd), d, sm)); break
            bal += v; best = max(best, v); peak = max(peak, bal); floor = max(floor, min(peak - dd, start + lock))
            if lockday is None and floor >= start + lock - 1e-9: lockday = nd; log is not None and log.append(('lock_eval', d))
            prof = bal - start
            if etf:
                if prof >= 3000.0 and nd >= 5: passed = True; break
            elif prof >= et and nd >= emd and (ec <= 0 or best <= ec * prof): passed = True; break
        if not passed: continue
        passes += 1; log is not None and log.append(('pass', d))
        bal = peak = start; floor = start - dd; wins = 0; best = cyc = 0.0; npay = 0; nd = 0; lockday = None; cyc_days = []; lk = False
        while i < N:                                                       # funded
            locked = lk if etf else floor >= start + lock - 1e-9
            v, w, sm = pick(i, locked, bal - floor); d = days[i]; i += 1; nd += 1
            if etf:
                if (not lk and w <= -1100.0) or bal + w <= floor: blows += 1; log is not None and log.append(('funded', lockday is not None, nd - (lockday or nd), d, sm)); break
                bal += v; cyc_days.append(v); peak = max(peak, bal)
                if not lk and bal - start >= dd + lock: lk = True
                floor = start + lock if lk else max(floor, peak - dd)
                if lockday is None and lk: lockday = nd; log is not None and log.append(('lock_funded', d))
                need = 8 if npay == 0 else 10; b_ = max(cyc_days) if cyc_days else 0.0
                atd = sum(1 for u in cyc_days if u >= 250.0 and u >= 0.30 * b_); nf = start + dd + lock
                if atd >= need and bal > nf:
                    amt = min([1250.0, 1500.0, 1750.0, 2000.0][min(npay, 3)], bal - nf)
                    if amt >= 100.0:
                        bal -= amt; pays.append((d, amt)); npay += 1; cyc_days = []; peak = bal
                        floor = start + lock if lk else max(floor, peak - dd); log is not None and log.append(('pay', d))
                continue
            if dl > 0 and w <= -dl: v = w = -dl
            if bal + w <= floor: blows += 1; log is not None and log.append(('funded', lockday is not None, nd - (lockday or nd), d, sm)); break
            bal += v
            if v >= wmin and wmin > 0: wins += 1
            cyc += v; best = max(best, v); peak = max(peak, bal); floor = max(floor, min(peak - dd, start + lock))
            if lockday is None and floor >= start + lock - 1e-9: lockday = nd; log is not None and log.append(('lock_funded', d))
            prof = bal - start; ok = cons <= 0 or (cyc > 0 and best <= cons * cyc)
            if wins >= wneed and prof > 0 and ok and (npay == 0 or cyc > 0):
                cap = caps[min(npay, len(caps) - 1)]; amt = 0.0
                if exc: amt = min(cap, bal - exc) if bal >= exc + minpay else 0.0
                elif mult > 0:
                    if prof > buf and cyc > 0: amt = min(cap, mult * cyc, prof - buf)
                    if amt < minpay: amt = 0.0
                elif prof >= minp:
                    amt = min(cap, share * prof)
                    if amt < minpay: amt = 0.0
                if amt > 0: bal -= amt; pays.append((d, amt * split)); npay += 1; wins = 0; best = cyc = 0.0; peak = bal; log is not None and log.append(('pay', d))
    return evals, blows, passes, pays, nsmall, days

def summ(name, lo, hi, rule=None):
    ev, bl, ps, pays, ns, days = life(name, lo, hi, rule)
    pr, act = PRICE[name]; yrs = len(days) / 252; months = sorted(set(days // 100)); pm = set(d // 100 for d, _ in pays); gap = r = 0
    for mo in months: r = 0 if mo in pm else r + 1; gap = max(gap, r)
    return dict(ev=ev, bl=bl, ps=ps, np=len(pays), blows=bl / yrs, net=(sum(a for _, a in pays) - ev * pr - ps * act) / yrs,
                pm=100 * len(pm) / len(months), pays=len(pays) / yrs, gap=gap, small=ns, days=days)

L = [DOC.strip().splitlines()[0], DOC.strip().splitlines()[1], '']
# ---- reproduction of launch_real_limits rows
L.append('REPRODUCTION (must equal launch_real_limits.txt: lucid variant 2, etf variant 3)')
for name, v in (('lucid_flex_50k', 2), ('etf_eod_50k', 3)):
    for k, (lo, hi) in P.items():
        a = run_acct(name, v, lo, hi); b = summ(name, lo, hi)
        same = a['blows'] == b['bl'] and len(a['pp']) == b['np'] and abs(sum(x for _, x in a['pp']) - sum(x for _, x in life(name, lo, hi)[3])) < 1e-6
        L.append(f'  {name:15s} {k}: reference blows {a["blows"]} payouts {len(a["pp"])} | here blows {b["bl"]} payouts {b["np"]} → {"OK" if same else "MISMATCH"}')
L.append('')
L.append('scale factor (today ATR ÷ that day ATR), mean per period: ' + ' · '.join(f'{k} {sc[(sc.index >= lo) & (sc.index <= hi)].mean():.2f}' for k, (lo, hi) in P.items()))
for name in ACC:
    f = SER[name]['full'][0]
    L.append(f'  {name} full book, $ per session: ' + ' · '.join(f'{k} mean {f[(f.index >= lo) & (f.index <= hi)].mean():+.0f} sd {f[(f.index >= lo) & (f.index <= hi)].std():.0f}' for k, (lo, hi) in P.items()))
L.append('')

# ---- Part A1: fresh account, first N sessions
def fresh(name, lo, hi, n, path):
    f = SER[name]['full']; m = (f[0].index >= lo) & (f[0].index <= hi); V = f[0].values[m]; W = np.minimum(f[1].values[m], V) if path else V
    etf = name == 'etf_eod_50k'; tot = blown = locked = lb = 0
    for s0 in range(0, len(V) - n):
        bal = peak = START; floor = START - DD; lk = False; dead = False
        for j in range(s0, s0 + n):
            if (etf and path and not lk and W[j] <= -1100.0) or bal + W[j] <= floor: dead = True; break
            bal += V[j]; peak = max(peak, bal); floor = max(floor, min(peak - DD, START + LOCK)); lk = lk or floor >= START + LOCK - 1e-9
        tot += 1; blown += dead; locked += lk; lb += dead and lk
    return 100 * blown / tot, 100 * locked / tot, 100 * lb / tot
L.append('A1 — FRESH ACCOUNT, FIRST N SESSIONS (every start day; no pass / payout modelled inside the window — as the forward report)')
L.append(f'  {"account":15s} {"period":8s} {"basis":7s} | 6 sessions: blown  locked  locked→blown | 20 sessions: blown  locked  locked→blown')
for name in ACC:
    for k, (lo, hi) in P.items():
        for path in (False, True):
            a = fresh(name, lo, hi, 6, path); b = fresh(name, lo, hi, 20, path)
            L.append(f'  {name:15s} {k:8s} {"path" if path else "closed":7s} |           {a[0]:5.1f}% {a[1]:6.1f}% {a[2]:10.1f}%   |            {b[0]:5.1f}% {b[1]:6.1f}% {b[2]:10.1f}%')
L.append('')

# ---- Part A2: whole lives, baseline
L.append('A2 — WHOLE ACCOUNT LIVES, BASELINE: blow-ups by phase and by whether the floor had locked in that life')
for name in ACC:
    for k, (lo, hi) in P.items():
        log = []; life(name, lo, hi, None, log)
        bl = [e for e in log if e[0] in ('eval', 'funded')]; out = {}
        for ph in ('eval', 'funded'):
            x = [e for e in bl if e[0] == ph]; lk = [e for e in x if e[1]]
            nl = sum(1 for e in log if e[0] == 'lock_' + ph)
            out[ph] = (len(x), len(lk), nl, np.median([e[2] for e in lk]) if lk else float('nan'))
        e_, f_ = out['eval'], out['funded']
        L.append(f'  {name:15s} {k}: blow-ups {len(bl)} | evaluation {e_[0]} ({e_[1]} after a lock; {e_[2]} locks → {100 * e_[1] / max(e_[2], 1):.0f}% of locks blown, median {e_[3]:.0f} sessions later)'
                 f' | funded {f_[0]} ({f_[1]} after a lock; {f_[2]} locks → {100 * f_[1] / max(f_[2], 1):.0f}% blown, median {f_[3]:.0f} sessions later)')
L.append('')

# ---- Part B: rule R + placebo
L.append(f'B — RULE R (reduced book on days that start locked with room < ${ROOM:.0f}): Lucid 3/1/3 → 2/1/2, ETF 2/1/2 → 1/1/1')
L.append(f'  {"account":15s} {"period":8s} {"row":9s} {"blow/yr":>7s} {"net$/yr":>8s} {"%mo":>4s} {"pay/yr":>6s} {"gap":>3s} {"small days":>10s}')
verdict = {}
for name in ACC:
    ok = True; rng = random.Random(20261118)
    for k, (lo, hi) in P.items():
        b = summ(name, lo, hi); r = summ(name, lo, hi, 'R')
        for lab, z in (('baseline', b), ('rule R', r)):
            L.append(f'  {name:15s} {k:8s} {lab:9s} {z["blows"]:7.1f} {z["net"]:+8.0f} {z["pm"]:3.0f}% {z["pays"]:6.1f} {z["gap"]:3d} {z["small"]:10d}')
        ok = ok and r['blows'] < b['blows'] and r['net'] >= b['net']
        pl = []
        for _ in range(200):
            pl.append(summ(name, lo, hi, frozenset(rng.sample(list(b['days']), min(r['small'], len(b['days'])))))['net'])
        L.append(f'  {name:15s} {k:8s} placebo   (reduced book on {r["small"]} random days, 200 draws) net$/yr median {np.median(pl):+.0f}, 5-95 % {np.percentile(pl, 5):+.0f} … {np.percentile(pl, 95):+.0f}'
                 f' → R {"above" if r["net"] > np.median(pl) else "not above"} the placebo median ({100 * np.mean(np.array(pl) >= r["net"]):.0f}% of draws ≥ R)')
    verdict[name] = ok
L.append('')
for name, ok in verdict.items(): L.append(f'VERDICT {name} (pre-registered: fewer blow-ups/yr AND net $/yr ≥ baseline in all three periods): {"PASS" if ok else "FAIL"}')
open(f'{OUT}/lock_then_blown.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

# ---- addendum (same run, description only): evaluations started / passed in the baseline, and the forward window's place in A1
X = ['', 'EVALUATIONS IN THE BASELINE (description): started → passed']
for name in ACC:
    X.append(f'  {name:15s} ' + ' · '.join(f'{k}: {z["ev"]} → {z["ps"]} passed ({100 * z["ps"] / z["ev"]:.0f}%), {z["np"]} payouts' for k, z in ((k, summ(name, lo, hi)) for k, (lo, hi) in P.items())))
open(f'{OUT}/lock_then_blown.txt', 'a').write('\n'.join(X) + '\n'); print('\n'.join(X))
