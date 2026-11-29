#!/usr/bin/env python3
"""s4_short_stop.py — research/preregistered/2026-11-29_s4_short_stop.md. Read-only research.
Runs build-exp/edge_lab once on research/ideas/s4_short_stop.json (S4 day short with stop = stopk x ATR, 2010-07 → 2024-12) and prints
edge_lab's own verdict, plus the dollar risk at the stop per MNQ at the latest ATR. → out/s4_short_stop.txt"""
import os, re, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m10_validate import days_of

ROOT = '/home/theone/Desktop/rithmic_engine'
DATA = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache'
SPEC = f'{ROOT}/research/ideas/s4_short_stop.json'
ODIR = f'{ROOT}/research/programs/out/s4_short_stop'
OUT = f'{ROOT}/research/programs/out/s4_short_stop.txt'


def main():
    os.makedirs(ODIR, exist_ok=True)
    r = subprocess.run([f'{ROOT}/build-exp/edge_lab', 'run', SPEC, '--data', DATA, '--out', ODIR, '--threads', '8'],
                       capture_output=True, text=True)
    open(f'{ODIR}/edge_lab.log', 'w').write(r.stdout + r.stderr)
    md = f'{ODIR}/reports/s4_short_stop.md'
    L = [f'# S4 day short with an ATR stop — edge_lab run (exit {r.returncode}), report {md}', '']
    if not os.path.exists(md):
        L += ['no report written; log tail:'] + (r.stdout + r.stderr).splitlines()[-15:] + ['', 'VERDICT: FAIL — edge_lab wrote no report']
        open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L)); return
    rep = open(md).read()
    L += rep.splitlines()
    D = days_of(f'{DATA}/NQ.csv', 'NQ'); a = D[-1]['atr']
    L += ['', f'Dollar risk at the stop, 1 MNQ ($2/pt), latest ATR {a:.1f} pts ({D[-1]["day"]}): '
          + ', '.join(f'stopk {k}: ${k * a * 2 + 0.25 * 2:.0f}' for k in (0.35, 0.5, 0.75, 1.0))]
    m = re.search(r'## Verdict: \*\*([A-Z]+)\*\*', rep)
    v = m.group(1) if m else 'UNKNOWN'
    L += ['', f"VERDICT: {'PASS' if v == 'PASS' else 'FAIL'} — S4 day short with stop = stopk × ATR, edge_lab 2010-07 → 2024-12 (edge_lab verdict {v})"]
    open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
