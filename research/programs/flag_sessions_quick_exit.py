#!/usr/bin/env python3
"""flag_sessions_quick_exit.py — research/preregistered/2026-11-09_flag_sessions_quick_exit.md. Read-only.
argv: dir with {nq,es}_<window>_g{true,false}_<exit>.csv; the measured-move base per window from flag_sessions' dir (argv 2)."""
import sys, os, numpy as np, pandas as pd
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
WIN = [('asia_1800', 'Asia open 18:00-19:00'), ('china_2130', 'China/HK open 21:30-22:30'), ('london_0300_1h', 'London open 03:00-04:00'),
       ('london_0300_2h', 'London 03:00-05:00'), ('nypre_0700', 'NY pre-market 07:00-09:25'), ('nydata_0830', 'NY data 08:30-09:25'),
       ('ny_midday', 'NY midday 11:30-15:00'), ('ny_last', 'NY last hour 15:00-15:50')]
EXITS = [('mm', 'measured move (base)'), ('r0.5', 'target 0.5 R'), ('r0.75', 'target 0.75 R'), ('r1', 'target 1 R'),
         ('tr0.5', 'trail 0.5 R'), ('tr1', 'trail 1 R')]

def load(path):
    if not os.path.exists(path) or os.path.getsize(path) == 0: return None
    T = pd.read_csv(path, header=None).iloc[:, :12]; T.columns = COLS
    T['risk'] = (T.entry - T.stop).abs(); T = T[T.risk > 0].copy()
    T['per'] = np.where(T.date // 10000 <= 2019, '2010-19', '2020-26'); return T

def st(T, cost, per):
    L = T[T.per == per]; R = (L.pts - cost) / L.risk
    return len(L), R.mean(), R.mean() / R.std() * np.sqrt(len(L)) if len(L) > 2 else np.nan, (R > 0).mean()

def main():
    qd, bd = sys.argv[1], sys.argv[2]
    print('R/flag (t) [win %] 2010-19 | 2020-26 · 2020-26 at 1.0 pt · ES 2010-19 / 2020-26 · PASS (R>0 both, t≥3 2020-26, >0 at 1 pt, ES>0 both)')
    npass = 0
    for key, name in WIN:
        for g in ('true', 'false'):
            print(f'\n{name} — {"gap side" if g == "true" else "both sides"}')
            for ex, lbl in EXITS:
                f = f'{bd}/{{}}_{key}_g{g}.csv' if ex == 'mm' else f'{qd}/{{}}_{key}_g{g}_{ex}.csv'
                N = load(f.format('nq')); E = load(f.format('es'))
                if N is None: print(f'  {lbl:22s} missing'); continue
                a, b, s1 = st(N, 0.25, '2010-19'), st(N, 0.25, '2020-26'), st(N, 1.0, '2020-26')
                ea, eb = st(E, 0.25, '2010-19'), st(E, 0.25, '2020-26')
                ok = ex != 'mm' and a[1] > 0 and b[1] > 0 and b[2] >= 3.0 and s1[1] > 0 and ea[1] > 0 and eb[1] > 0
                npass += ok
                print(f'  {lbl:22s} {a[1]:+.3f} ({a[2]:+4.1f}) [{a[3]:.0%}] | {b[1]:+.3f} ({b[2]:+4.1f}) [{b[3]:.0%}] · 1.0pt {s1[1]:+.3f}'
                      f' · ES {ea[1]:+.3f} / {eb[1]:+.3f} · {"PASS" if ok else "-"}')
    print(f'\nCELLS PASSING: {npass} of 80')

if __name__ == '__main__':
    main()
