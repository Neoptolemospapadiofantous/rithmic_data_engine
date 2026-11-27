#!/usr/bin/env python3
"""flag_sessions.py — research/preregistered/2026-11-09_flag_sessions.md. Read-only.
argv: dir with {nq,es}_<window>_g{true,false}.csv (wick_flag_replay of arm F per window). Output → stdout (tee to out/flag_sessions.txt)."""
import sys, os, numpy as np, pandas as pd
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
WIN = [('asia_1800', 'Asia open 18:00-19:00'), ('china_2130', 'China/HK open 21:30-22:30'), ('london_0300_1h', 'London open 03:00-04:00'),
       ('london_0300_2h', 'London 03:00-05:00'), ('nypre_0700', 'NY pre-market 07:00-09:25'), ('nydata_0830', 'NY data 08:30-09:25'),
       ('ny_1h', 'NY first hour 09:30-10:30'), ('ny_2h', 'NY first 2 h 09:30-11:30'), ('ny_midday', 'NY midday 11:30-15:00'),
       ('ny_last', 'NY last hour 15:00-15:50'), ('ny_2h_news', 'NY first 2 h + news skip (= arm F)')]
YEARS = 2026.85 - 2010.5

def load(path):
    if not os.path.exists(path) or os.path.getsize(path) == 0: return None
    T = pd.read_csv(path, header=None).iloc[:, :12]; T.columns = COLS
    T['risk'] = (T.entry - T.stop).abs(); T = T[T.risk > 0].copy()
    T['per'] = np.where(T.date // 10000 <= 2019, '2010-19', '2020-26'); return T

def st(T, cost, per):
    L = T[T.per == per]; R = (L.pts - cost) / L.risk
    return len(L), R.mean(), R.mean() / R.std() * np.sqrt(len(L)) if len(L) > 2 else np.nan, (L.pts - cost).sum(), (L.reason == 'target').mean()

def main():
    d = sys.argv[1]
    print('arm F 1m flags per window. R = (pts − cost) ÷ risk. Columns: n, R/flag, t, net pts, target-hit share — 2010-19 | 2020-26;'
          ' then 2020-26 R at 1.0 pt, ES R 2010-19 / 2020-26, flags/yr, PASS')
    for key, name in WIN:
        for g in ('true', 'false'):
            N = load(f'{d}/nq_{key}_g{g}.csv'); E = load(f'{d}/es_{key}_g{g}.csv')
            if N is None: continue
            a, b = st(N, 0.25, '2010-19'), st(N, 0.25, '2020-26'); s1 = st(N, 1.0, '2020-26')
            ea, eb = (st(E, 0.25, '2010-19'), st(E, 0.25, '2020-26')) if E is not None else ((0, np.nan, 0, 0, 0),) * 2
            fy = len(N) / YEARS
            ok = a[1] > 0 and b[1] > 0 and b[2] >= 2.5 and s1[1] > 0 and ea[1] > 0 and eb[1] > 0 and fy >= 30
            print(f'{name:36s} {"gap side" if g == "true" else "both    "} '
                  f'{a[0]:5d} {a[1]:+.3f} t{a[2]:+5.1f} {a[3]:+7.0f} {a[4]:.0%} | {b[0]:5d} {b[1]:+.3f} t{b[2]:+5.1f} {b[3]:+7.0f} {b[4]:.0%}'
                  f' | 1.0pt {s1[1]:+.3f} | ES {ea[1]:+.3f} {eb[1]:+.3f} | {fy:5.0f}/yr | {"PASS" if ok else "-"}')
            if key == 'ny_2h_news': break

if __name__ == '__main__':
    main()
