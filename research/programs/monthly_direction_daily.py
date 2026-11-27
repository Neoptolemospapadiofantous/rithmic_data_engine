#!/usr/bin/env python3
"""monthly_direction_daily.py — research/preregistered/2026-11-11_monthly_direction_daily.md. Read-only research.
Founder: "on the monthly we have a direction short we should be doing this once a day sell and reverse". Monthly direction (20-session
move / prior month's range) → one trade at the 09:30 open, three brackets, with / without one stop-and-reverse; vs coin and always long.
→ out/monthly_direction_daily.txt"""
import sys, numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/monthly_direction_daily.txt'
PV, COST = 20.0, 0.25
BR = {'B1 green 0.30/0.10': (0.30, 0.10), 'B2 1:1 0.10': (0.10, 0.10), 'B3 hold, stop 0.30': (0.30, None)}
L = []
def say(s=''): L.append(s); print(s, flush=True)


def leg(d, s, j0, fill, stop_k, tgt_k):
    """from bar j0 (inclusive, stop first), price `fill`, side s → (exit price, exit bar, stopped?) in REAL prices"""
    o, h, l, c, mm = d['o'], d['h'], d['l'], d['c'], d['mm']
    sp = fill - s * stop_k * d['atr']; tp = None if tgt_k is None else fill + s * tgt_k * d['atr']
    end = np.flatnonzero(mm >= 384); end = int(end[0]) if len(end) else len(mm) - 1
    for i in range(j0, end + 1):
        if (s > 0 and l[i] <= sp) or (s < 0 and h[i] >= sp):
            xp = sp if i == j0 else (min(sp, o[i]) if s > 0 else max(sp, o[i])); return xp, i, True
        if tp is not None and ((s > 0 and h[i] >= tp) or (s < 0 and l[i] <= tp)):
            return tp, i, False
    return c[end], end, False


def day_pnl(d, s, br, sar):
    sk, tk = BR[br]; fill = d['o'][0]
    xp, i, stopped = leg(d, s, 0, fill, sk, tk); pnl = (s * (xp - fill) - COST) * PV
    if sar and stopped:
        end = np.flatnonzero(d['mm'] >= 384); end = int(end[0]) if len(end) else len(d['mm']) - 1
        if i < end:   # reverse at the stop price, from the next bar (the stop's own bar is spent)
            xp2, _, _ = leg(d, -s, i + 1, xp, sk, tk); pnl += (-s * (xp2 - xp) - COST) * PV
    return pnl


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ')
    closes = np.array([d['c'][-1] for d in D]); highs = [d['h'].max() for d in D]; lows = [d['l'].min() for d in D]
    rows = []
    for n, d in enumerate(D):
        if n < 61: continue
        r20 = (closes[n - 1] - closes[n - 21]) / d['atr']
        path = np.abs(np.diff(closes[n - 21:n])).sum(); e20 = abs(closes[n - 1] - closes[n - 21]) / path if path > 0 else 0
        ym = d['day'] // 100; pm = ym - 1 if ym % 100 != 1 else ym - 89
        pmi = [k for k in range(n - 45, n) if D[k]['day'] // 100 == pm]
        md4 = 0
        if pmi:
            ph = max(highs[k] for k in pmi); pl = min(lows[k] for k in pmi); op = d['o'][0]
            md4 = 1 if op > ph else -1 if op < pl else 0
        s1 = int(np.sign(r20)) if abs(r20) >= 1 else 0
        rows.append(dict(d=d, MD1=s1, MD2=int(np.sign(r20)) if abs(r20) >= 2 else 0, MD3=s1 if e20 >= 0.3 else 0, MD4=md4))
    PER = {'2011-19': (20110101, 20191231), '2020-26': (20200101, 20261231), '2011-26': (20110101, 20261231)}
    say(f'monthly direction → one trade a day at the 09:30 open, 1 NQ, $5 · {len(rows)} sessions 2010-26')
    say('cell                              | days  long/short | green% $/day  t  (2011-26) | 2011-19 $/day | 2020-26 $/day | coin p95 | always long | short days $/day (n) | verdict')
    rng = np.random.default_rng(9)
    for md in ('MD1', 'MD2', 'MD3', 'MD4'):
        for br in BR:
            for sar in (False, True):
                sel = [r for r in rows if r[md] and r['d']['day'] >= 20110101]
                v = np.array([day_pnl(r['d'], r[md], br, sar) for r in sel])
                days = np.array([r['d']['day'] for r in sel]); sides = np.array([r[md] for r in sel])
                t = v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 else 0
                p = {k: v[(days >= lo) & (days <= hi)].mean() for k, (lo, hi) in PER.items()}
                coin = [np.mean([day_pnl(r['d'], int(rng.choice([1, -1])), br, sar) for r in sel]) for _ in range(200)]
                al = np.mean([day_pnl(r['d'], 1, br, sar) for r in sel])
                sh = v[sides < 0]
                ok = v.mean() > 0 and t >= 2 and v.mean() > np.percentile(coin, 95) and v.mean() > al and p['2011-19'] > 0 and p['2020-26'] > 0
                name = f"{md} {br}{' +SAR' if sar else ''}"
                say(f"{name:33s} | {len(v):4d} {int((sides > 0).sum()):4d}/{int((sides < 0).sum()):4d} | {100 * (v > 0).mean():4.1f} {v.mean():+6.1f} {t:+5.2f} | "
                    f"{p['2011-19']:+7.1f} | {p['2020-26']:+7.1f} | {np.percentile(coin, 95):+7.1f} | {al:+7.1f} | {sh.mean() if len(sh) else 0:+7.1f} ({len(sh)}) | {'PASS' if ok else 'fail'}")
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
