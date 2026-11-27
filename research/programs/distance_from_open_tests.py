#!/usr/bin/env python3
"""distance_from_open_tests.py — research/preregistered/2026-11-11_distance_from_open_tests.md. Read-only research.
A 10:00 momentum hold with an ATR stop, B afternoon stand-aside for the book legs, C afternoon entry with the day's side.
→ out/distance_from_open_tests.txt"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V
ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/distance_from_open_tests.txt'
PER = [('FIT', 20100101, 20191231), ('JUDGE', 20200101, 20241231), ('RECENT', 20250101, 20261231)]
EL = ['so_cascade', 'gap_or_retest', 'strong_open', 'gap_breakout', 'bdh_opt', 'flag5_trend', 'weak_day_long', 'monday_long',
      'cascade_noon', 'mom_scan_3_pb']
L = []
def say(s=''): L.append(s); print(s, flush=True)
def tst(v):
    v = np.asarray(v, float)
    return v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else 0.0
def per_of(day): return next(p for p, a, z in PER if a <= day <= z)
def end_idx(mm):
    e = np.flatnonzero(mm >= 384); return int(e[0]) if len(e) else len(mm) - 1


def hold(d, s, m, stop=None, be=False):
    """points (before cost) for an entry at minute m's open on side s, held to 15:54; stop in points or None."""
    mm = d['mm']; k = np.flatnonzero(mm == m)
    if not len(k): return None
    j = int(k[0]); E = end_idx(mm)
    if j > E: return None
    o, h, l, c = (d['o'], d['h'], d['l'], d['c']) if s > 0 else (-d['o'], -d['l'], -d['h'], -d['c'])
    f = o[j]
    if stop is None: return c[E] - f
    sp = f - stop; pending = False
    for i in range(j, E + 1):
        if pending: sp = max(sp, f)                 # break-even takes effect from the bar after +1 stop was reached
        if l[i] <= sp: return (sp if i == j else min(sp, o[i])) - f
        if be and h[i] >= f + stop: pending = True
    return c[E] - f


def report(name, res, coin=None, primary=True):
    """res = [(day, pts)] → $ per NQ after cost; returns pass flag on the pre-registered terms."""
    out = []; ok = True
    for lab, a, z in PER:
        v = np.array([(x - 0.25) * 20 for dd, x in res if a <= dd <= z])
        out.append(f'{lab} n {len(v):4d} {v.mean() if len(v) else 0:+7.1f} t {tst(v):+5.2f}')
        ok = ok and len(v) > 2 and v.mean() > 0 and (tst(v) >= 2 if lab != 'RECENT' else True)
    tail = ''
    if coin is not None:
        p95 = np.percentile(coin, 95); jv = np.mean([(x - 0.25) * 20 for dd, x in res if 20200101 <= dd <= 20241231])
        ok = ok and jv > p95; tail = f' | coin p95 (JUDGE) {p95:+.1f}'
    say(f'{name:34s} ' + ' | '.join(out) + tail + f' | {"PASS" if ok else "fail"}{"" if primary else " (secondary)"}')
    return ok


