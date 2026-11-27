#!/usr/bin/env python3
"""web_daytype.py — research/preregistered/2026-11-12_false_discovery_audit_and_hold.md, Part W. Read-only research.
W1 Crabel NR4 / NR7 / inside day, W2 Dalton open test drive / open rejection reverse, W3 Liu-Tse overnight → last half hour.
→ out/web_daytype.txt"""
import sys, numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V, distance_from_open_tests as DT, session_stories as S
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/web_daytype.txt'
PER = [('FIT', 20100101, 20191231), ('JUDGE', 20200101, 20241231), ('RECENT', 20250101, 20261231)]
L = []
def say(s=''): L.append(s); print(s, flush=True)
def tst(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else 0.0
def dtype(d):
    o, h, l, c = d['o'], d['h'], d['l'], d['c']; rng = h.max() - l.min(); net = c[-1] - o[0]
    return S.day_type(0, c[min(59, len(c) - 1)] - o[0], rng, net, (c[-1] - l.min()) / rng if rng > 0 else .5, 0)
def usd(pts): return (pts - 0.25) * 20


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); rngs = [d['h'].max() - d['l'].min() for d in D]
    say('Web day-type models — Part W of research/preregistered/2026-11-12_false_discovery_audit_and_hold.md · NQ 1m, 1 NQ, $5'); say()
    # ---------------- W1
    say('== W1 Crabel narrow range: NR7 / NR4 / inside day (yesterday\'s RTH range)')
    rows = []
    for n in range(7, len(D)):
        d = D[n]; r = rngs[n - 7:n]; nr7 = r[-1] == min(r); nr4 = r[-1] == min(r[-4:])
        inside = D[n - 1]['h'].max() < D[n - 2]['h'].max() and D[n - 1]['l'].min() > D[n - 2]['l'].min()
        t = dtype(d); s = V.side(d)[0]
        hp = DT.hold(d, s, 30, 0.15 * d['atr'], True) if s else None
        rows.append(dict(day=d['day'], nr=nr7 or nr4, nr7=nr7, inside=inside, rr=rngs[n] / d['atr'], trend=t.startswith('TREND'), hold=hp))
    for lab, a, z in PER:
        pr = [r for r in rows if a <= r['day'] <= z]
        for nm in ('nr7', 'nr', 'inside'):
            y = [r for r in pr if r[nm]]; nn = [r for r in pr if not r[nm]]
            say(f'  {lab:6s} {nm:6s} days {len(y):4d}: range/ATR {np.mean([r["rr"] for r in y]):.2f} vs {np.mean([r["rr"] for r in nn]):.2f}, '
                f'trend days {100 * np.mean([r["trend"] for r in y]):.0f}% vs {100 * np.mean([r["trend"] for r in nn]):.0f}%')
    ok = True
    for lab, a, z in PER:
        y = np.array([usd(r['hold']) for r in rows if a <= r['day'] <= z and r['nr'] and r['hold'] is not None])
        nn = np.array([usd(r['hold']) for r in rows if a <= r['day'] <= z and not r['nr'] and r['hold'] is not None])
        say(f'  hold on NR4/NR7 days {lab:6s} n {len(y):3d} {y.mean():+7.1f} t {tst(y):+.2f} | other days n {len(nn):3d} {nn.mean():+7.1f}')
        ok = ok and y.mean() > nn.mean() and (tst(y) >= 2 if lab == 'JUDGE' else True)
    say(f"W1 {'PASS' if ok else 'FAIL'}"); say()
    # ---------------- W2
    say('== W2 Dalton open types at 10:00, trade the direction of the 10:00 close, 0.15 ATR + break-even, hold to 15:54')
    rng = np.random.default_rng(41)
    for typ in ('test drive', 'rejection reverse'):
        sel = []
        for d in D:
            mm = d['mm']
            if not ((mm == 29).any() and (mm == 14).any() and (mm == 30).any()): continue
            o0 = d['o'][0]; a = d['atr']; c29 = d['c'][int(np.flatnonzero(mm == 29)[0])]; c14 = d['c'][int(np.flatnonzero(mm == 14)[0])]
            hi30 = d['h'][:30].max(); lo30 = d['l'][:30].min(); s = 0
            if typ == 'test drive':
                if c29 >= o0 + 0.2 * a and lo30 <= o0 - 0.1 * a: s = 1
                elif c29 <= o0 - 0.2 * a and hi30 >= o0 + 0.1 * a: s = -1
            else:
                if c14 >= o0 + 0.2 * a and c29 < o0: s = -1
                elif c14 <= o0 - 0.2 * a and c29 > o0: s = 1
            if s: sel.append((d, s))
        res = [(d['day'], usd(r)) for d, s in sel if (r := DT.hold(d, s, 30, 0.15 * d['atr'], True)) is not None]
        jd = [d for d, s in sel if 20200101 <= d['day'] <= 20241231]
        coin = [np.mean([usd(DT.hold(d, int(rng.choice([1, -1])), 30, 0.15 * d['atr'], True)) for d in jd]) for _ in range(200)]
        ok = True; parts = []
        for lab, a0, z0 in PER:
            v = np.array([x for dd, x in res if a0 <= dd <= z0]); parts.append(f'{lab} n {len(v):3d} {v.mean():+7.1f} t {tst(v):+.2f}')
            ok = ok and v.mean() > 0 and (tst(v) >= 2 if lab != 'RECENT' else True)
        jv = np.mean([x for dd, x in res if 20200101 <= dd <= 20241231]); ok = ok and jv > np.percentile(coin, 95)
        say(f'  {typ:18s} ' + ' | '.join(parts) + f' | coin p95 {np.percentile(coin, 95):+.1f} | {"PASS" if ok else "FAIL"}')
    say()
    # ---------------- W3
    say('== W3 Liu-Tse: sign of the overnight return (09:30 open − prior close) traded 15:30 → 15:59')
    res = []
    for n in range(1, len(D)):
        d = D[n]; mm = d['mm']; k = np.flatnonzero(mm == 360)
        if not len(k): continue
        s = int(np.sign(d['o'][0] - D[n - 1]['c'][-1]))
        if s: res.append((d['day'], usd(s * (d['c'][-1] - d['o'][int(k[0])]))))
    ok = True; parts = []
    for lab, a0, z0 in PER:
        v = np.array([x for dd, x in res if a0 <= dd <= z0]); parts.append(f'{lab} n {len(v):4d} {v.mean():+6.1f} t {tst(v):+.2f}')
        ok = ok and v.mean() > 0 and (tst(v) >= 2 if lab != 'RECENT' else True)
    say('  ' + ' | '.join(parts) + f' | {"PASS" if ok else "FAIL"}')
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
