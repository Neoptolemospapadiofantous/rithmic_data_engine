#!/usr/bin/env python3
"""leg_conflict_guard.py — research/preregistered/2026-11-10_leg_conflict_guard.md. Research only.
Three legs on one account: how often they conflict, which resolution rule, and the account-wide daily guard level."""
import os, numpy as np, pandas as pd
os.environ['MODE'] = 'path'; os.environ.setdefault('FLAGS_CSV', 'flags_abkcfg_trades.csv')
DOC0 = __doc__
src = open('/home/theone/Desktop/rithmic_engine/research/programs/launch_real_limits.py').read().split("L = [DOC")[0]
exec(src)
DOC = DOC0

# ── per-trade rebuild (same arithmetic as abk_monthly_firms.leg_paths) ─────────────────────────────────────────────────
di = {d: j for j, d in enumerate(idx)}
SC = sc.values
TR = {j: [] for j in range(len(idx))}   # day → list of dict(leg, side, em, xm, path (NM,), pts)
for r in F.itertuples():
    if r.date not in di: continue
    g = G[r.date]; lo = g.l.values; hi = g.h.values; mm = g.m.values; j = di[r.date]
    em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]); dr = 1 if r.side == 'LONG' else -1; xm = 690 if r.reason == 'flat1130' else 955
    if r.reason in ('stop', 'target'):
        for t in range(len(mm)):
            if mm[t] > em and ((lo[t] <= r.stop or hi[t] >= r.tgt) if dr > 0 else (hi[t] >= r.stop or lo[t] <= r.tgt)): xm = int(mm[t]); break
    path = np.zeros(NM)
    for t in range(len(mm)):
        k = mm[t] - M0
        if k < 0 or k >= NM or mm[t] < em: continue
        if mm[t] < xm: adv = (lo[t] - r.entry) if dr > 0 else (r.entry - hi[t]); path[k] = max(adv, -abs(r.entry - r.stop))
        else: path[k] = r.pts
    path[(xm - M0):] = r.pts
    TR[j].append(dict(leg='A', side=dr, em=em, xm=xm, path=path * SC[j], pts=r.pts * SC[j]))
for d, x in Wp.items():
    if d not in di: continue
    g = G[d]; j = di[d]; o = g.o.iloc[0]; path = np.zeros(NM)
    for t in range(len(g)):
        k = g.m.iloc[t] - M0
        if 0 <= k < NM: path[k] = g.l.iloc[t] - o
    TR[j].append(dict(leg='W', side=1, em=570, xm=955, path=path * SC[j], pts=x * SC[j]))
for d, x in Kp.items():
    if d not in di: continue
    g = G[d]; j = di[d]; a = ATR[d]; o = g.o.iloc[0]; side = 0
    for at, kk in KSET:
        b = g[g.m == at - 1]
        if len(b) and abs(b.c.iloc[0] - o) > kk * a: side = 1 if b.c.iloc[0] > o else -1; em = at; E = b.c.iloc[0]; break
    st = E - side * 0.25 * a; done = None; path = np.zeros(NM); xm = 955
    for b in g[g.m >= em].itertuples():
        k = b.m - M0
        if k >= NM: break
        if done is None and b.m >= KX: done = (b.o - E) * side; xm = b.m
        if done is not None: path[k] = done; continue
        if (b.l <= st) if side > 0 else (b.h >= st): done = -0.25 * a; path[k] = done; xm = b.m; continue
        if (b.h >= E + side * 0.75 * a) if side > 0 else (b.l <= E + side * 0.75 * a): done = 0.75 * a; path[k] = done; xm = b.m; continue
        path[k] = (b.l - E) if side > 0 else (E - b.h)
    TR[j].append(dict(leg='K', side=side, em=em, xm=xm, path=path * SC[j], pts=x * SC[j]))
ORD = {'W': 0, 'A': 1, 'K': 2}
for j in TR: TR[j].sort(key=lambda t: (t['em'], ORD[t['leg']]))

def accept(trs, rule):
    out = []
    for t in trs:
        if rule == 'R1' and any(u['side'] == -t['side'] and u['em'] <= t['em'] < u['xm'] and u['leg'] != t['leg'] for u in out): continue
        if rule == 'R2' and any(u['side'] == -t['side'] for u in out): continue
        out.append(t)
    return out

