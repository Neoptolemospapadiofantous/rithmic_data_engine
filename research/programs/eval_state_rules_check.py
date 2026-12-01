#!/usr/bin/env python3
"""eval_state_rules_check.py — a VALIDATION of eval_state_rules.py, not a test (founder 2026-11-30: "validate all").
Every in-trade rule is computed a second way — per minute with array operations (running peak, trigger minute, stop in force) instead of
the point-by-point loop of state_walk — and the two exits are compared flag by flag. → out/eval_state_rules_check.txt"""
import os, numpy as np
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_state_rules.py').read()
src = src[:src.index("say('EVALUATION WITH DECISIONS")]            # its data, paths, VWAP and state_walk — nothing is run or written
exec(src)
L.clear(); OUT = f'{PR}/out/eval_state_rules_check.txt'
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv')
RULES = eval(open(f'{PR}/eval_state_rules.py').read().split('RULES = ')[1].split('\ndef perflag')[0])

def second(P, M, fs, lim, rule, need, vfav):
    kind = rule[0]; R = -fs; m_ent = int(M[0])
    # minutes after the entry point
    idx = np.arange(1, len(P)); mins = M[1:]; cut = np.flatnonzero(np.diff(mins)) + 1
    starts = np.r_[0, cut]; ends = np.r_[cut, len(mins)]; nb = len(starts)
    hi = np.array([P[1:][a:b].max() for a, b in zip(starts, ends)]); lo = np.array([P[1:][a:b].min() for a, b in zip(starts, ends)])
    cl = np.array([P[1:][b - 1] for b in ends]); op = np.array([P[1:][a] for a in starts]); mb = mins[starts].astype(int)
    best = np.maximum.accumulate(np.maximum(hi, 0.0))
    newhi = np.r_[best[0] > 1e-9, best[1:] > best[:-1] + 1e-9]
    mh = np.where(newhi, mb, -1); mh = np.maximum.accumulate(np.where(mh < 0, m_ent if True else 0, mh)); mh = np.maximum.accumulate(np.where(newhi, mb, 0)); mh = np.where(mh == 0, m_ent, mh)
    stall = (best >= R)
    trig = None; after = np.full(nb, fs)                              # the stop in force AFTER each bar
    if kind in ('stall_exit', 'stall_trail'):
        c = stall & (mb - mh >= rule[1])
        if kind == 'stall_exit': trig = c
        else: arm = np.maximum.accumulate(c); after = np.where(arm, np.maximum(fs, best - 0.5 * R), fs)
    elif kind == 'giveback': trig = (best >= rule[1] * R) & (cl <= 0.5 * best)
    elif kind == 'slow':
        trig = np.zeros(nb, bool); w = np.flatnonzero(mb - m_ent >= rule[1])
        if w.size and best[w[0]] < 0.5 * R: trig[w[0]] = True
    elif kind == 'close_half': trig = cl <= -0.5 * R
    elif kind == 'first_bar': trig = np.zeros(nb, bool); trig[0] = cl[0] < 0
    elif kind == 'vwap':
        v0 = vfav(m_ent - 1); ok = (v0 == v0) and v0 <= 0; vv = np.array([vfav(int(m)) for m in mb]) if ok else np.full(nb, np.nan)
        trig = (best >= rule[1] * R) & (cl < vv) if ok else np.zeros(nb, bool)
    elif kind == 'clock_trail': after = np.where(mb >= rule[1], np.maximum(fs, best - rule[2] * R), fs)
    elif kind == 'clock_cut':
        trig = np.zeros(nb, bool); w = np.flatnonzero(mb >= rule[1])
        if w.size and cl[w[0]] < 0: trig[w[0]] = True
    elif kind == 'pass_lock': arm = np.maximum.accumulate(cl >= rule[1] * need); after = np.where(arm, np.maximum(fs, 0.5 * best), fs)
    elif kind == 'pass_be': arm = np.maximum.accumulate(cl >= rule[1] * need); after = np.where(arm, np.maximum(fs, 0.0), fs)
    inforce = np.r_[fs, after[:-1]]
    t_out = nb + 1
    if trig is not None and trig.any(): t_out = int(np.flatnonzero(trig)[0]) + 1          # the bar whose open is the market exit
    hitbar = np.flatnonzero((lo <= inforce) | (hi >= lim)); u = int(hitbar[0]) if hitbar.size else nb + 1
    if t_out <= u:
        return (float(op[t_out]), 'stop') if t_out < nb else (float(P[-1]), 'eod')
    if u > nb: return float(P[-1]), 'eod'
    seg = P[1:][starts[u]:ends[u]]; st = inforce[u]
    for k, v in enumerate(seg):
        if v >= lim: return lim, 'target'
        if v <= st: return (float(v) if (k == 0 and u > 0 and len(seg) == 4 and starts[u] > 0) else float(st)), 'stop'
    raise RuntimeError('unreachable')

say('VALIDATION of eval_state_rules.py — each rule computed a second way, flag by flag (flags with a path and a stop ≤ 30 pts; the flag\'s own target)')
say(f'live list: {LV.parity()}')
bad_total = 0
for name, rule in RULES:
    n = 0; same = 0; dsum = 0.0; worst = []
    for i, (r, p) in enumerate(zip(LV.rows, LV.P)):
        if p is None or r.risk > 30: continue
        vf = lambda m, r=r: r.s * (vwap_at(r.date, m) - r.entry)
        a = state_walk(p, LV.M[i], r.fs, r.ft, rule, -1e9, 76.5, vf); b = second(p, LV.M[i], r.fs, r.ft, rule, 76.5, vf)
        n += 1; ok = a[1] == b[1] and abs(a[0] - b[0]) < 1e-6; same += ok; dsum += abs(a[0] - b[0])
        if not ok and len(worst) < 2: worst.append(f'{r.date} {r.hhmm}: loop {a[0]:+.2f} {a[1]} vs second {b[0]:+.2f} {b[1]}')
    bad_total += n - same
    say(f"{name:<42} | {same}/{n} identical · summed difference {dsum:.2f} pts" + (' · e.g. ' + ' ; '.join(worst) if worst else ''))
say()
say(f"RESULT: {'the two implementations agree on every flag and every rule' if bad_total == 0 else str(bad_total) + ' flag-rule pairs differ — see the lines above'}")
open(OUT, 'w').write('\n'.join(L) + '\n')
