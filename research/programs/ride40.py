import sys, numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V
D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); rng = np.random.default_rng(1)
def race(d, s, tgt, stop, entry_m=30):
    mm = d['mm']; k = np.flatnonzero(mm == entry_m)
    if not len(k): return None
    j = int(k[0]); o, h, l = (d['o'], d['h'], d['l']) if s > 0 else (-d['o'], -d['l'], -d['h'])
    f = o[j]; end = np.flatnonzero(mm >= 385); end = int(end[0]) if len(end) else len(mm) - 1
    for i in range(j, end + 1):
        if l[i] <= f - stop: return 0      # stop first when both in one bar (conservative)
        if h[i] >= f + tgt: return 1
    return None                             # neither by 15:55
PER = [('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)]
print('Enter 1 NQ at the 10:00 open; P(+40 pts before -stop) by 15:55; "neither" = no hit by 15:55. Stop-first if both in one bar.')
for lab, a, z in PER:
    dd = [d for d in D if a <= d['day'] <= z]; atr = np.median([d['atr'] for d in dd])
    print(f'\n{lab}: {len(dd)} days, median NY range {atr:.0f} pts -> 40 pts = {40/atr:.2f} of a day')
    for stop in (20, 40, 60):
        for name in ('momentum side', 'random side', 'right side (hindsight)'):
            w = l_ = n = 0
            for d in dd:
                if name == 'momentum side':
                    s = V.side(d)[0]
                    if not s: continue
                elif name == 'random side': s = int(rng.choice([1, -1]))
                else: s = 1 if d['c'][-1] > d['o'][30] else -1
                r = race(d, s, 40, stop); n += 1
                if r == 1: w += 1
                elif r == 0: l_ += 1
            be = 100 * stop / (stop + 40)
            print(f'  stop {stop:2d}: {name:24s} n {n:5d}  +40 first {100*w/n:5.1f}%  stop first {100*l_/n:5.1f}%  neither {100*(n-w-l_)/n:4.1f}%   (coin breakeven win {be:.0f}% of decided)')