def series(c, rule='R0', guard=None):
    q = {'A': c[0], 'W': c[1], 'K': c[2]}; cl = np.zeros(len(idx)); wo = np.zeros(len(idx)); hits = 0; skipped = 0
    for j in range(len(idx)):
        trs = [t for t in TR[j] if q[t['leg']] > 0]
        acc = accept(trs, 'R1' if rule == 'R1' else 'R2' if rule == 'R2' else 'R0'); skipped += len(trs) - len(acc)
        if not acc: continue
        tot = np.zeros(NM)
        for t in acc:
            k0 = t['em'] - M0
            tot[k0:] += 2.0 * q[t['leg']] * t['path'][k0:] - 5.0 * q[t['leg']]
        close = sum(2.0 * q[t['leg']] * t['pts'] - 5.0 * q[t['leg']] for t in acc)
        if guard is not None:
            hit = np.nonzero(tot <= -guard)[0]
            if len(hit):
                k = hit[0]; hits += 1
                # flatten at that minute's value; trades entering later are not taken (they are already absent from tot[:k+1])
                cl[j] = tot[k]; wo[j] = min(tot[:k + 1].min(), tot[k]); continue
        cl[j] = close; wo[j] = min(tot.min(), close)
    return pd.Series(cl, index=idx), pd.Series(wo, index=idx), hits, skipped

