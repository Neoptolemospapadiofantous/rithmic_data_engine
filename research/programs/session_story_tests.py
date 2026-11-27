#!/usr/bin/env python3
"""session_story_tests.py — research/preregistered/2026-11-11_session_story_tests.md. Read-only research.
T1 extreme-already-in hold rule, T2 analog days, T3 order of levels, T4 one-sided morning filter. → out/session_story_tests.txt"""
import sys, csv, numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V
import session_stories as S
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/session_story_tests.txt'
PER = [('FIT', 20100101, 20191231), ('JUDGE', 20200101, 20241231), ('RECENT', 20250101, 20261231)]
COST = 0.25; PV = 20.0
L = []
def say(s=''): L.append(s); print(s, flush=True)
def per_of(day): return next(p for p, a, z in PER if a <= day <= z)
def tstat(v):
    v = np.asarray(v, float)
    return v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else 0.0


def levels():
    """day -> (pdh, pdl, pc, onh, onl) from the same cache / session split as session_stories."""
    mod, key, O, H, Lo, C, Vv = S.load()
    rth = np.flatnonzero((mod >= 570) & (mod < 960))
    b = np.flatnonzero(np.diff(key[rth])) + 1; st = np.r_[0, b]; en = np.r_[b, len(rth)]
    out = {}; prev = None
    for s, e in zip(st, en):
        a, z = rth[s], rth[e - 1]
        if e - s < 200 or mod[a] != 570: continue
        if prev is not None:
            on = np.arange(prev[1] + 1, a); tm = mod[on]; on = on[(tm >= 1080) | (tm < 570)]
            if len(on):
                out[int(key[a])] = (H[prev[0]:prev[1] + 1].max(), Lo[prev[0]:prev[1] + 1].min(), C[prev[1]], H[on].max(), Lo[on].min())
        prev = (a, z)
    return out


def orient(d, s):
    return (d['o'], d['h'], d['l'], d['c']) if s > 0 else (-d['o'], -d['l'], -d['h'], -d['c'])


def vwap_cross(d, upto):
    h, l, c, v = d['h'][:upto + 1], d['l'][:upto + 1], d['c'][:upto + 1], d['v'][:upto + 1]
    vw = np.cumsum((h + l + c) / 3 * v) / np.maximum(np.cumsum(v), 1e-9)
    sd = np.sign(c - vw); sd = sd[sd != 0]
    return int((np.diff(sd) != 0).sum())


def end_idx(mm):
    e = np.flatnonzero(mm >= 384); return int(e[0]) if len(e) else len(mm) - 1


# ---------------------------------------------------------------- T1
def t1(D, LV):
    say('== T1 extreme already in: 10:00 momentum entry, stop 40; A take +40, B hold, C hold (stop to entry) if P(extreme in) >= 0.7')
    ev = []
    for d in D:
        s = V.side(d)[0]
        if not s or d['day'] not in LV: continue
        mm = d['mm']; k = np.flatnonzero(mm == 30)
        if not len(k): continue
        j = int(k[0]); o, h, l, c = orient(d, s); f = o[j]; E = end_idx(mm); atr = d['atr']
        hit = None
        for i in range(j, E + 1):
            if l[i] <= f - 40: hit = ('stop', i); break
            if h[i] >= f + 40: hit = ('tgt', i); break
        if hit is None:
            x = c[E] - f; ev.append(dict(day=d['day'], kind='none', A=x, B=x, Bh=x, C0=x)); continue
        if hit[0] == 'stop':
            x = (f - 40 if hit[1] == j else min(f - 40, o[hit[1]])) - f
            ev.append(dict(day=d['day'], kind='stop', A=x, B=x, Bh=x, C0=x)); continue
        i = hit[1]
        def hold(stop):
            for q in range(i + 1, E + 1):
                if l[q] <= stop: return min(stop, o[q]) - f
            return c[E] - f
        B = hold(f - 40); Bh = hold(f)              # Bh = hold with the stop moved to entry (what C does when it holds)
        lo_i = int(np.argmin(l[:i + 1])); g = (o[0] - LV[d['day']][2]) * s / atr
        feat = [mm[i] / 390, (c[i] - o[0]) / atr, (c[i] - l[lo_i]) / atr, (mm[i] - mm[lo_i]) / 390, vwap_cross(d, i), g]
        label = int(int(np.argmin(l[:E + 1])) <= i)
        ev.append(dict(day=d['day'], kind='tgt', A=40.0, B=B, Bh=Bh, C0=40.0, f=feat, y=label))
    tg = [e for e in ev if e['kind'] == 'tgt']; fit = [e for e in tg if per_of(e['day']) == 'FIT']
    say(f'momentum days {len(ev)}; reached +40 first {len(tg)} (FIT {len(fit)})')
    m = LogisticRegression(max_iter=1000).fit(np.array([e['f'] for e in fit]), [e['y'] for e in fit])
    for e in tg: e['p'] = float(m.predict_proba([e['f']])[0, 1])
    for e in ev: e['C'] = (e['Bh'] if e['p'] >= 0.7 else 40.0) if e['kind'] == 'tgt' else e['A']
    jt = [e for e in tg if per_of(e['day']) == 'JUDGE']
    if len(set(e['y'] for e in jt)) > 1:
        pj = np.array([e['p'] for e in jt]); yj = np.array([e['y'] for e in jt])
        say(f"JUDGE model: AUC {roc_auc_score(yj, pj):.3f}, mean P {pj.mean():.2f} vs actual {yj.mean():.2f}, base rate FIT {np.mean([e['y'] for e in fit]):.2f}")
    ok = True; rng = np.random.default_rng(11)
    for lab, a, z in PER:
        pe = [e for e in ev if a <= e['day'] <= z]; pt = [e for e in pe if e['kind'] == 'tgt']
        r = {k: np.array([(e[k] - COST) * PV for e in pe]) for k in 'ABC'}
        nh = sum(1 for e in pt if e['p'] >= 0.7)
        say(f"{lab:6s} n {len(pe):4d} (+40 {len(pt)}, held {nh}) $/tr A {r['A'].mean():+7.1f}  B {r['B'].mean():+7.1f}  C {r['C'].mean():+7.1f} (t {tstat(r['C']):+.2f})")
        ok = ok and r['C'].mean() > r['A'].mean()
        if lab == 'JUDGE':
            ctrl = []
            for _ in range(200):
                hs = set(rng.choice(len(pt), size=nh, replace=False)) if nh else set()
                tot = sum(((pt[q]['Bh'] if q in hs else 40.0) - COST) * PV for q in range(len(pt)))
                tot += sum((e['A'] - COST) * PV for e in pe if e['kind'] != 'tgt')
                ctrl.append(tot / len(pe))
            p95 = np.percentile(ctrl, 95); say(f'        random-hold control p95 {p95:+.1f} $/tr'); ok = ok and r['C'].mean() > p95
    say(f"T1 {'PASS' if ok else 'FAIL'}"); say()


