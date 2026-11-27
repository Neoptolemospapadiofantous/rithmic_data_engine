#!/usr/bin/env python3
"""asia_estimates.py — DESCRIPTION (no rule, no P&L). Founder 2026-11-12: "check asia session behavior something we can estimate".
Asia = 18:00-02:00 ET (session_stories split). What is estimable: (1) the session's range (out-of-sample R² of a HAR-style forecast);
(2) how early the closing side of its 18:00 open is known; (3) when the high / low is set; (4) whether Asia's high / low survive London
and NY; (5) reach odds by distance (in Asia ATR) and time left. NQ 1m hole-filled cache, 2010-26; fit 2010-19, judged 2020-26.
→ out/asia_estimates.txt"""
import sys, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import session_stories as S
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/asia_estimates.txt'
L = []
def say(s=''): L.append(s); print(s, flush=True)


def main():
    mod, key, O, H, Lo, C, Vv = S.load()
    rth = np.flatnonzero((mod >= 570) & (mod < 960)); b = np.flatnonzero(np.diff(key[rth])) + 1; st = np.r_[0, b]; en = np.r_[b, len(rth)]
    sess = [(rth[s], rth[e - 1]) for s, e in zip(st, en) if e - s >= 200 and mod[rth[s]] == 570]
    rows = []
    for (pa, pz), (a, z) in zip(sess[:-1], sess[1:]):
        on = np.arange(pz + 1, a); tm = mod[on]; asia = on[(tm >= 1080) | (tm < 120)]; ldn = on[(tm >= 120) & (tm < 570)]
        if len(asia) < 300 or len(ldn) < 200: continue
        t = np.where(mod[asia] >= 1080, mod[asia] - 1080, mod[asia] + 360)          # minutes since 18:00
        o, h, l, c = O[asia], H[asia], Lo[asia], C[asia]; hi, lo = h.max(), l.min()
        rows.append(dict(day=int(key[a]), o=o[0], c=c[-1], hi=hi, lo=lo, t=t, h=h, l=l, cl=c, ny_prev_rng=H[pa:pz + 1].max() - Lo[pa:pz + 1].min(),
                         t_hi=t[h.argmax()], t_lo=t[l.argmin()], ldn_hi=H[ldn].max(), ldn_lo=Lo[ldn].min(),
                         ny_hi=H[a:z + 1].max(), ny_lo=Lo[a:z + 1].min()))
    A = pd.DataFrame([{k: v for k, v in r.items() if k not in ('t', 'h', 'l', 'cl')} for r in rows]); A['rng'] = A.hi - A.lo
    fit = A.day <= 20191231; jud = A.day >= 20200101
    say(f'ASIA 18:00-02:00 ET — {len(A)} sessions 2010-26. Description only.'); say()
    # 1 range forecast
    lr = np.log(A.rng.values); X = np.column_stack([np.log(A.ny_prev_rng.values), pd.Series(lr).shift(1), pd.Series(lr).rolling(5).mean().shift(1), pd.Series(lr).rolling(22).mean().shift(1)])
    ok = ~np.isnan(X).any(1); m = LinearRegression().fit(X[ok & fit.values], lr[ok & fit.values]); pr = m.predict(X[ok])
    yy = lr[ok]; jj = jud.values[ok]; ff = fit.values[ok]
    r2 = lambda y, p: 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    naive = pd.Series(lr).rolling(22).mean().shift(1).values[ok]
    say('== 1. Can we estimate the Asia RANGE before 18:00? (log range; inputs: the NY range just closed, yesterday\'s Asia, 5- and 22-day Asia means)')
    say(f'  R² fit 2010-19 {r2(yy[ff], pr[ff]):.2f} | judged 2020-26 {r2(yy[jj], pr[jj]):.2f} (22-day mean alone {r2(yy[jj], naive[jj]):.2f}); coefficients {np.round(m.coef_, 2)}')
    err = np.exp(np.abs(yy[jj] - pr[jj])); say(f'  2020-26: the forecast is within ×1.25 of the real range on {100 * (err <= 1.25).mean():.0f}% of nights, within ×1.5 on {100 * (err <= 1.5).mean():.0f}%')
    say()
    # 2 when known
    say('== 2. When is Asia\'s closing side (vs its 18:00 open) known? (distance in units of the 22-session average Asia range)')
    ar = A.rng.rolling(22).mean().shift(1).values
    for cut, lab in ((60, '19:00'), (120, '20:00'), (240, '22:00'), (360, '00:00'), (420, '01:00')):
        same = []; far = []
        for i, r in enumerate(rows):
            if i < 22 or r['day'] < 20110101: continue
            k = np.flatnonzero(r['t'] <= cut)
            if not len(k): continue
            now = r['cl'][k[-1]]; s = np.sign(now - r['o']) == np.sign(r['c'] - r['o']); same.append(s)
            if abs(now - r['o']) >= 0.5 * ar[i]: far.append(s)
        say(f'  {lab}: all {100 * np.mean(same):3.0f}% · ≥ 0.5 avg range from the open {100 * np.mean(far) if far else float("nan"):3.0f}% (n {len(far)})')
    say()
    # 3 when high / low set
    say('== 3. When does Asia make its high and low? (share of sessions with the extreme already in by …)')
    for cut, lab in ((60, '19:00'), (120, '20:00'), (240, '22:00'), (360, '00:00')):
        say(f'  by {lab}: high {100 * (A.t_hi <= cut).mean():3.0f}% · low {100 * (A.t_lo <= cut).mean():3.0f}% · both {100 * ((A.t_hi <= cut) & (A.t_lo <= cut)).mean():3.0f}%')
    say()
    # 4 survival
    say('== 4. Do Asia\'s high and low survive? (share of sessions where the level is NOT taken out)')
    for lab, a, z in (('2010-19', 20100101, 20191231), ('2020-26', 20200101, 20261231)):
        q = A[(A.day >= a) & (A.day <= z)]
        say(f'  {lab}: London keeps Asia high {100 * (q.ldn_hi <= q.hi).mean():3.0f}% · low {100 * (q.ldn_lo >= q.lo).mean():3.0f}% · both {100 * ((q.ldn_hi <= q.hi) & (q.ldn_lo >= q.lo)).mean():3.0f}% | '
            f'NY keeps Asia high {100 * (q.ny_hi <= q.hi).mean():3.0f}% · low {100 * (q.ny_lo >= q.lo).mean():3.0f}% | London + NY take neither {100 * ((q.ldn_hi <= q.hi) & (q.ldn_lo >= q.lo) & (q.ny_hi <= q.hi) & (q.ny_lo >= q.lo)).mean():3.0f}%')
    say()
    # 5 reach odds inside Asia
    say('== 5. Asia reach odds: P(a price d × (22-session avg Asia range) away from the current price is touched before 02:00), 2020-26')
    DS = (0.1, 0.2, 0.3, 0.5, 0.75)
    for cut, lab in ((60, '19:00'), (120, '20:00'), (240, '22:00'), (360, '00:00')):
        hit = {d: [] for d in DS}
        for i, r in enumerate(rows):
            if i < 22 or r['day'] < 20200101: continue
            k = np.flatnonzero(r['t'] <= cut)
            if not len(k) or k[-1] >= len(r['t']) - 1: continue
            j = k[-1]; px = r['cl'][j]; hf = r['h'][j + 1:].max(); lf = r['l'][j + 1:].min()
            for d in DS: hit[d] += [hf >= px + d * ar[i], lf <= px - d * ar[i]]
        say(f'  {lab}  ' + '  '.join(f'{d:.2f}:{100 * np.mean(hit[d]):3.0f}%' for d in DS))
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
