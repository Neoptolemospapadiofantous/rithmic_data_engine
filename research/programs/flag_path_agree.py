#!/usr/bin/env python3
"""flag_path_agree.py — research/preregistered/2026-11-09_flag_path_agree.md. Read-only.
argv: NQ trades CSV, ES trades CSV (wick_flag_replay of config/lucid50flex_flags_wide_config.json). Day read at 10:00 = orb_path_book.py."""
import sys, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261109)
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']

def day_read(sym):
    A = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
    d = pd.to_datetime(A.t, unit='s'); A['date'] = d.dt.strftime('%Y%m%d').astype(int); A['m'] = d.dt.hour * 60 + d.dt.minute
    R = A[(A.m >= 570) & (A.m < 960)]
    last = R.groupby('date').c.last(); prevc = last.shift(1)
    F = R[R.m < 600].groupby('date').agg(o=('o', 'first'), c=('c', 'last'), h=('h', 'max'), l=('l', 'min'), n=('c', 'size'))
    F['eff'] = (F.c - F.o).abs() / np.maximum(F.h - F.l, 1.0)
    F['gs'] = np.sign(F.o - prevc.reindex(F.index)); F['ms'] = np.sign(F.c - F.o)
    return F[F.n >= 25]

def load(path, sym):
    T = pd.read_csv(path, header=None).iloc[:, :12]; T.columns = COLS
    T['m'] = T.hhmm.str[:2].astype(int) * 60 + T.hhmm.str[3:5].astype(int)
    T['dir'] = np.where(T.side == 'LONG', 1, -1); T['risk'] = (T.entry - T.stop).abs()
    T['year'] = T.date // 10000; T['per'] = np.where(T.year <= 2019, '2010-19', '2020-26')
    D = day_read(sym); T = T.join(D[['eff', 'gs', 'ms']], on='date')
    return T[T.risk > 0]

def agree(T, thr):
    return (T.eff >= thr) & (T.ms == T.dir) & (T.gs == T.dir)

def main():
    P = print
    N = load(sys.argv[1], 'NQ'); E = load(sys.argv[2], 'ES')
    P(f'NQ arm F flags {len(N)} ({N.date.min()} → {N.date.max()}), ES {len(E)}; flags at/after 10:00: NQ {(N.m >= 600).sum()}, ES {(E.m >= 600).sum()}')
    ok = True
    for cost in (0.25, 1.0):
        P(f'\n=== cost {cost} pt a round trip ===')
        for nm, T in (('NQ', N), ('ES', E)):
            T = T.copy(); T['net'] = T.pts - cost; T['R'] = T.net / T.risk
            late = T[T.m >= 600]; ag = agree(late, 0.55)
            P(f'[{nm}] flags ≥ 10:00 by the 10:00 read (eff ≥ 0.55, gap side): n, R/flag, net pts total')
            for per in ('2010-19', '2020-26', 'all'):
                L = late if per == 'all' else late[late.per == per]; a = agree(L, 0.55)
                d = L[a].R.mean() - L[~a].R.mean()
                P(f'  {per:8s} agree {a.sum():4d} {L[a].R.mean():+.3f} {L[a].net.sum():+8.0f} | not {(~a).sum():4d} {L[~a].R.mean():+.3f} {L[~a].net.sum():+8.0f} | diff {d:+.3f}'
                  f' | skip-not gain {-L[~a].net.sum():+.0f} pts')
                if per != 'all' and cost == 0.25 and nm == 'NQ':
                    gain = -L[~a].net.sum(); k = int((~a).sum())
                    draws = np.array([-L.net.values[rng.choice(len(L), k, replace=False)].sum() for _ in range(1000)])
                    beat = np.mean(gain > draws)
                    P(f'           random skip of {k}: real gain {gain:+.0f} vs draws mean {draws.mean():+.0f} → beats {beat*100:.1f} %')
                    ok &= (d >= 0.10) and (gain > 0) and (beat >= 0.95)
                if per != 'all' and nm == 'ES' and cost == 0.25:
                    ok &= d > 0
                if per != 'all' and nm == 'NQ' and cost == 1.0:
                    ok &= (L[a].R.mean() - L[~a].R.mean() >= 0.10) and (-L[~a].net.sum() > 0)
    T = N.copy(); T['net'] = T.pts - 0.25; T['R'] = T.net / T.risk; late = T[T.m >= 600]; early = T[T.m < 600]
    P('\n[descriptive, NQ, 0.25 pt]')
    for thr in (0.45, 0.55, 0.65):
        a = agree(late, thr)
        P(f'  eff ≥ {thr}: agree {a.sum()} R {late[a].R.mean():+.3f} | not {(~a).sum()} R {late[~a].R.mean():+.3f}')
    s = late[late.year >= 2025]; a = agree(s, 0.55)
    P(f'  2025-26 ≥ 10:00: agree {a.sum()} R {s[a].R.mean():+.3f} net {s[a].net.sum():+.0f} | not {(~a).sum()} R {s[~a].R.mean():+.3f} net {s[~a].net.sum():+.0f}')
    a = agree(early, 0.55)
    P(f'  before 10:00 (look-ahead, explanation only): later-agree {a.sum()} R {early[a].R.mean():+.3f} | not {(~a).sum()} R {early[~a].R.mean():+.3f}; all early R {early.R.mean():+.3f}')
    a = agree(late, 0.55)
    for per in ('2010-19', '2020-26'):
        msk = late.per == per
        base = T[T.per == per].net.sum(); skip = base - late[msk & ~a].net.sum(); dbl = base + late[msk & a].net.sum()
        P(f'  {per} total net pts all flags: as is {base:+.0f} | skip non-agree ≥10:00 {skip:+.0f} | 2× on agree ≥10:00 {dbl:+.0f}')
    P('  by year, ≥ 10:00 agree R / not R: ' + ', '.join(f'{y} {g[agree(g,0.55)].R.mean():+.2f}/{g[~agree(g,0.55)].R.mean():+.2f}' for y, g in late.groupby('year')))
    P(f'\nVERDICT: {"PASS" if ok else "FAIL"} (pre-registered bars 1-5)')

if __name__ == '__main__':
    main()