# ---------------------------------------------------------------- T2
def t2(D, LV, ST):
    say('== T2 analog days: 20 nearest earlier mornings at 10:30, trade the sign of their afternoon, hold to 15:54')
    X = []; Y = []; days = []; ent = []; atrs = []
    for d in D:
        st = ST.get(d['day']); mm = d['mm']
        if st is None or d['day'] not in LV: continue
        k = np.flatnonzero(mm == 60)
        if not len(k): continue
        j = int(k[0]); E = end_idx(mm); o, h, l, c = d['o'], d['h'], d['l'], d['c']; atr = d['atr']
        pdh, pdl, pc, onh, onl = LV[d['day']]
        took = sum(1 for p in (pdh, pdl, pc, onh, onl) if (o[0] < p <= h[:j].max()) or (o[0] > p >= l[:j].min()))
        f = lambda x: float(x) if x not in ('', 'None') else np.nan
        X.append([f(st['gap_atr']), f(st['asia_net']), f(st['ldn_net']), (c[29] - o[0]) / atr, (c[59] - o[0]) / atr, vwap_cross(d, 59),
                  {'above': 1, 'below': -1}.get(st['open_loc'].split()[0], 0), took, f(st['vix_prev'])])
        Y.append((c[E] - o[j]) / atr); days.append(d['day']); ent.append((o[j], c[E], o[0])); atrs.append(atr)
    X = np.array(X, float); Y = np.array(Y); days = np.array(days); fitm = days <= 20191231
    mu = np.nanmean(X[fitm], 0); sd = np.nanstd(X[fitm], 0); Z = np.nan_to_num((X - mu) / sd)
    rng = np.random.default_rng(12); n = len(Y); START = 250
    pred = np.zeros(n); ctrl = np.zeros((200, n))
    for q in range(START, n):
        dist = ((Z[:q] - Z[q]) ** 2).sum(1); nb = np.argpartition(dist, 20)[:20]; pred[q] = np.sign(Y[nb].mean())
        ctrl[:, q] = np.sign(Y[rng.integers(0, q, size=(200, 20))].mean(1))
    pnl = lambda sg: np.array([(sg[q] * (ent[q][1] - ent[q][0]) - COST) * PV if sg[q] != 0 else 0.0 for q in range(n)])
    P = pnl(pred); B = pnl(np.array([np.sign(ent[q][0] - ent[q][2]) for q in range(n)]))
    ok = True
    for lab, a, z in PER:
        m = (days >= a) & (days <= z) & (np.arange(n) >= START)
        cm = np.array([pnl(ctrl[s])[m].mean() for s in range(0, 200, 4)])        # 50 of the 200 seeds for speed
        hit = (np.sign(Y[m]) == pred[m]).mean()
        say(f'{lab:6s} n {m.sum():4d} analog {P[m].mean():+7.1f} $/tr t {tstat(P[m]):+.2f} hit {100 * hit:.1f}% | follow-the-morning {B[m].mean():+7.1f} | random-neighbours p95 {np.percentile(cm, 95):+.1f}')
        if lab in ('FIT', 'JUDGE'): ok = ok and P[m].mean() > 0 and tstat(P[m]) >= 2
        if lab == 'RECENT': ok = ok and P[m].mean() > 0
        if lab == 'JUDGE': ok = ok and P[m].mean() > np.percentile(cm, 95) and P[m].mean() > B[m].mean()
    say(f"T2 {'PASS' if ok else 'FAIL'}"); say()


