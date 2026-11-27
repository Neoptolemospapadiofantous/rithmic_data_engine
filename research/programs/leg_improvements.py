#!/usr/bin/env python3
"""leg_improvements.py — research/preregistered/2026-11-11_leg_improvements.md. Read-only research.
T1 strategy momentum (leg on/off by its own past net), T2 no-gap days off for momentum legs, T3 the 09:30 opening print (non-lagging),
T4 time-of-day map per leg. → out/leg_improvements.txt"""
import sys, numpy as np, pandas as pd
from datetime import datetime, timezone
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import path_to_300 as P, m10_validate as V, daily_target_book as B
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/leg_improvements.txt'
L = []
def say(s=''): L.append(s); print(s, flush=True)
FIT, JUD, REC = (20110101, 20191231), (20200101, 20241231), (20250101, 20261231)


def legs_series(D):
    days = [d['day'] for d in D if d['day'] >= 20110101]; idx = {k: i for i, k in enumerate(days)}
    M, T = {}, {}
    for leg in P.EL:
        a = pd.read_csv(f'{P.ROOT}/data/readiness/reports/{leg}__full.wf_trades.csv').sort_values(['date', 'entry_epoch']).groupby('date').head(1)
        s = np.zeros(len(days)); tr = []
        for r in a.itertuples():
            if int(r.date) in idx:
                s[idx[int(r.date)]] = (r.gross_pts - 0.25) * 20
                tr.append((int(r.date), datetime.fromtimestamp(int(r.entry_epoch), timezone.utc).hour * 100 + datetime.fromtimestamp(int(r.entry_epoch), timezone.utc).minute, (r.gross_pts - 0.25) * 20))
        M[leg], T[leg] = s, tr
    E = B.entries(D)
    for leg, tp, sp in (('M10', 15.25, 30.0), ('WV', 15.25, 45.75)):
        s = np.zeros(len(days)); tr = []
        for k, (d, ev) in E.items():
            if k in idx:
                e = next((x for x in ev if x[0] == leg), None)
                if e:
                    s[idx[k]] = B.exit_pnl(d, e[1], e[2], e[3], tp, sp); mm = 570 + int(d['mm'][e[1]]) if e[1] < len(d['mm']) else 570
                    tr.append((k, (mm // 60) * 100 + mm % 60, s[idx[k]]))
        M[leg], T[leg] = s, tr
    return np.array(days), M, T


def stats(v):
    v = np.asarray(v); eq = np.cumsum(v); dd = float((np.maximum.accumulate(eq) - eq).max()) if len(v) else 0
    sh = v.mean() / v.std() * np.sqrt(252) if v.std() > 0 else 0
    return v.mean(), sh, dd


def per(dk, v, r): m = (dk >= r[0]) & (dk <= r[1]); return v[m]


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); dk, M, T = legs_series(D)
    legs = list(M); X = np.column_stack([M[k] for k in legs])
    say('== T1 strategy momentum: a leg trades only if its own net over the previous L sessions > 0 (equal weight, 1 NQ per leg)')
    base = X.sum(axis=1)
    for name, v in [('always on', base)] + [(f'L = {Lb}', None) for Lb in (60, 120, 250)]:
        if v is None:
            Lb = int(name.split('= ')[1]); on = np.zeros_like(X)
            cs = np.vstack([np.zeros((1, X.shape[1])), np.cumsum(X, axis=0)])
            for i in range(len(dk)):
                past = cs[i] - cs[max(0, i - Lb)]
                on[i] = (past > 0) if i >= Lb else 1
            v = (X * on).sum(axis=1)
        out = []
        for lab, r in (('fit', FIT), ('judge', JUD), ('recent', REC)):
            m, sh, dd = stats(per(dk, v, r)); out.append(f'{lab} {m:+6.0f} $/day Sharpe {sh:4.2f} DD {dd:7,.0f}')
        say(f'   {name:10s}: ' + ' | '.join(out))
    say('')
    say('== T2 no-gap days off (|gap| < 0.1 ATR) for the momentum legs — net $/trade and total $, kept vs all')
    gap = {}
    for n, d in enumerate(D):
        if n and d['day'] >= 20110101: gap[d['day']] = abs(d['o'][0] - D[n - 1]['c'][-1]) / d['atr'] if d['atr'] > 0 else 0
    for leg in ('so_cascade', 'cascade_noon', 'strong_open', 'mom_scan_3_pb', 'flag5_trend', 'M10'):
        s = M[leg]; line = []
        for lab, r in (('fit', FIT), ('judge', JUD), ('recent', REC)):
            m = (dk >= r[0]) & (dk <= r[1]) & (s != 0)
            keep = m & np.array([gap.get(k, 0) >= 0.1 for k in dk])
            a, k_ = s[m], s[keep]
            line.append(f'{lab} all {a.mean():+5.0f}/tr ({len(a)}) kept {k_.mean():+5.0f}/tr ({len(k_)}) total {k_.sum() / max(a.sum(), 1e-9) * 100 if a.sum() > 0 else float("nan"):4.0f}% of $ on {100 * len(k_) / max(len(a), 1):3.0f}% of trades')
        say(f'   {leg:14s}: ' + ' | '.join(line))
    say('')
    say('== T3 opening print: 09:30 bar direction + relative volume → enter at 09:31 (coin control on the same days; 09:45 lagging twin)')
    rng = np.random.default_rng(3); vols = []
    rows = []
    for n, d in enumerate(D):
        mm = d['mm']; k0 = np.flatnonzero(mm == 0); k1 = np.flatnonzero(mm == 1); k15 = np.flatnonzero(mm == 15); k16 = np.flatnonzero(mm == 16)
        if not (len(k0) and len(k1)): vols.append(np.nan); continue
        v0 = d['v'][k0[0]]; med = np.nanmedian(vols[-20:]) if len(vols) >= 20 else np.nan; vols.append(v0)
        if not (med > 0) or d['day'] < 20110101: continue
        rows.append(dict(d=d, k1=int(k1[0]), rv=v0 / med, mv=(d['c'][k0[0]] - d['o'][k0[0]]) / d['atr'],
                         k16=int(k16[0]) if len(k16) else -1, mv15=(d['c'][k15[0]] - d['o'][k15[0]]) / d['atr'] if len(k15) else 0))
    def tr(d, j, side, stop_k, flat_min):
        o, h, l, c, mm = (d['o'], d['h'], d['l'], d['c'], d['mm']) if side > 0 else (-d['o'], -d['l'], -d['h'], -d['c'], d['mm'])
        fill = o[j]; sp = fill - stop_k * d['atr']; tp = fill + 2 * stop_k * d['atr'] if flat_min == 384 else None
        end = np.flatnonzero(mm >= flat_min); end = int(end[0]) if len(end) else len(mm) - 1
        for i in range(j, end + 1):
            if l[i] <= sp: return (side * 0 + (min(sp, o[i]) if i > j else sp) - fill - 0.25) * 20
            if tp is not None and h[i] >= tp: return (tp - fill - 0.25) * 20
        return (c[end] - fill - 0.25) * 20
    for kk in (1.5, 2.0):
        for m_ in (0.03, 0.06):
            for ex, flat in (('2R to 15:55', 384), ('flat 11:30', 120)):
                sel = [r for r in rows if r['rv'] >= kk and abs(r['mv']) >= m_]
                res = [(r['d']['day'], tr(r['d'], r['k1'], int(np.sign(r['mv'])), 0.25, flat)) for r in sel]
                lag = [(r['d']['day'], tr(r['d'], r['k16'], int(np.sign(r['mv15'])), 0.25, flat)) for r in sel if r['k16'] >= 0 and r['mv15'] != 0]
                coin = [np.mean([tr(r['d'], r['k1'], int(rng.choice([1, -1])), 0.25, flat) for r in sel]) for _ in range(200)]
                out = []; ok = True
                for lab, rr in (('fit', FIT), ('judge', JUD), ('recent', REC)):
                    v = np.array([x for dd, x in res if rr[0] <= dd <= rr[1]])
                    t = v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 else 0
                    out.append(f'{lab} n {len(v)} {v.mean():+6.0f}/tr t {t:+5.2f}')
                    if lab in ('fit', 'judge'): ok = ok and v.mean() > 0 and t >= 2
                    else: ok = ok and v.mean() > 0
                allv = np.array([x for _, x in res]); ok = ok and allv.mean() > np.percentile(coin, 95)
                lv = np.array([x for _, x in lag])
                say(f'   rv ≥ {kk} · |move| ≥ {m_} ATR · {ex:11s}: ' + ' | '.join(out) + f' | coin p95 {np.percentile(coin, 95):+.0f} | 09:45 twin {lv.mean():+.0f}/tr | {"PASS" if ok else "fail"}')
    say('')
    say('== T4 time-of-day map: net $/trade by entry hour (fit / judge / recent; n)')
    buckets = [(930, 1000), (1000, 1100), (1100, 1200), (1200, 1400), (1400, 1600)]
    for leg in legs:
        tr_ = T[leg]
        if not tr_: continue
        cells = []
        for a, b in buckets:
            parts = []
            for r in (FIT, JUD, REC):
                v = [x for dd, hm, x in tr_ if a <= hm < b and r[0] <= dd <= r[1]]
                parts.append(f'{np.mean(v):+5.0f}({len(v)})' if v else '   —')
            cells.append(f'{a // 100}:{a % 100:02d} ' + '/'.join(parts))
        say(f'   {leg:14s} ' + ' · '.join(cells))
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
