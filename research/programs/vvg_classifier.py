#!/usr/bin/env python3
"""vvg_classifier.py — research/preregistered/2026-11-29_vvg_classifier.md. Read-only research.
The Volatility-Volume-Gap day classifier (Mesfin, arXiv 2605.11423) on NQ 2010-26, three close-based rules. → out/vvg_classifier.txt"""
import os, sys, datetime as dt, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m10_validate import days_of, side
from gap_retest_highwr import gap_signal, holm

ROOT = '/home/theone/Desktop/rithmic_engine'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache/NQ.csv'
OUT = f'{ROOT}/research/programs/out/vvg_classifier.txt'
P1 = (20100701, 20201231); P2 = (20210101, 20991231)
NDRAW = 5000; SEED = 20261129; COST, SLIP, TICK = 0.25, 1, 0.25
L = []
def say(s=''): L.append(s); print(s, flush=True)
DT = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100)


def px_at(d, m, field):                          # price of the 1m bar starting m minutes after 09:30
    k = np.flatnonzero(d['mm'] == m)
    return float(d[field][k[0]]) if len(k) else None


def run_trade(d, s, m_in, m_out):                # market at the m_in bar's open, out at the close of the bar before m_out ... see rules
    o = px_at(d, m_in, 'o'); c = px_at(d, m_out, 'c') if m_out == 385 else px_at(d, m_out, 'o')
    if o is None or c is None or s == 0: return None
    return s * (c - o) - COST - 2 * SLIP * TICK


