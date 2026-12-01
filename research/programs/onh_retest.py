#!/usr/bin/env python3
"""onh_retest.py — research/preregistered/2026-12-01_onh_retest.md. Read-only research.
Runs build-exp/edge_lab once on research/ideas/onh_retest.json (first-hour break of the overnight high / low, then a retest that holds;
2010-07 → 2024-12) and prints edge_lab's own verdict. → out/onh_retest.txt"""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = '/home/theone/Desktop/rithmic_engine'
DATA = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache'
SPEC = f'{ROOT}/research/ideas/onh_retest.json'
ODIR = f'{ROOT}/research/programs/out/onh_retest'
OUT = f'{ROOT}/research/programs/out/onh_retest.txt'


def main():
    os.makedirs(ODIR, exist_ok=True)
    r = subprocess.run([f'{ROOT}/build-exp/edge_lab', 'run', SPEC, '--data', DATA, '--out', ODIR, '--threads', os.environ.get('EDGE_THREADS', '8')],
                       capture_output=True, text=True)
    open(f'{ODIR}/edge_lab.log', 'w').write(r.stdout + r.stderr)
    md = f'{ODIR}/reports/onh_retest.md'
    L = [f'# Overnight high / low break and retest, first hour — edge_lab run (exit {r.returncode}), report {md}', '']
    if not os.path.exists(md):
        L += ['no report written; log tail:'] + (r.stdout + r.stderr).splitlines()[-15:] + ['', 'VERDICT: FAIL — edge_lab wrote no report']
        open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L)); return
    rep = open(md).read()
    L += rep.splitlines()
    m = re.search(r'## Verdict: \*\*([A-Z]+)\*\*', rep)
    v = m.group(1) if m else 'UNKNOWN'
    L += ['', f"VERDICT: {'PASS' if v == 'PASS' else 'FAIL'} — overnight high / low break and retest in the first hour, edge_lab 2010-07 → 2024-12 (edge_lab verdict {v})"]
    open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
