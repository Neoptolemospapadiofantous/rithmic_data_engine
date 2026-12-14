#!/usr/bin/env python3
"""flag_leads_forward.py — research/preregistered/2026-12-14_flag_three_leads.md, Part 2. Forward record, read-only.
Tags every new gap-side flag (sessions from 2026-12-14) with A credit wider, B 10:00 signal on the flag's side, C clear of the overnight
value-area low, and SCORE, with the same functions as the backtest → data/flag_leads_forward/{flags.csv,report.md}. Never changes the bot."""
import csv, datetime as dt, math, os, sys, urllib.request
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR)); sys.path.insert(0, PR)
START = 20261214; JUDGE = dt.date(2027, 12, 14); OD = f'{ROOT}/data/flag_leads_forward'; os.makedirs(OD, exist_ok=True)
def refresh_credit():
    d = f'{ROOT}/data/regime/fred_live'; os.makedirs(d, exist_ok=True); f = f'{d}/BAA10Y.csv'
    try:
        raw = urllib.request.urlopen('https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAA10Y', timeout=60).read().decode()
        rows = [r for r in csv.reader(raw.splitlines()) if len(r) == 2 and r[0][:2] == '20' or (len(r) == 2 and r[0][:2] == '19')]
        if len(rows) < 5000: raise ValueError(f'only {len(rows)} rows')
        open(f + '.new', 'w').write(raw); os.replace(f + '.new', f); return f'credit series refreshed, last observation {rows[-1][0]}'
    except Exception as e:                                                # keep the previous file; A turns "unknown" after 10 days without data
        return f'credit series NOT refreshed ({e}); using {"the last live copy" if os.path.exists(f) else "the frozen 2026-11-26 copy"}'
note = refresh_credit()
from flag_three_leads import build
T = [t for t in build() if t['d'] >= START]
with open(f'{OD}/flags.csv', 'w') as f:
    f.write('date,time,side,R,credit_wider,m10_side,clear_onval,score\n')
    for t in T: f.write(f"{t['d']},{t['time']},{t['side']},{t['R']:.4f},{'' if t['A'] is None else int(t['A'])},{int(t['B'])},{int(t['C'])},{t['score']}\n")
def welch(a, b):
    if len(a) < 2 or len(b) < 2: return float('nan')
    ma, mb = sum(a) / len(a), sum(b) / len(b); va = sum((x - ma) ** 2 for x in a) / (len(a) - 1); vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    se = math.sqrt(va / len(a) + vb / len(b)); z = (ma - mb) / se if se > 0 else float('nan'); return 0.5 * math.erfc(z / math.sqrt(2)) if z == z else float('nan')
today = dt.date.today(); due = today >= JUDGE; L = []
L.append(f'# Forward record of the three flag leads — written {dt.datetime.now():%Y-%m-%d %H:%M}; counted from {START}; judged once on {JUDGE}')
L.append(f'{note}'); L.append(f'flags since the start: {len(T)} · total {sum(t["R"] for t in T):+.1f} R'); L.append('')
L.append('| read | kept flags | kept mean R | rest flags | rest mean R | status |'); L.append('|---|---|---|---|---|---|')
for name, f in (('A credit wider', lambda t: t['A']), ('B 10:00 signal, flag side', lambda t: t['B']), ('C clear of the overnight VA low', lambda t: t['C']),
                ('SCORE >= 2', lambda t: t['score'] >= 2), ('A & C', lambda t: bool(t['A']) and t['C']), ('B & C', lambda t: t['B'] and t['C'])):
    k = [t['R'] for t in T if f(t) is True]; r = [t['R'] for t in T if f(t) is False]
    mk = sum(k) / len(k) if k else float('nan'); mr = sum(r) / len(r) if r else float('nan')
    if not due: st = f'open ({len(k)} kept; judged {JUDGE})'
    elif len(k) < 15: st = 'not enough (under 15 kept): open one more year'
    else:
        p = welch(k, r); st = f'{"PASS" if mk > mr and p < 0.10 else "CLOSED"} (p {p:.3f})'
    L.append(f'| {name} | {len(k)} | {mk:+.2f} | {len(r)} | {mr:+.2f} | {st} |')
L.append(''); L.append('Last ten flags: ' + ('; '.join(f"{t['d']} {t['time']} {t['side']} {t['R']:+.2f} R score {t['score']}" for t in T[-10:]) or 'none yet'))
open(f'{OD}/report.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