def test_a(D):
    say('== A 10:00 momentum hold to 15:54, stop k × ATR (PRIMARY k 0.15 plain)')
    rng = np.random.default_rng(21); mom = [(d, V.side(d)[0]) for d in D]; mom = [(d, s) for d, s in mom if s]
    jud = [d for d, s in mom if 20200101 <= d['day'] <= 20241231]
    for k in (0.10, 0.15, 0.25):
        for be in (False, True):
            res = [(d['day'], r) for d, s in mom if (r := hold(d, s, 30, k * d['atr'], be)) is not None]
            coin = None
            if k == 0.15 and not be:
                coin = []
                for _ in range(200):
                    v = [hold(d, int(rng.choice([1, -1])), 30, k * d['atr'], be) for d in jud]
                    coin.append(np.mean([(x - 0.25) * 20 for x in v if x is not None]))
            report(f'k {k:.2f} {"break-even" if be else "plain"}', res, coin, primary=(k == 0.15 and not be))
            if k == 0.15 and not be:
                for lab, a, z in PER:
                    v = np.array([x for dd, x in res if a <= dd <= z]); mnq = (v - 0.91) * 2; eq = np.cumsum(mnq)
                    dd = (np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max()
                    say(f'    prop read {lab}: 1 MNQ {mnq.mean():+.1f} $/tr, win {100 * (v > 0).mean():.0f}%, max drawdown ${dd:,.0f}, '
                        f'MNQ for ≤ $2,000 drawdown: {int(2000 // dd) if dd > 0 else "any"}')
    say()


def test_b(D):
    say('== B afternoon stand-aside: skip leg trades entered ≥ 12:00 when |price − 09:30 open| < 0.1 ATR')
    dm = {d['day']: d for d in D}; rows = []
    for leg in EL:
        a = pd.read_csv(f'{ROOT}/data/readiness/reports/{leg}__full.wf_trades.csv').sort_values(['date', 'entry_epoch']).groupby('date').head(1)
        for r in a.itertuples():
            day = int(r.date); d = dm.get(day)
            if d is None: continue
            em = int((r.entry_epoch % 86400) // 60) - 570; pnl = (r.gross_pts - 0.25) * 20
            aft = em >= 150; skip = False
            if aft:
                k = np.flatnonzero(d['mm'] == em)
                if len(k): skip = abs(d['o'][int(k[0])] - d['o'][0]) < 0.1 * d['atr']
            rows.append((day, leg, aft, skip, pnl))
    df = pd.DataFrame(rows, columns=['day', 'leg', 'aft', 'skip', 'pnl']); ok = True; rng = np.random.default_rng(22)
    for lab, a, z in PER:
        p = df[(df.day >= a) & (df.day <= z)]; sk = p[p.skip]; kp = p[~p.skip]; af = p[p.aft]
        say(f'{lab:6s} trades {len(p):5d} afternoon {len(af):4d} skipped {len(sk):4d}: skipped {sk.pnl.mean() if len(sk) else 0:+7.1f} $/tr '
            f'(t {tst(sk.pnl):+.2f}) | afternoon kept {af[~af.skip].pnl.mean():+7.1f} | total ${p.pnl.sum():+,.0f} → ${kp.pnl.sum():+,.0f}')
        ok = ok and len(sk) > 2 and sk.pnl.mean() < 0
        if lab == 'JUDGE':
            ap = af.pnl.values; nsk = len(sk); base = p[~p.aft].pnl.sum()
            ctrl = [base + np.delete(ap, rng.choice(len(ap), nsk, replace=False)).sum() for _ in range(200)]
            p95 = np.percentile(ctrl, 95); say(f'        random-skip control p95 ${p95:+,.0f}'); ok = ok and kp.pnl.sum() >= p95
    say('per leg, skipped trades $/tr 2010-26 (n): ' + ', '.join(f'{lg} {g.pnl.mean():+.0f} ({len(g)})' for lg, g in df[df.skip].groupby('leg')))
    say(f"B {'PASS' if ok else 'FAIL'}"); say()


def test_c(D):
    say('== C afternoon entry with the day\'s side when ≥ 0.5 ATR from the open, hold to 15:54, no stop')
    rng = np.random.default_rng(23)
    for m, lab in ((150, '12:00'), (210, '13:00')):
        sel = []; follow = []
        for d in D:
            k = np.flatnonzero(d['mm'] == m)
            if not len(k): continue
            mv = d['o'][int(k[0])] - d['o'][0]; s = int(np.sign(mv))
            if s == 0: continue
            r = hold(d, s, m)
            if r is None: continue
            follow.append((d['day'], r))
            if abs(mv) >= 0.5 * d['atr']: sel.append((d, s, r))
        jd = [d for d, s, r in sel if 20200101 <= d['day'] <= 20241231]
        coin = [np.mean([(hold(d, int(rng.choice([1, -1])), m) - 0.25) * 20 for d in jd]) for _ in range(200)]
        report(f'{lab} with the side, ≥ 0.5 ATR', [(d['day'], r) for d, s, r in sel], coin)
        report(f'{lab} follow the move, every day', follow, None, primary=False)
    say()


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ')
    say('Distance-from-the-open tests — research/preregistered/2026-11-11_distance_from_open_tests.md · $ per NQ after $5'); say()
    test_a(D); test_b(D); test_c(D)
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