def main():
    D = days_of(CACHE, 'NQ')
    feats = []; prev = None
    for d in D:
        mm = d['mm']
        ok = prev is not None and (DT(d['day']) - DT(prev['day'])).days <= 4 and (mm == 29).any() and (mm < 5).sum() == 5
        if ok:
            o930 = d['o'][0]; p10 = float(d['c'][np.flatnonzero(mm == 29)[0]])
            feats.append(dict(d=d, r1=abs(p10 - o930) / o930, gap=abs(o930 - prev['c'][-1]) / prev['c'][-1], fbv=float(d['v'][mm < 5].sum()),
                              move=p10 - o930, gside=gap_signal(prev, d), m10=side(d)[0]))
        prev = d
    # volume z-score vs the prior 20 sessions' first-bar volume; expanding top tercile of each feature over prior sessions, from the 61st
    fbv = np.array([f['fbv'] for f in feats])
    for i, f in enumerate(feats):
        w = fbv[max(0, i - 20):i]; f['vz'] = (f['fbv'] - w.mean()) / w.std() if len(w) == 20 and w.std() > 0 else np.nan
    R1v = np.array([f['r1'] for f in feats]); GV = np.array([f['gap'] for f in feats]); VZ = np.array([f['vz'] for f in feats])
    for i, f in enumerate(feats):
        f['vvg'] = None
        if i < 60 or not np.isfinite(f['vz']): continue
        vz_prior = VZ[:i][np.isfinite(VZ[:i])]
        f['vvg'] = bool(f['r1'] > np.percentile(R1v[:i], 66.7) and f['gap'] > np.percentile(GV[:i], 66.7) and f['vz'] > np.percentile(vz_prior, 66.7))
    F = [f for f in feats if f['vvg'] is not None]; V = [f for f in F if f['vvg']]
    yrs = len(F) / 252
    say(f'# VVG classifier on NQ — {len(F)} classified sessions {F[0]["d"]["day"]} → {F[-1]["d"]["day"]}; VVG days {len(V)} ({len(V)/yrs:.1f} a year, '
        f'{100*len(V)/len(F):.1f} % of sessions; paper: 4.4 %)')
    say(f'overlap: VVG days with a 10:00 momentum signal {sum(1 for f in V if f["m10"])} ({100*sum(1 for f in V if f["m10"])/max(1,len(V)):.0f} %), '
        f'with a gap-retest signal {sum(1 for f in V if f["gside"])} ({100*sum(1 for f in V if f["gside"])/max(1,len(V)):.0f} %)')
    # peak-reversal description: close ≥ 0.25 ATR back from the intraday extreme in the morning's direction
    def rev(f):
        d = f['d']; s = 1 if f['move'] > 0 else -1; end = np.flatnonzero(d['mm'] <= 385)
        ext = d['h'][end].max() if s > 0 else d['l'][end].min(); cl = d['c'][end[-1]]
        return s * (ext - cl) >= 0.25 * d['atr']
    rv = np.mean([rev(f) for f in V]); rn = np.mean([rev(f) for f in F if not f['vvg']])
    say(f'peak reversal (15:55 close ≥ 0.25 ATR back from the day\'s extreme in the morning direction): VVG {100*rv:.1f} % vs other days {100*rn:.1f} % (paper: 77.6 %, no base rate)')
    say('cost 0.25 pt + 1 tick on entry and exit; no stop / target')
    say('')
    RULES = {'R1 close fade 15:30→15:55': (lambda f: -np.sign(px_at(f['d'], 359, 'c') - f['d']['o'][0]) if px_at(f['d'], 359, 'c') is not None else 0, 360, 385),
             'R2 afternoon fade 14:00→15:55': (lambda f: -np.sign(px_at(f['d'], 269, 'c') - f['d']['o'][0]) if px_at(f['d'], 269, 'c') is not None else 0, 270, 385),
             'R3 morning continuation 10:00→14:00': (lambda f: np.sign(f['move']), 30, 270)}
    rng = np.random.default_rng(SEED); rows = []
    for name, (sfn, mi, mo) in RULES.items():
        res = []
        for f in F:
            s = int(sfn(f)); p = run_trade(f['d'], s, mi, mo); q = run_trade(f['d'], -s, mi, mo)
            if p is None or q is None: continue
            res.append((f['d']['day'], f['vvg'], p, q))
        day = np.array([r[0] for r in res]); vv = np.array([r[1] for r in res]); P = np.array([r[2] for r in res]); Q = np.array([r[3] for r in res])
        def per(lo, hi, flag): m = (day >= lo) & (day <= hi) & (vv == flag); return P[m]
        a1, a2, b1, b2 = per(*P1, True), per(*P2, True), per(*P1, False), per(*P2, False)
        Pv, Qv = P[vv], Q[vv]
        pick = rng.random((NDRAW, len(Pv))) < 0.5; draws = np.where(pick, Pv, Qv).mean(axis=1)
        pr = (1 + (draws >= Pv.mean()).sum()) / (NDRAW + 1)
        yr = {}
        for dday, flag, p in zip(day, vv, P):
            if flag: yr.setdefault(dday // 10000, []).append(p)
        rows.append(dict(name=name, a1=a1, a2=a2, b1=b1, b2=b2, p=pr, yr=yr, day=day, vv=vv, P=P))
    adj = holm(np.array([r['p'] for r in rows]))
    g = lambda x: f"{len(x):4d} {x.mean() if len(x) else 0:+7.2f} {100*(x > 0).mean() if len(x) else 0:5.1f}%"
    say('rule                                 | P1 VVG n pts win | P1 other n pts win  | P2 VVG n pts win | P2 other n pts win  | random side p (Holm) | pass')
    passed = []
    for r, ph in zip(rows, adj):
        ok = (len(r['a1']) >= 60 and len(r['a2']) >= 30 and r['a1'].mean() > 0 and r['a2'].mean() > 0 and r['a1'].mean() > r['b1'].mean()
              and r['a2'].mean() > r['b2'].mean() and ph <= 0.05)
        if ok: passed.append(r['name'])
        say(f"{r['name']:<36} | {g(r['a1'])} | {g(r['b1'])} | {g(r['a2'])} | {g(r['b2'])} | {r['p']:.4f} ({ph:.4f}) | {'PASS' if ok else '—'}")
    say('')
    r = rows[0]
    say('R1 close fade, VVG days per year: ' + ' · '.join(f"{y} {len(v)} {np.mean(v):+.1f}" for y, v in sorted(r['yr'].items())))
    for r in rows:
        m1 = (r['day'] >= 20210101) & (r['day'] <= 20241231) & r['vv']; m2 = (r['day'] >= 20250101) & r['vv']
        say(f"  {r['name']:<36} P2 split 2021-24 {g(r['P'][m1])} · 2025-26 {g(r['P'][m2])}")
    say('')
    say(f"VERDICT: {'PASS (' + ', '.join(passed) + ')' if passed else 'FAIL'} — VVG classifier (arXiv 2605.11423) on NQ 2010-26 "
        f"({len(passed)} of {len(rows)} rules pass all four conditions)")
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
