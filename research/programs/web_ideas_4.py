#!/usr/bin/env python3
"""web_ideas_4.py — research/preregistered/2026-11-11_web_ideas_4.md. Read-only research.
W1 close-to-open reversal × VIX open gap, W2 Yu-Rentzler-Wolf sign regimes, W3 night extends the day (info). → out/web_ideas_4.txt"""
import sys, csv, bisect, numpy as np
from datetime import datetime
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V
ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/web_ideas_4.txt'
PER = {'fit': (20110101, 20191231), 'judge': (20200101, 20241231), 'recent': (20250101, 20261231)}
L = []
def say(s=''): L.append(s); print(s, flush=True)


def vix():
    o = {}
    for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
        try: o[int(datetime.strptime(r[0], '%m/%d/%Y').strftime('%Y%m%d'))] = (float(r[1]), float(r[4]))
        except (ValueError, IndexError): pass
    return o


def day_trade(d, side, j, stop_k=None, end_min=384):
    o, h, l, c, mm = (d['o'], d['h'], d['l'], d['c'], d['mm']) if side > 0 else (-d['o'], -d['l'], -d['h'], -d['c'], d['mm'])
    fill = o[j]; end = np.flatnonzero(mm >= end_min); end = int(end[0]) if len(end) else len(mm) - 1
    if stop_k:
        sp = fill - stop_k * d['atr']
        for i in range(j, end + 1):
            if l[i] <= sp: return ((sp if i == j else min(sp, o[i])) - fill - 0.25) * 20
    return (c[end] - fill - 0.25) * 20


def report(name, res, coin=None):
    out = []; ok = True
    for lab, (a, b) in PER.items():
        v = np.array([x for dd, x in res if a <= dd <= b])
        t = v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 else 0
        out.append(f'{lab} n {len(v):4d} {v.mean() if len(v) else 0:+7.1f} $/tr t {t:+5.2f}')
        ok = ok and len(v) > 2 and v.mean() > 0 and (t >= 2 if lab != 'recent' else True)
    tail = ''
    if coin is not None:
        allv = np.mean([x for _, x in res]); p95 = np.percentile(coin, 95); ok = ok and allv > p95; tail = f' | coin p95 {p95:+.0f}'
    say(f'{name:44s} ' + ' | '.join(out) + tail + f' | {"PASS" if ok else "fail"}')


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); VX = vix(); rng = np.random.default_rng(8)
    rows = []
    for n, d in enumerate(D):
        if n == 0 or d['day'] < 20110101 or d['atr'] <= 0: continue
        p = D[n - 1]; mm = d['mm']; k1 = np.flatnonzero(mm == 1)
        if not len(k1): continue
        gap = (d['o'][0] - p['c'][-1]) / d['atr']; yday = (p['c'][-1] - p['o'][0]) / d['atr']
        vt = VX.get(d['day']); pk = sorted(k for k in VX if k < d['day']); vp = VX[pk[-1]][1] if pk else None
        vg = (vt[0] / vp - 1) if vt and vp else np.nan
        dow = datetime.strptime(str(d['day']), '%Y%m%d').weekday()
        rows.append(dict(d=d, j=int(k1[0]), gap=gap, yday=yday, vg=vg, mon=dow == 0))
    say('== W1 close-to-open reversal × VIX open gap (enter 09:31, hold 15:55)')
    for side_name, sgn in (('AGAINST the gap', -1), ('WITH the gap', 1)):
        for v in (0.0, 0.03, 0.06):
            for ex, sk in (('no stop', None), ('stop 0.30 ATR', 0.30)):
                sel = [r for r in rows if abs(r['gap']) >= 0.1 and (v == 0 or (not np.isnan(r['vg']) and abs(r['vg']) >= v))]
                res = [(r['d']['day'], day_trade(r['d'], sgn * int(np.sign(r['gap'])), r['j'], sk)) for r in sel]
                coin = [np.mean([day_trade(r['d'], int(rng.choice([1, -1])), r['j'], sk) for r in sel]) for _ in range(100)]
                report(f'{side_name}, |VIX gap| ≥ {v:.2f}, {ex}', res, coin)
    say('')
    say('== W2 sign regimes: mean 09:31 → 15:55 (long) per cell, then the paper-direction trade')
    for ys in (1, -1):
        for gs in (1, -1):
            for mon in (False, True):
                sel = [r for r in rows if np.sign(r['yday']) == ys and np.sign(r['gap']) == gs and r['mon'] == mon]
                res = [(r['d']['day'], day_trade(r['d'], 1, r['j'])) for r in sel]
                report(f'yesterday {"+" if ys > 0 else "−"} gap {"+" if gs > 0 else "−"} {"Monday" if mon else "Tue-Fri"} (long)', res)
    sel = [r for r in rows if np.sign(r['yday']) != np.sign(r['gap']) and r['yday'] != 0 and r['gap'] != 0]
    res = [(r['d']['day'], day_trade(r['d'], int(np.sign(r['yday'])), r['j'])) for r in sel]
    coin = [np.mean([day_trade(r['d'], int(rng.choice([1, -1])), r['j']) for r in sel]) for _ in range(100)]
    report('TRADE: with yesterday when the gap disagrees', res, coin)
    say('')
    say('== W3 night extends the day (16:00 close → next 09:30 open with the day, |day| ≥ 0.3 ATR) — information, own account only')
    res = []
    for n in range(1, len(D) - 1):
        d, nx = D[n], D[n + 1]
        if d['day'] < 20110101 or d['atr'] <= 0: continue
        dr = (d['c'][-1] - d['o'][0]) / d['atr']
        if abs(dr) < 0.3: continue
        s = int(np.sign(dr)); res.append((d['day'], (s * (nx['o'][0] - d['c'][-1]) - 0.25) * 20))
    report('with the day, overnight hold', res)
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
