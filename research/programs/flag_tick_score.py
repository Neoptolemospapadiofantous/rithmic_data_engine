#!/usr/bin/env python3
"""flag_tick_score.py — preregistered/2026-11-08_flag_1m_tick.md Part 2: flags detected on tick bars (flag_tick.cpp)."""
import csv, glob, math, statistics as st, collections, sys
O = '/home/theone/Desktop/rithmic_engine/research/programs/out/flag_tick'; SN = {0: 'NY', 1: 'ASIA', 2: 'LONDON'}
rows = []
for f in sorted(glob.glob(f'{O}/20*.csv')):
    for a in csv.DictReader(open(f)):
        if a['kind'] == 'U': continue
        di = int(a['dir']); ei, er, sp = float(a['entry_ideal']), float(a['entry_real']), float(a['stop']); risk = abs(ei - sp)
        r = dict(N=int(a['N']), sess=int(a['sess']), di=di, d=int(a['date']), reg=int(a['reg_min']), risk=risk, kind=a['kind'], pb=int(a['pb']),
                 pole=float(a['pole']), bar=float(a['avg_bar']), pull=float(a['pull']), fill=int(a['fill_us']),
                 R=(di * (float(a['exit_real']) - er) - 0.20) / risk, Rslip=(di * (float(a['exit_real']) - er) - 0.20 - (0.25 if a['kind'] == 'S' else 0)) / risk,
                 Rtouch=(di * (float(a['exit_touch_real']) - er) - 0.20) / risk, Rid15=(di * (float(a['exit_ideal']) - ei) - 1.5) / risk)
        r['half'] = 0 if r['d'] <= 20240930 else 1; rows.append(r)
TW = {}
if len(sys.argv) > 1:
    for f in glob.glob(f'{O}/ctrl_*.csv'):
        for a in csv.reader(open(f)):
            if a[1] == '1' and a[5] != 'U': TW[int(a[0])] = a
for i, r in enumerate(rows):
    a = TW.get(i)
    if a: r['twin'] = (r['di'] * (float(a[7]) - float(a[4])) - 0.20) / r['risk']
ALLD = len({r['d'] for r in rows}); days = {s: ALLD for s in (0, 1, 2)}
def stat(v, k):
    x = [r[k] for r in v if k in r]
    if len(x) < 2: return f'{"n<2":>20}'
    m = st.mean(x); sd = st.stdev(x); t = m / (sd / math.sqrt(len(x))) if sd > 0 else 0
    return f'{m:+.3f} t{t:+5.1f} n{len(x):5d}'
def line(nm, v, s):
    if len(v) < 20: print(f'   {nm:34s} n {len(v)}'); return
    print(f'   {nm:34s} {len(v)/days[s]:4.2f}/day  R {stat(v,"R")} | +1tk stop {stat(v,"Rslip")} | 1.5pt cost {stat(v,"Rid15")} | halves {stat([r for r in v if r["half"]==0],"R")} / {stat([r for r in v if r["half"]==1],"R")}'
          f' | control {stat(v,"twin")} | win {100*st.mean(r["R"]>0 for r in v):.0f}% | stop {st.median(r["risk"] for r in v):.1f} pts')
print(f'tick-bar flags, MBO 2023-03 → 2026-03-18: {len(rows)} trades. R = real fills, 0.20 pts commission. Days per session {days}.')
for N in (500, 1000, 2000):
    for s in (0, 1, 2):
        print(f'\n## {N}-tick bars · {SN[s]}')
        allv = [r for r in rows if r['N'] == N and r['sess'] == s]
        line('ALL (both sides)', allv, s)
        for di in (1, -1): line('BULL' if di > 0 else 'BEAR', [r for r in allv if r['di'] == di], s)
        for cap in (1, 2):
            by = collections.defaultdict(list)
            for r in sorted(allv, key=lambda r: r['fill']): by[r['d']].append(r)
            line(f'first {cap} a day', [r for d in by for r in by[d][:cap]], s)
        line('1st pullback only', [r for r in allv if r['pb'] == 1], s)
        line('pole >= 6x bar', [r for r in allv if r['pole'] >= 6 * r['bar']], s)
        md = st.median(r['risk'] for r in allv) if allv else 0
        line(f'stop >= median ({md:.1f} pts)', [r for r in allv if r['risk'] >= md], s)
        line('shallow pullback (<= 30 %)', [r for r in allv if r['pull'] <= 0.30], s)
