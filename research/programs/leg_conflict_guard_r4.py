#!/usr/bin/env python3
"""leg_conflict_guard_r4.py — addendum 2026-11-10 to research/preregistered/2026-11-10_leg_conflict_guard.md: R4 / R5 / R6 = ONE
position at a time across the three legs (the executor's `multi` semantics) vs R0 (independent legs, netted). Read-only research."""
import os
DOC4 = __doc__
src = open('/home/theone/Desktop/rithmic_engine/research/programs/leg_conflict_guard.py').read().split("# (2) resolution rules")[0]
exec(src)
PRI = {'A': 0, 'K': 1, 'W': 2}   # R6 same-minute priority: flags > cascade > weak-day

def accept(trs, rule):
    if rule in ('R4', 'R5', 'R6'):
        if rule == 'R6': trs = sorted(trs, key=lambda t: (t['em'], PRI[t['leg']]))
        out = []
        for t in trs:
            if any(u['em'] <= t['em'] < u['xm'] for u in out): continue   # any leg in a position → skip (R5 identical)
            out.append(t)
        return out
    return [t for t in trs]   # R0

SKIP = {}
def series(c, rule='R0', guard=None):
    q = {'A': c[0], 'W': c[1], 'K': c[2]}; cl = np.zeros(len(idx)); wo = np.zeros(len(idx)); sk = {'A': 0, 'W': 0, 'K': 0}
    for j in range(len(idx)):
        trs = [t for t in TR[j] if q[t['leg']] > 0]
        acc = accept(trs, rule)
        ids = {id(t) for t in acc}
        for t in trs:
            if id(t) not in ids: sk[t['leg']] += 1
        if not acc: continue
        tot = np.zeros(NM)
        for t in acc:
            k0 = t['em'] - M0; tot[k0:] += 2.0 * q[t['leg']] * t['path'][k0:] - 5.0 * q[t['leg']]
        cl[j] = sum(2.0 * q[t['leg']] * t['pts'] - 5.0 * q[t['leg']] for t in acc); wo[j] = min(tot.min(), cl[j])
    SKIP[(c, rule)] = sk
    return pd.Series(cl, index=idx), pd.Series(wo, index=idx), 0, sum(sk.values())

L = [DOC4.strip().splitlines()[0], f'MODE path, FLAGS_CSV={os.environ["FLAGS_CSV"]}; per account and combo: %months paid, payouts/yr, blowups/yr, net $/yr, longest gap', '']
L.append(f'{"rule / account":46s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"pay/yr":>6s} {"blow/yr":>7s} {"net$/yr":>8s} {"gap":>3s}' for k in P))
yrs = len(idx) / 252
for rule in ('R0', 'R4', 'R5', 'R6'):
    combo, per, _, skipped = evaluate(rule, None)
    for n in PICK:
        sk = SKIP[(PICK[n], rule)]
        L.append(fmt(f'{rule} {n} {"%d/%d/%d" % PICK[n]}', per[n]))
        if rule != 'R0': L.append(f'    skipped per yr (2010-26): flags {sk["A"] / yrs:.1f} · weak {sk["W"] / yrs:.1f} · cascade {sk["K"] / yrs:.1f}')
    L.append(fmt(f'{rule} COMBO', combo)); L.append('')
open(f'{OUT}/leg_conflict_guard_r4.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
