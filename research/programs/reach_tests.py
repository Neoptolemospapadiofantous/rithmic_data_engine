#!/usr/bin/env python3
"""reach_tests.py — research/preregistered/2026-11-12_reach_odds.md. Read-only research.
R1 calibrated reach model (distance, time left, range so far, HAR forecast), R2 adaptive first target for the 10:00 scale-out,
R3 "the day still owes range" OCO bracket at 11:00. → out/reach_tests.txt"""
import sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V, distance_from_open_tests as DT
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/reach_tests.txt'
PER = [('FIT', 20100101, 20191231), ('JUDGE', 20200101, 20241231), ('RECENT', 20250101, 20261231)]
DS = [0.1, 0.2, 0.3, 0.5, 0.75, 1.0]; TIMES = list(range(30, 331, 30))      # minutes after 09:30: 10:00 … 15:00
L = []
def say(s=''): L.append(s); print(s, flush=True)
def tst(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else 0.0
def ece(y, p, nb=15):
    b = np.minimum((p * nb).astype(int), nb - 1); return sum((b == i).mean() * abs(y[b == i].mean() - p[b == i].mean()) for i in range(nb) if (b == i).any())
def ll(y, p): p = np.clip(p, 1e-6, 1 - 1e-6); return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def har(D):
    rng = np.array([d['h'].max() - d['l'].min() for d in D]); lr = np.log(np.maximum(rng, 1e-9)); X = []; y = []; days = []
    for n in range(22, len(D)):
        X.append([lr[n - 1], np.log(rng[n - 5:n].mean()), np.log(rng[n - 22:n].mean())]); y.append(lr[n]); days.append(D[n]['day'])
    X, y, days = np.array(X), np.array(y), np.array(days); fit = days <= 20191231
    m = LinearRegression().fit(X[fit], y[fit]); resid = y[fit] - m.predict(X[fit]); adj = np.exp(resid.var() / 2)
    return {d: float(np.exp(p) * adj) for d, p in zip(days, m.predict(X))}


def samples(D, F):
    rows = []
    for d in D:
        if d['day'] not in F: continue
        mm, h, l, c = d['mm'], d['h'], d['l'], d['c']; E = DT.end_idx(mm); a = d['atr']
        for t in TIMES:
            k = np.flatnonzero(mm == t - 1)
            if not len(k) or k[0] >= E: continue
            j = int(k[0]); px = c[j]; hiF = h[j + 1:E + 1].max(); loF = l[j + 1:E + 1].min(); rs = (h[:j + 1].max() - l[:j + 1].min()) / a
            f = F[d['day']] / a; left = 385 - t
            for dd in DS:
                for side in (1, -1):
                    hit = (hiF >= px + dd * a) if side > 0 else (loF <= px - dd * a)
                    rows.append((d['day'], t, dd, left, rs, f, max(f - rs, 0), int(hit)))
    return pd.DataFrame(rows, columns=['day', 't', 'd', 'left', 'rs', 'f', 'rem', 'y'])


def X_of(S): return np.column_stack([np.log(S.d), np.log(S.left), S.rs, S.f, S.rem])


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); F = har(D)
    say('Reach odds — research/preregistered/2026-11-12_reach_odds.md'); say()
    S = samples(D, F); fit = S.day <= 20191231
    m = LogisticRegression(max_iter=2000).fit(X_of(S[fit]), S.y[fit])
    say(f'R1 logistic coefficients (log d, log minutes left, range so far, HAR forecast, forecast remaining): {np.round(m.coef_[0], 3)}  intercept {m.intercept_[0]:.3f}')
    b1 = S[fit].groupby(['d', 't']).y.mean()
    S['p'] = m.predict_proba(X_of(S))[:, 1]; S['b1'] = [b1.get((dd, tt), S.y[fit].mean()) for dd, tt in zip(S.d, S.t)]
    ok = True
    say('== R1 calibration and log-loss (samples = blank prices at fixed distances, both sides, every 30 min 10:00-15:00)')
    for lab, a, z in PER:
        q = S[(S.day >= a) & (S.day <= z)]; e_m, e_b = ece(q.y.values, q.p.values), ece(q.y.values, q.b1.values)
        l_m, l_b = ll(q.y.values, q.p.values), ll(q.y.values, q.b1.values)
        say(f'  {lab:6s} n {len(q):7d} touch rate {q.y.mean():.3f} | ECE model {e_m:.4f}  B1 {e_b:.4f} | log-loss model {l_m:.4f}  B1 {l_b:.4f}')
        if lab != 'FIT': ok = ok and e_m <= 0.02 and l_m < l_b
    say(f'  R1 {"PASS" if ok else "FAIL"}')
    say('  reach-odds map (model, median day of 2025-26; rows = time, cols = distance in ATR): P(touch by 15:54)')
    q = S[S.day >= 20250101]; rs_med = q.groupby('t').rs.median(); f_med = q.f.median()
    for t in (30, 90, 150, 210, 270, 330):
        rs = rs_med[t]; row = [m.predict_proba([[np.log(dd), np.log(385 - t), rs, f_med, max(f_med - rs, 0)]])[0, 1] for dd in DS]
        say(f'    {9 + (30 + t) // 60:02d}:{(30 + t) % 60:02d}  ' + '  '.join(f'{dd:.2f}:{100 * p:3.0f}%' for dd, p in zip(DS, row)))
    say()

    def dist_for(prob, t, rs, f):
        lo, hi = 0.01, 3.0
        for _ in range(40):
            mid = (lo + hi) / 2; p = m.predict_proba([[np.log(mid), np.log(385 - t), rs, f, max(f - rs, 0)]])[0, 1]
            lo, hi = (mid, hi) if p > prob else (lo, mid)
        return (lo + hi) / 2
    # R2
    say('== R2 adaptive first target (P(touch) = 0.80 at 10:00) vs fixed 15.25 pts, 10:00 scale-out, 2 MNQ')
    res = {'fixed': [], 'adaptive': []}
    for d in D:
        s = V.side(d)[0]; mm = d['mm']
        if not s or d['day'] not in F or not (mm == 30).any(): continue
        j = int(np.flatnonzero(mm == 30)[0]); a = d['atr']; rs = (d['h'][:j].max() - d['l'][:j].min()) / a
        tgt = dist_for(0.80, 30, rs, F[d['day']] / a) * a
        for nm, t1 in (('fixed', 15.25), ('adaptive', tgt)):
            o, h, l, c = (d['o'], d['h'], d['l'], d['c']) if s > 0 else (-d['o'], -d['l'], -d['h'], -d['c'])
            E = DT.end_idx(mm); f0 = o[j]; sp = f0 - 0.15 * a; u = [True, True]; real = 0.0; pend = False
            for i in range(j, E + 1):
                if pend: sp = max(sp, f0)
                if l[i] <= sp: real += sum(u) * ((sp if i == j else min(sp, o[i])) - f0); u = [False, False]; break
                if u[0] and h[i] >= f0 + t1: real += t1; u[0] = False; pend = True
            real += sum(u) * (c[E] - f0); res[nm].append((d['day'], (real - 1.82) * 2, t1))
    ok = True
    for lab, a, z in PER:
        fx = np.array([v for dd, v, _ in res['fixed'] if a <= dd <= z]); ad = np.array([v for dd, v, _ in res['adaptive'] if a <= dd <= z])
        tg = np.median([t for dd, _, t in res['adaptive'] if a <= dd <= z])
        say(f'  {lab:6s} n {len(fx):3d} fixed {fx.mean():+7.1f} $/tr (win {100 * (fx > 0).mean():.0f}%) | adaptive {ad.mean():+7.1f} (win {100 * (ad > 0).mean():.0f}%, median target {tg:.1f} pts)')
        ok = ok and ad.mean() > fx.mean()
    say(f'  R2 {"PASS" if ok else "FAIL"}'); say()
    # R3
    say('== R3 "the day still owes range" at 11:00 (range so far ≤ 0.5 × HAR forecast): OCO ± k (P = 0.5), stop 2k, hold to 15:54, 1 NQ')
    out = {True: [], False: []}
    for d in D:
        mm = d['mm']
        if d['day'] not in F or not (mm == 89).any(): continue
        j = int(np.flatnonzero(mm == 89)[0]); a = d['atr']; E = DT.end_idx(mm)
        if j >= E: continue
        rs = (d['h'][:j + 1].max() - d['l'][:j + 1].min()) / a; f = F[d['day']] / a; owed = rs <= 0.5 * f
        k = dist_for(0.5, 90, rs, f) * a; px = d['c'][j]; up, dn = px + k, px - k; res_pts = None
        for i in range(j + 1, E + 1):
            hu, hd = d['h'][i] >= up, d['l'][i] <= dn
            if hu or hd:
                if hu and hd: res_pts = None; break                  # both in one bar: ambiguous, skipped
                s = 1 if hu else -1; e = max(up, d['o'][i]) if s > 0 else min(dn, d['o'][i]); st = e - s * 2 * k
                o, h, l, c = (d['o'], d['h'], d['l'], d['c']) if s > 0 else (-d['o'], -d['l'], -d['h'], -d['c'])
                ee, ss = s * e, s * st; res_pts = c[E] - ee
                for q2 in range(i + 1, E + 1):
                    if l[q2] <= ss: res_pts = min(ss, o[q2]) - ee; break
                break
        if res_pts is not None: out[owed].append((d['day'], (res_pts - 0.25) * 20))
    ok = True
    for lab, a, z in PER:
        ow = np.array([v for dd, v in out[True] if a <= dd <= z]); no = np.array([v for dd, v in out[False] if a <= dd <= z])
        say(f'  {lab:6s} owed n {len(ow):4d} {ow.mean():+7.1f} $/tr t {tst(ow):+.2f} | not owed n {len(no):4d} {no.mean():+7.1f}')
        ok = ok and ow.mean() > no.mean() and ow.mean() > 0 and (tst(ow) >= 2 if lab != 'RECENT' else True)
    say(f'  R3 {"PASS" if ok else "FAIL"}')
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
