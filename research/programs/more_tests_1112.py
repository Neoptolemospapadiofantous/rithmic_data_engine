#!/usr/bin/env python3
"""more_tests_1112.py — research/preregistered/2026-11-12_vol_sizing_breadth_rty_caps.md, parts V, M, C. Read-only research.
V volatility-managed sizing of book C, M mega-cap breadth at 10:00 on the hold, C daily caps for book C on a 50K. (X = edge_lab.)
→ out/more_tests_1112.txt"""
import sys, glob, subprocess, numpy as np, pandas as pd
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V, book_clean as BC, payout_in_a_month as PM, hold_gates as HG, hold_checks as HC
ROOT = '/home/theone/Desktop/rithmic_engine'; DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{ROOT}/research/programs/out/more_tests_1112.txt'
PER = [('FIT', 20110101, 20191231), ('JUDGE', 20200101, 20241231), ('RECENT', 20250101, 20261231)]
L = []
def say(s=''): L.append(s); print(s, flush=True)
def tst(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else 0.0
PL = PM.PLANS[0]


def evals(dk, p, m, per_day):
    base = dk >= 20200101; k = per_day / p[base].mean(); P, M = p * k, m * k; r = []
    for s0 in range(int(np.flatnonzero(base)[0]), len(P) - 60, 3): r.append(PM.run_eval(PL, P, M, s0, 60)[0])
    return sum(x is True for x in r) / len(r), sum(x is False for x in r) / len(r)


def part_v(dk, pc, mc):
    say('== V volatility-managed sizing of book C (w from the prior session\'s NQ ATR14 / close; capped 0.25-3)')
    F = HG.day_features(); rel = F.relv.reindex(dk).values; med = F.relv_med.reindex(dk).values
    ratio = np.clip(np.nan_to_num(med / rel, nan=1.0), 0.25, 3.0)
    forms = {'plain': np.ones(len(dk)), 'V1 constant risk': ratio, 'V2 variance': np.clip(ratio ** 2, 0.25, 3.0)}
    base = dk >= 20200101; ref = pc[base].std(); res = {}
    for nm, w in forms.items():
        p = pc * w; m = mc * w; k = ref / p[base].std(); p, m = p * k, m * k; sh = []
        for lab, a, z in PER:
            q = p[(dk >= a) & (dk <= z)]; sh.append(q.mean() / q.std() * np.sqrt(252))
        ps, bl = evals(dk, p, m, 150); res[nm] = (sh, bl)
        say(f'  {nm:17s} Sharpe {sh[0]:.2f} / {sh[1]:.2f} / {sh[2]:.2f}  | 50K eval at $150/day: pass {100 * ps:.0f}%  blown {100 * bl:.0f}%')
    for nm in ('V1 constant risk', 'V2 variance'):
        ok = all(res[nm][0][i] > res['plain'][0][i] for i in range(3)) and res[nm][1] < res['plain'][1]
        say(f'  {nm}: {"PASS" if ok else "FAIL"}')
    say()


def part_m():
    say('== M mega-cap breadth at 10:00 (09:30 → 09:59, 8 names) on the hold, 2018-05 →')
    f = glob.glob(f'{DB}/mega_1m/*.zst')[0]; pr = subprocess.Popen(['zstd', '-dc', f], stdout=subprocess.PIPE)
    parts = []
    for ch in pd.read_csv(pr.stdout, usecols=['ts_event', 'open', 'close', 'symbol'], chunksize=2_000_000):
        t = pd.to_datetime(ch.ts_event, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
        mm = t.dt.hour * 60 + t.dt.minute; keep = (mm == 570) | (mm == 599)
        parts.append(pd.DataFrame({'day': (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day)[keep].values, 'm': mm[keep].values,
                                   'o': ch.open[keep].values, 'c': ch.close[keep].values, 's': ch.symbol[keep].values}))
    pr.wait(); b = pd.concat(parts)
    op = b[b.m == 570].groupby(['day', 's']).o.first(); cl = b[b.m == 599].groupby(['day', 's']).c.last()
    mv = np.sign((cl - op).dropna()).unstack()
    h = pd.read_csv(f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'); h = h[h.stop_pts > 0]
    h['R'] = h.net_pts / h.stop_pts; h = h[h.date.isin(mv.index)].copy()
    h['br'] = [(mv.loc[d] == s).sum() for d, s in zip(h.date, h.dir)]; hi = h.br >= 7; ok = True
    say(f'  trades {len(h)}; breadth distribution ' + ', '.join(f'{k}:{v}' for k, v in h.br.value_counts().sort_index().items()))
    for lab, a, z in (('2018-22', 20180101, 20221231), ('2023-26', 20230101, 20261231)):
        m = (h.date >= a) & (h.date <= z); x, y = h.R[m & hi], h.R[m & ~hi]
        say(f'  {lab}: HIGH (≥ 7/8) {len(x):3d} {x.mean():+.3f}R | rest {len(y):3d} {y.mean() if len(y) else 0:+.3f}R'); ok = ok and len(y) and x.mean() > y.mean()
    gap = h.R[hi].mean() - h.R[~hi].mean(); rng = np.random.default_rng(61); c = []
    for _ in range(1000):
        sh = rng.permutation(hi.values); c.append(h.R[sh].mean() - h.R[~sh].mean())
    p95 = np.percentile(c, 95); ok = ok and hi.mean() >= 0.3 and gap > p95
    say(f'  HIGH share {100 * hi.mean():.0f}%, gap {gap:+.3f}R vs shuffled p95 {p95:+.3f} → M {"PASS" if ok else "FAIL"}'); say()


def so_exit(d, s):
    """second-of-day of the scale-out's LAST exit (stop, or 15:54 close), mirroring hold_checks.sim."""
    mm = d['mm']; j = int(np.flatnonzero(mm == 30)[0]); E = HC.DT.end_idx(mm)
    o, h, l, c = (d['o'], d['h'], d['l'], d['c']) if s > 0 else (-d['o'], -d['l'], -d['h'], -d['c'])
    f = o[j]; sp = f - 0.15 * d['atr']; pend = False; u1 = True
    for i in range(j, E + 1):
        if pend: sp = max(sp, f)
        if l[i] <= sp: return int((570 + mm[i]) * 60 + 59)
        if u1 and h[i] >= f + 15.25: u1 = False; pend = True
    return int((570 + mm[E]) * 60 + 59)


def part_c():
    say('== C daily caps for book C on a Lucid Flex 50K (eval $150/day → funded $50/day), legs in entry order')
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); days = [d['day'] for d in D if d['day'] >= 20110101]; idx = {k: i for i, k in enumerate(days)}
    legs = {}
    for leg in BC.LEGS:
        a = pd.read_csv(f'{BC.REP}/{leg}__full.wf_trades.csv').sort_values(['date', 'entry_epoch']).groupby('date').head(1)
        pv, c = (50.0, 0.10) if leg.startswith('es_') else (20.0, 0.25)
        legs[leg] = {int(r.date): (int(r.entry_epoch % 86400), int(r.exit_epoch % 86400), (r.gross_pts - c) * pv, min(r.mae, 0) * pv - c * pv) for r in a.itertuples() if int(r.date) in idx}
    so = {}
    for d in D:
        if d['day'] in idx and (s := V.side(d)[0]) and (d['mm'] == 30).any():
            pnl, mae = HC.sim(d, s, [15.25, None], 0.15 * d['atr'], False, True); so[d['day']] = (600 * 60, so_exit(d, s), pnl, mae)
    legs['m10_scaleout'] = so
    names = list(legs); dk = np.array(days); fit = dk <= 20191231
    X = np.zeros((len(days), len(names)))
    for j, k in enumerate(names):
        for dd, (_, _, pnl, _) in legs[k].items(): X[idx[dd], j] = pnl
    sd = X[fit].std(0); w = dict(zip(names, (1 / sd) * sd.mean()))
    plain = X @ np.array([w[k] for k in names]); base = dk >= 20200101; unit = plain[base].mean()
    per_day = [sorted((legs[k][dd][0], legs[k][dd][1], legs[k][dd][2] * w[k], legs[k][dd][3] * w[k]) for k in names if dd in legs[k]) for dd in days]
    def series(scale, P, S):
        pn = np.zeros(len(days)); mn = np.zeros(len(days))
        for i, ev in enumerate(per_day):
            taken = []; worst = 0.0                     # a leg is skipped only on P&L REALISED (exited) before its entry
            for ent, ex, pnl, mae in ev:
                real = sum(q for e2, q in taken if e2 <= ent)
                if (P and real >= P) or (S and real <= -S): continue
                worst = min(worst, real + mae * scale); taken.append((ex, pnl * scale))
            tot = sum(q for _, q in taken); pn[i], mn[i] = tot, min(worst, tot)
        return pn, mn
    se, sf = 150 / unit, 50 / unit; res = {}
    for P in (0, 300, 500, 800):
        for S in (0, 300, 500):
            ev = series(se, P, S); fu = series(sf, P, S); out = []
            for lo, hi in ((20200101, 20231231), (20240101, 20261231)):
                st = [s0 for s0 in range(len(days) - 100) if lo <= days[s0] <= hi and s0 % 3 == 0]
                out.append(np.mean([PM.first_payout(PL, ev, fu, s0, 60)[0] is not None for s0 in st]))
            res[(P, S)] = out
            say(f'  profit stop {P or "none":>4} · loss stop {S or "none":>4}: first payout ≤ 60 sessions, starts 2020-23 {100 * out[0]:4.0f}% | 2024-26 {100 * out[1]:4.0f}%')
    best = max(res, key=lambda k: res[k][0]); ok = res[best][1] > res[(0, 0)][1]
    say(f'  chosen on 2020-23: profit {best[0] or "none"}, loss {best[1] or "none"} → 2024-26 {100 * res[best][1]:.0f}% vs no caps {100 * res[(0, 0)][1]:.0f}% → C {"PASS" if ok else "FAIL"}')


def main():
    say('More tests 2026-11-12 — research/preregistered/2026-11-12_vol_sizing_breadth_rty_caps.md (X = edge_lab, out/hold_xmkt/)'); say()
    dk, legs, X, Mx = BC.book_c(); fit = dk <= 20191231; sd = X[fit].std(0); w = (1 / sd) * sd.mean()
    part_v(dk, X @ w, Mx @ w); part_m(); part_c()
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
