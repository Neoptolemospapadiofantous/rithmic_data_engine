#!/usr/bin/env python3
"""flag1m_tick_score.py — research/preregistered/2026-11-08_flag_1m_tick.md, Part 1 read-outs (1m flags replayed on ticks)."""
import csv, glob, math, statistics as st, collections, random
ROOT = '/home/theone/Desktop/rithmic_engine'; O = f'{ROOT}/research/programs/out/flag_1m_tick'
SN = {0: 'NY', 1: 'ASIA', 2: 'LONDON'}
TR = list(csv.DictReader(open(f'{O}/trades.csv')))
RP = {}
for f in glob.glob(f'{O}/replay_20*.csv'):
    for a in csv.reader(open(f)): RP[int(a[0])] = a
def tmin(ep): return ((ep % 86400) // 60 - 1080) % 1440   # tday_min of an ET wall epoch
WIN = {0: (945, 1125), 1: (120, 300), 2: (540, 720)}   # registration ≈ entry windows in tday_min: NY 09:45-12:45, ASIA 20:00-23:00, LONDON 03:00-06:00
rows = []
for i, a in enumerate(TR):
    d = int(a['date'])
    if not (20230301 <= d <= 20260319) or i not in RP: continue
    p = RP[i]
    if p[1] != '1' or p[5] == 'U': continue
    di = int(a['side']); risk = abs(float(p[3]) - float(a['stop']))
    ei, er, xh, xhr, xtr = float(p[3]), float(p[4]), float(p[6]), float(p[7]), float(p[10])
    r = dict(d=d, sess=int(a['sess']), di=di, inner=int(a['inner']), ent=int(a['entry_et']), risk=risk,
             Rbar=float(a['R_bar']), Rid=(di * (xh - ei) - 1.5) / risk, Rreal=(di * (xhr - er) - 0.20) / risk,
             Rreal_slip=(di * (xhr - er) - 0.20 - (0.25 if p[5] == 'S' else 0)) / risk,
             Rtouch=(di * (xtr - er) - 0.20) / risk, kind=p[5], half=0 if d <= 20240930 else 1)
    r['exit'] = r['ent'] + (int(a['exit_tm']) - tmin(r['ent'])) * 60
    t = 1000000 + i
    if t in RP and RP[t][1] == '1' and RP[t][5] != 'U':
        q = RP[t]; tri = abs(float(q[3]) - float(a['stop'])) if False else abs(float(a['trigger']) - float(a['stop']))
        r['Rtwin'] = (di * (float(q[7]) - float(q[4])) - 0.20) / tri
    rows.append(r)
def one_at_a_time(v):
    v = sorted(v, key=lambda r: (r['d'], r['ent'])); out, ld, lo = [], 0, 0
    for r in v:
        if r['d'] == ld and r['ent'] < lo: continue
        out.append(r); ld, lo = r['d'], r['exit']
    return out
def stat(v, k):
    x = [r[k] for r in v if k in r]
    if len(x) < 2: return f'{"n<2":>24}'
    m = st.mean(x); t = m / (st.stdev(x) / math.sqrt(len(x))) if st.stdev(x) > 0 else 0
    return f'{m:+.3f} t{t:+5.1f} n{len(x):5d}'
days = len({r['d'] for r in rows}) or 1
print(f'1m flags in the MBO period replayed on ticks: {len(rows)} trades on {days} days')
print('\n1) bar R vs tick ORDER (same 1.5-pt cost): how much the bar sim\'s same-minute "stop first" rule decides')
ch = sum(1 for r in rows if (r['Rbar'] > 0) != (r['Rid'] > 0)); print(f'   outcome changes win<->loss: {ch} of {len(rows)} ({100*ch/len(rows):.1f} %)')
print(f'   mean R  bar {st.mean(r["Rbar"] for r in rows):+.3f} | tick order {st.mean(r["Rid"] for r in rows):+.3f} | real fills+0.20 {st.mean(r["Rreal"] for r in rows):+.3f}')
print('\n2) per session × side, one position at a time — R_real (real fills, 0.20 commission) | +1 tick stop slippage | target on touch | random-minute control')
for s in (0, 1, 2):
    for di in (1, -1):
        v = one_at_a_time([r for r in rows if r['sess'] == s and r['di'] == di])
        if not v: continue
        print(f'   {SN[s]:6s} {"BULL" if di > 0 else "BEAR"}  {len(v)/days:4.2f}/day  real {stat(v,"Rreal")} | slip {stat(v,"Rreal_slip")} | touch {stat(v,"Rtouch")} | twin {stat(v,"Rtwin")}'
              f' | halves {stat([r for r in v if r["half"]==0],"Rreal")} / {stat([r for r in v if r["half"]==1],"Rreal")} | win {100*st.mean(r["Rreal"]>0 for r in v):.0f}%')
print('\n3) founder rule: first 1 / first 2 trades a day inside the 3-hour window (both sides, one at a time)')
for s in (0, 1, 2):
    v = one_at_a_time([r for r in rows if r['sess'] == s and WIN[s][0] <= tmin(r['ent']) < WIN[s][1]])
    for cap in (1, 2):
        by = collections.defaultdict(list)
        for r in v: by[r['d']].append(r)
        w = [r for d in by for r in by[d][:cap]]
        if not w: continue
        print(f'   {SN[s]:6s} cap {cap}: {len(w)/days:4.2f}/day on {100*len(by)/days:.0f}% of days  real {stat(w,"Rreal")} | halves {stat([r for r in w if r["half"]==0],"Rreal")} / {stat([r for r in w if r["half"]==1],"Rreal")} | twin {stat(w,"Rtwin")} | win {100*st.mean(r["Rreal"]>0 for r in w):.0f}%')
