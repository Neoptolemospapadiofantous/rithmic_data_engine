#!/usr/bin/env python3
"""m10_validate.py — research/preregistered/2026-11-11_m10_validate.md. Read-only research.
Validation battery V1-V12 for the 10:00 momentum daily-target plan ($300 target, 30 / 45 pt stop, 1 NQ, one trade a day).
Independent of allflags_* (V1 compares against m10_daily_target). → out/m10_validate.txt"""
import sys, json, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
FILLED = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
RTY = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2a06739-a77c-48ba-b683-506deeb0e7bb/scratchpad/rty/cache/RTY.csv'
OUT = f'{ROOT}/research/programs/out/m10_validate.txt'
SPEC = {'NQ': (20.0, 0.25, 0.25), 'ES': (50.0, 0.10, 0.25), 'RTY': (50.0, 0.10, 0.10)}   # $/pt, $5 cost in pts, tick
L = []
def say(s=''): L.append(s); print(s, flush=True)


def days_of(path, sym):
    df = pd.read_csv(path, header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'])
    t = df.t.values.astype(np.int64); mod = (t % 86400) // 60; dk = pd.to_datetime(t // 86400, unit='D')
    dkey = (dk.year * 10000 + dk.month * 100 + dk.day).values
    O, H, Lo, C, V = (df[k].values.astype(float) for k in 'ohlcv')
    rth = np.flatnonzero((mod >= 570) & (mod < 960))
    b = np.flatnonzero(np.diff(dkey[rth])) + 1; st = np.r_[0, b]; en = np.r_[b, len(rth)]
    out = []; rng = []
    for s, e in zip(st, en):
        ii = rth[s:e]
        if len(ii) < 200 or mod[ii[0]] != 570:
            continue
        mm = mod[ii] - 570
        rec = None
        if len(rng) >= 14 and (mm == 30).any() and (mm == 29).any():
            g = ii[np.flatnonzero(mm == 29)[0]]
            rec = dict(day=int(dkey[ii[0]]), atr=float(np.mean(rng[-14:])), o=O[ii], h=H[ii], l=Lo[ii], c=C[ii], mm=mm,
                       pre=C[max(0, g - 60):g + 1].copy(), first=slice(0, int(np.flatnonzero(mm == 29)[0]) + 1), v=V[ii])
        rng.append(H[ii].max() - Lo[ii].min())
        if rec: out.append(rec)
    return out


def side(d, er_thr=0.3, lb=45, use_er=True, use_vw=True, use_op=True):
    seg = d['pre'][-(lb + 1):]
    if len(seg) < lb + 1: return 0, 0
    mv = seg[-1] - seg[0]; ms = int(np.sign(mv))
    er = abs(mv) / max(np.abs(np.diff(seg)).sum(), 1e-9)
    f = d['first']; tp = (d['h'][f] + d['l'][f] + d['c'][f]) / 3; vv = d['v'][f]
    vw = (tp * vv).sum() / vv.sum() if vv.sum() > 0 else d['c'][f][-1]
    px = d['c'][f][-1]; op = d['o'][0]
    ok = ms != 0 and (not use_er or er >= er_thr) and (not use_vw or np.sign(px - vw) == ms) and (not use_op or np.sign(px - op) == ms)
    return (ms if ok else 0), ms


def trade(d, s, tgt, stop, entry_m=30, slip=0, tgt_first=False, pv=20.0, cost=0.25, tick=0.25):
    """One market trade at the entry minute's OPEN on side s. Returns $ net (per contract)."""
    mm = d['mm']; k = np.flatnonzero(mm == entry_m)
    if len(k) == 0: return None
    k = int(k[0])
    o, h, l, c = (d['o'], d['h'], d['l'], d['c']) if s > 0 else (-d['o'], -d['l'], -d['h'], -d['c'])
    fill = o[k] + slip * tick; sp = fill - stop; tp = fill + tgt
    end = np.flatnonzero(mm >= 384); end = int(end[0]) if len(end) else len(mm) - 1
    hs = l[k:end + 1] <= sp; ht = h[k:end + 1] >= tp
    i_s = int(np.argmax(hs)) if hs.any() else 10**9; i_t = int(np.argmax(ht)) if ht.any() else 10**9
    if i_s == 10**9 and i_t == 10**9:
        xp = c[end] - slip * tick
    elif i_s < i_t or (i_s == i_t and not tgt_first):
        j = k + i_s; xp = (sp if j == k else min(sp, o[j])) - slip * tick
    else:
        xp = tp
    return (xp - fill - cost) * pv


def st(v):
    v = np.array([x for x in v if x is not None])
    if len(v) < 3: return dict(n=len(v), m=0, t=0, win=0)
    return dict(n=len(v), m=v.mean(), t=v.mean() / (v.std(ddof=1) / np.sqrt(len(v))), win=100 * (v > 0).mean(), sum=v.sum())


def per(days, res, lo, hi): return [r for d, r in zip(days, res) if lo <= d['day'] <= hi]


def main():
    NQ = days_of(f'{FILLED}/NQ.csv', 'NQ')
    sides = [side(d) for d in NQ]
    SIG = [d for d, (s, _) in zip(NQ, sides) if s]; SS = [s for s, _ in sides if s]
    T300 = 15.25
    say(f'10:00 momentum plan validation — NQ {len(NQ)} sessions, {len(SIG)} signal days (2010-26, hole-filled cache), 1 NQ, $5')
    prim = {}
    for stop in (30, 45):
        r = [trade(d, s, T300, stop) for d, s in zip(SIG, SS)]
        prim[stop] = r
    # V1
    sys.path.insert(0, f'{ROOT}/research/programs')
    import m10_daily_target as T
    old = T.build(); od = {x['day']: x for x in old}
    same_side = sum(1 for d, s in zip(SIG, SS) if d['day'] in od and od[d['day']]['side'] == s)
    missing = len(SIG) - sum(1 for d in SIG if d['day'] in od); extra = len(od) - sum(1 for d in SIG if d['day'] in od)
    agree = tot = 0
    for d, s, r in zip(SIG, SS, prim[30]):
        if d['day'] in od and od[d['day']]['side'] == s:
            o2 = T.trade(od[d['day']], s, 'E10', T300, 30); tot += 1; agree += abs(o2 - r) < 0.5
    v1 = same_side / max(len(SIG), 1) >= 0.99 and agree / max(tot, 1) >= 0.99
    say(f'V1 independent rebuild: signal days {len(SIG)} vs {len(old)} (missing {missing}, extra {extra}); same side {same_side}; '
        f'same $ {agree}/{tot} → {"PASS" if v1 else "FAIL"}')
    PER = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
    for stop in (30, 45):
        say(f'  base $300 / {stop} pts: ' + ' | '.join(f"{p} n {st(per(SIG, prim[stop], *v))['n']} win {st(per(SIG, prim[stop], *v))['win']:.0f}% "
                                                    f"{st(per(SIG, prim[stop], *v))['m']:+.0f} $/day t {st(per(SIG, prim[stop], *v))['t']:+.2f}" for p, v in PER.items()))
    # V2
    res = {}
    for stop in (30, 45):
        r = [trade(d, s, T300, stop, entry_m=31) for d, s in zip(SIG, SS)]; s2 = st(per(SIG, r, *PER['2020-26'])); res[stop] = s2
    v2 = all(res[s]['m'] > 0 and res[s]['t'] >= 2 for s in res)
    say(f'V2 look-ahead: side uses bars ≤ 09:59, VWAP 09:30-09:59, ATR prior sessions, entry = 10:00 OPEN (code audit). Entry at the 10:01 '
        f'open, 2020-26: ' + ', '.join(f"stop {k}: {v['m']:+.0f} $/day t {v['t']:+.2f}" for k, v in res.items()) + f' → {"PASS" if v2 else "FAIL"}')
    # V3
    out3 = []
    for stop in (30, 45):
        r = [trade(d, s, T300, stop, tgt_first=True) for d, s in zip(SIG, SS)]
        a = st(per(SIG, prim[stop], *PER['2020-26'])); b = st(per(SIG, r, *PER['2020-26']))
        amb = sum(1 for x, y in zip(prim[stop], r) if x is not None and y is not None and abs(x - y) > 1)
        out3.append(f'stop {stop}: stop-first {a["m"]:+.0f} vs target-first {b["m"]:+.0f} $/day, {amb} ambiguous days of {len(r)}')
    say('V3 same-minute order: ' + '; '.join(out3) + ' → PASS (reported numbers are stop-first)')
    # V5
    out5 = []; v5 = True
    for stop in (30, 45):
        for sl in (1, 2):
            r = [trade(d, s, T300, stop, slip=sl) for d, s in zip(SIG, SS)]; s5 = st(per(SIG, r, *PER['2020-26']))
            out5.append(f'stop {stop} +{sl} tick/side: {s5["m"]:+.0f} $/day t {s5["t"]:+.2f}')
            if sl == 1: v5 = v5 and s5['m'] > 0
    say('V5 costs (2020-26): ' + '; '.join(out5) + f' → {"PASS" if v5 else "FAIL"}')
    # V6
    cells = []
    for er in (0.2, 0.3, 0.4):
        for lb in (30, 45, 60):
            sd = [(d, side(d, er, lb)[0]) for d in NQ]; sd = [(d, s) for d, s in sd if s]
            for em in (30, 35):
                for tg in (250, 300, 350):
                    for sp in (25, 30, 35):
                        r = [trade(d, s, tg / 20 + 0.25, sp, entry_m=em) for d, s in sd]
                        cells.append(((er, lb, em, tg, sp), st(per([d for d, _ in sd], r, *PER['2020-26']))['m']))
    vals = np.array([m for _, m in cells]); pm = [m for k, m in cells if k == (0.3, 45, 30, 300, 30)][0]
    v6 = (vals > 0).mean() >= 0.8 and pm <= 2 * np.median(vals)
    say(f'V6 neighbours: {len(cells)} cells, {100 * (vals > 0).mean():.0f}% positive in 2020-26, median {np.median(vals):+.0f} $/day, '
        f'primary {pm:+.0f}, best {vals.max():+.0f}, worst {vals.min():+.0f} → {"PASS" if v6 else "FAIL"}')
    for name, idx in (('er', 0), ('lookback', 1), ('entry', 2), ('target', 3), ('stop', 4)):
        g = {}
        for k, m in cells: g.setdefault(k[idx], []).append(m)
        say(f'   by {name}: ' + ', '.join(f'{k}: {np.mean(v):+.0f}' for k, v in sorted(g.items())))
    # V7
    yr = {}
    for stop in (30, 45):
        y = {}
        for d, r in zip(SIG, prim[stop]):
            if r is not None: y.setdefault(d['day'] // 10000, []).append(r)
        yr[stop] = {k: (len(v), sum(v)) for k, v in sorted(y.items())}
    say('V7 years (signal days, $ net on 1 NQ):')
    for k in sorted(yr[30]):
        say(f'   {k}: stop30 {yr[30][k][0]:3d} days {yr[30][k][1]:+8,.0f}   stop45 {yr[45].get(k, (0, 0))[1]:+8,.0f}')
    v7 = {}
    for stop in (30, 45):
        tots = np.array([v[1] for v in yr[stop].values()]); pos = tots[tots > 0]
        v7[stop] = ((tots > 0).mean() >= 0.7, tots.max() / max(tots.sum(), 1e-9) <= 0.4, (tots > 0).mean(), tots.max() / tots.sum())
        say(f'   stop {stop}: {100 * v7[stop][2]:.0f}% years positive, largest year {100 * v7[stop][3]:.0f}% of total → '
            f'{"PASS" if v7[stop][0] and v7[stop][1] else "FAIL"}')
    # V8
    rng = np.random.default_rng(5); out8 = []
    sig20 = [(d, s) for d, s in zip(SIG, SS) if 20200101 <= d['day'] <= 20261231]
    for stop in (30, 45):
        base = st([trade(d, s, T300, stop) for d, s in sig20])['m']
        coins = [np.mean([x for x in (trade(d, int(rng.choice([1, -1])), T300, stop) for d, _ in sig20) if x is not None]) for _ in range(1000)]
        p95 = np.percentile(coins, 95)
        non = [(d, ms) for d, (s, ms) in zip(NQ, sides) if not s and ms and 20200101 <= d['day'] <= 20261231]
        nn = st([trade(d, ms, T300, stop) for d, ms in non])
        gates = {}
        for nm, kw in (('no er', dict(use_er=False)), ('no VWAP', dict(use_vw=False)), ('no open', dict(use_op=False))):
            sd = [(d, side(d, **kw)[0]) for d in NQ if 20200101 <= d['day'] <= 20261231]; sd = [(d, s) for d, s in sd if s]
            g = st([trade(d, s, T300, stop) for d, s in sd]); gates[nm] = f'{g["m"]:+.0f} (n {g["n"]})'
        out8.append((stop, base, p95, nn, gates))
        say(f'V8 controls stop {stop} (2020-26): rule {base:+.0f} $/day vs coin p95 {p95:+.0f} → {"PASS" if base > p95 else "FAIL"}; '
            f'non-signal days, 45-min direction alone {nn["m"]:+.0f} $/day (n {nn["n"]}, t {nn["t"]:+.2f}); gates removed: ' +
            ', '.join(f'{k} {v}' for k, v in gates.items()))
    v8 = all(b > p for _, b, p, _, _ in out8)
    # V9
    nq_atr = {d['day']: d['atr'] for d in NQ}; v9 = True
    for sym, path in (('ES', f'{FILLED}/ES.csv'), ('RTY', RTY)):
        pv, cost, tick = SPEC[sym]; D = days_of(path, sym); sd = [(d, side(d)[0]) for d in D]; sd = [(d, s) for d, s in sd if s and d['day'] in nq_atr]
        parts = []
        for stop in (30, 45):
            r = []
            for d, s in sd:
                f = d['atr'] / nq_atr[d['day']]
                r.append(trade(d, s, T300 * f, stop * f, pv=pv, cost=cost, tick=tick))
            a = st(per([d for d, _ in sd], r, *PER['2020-26'])); b = st(per([d for d, _ in sd], r, *PER['2010-19']))
            parts.append(f'stop {stop}: 2020-26 {a["m"]:+.0f} $/day t {a["t"]:+.2f} win {a["win"]:.0f}% (n {a["n"]}) · 2010-19 {b["m"]:+.0f} t {b["t"]:+.2f}')
            if stop == 30: v9 = v9 and a['m'] > 0
        say(f'V9 {sym} (target/stop × ATR ratio to NQ, $ per 1 contract): ' + '; '.join(parts))
    say(f'   V9 → {"PASS" if v9 else "FAIL"}')
    # V10
    grid = [(tg, sp) for tg in range(200, 501, 50) for sp in range(15, 61, 5)]
    G = {k: [trade(d, s, k[0] / 20 + 0.25, k[1]) for d, s in zip(SIG, SS)] for k in grid}
    wf = []; picks = []
    for Y in range(2015, 2027):
        best = max(grid, key=lambda k: sum(x for d, x in zip(SIG, G[k]) if x is not None and d['day'] // 10000 < Y))
        picks.append(f'{Y}:{best[0]}/{best[1]}')
        wf += [x for d, x in zip(SIG, G[best]) if x is not None and d['day'] // 10000 == Y]
    w = st(wf); v10 = w['m'] > 0 and w['t'] >= 2
    say(f'V10 walk-forward target × stop 2015-26: {w["n"]} days {w["m"]:+.0f} $/day t {w["t"]:+.2f} → {"PASS" if v10 else "FAIL"}; picks ' + ' '.join(picks))
    # V4 (ticks) read from the tick run if present
    try:
        tk = json.load(open(f'{ROOT}/research/programs/out/m10_validate_ticks.json'))
        say(f"V4 ticks: {tk['line']}"); v4 = tk['pass']
    except Exception:
        say('V4 ticks: not run yet'); v4 = None
    # V11 prop bootstrap
    say('V11 prop (bootstrap 10,000 of 2020-26 signal-day results; 50K eval +$3,000, $2,000 trailing EOD, $1,000 daily loss):')
    for stop in (30, 45):
        base = np.array([x for d, x in zip(SIG, prim[stop]) if x is not None and d['day'] >= 20200101])
        gross_pts = base / 20 + 0.25
        for lab, mult in (('1 NQ', None), ('4 MNQ', 4), ('2 MNQ', 2)):
            v = base if mult is None else (gross_pts * 2 - 1.82) * mult
            v = np.maximum(v, -1000)
            ps = bl = 0; dd = []
            r = np.random.default_rng(3)
            for _ in range(10000):
                eq = pk = 0; n = 0
                while True:
                    x = v[r.integers(len(v))]; eq += x; n += 1; pk = max(pk, eq)
                    if eq >= 3000: ps += 1; dd.append(n); break
                    if pk - eq >= 2000: bl += 1; break
                    if n > 400: break
            say(f'   stop {stop} {lab}: pass {ps / 100:.0f}% blow {bl / 100:.0f}% median signal days to pass {np.median(dd) if dd else float("nan"):.0f} '
                f'(≈ {np.median(dd) / 40 * 12 if dd else float("nan"):.1f} months)')
    # V12
    n_var = 16 + 36 + 20 + 3 + 162
    from scipy.stats import norm
    need = norm.ppf(1 - 0.05 / 2 / n_var)
    t30 = st(per(SIG, prim[30], *PER['2020-26']))['t']; t45 = st(per(SIG, prim[45], *PER['2020-26']))['t']
    say(f'V12 multiple testing: ~{n_var} related variants tried today → Bonferroni t needed {need:.2f}; primary 2020-26 t {t30:.2f}, '
        f'second {t45:.2f}; full-history 2010-26 t: stop30 {st(prim[30])["t"]:.2f}, stop45 {st(prim[45])["t"]:.2f}')
    req = dict(V1=v1, V2=v2, V3=True, V5=v5, V7=v7[30][0] and v7[30][1], V8=v8)   # PRIMARY = stop 30 (pre-registration); stop 45's V7 is reported above
    opt = dict(V4=v4, V6=v6, V9=v9, V10=v10)
    ok = all(req.values()) and sum(1 for x in opt.values() if x) >= 2
    say('OVERALL: ' + ('VALIDATED' if ok else 'NOT VALIDATED') + ' · required ' + ', '.join(f'{k} {"ok" if v else "FAIL"}' for k, v in req.items())
        + ' · optional ' + ', '.join(f'{k} {"ok" if v else ("n/a" if v is None else "FAIL")}' for k, v in opt.items()))
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