# ---------------------------------------------------------------- T3
def t3(D, LV):
    say('== T3 order of levels: overnight high/low broken first while yesterday\'s high/low still untouched → touched by 15:54?')
    byp = {p: [d for d in D if a <= d['day'] <= z] for p, a, z in PER}; rng = np.random.default_rng(13); allok = True
    for side in (1, -1):
        name = 'ON high → PDH' if side > 0 else 'ON low → PDL'; okside = True
        for lab, a, z in PER:
            diffs = []; reals = []; ctrls = []; pool = byp[lab]
            for d in pool:
                if d['day'] not in LV: continue
                pdh, pdl, pc, onh, onl = LV[d['day']]
                o, h, l, c = orient(d, side); ON, PD = (onh, pdh) if side > 0 else (-onl, -pdl)
                if not (o[0] < ON < PD): continue
                E = end_idx(d['mm']); br = np.flatnonzero(h[:E + 1] >= ON)
                if not len(br): continue
                i = int(br[0]); x = (PD - ON) / d['atr']; real = float(h[i:E + 1].max() >= PD)
                cs = []
                for dd in rng.choice(len(pool), 50):
                    e2 = pool[dd]
                    if e2['day'] == d['day']: continue
                    k = np.flatnonzero(e2['mm'] == d['mm'][i])
                    if not len(k): continue
                    k = int(k[0]); o2, h2, l2, c2 = orient(e2, side); E2 = end_idx(e2['mm'])
                    if k > E2: continue
                    cs.append(float(h2[k:E2 + 1].max() >= o2[k] + x * e2['atr']))
                if cs: reals.append(real); ctrls.append(np.mean(cs)); diffs.append(real - np.mean(cs))
            diffs = np.array(diffs); bs = [rng.choice(diffs, len(diffs)).mean() for _ in range(1000)]
            lo, hi = np.percentile(bs, [2.5, 97.5])
            say(f'{name} {lab:6s} n {len(diffs):4d} real {100 * np.mean(reals):5.1f}%  control {100 * np.mean(ctrls):5.1f}%  diff {100 * diffs.mean():+5.1f} pp [{100 * lo:+.1f}, {100 * hi:+.1f}]')
            if lab in ('FIT', 'JUDGE'): okside = okside and diffs.mean() >= 0.05 and lo > 0
            else: okside = okside and diffs.mean() > 0
        say(f"  {name}: {'PASS' if okside else 'FAIL'}"); allok = allok and okside
    say(f"T3 {'PASS (both sides)' if allok else 'FAIL (see sides)'}"); say()


# ---------------------------------------------------------------- T4
def t4(D):
    say('== T4 one-sided morning: VWAP crossings 09:30-10:00 <= 1 as a filter on the 10:00 momentum trade')
    rows = []
    for d in D:
        s = V.side(d)[0]
        if not s: continue
        a = V.trade(d, s, 15.25, 30); b = V.trade(d, s, 1e9, 40)
        if a is None: continue
        rows.append((d['day'], vwap_cross(d, 29) <= 1, a, b))
    for name, col in (('plan $300/30', 2), ('hold, stop 40', 3)):
        ok = True
        for lab, a0, z0 in PER:
            pr = [r for r in rows if a0 <= r[0] <= z0]; kp = np.array([r[col] for r in pr if r[1]]); rs = np.array([r[col] for r in pr if not r[1]])
            allv = np.array([r[col] for r in pr]); share = len(kp) / max(len(pr), 1)
            say(f'{name:14s} {lab:6s} kept {len(kp):3d} ({100 * share:.0f}%) {kp.mean() if len(kp) else 0:+7.1f} $/tr | rest {len(rs):3d} {rs.mean() if len(rs) else 0:+7.1f} | all {allv.mean():+7.1f}  kept $ / all $ {kp.sum() / allv.sum() if allv.sum() else 0:.2f}')
            ok = ok and len(kp) and len(rs) and kp.mean() > rs.mean() and share >= 0.30
            if lab == 'JUDGE': ok = ok and allv.sum() > 0 and kp.sum() >= 0.9 * allv.sum()
        say(f"  {name}: {'PASS' if ok else 'FAIL'}")
    say()


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); LV = levels()
    ST = {int(r['day']): r for r in csv.DictReader(open('/home/theone/Desktop/rithmic_engine/research/programs/out/session_stories.csv'))}
    say('Session-story tests — research/preregistered/2026-11-11_session_story_tests.md · NQ 1m, 1 NQ, $5 a round trip'); say()
    t1(D, LV); t2(D, LV, ST); t3(D, LV); t4(D)
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