def run_series(name, s, ws, lo, hi):
    m = (s.index >= lo) & (s.index <= hi); x = s[m]; wx = ws[m]; pr, act = PRICE[name]
    if name == 'etf_eod_50k': ev, bl, ps, pp = sim_etf_real(x, wx)
    else: PASSES[0] = 0; ev, bl, pp = sim(PLN[name], x, wx); ps = PASSES[0]
    return dict(pp=pp, cost=ev * pr + ps * act, months=sorted(set(x.index // 100)), yrs=len(x) / 252, blows=bl)

L = [DOC.strip().splitlines()[0], f'MODE path, FLAGS_CSV={os.environ["FLAGS_CSV"]}; Lucid Flex 50K 3/1/3 (rules v4), ETF EOD 50K 2/1/2 (real rules v3)', '']

# verification: R0, no guard, closed == books[c]
for name, c in PICK.items():
    s, w, _, _ = series(c)
    dmax = float((s - books[c]).abs().max()); L.append(f'check {name} {c}: max |closed − books| = {dmax:.6f} $ · worst path vs engine pworst: mean {float((w - wbooks[c]).mean()):+.1f} $ (costs now charged from each entry minute)')
L.append('')

# (1) conflict frequency
yrs_of = np.array([d // 10000 for d in idx])
def conflict(lo, hi):
    opp_days = opp_min = same_days = 0; stack = {n: 0 for n in PICK}; nd = 0; pair = {}
    for j, d in enumerate(idx):
        if not (lo <= d <= hi): continue
        nd += 1; trs = TR[j]; od = sd = False
        for a in range(len(trs)):
            for b in range(a + 1, len(trs)):
                u, v = trs[a], trs[b]
                if u['leg'] == v['leg']: continue
                ov = max(0, min(u['xm'], v['xm']) - max(u['em'], v['em']))
                if ov <= 0: continue
                if u['side'] == -v['side']: od = True; opp_min += ov; key = ''.join(sorted(u['leg'] + v['leg'])); pair[key] = pair.get(key, 0) + 1
                else: sd = True
        opp_days += od; same_days += sd
        for n, c in PICK.items():
            q = {'A': c[0], 'W': c[1], 'K': c[2]}; best = 0
            for t in trs:
                tot = sum(q[u['leg']] for u in trs if u['side'] == t['side'] and u['em'] <= t['em'] < u['xm'] or u is t)
                best = max(best, tot)
            stack[n] = max(stack[n], best)
    y = nd / 252
    return opp_days / y, opp_min / max(opp_days, 1), same_days / y, stack, {k: v / y for k, v in pair.items()}
L.append('(1) CONFLICTS between legs (per year): opposite-side overlap days · avg overlap minutes on such a day · same-side overlap days · max stacked MNQ (limit Lucid 40 / ETF 50) · opposite pairs (A flags, W weak-day, K cascade)')
for k, (lo, hi) in P.items():
    od, om, sd, st, pr_ = conflict(lo, hi)
    L.append(f'  {k}: opposite {od:5.1f} days/yr · {om:5.0f} min each · same-side {sd:5.1f} days/yr · max stack Lucid {st["lucid_flex_50k"]} / ETF {st["etf_eod_50k"]} MNQ · pairs ' + ', '.join(f'{p} {v:.1f}' for p, v in sorted(pr_.items())))
L.append('')

hdr = f'{"row":46s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"pay/yr":>6s} {"blow/yr":>7s} {"net$/yr":>8s} {"gap":>3s}' for k in P)
def fmt(label, z): return f'{label:46s} ' + ' | '.join(f'{k}: {z[k]["pm"]:3.0f}% {z[k]["pays"]:6.1f} {z[k]["blows"]:7.1f} {z[k]["net"]:+8.0f} {z[k]["gap"]:3d}' for k in P)

def evaluate(rule, guard):
    res = {}
    for name, c in PICK.items():
        s, w, hits, skipped = series(c, rule, guard)
        res[name] = ({k: run_series(name, s, w, lo, hi) for k, (lo, hi) in P.items()}, hits, skipped)
    combo = {k: stats([res[n][0][k] for n in PICK]) for k in P}
    per = {n: {k: stats([res[n][0][k]]) for k in P} for n in PICK}
    return combo, per, {n: res[n][1] for n in PICK}, {n: res[n][2] for n in PICK}

def adopt(cands):
    best_pm = {k: max(z[k]['pm'] for z in cands.values()) for k in P}; best_net = {k: max(z[k]['net'] for z in cands.values()) for k in P}
    ok = [lab for lab, z in cands.items() if all(z[k]['pm'] >= best_pm[k] - 2 and z[k]['net'] >= (0.9 * best_net[k] if best_net[k] > 0 else best_net[k]) for k in P)]
    return ok

# (2) resolution rules
L.append('(2) RESOLUTION RULES (no guard)'); L.append(hdr)
rules = {}
for rule in ('R0', 'R1', 'R2'):
    combo, per, hits, skipped = evaluate(rule, None); rules[rule] = combo
    for n in PICK: L.append(fmt(f'{rule} {n} {"%d/%d/%d" % PICK[n]} (skipped {skipped[n]})', per[n]))
    L.append(fmt(f'{rule} COMBO', combo))
L.append('  R3 broker nets = R0 by construction (same fills, same costs); execution risk not modelled.')
ok2 = adopt(rules)
rec_rule = next((r for r in ('R2', 'R1', 'R0') if r in ok2), 'R0')
L.append(f'  adopt test (pm within 2 pp of best AND net ≥ 90 % of best, all periods): passing {ok2 or "none"} → recommended {rec_rule}')
L.append('')

# (3) account guard
L.append('(3) ACCOUNT GUARD on the combined minute path (flatten all + stop for the day at −G)'); L.append(hdr)
def guard_block(rule):
    cands = {}
    for G_ in (None, 1500, 1200, 1000, 800, 600):
        combo, per, hits, _ = evaluate(rule, G_); lab = f'{rule} guard {"none" if G_ is None else -G_}'
        cands[lab] = combo
        for n in PICK: L.append(fmt(f'{lab} {n} (hit days {hits[n]})', per[n]))
        L.append(fmt(f'{lab} COMBO', combo))
    ok = adopt(cands)
    order = [f'{rule} guard {g}' for g in (-600, -800, -1000, -1200, -1500, 'none')]
    rec = next((o for o in order if o in ok), None)
    L.append(f'  adopt test on {rule}: passing {ok or "none"} → recommended {rec}')
    return rec
rec0 = guard_block('R0')
recr = guard_block(rec_rule) if rec_rule != 'R0' else rec0
L.append('')
# reference: the per-leg flattens deployed today
ref = {k: stats([run_acct('lucid_flex_50k', 2, lo, hi), run_acct('etf_eod_50k', 3, lo, hi)]) for k, (lo, hi) in P.items()}
L.append(fmt('REFERENCE deployed per-leg flattens COMBO', ref))
L += ['', f'VERDICT: resolution rule → {rec_rule}; account guard → {recr} (pre-registered adopt test; differences of 1-2 pp are noise)']
open(f'{OUT}/leg_conflict_guard.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
