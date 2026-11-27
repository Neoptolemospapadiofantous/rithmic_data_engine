#!/usr/bin/env python3
"""cost_rescore.py — research/preregistered/2026-11-03_cost_reduction.md part (a). Read-only.
Re-implements research/programs/readiness.cpp (standard v2) gates R2, R4, R5, R8, R9 from each setup's wf_trades file with the
commission as a parameter, checks it reproduces data/readiness/all/scorecard.csv at the MNQ cost, then re-scores at NQ cost.
R1, R3, R6, R7 come from inputs.tsv exactly as readiness.cpp reads them."""
import csv, math, collections, sys, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
ATR_NOW = 307.0          # scorecard.md header: "Today's ATR: NQ 307" (readiness.cpp reads the last cache day; printed rounded)
SCEN = {'MNQ': 0.91, 'NQ_hi': 0.25, 'NQ_lo': 0.175}
COST_ONLY = {'R2', 'R4', 'R5', 'R8', 'R9'}

def load(path):
    rows = []
    with open(f'{ROOT}/{path}') as f:
        r = csv.reader(f); head = next(r); wave = head[:2] == ['date', 'et_hhmm']
        for v in r:
            d = int(v[0])
            if wave: net = float(v[5]) - 1.5; stop = float(v[4]); atr = float(v[7]); hm = -1; gross = net + 1.5
            else: net = float(v[5]); stop = float(v[9]); atr = float(v[10]); hm = int(int(v[1]) % 86400 // 60); gross = float(v[4])
            if atr > 0 and 20110701 <= d <= 20261023: rows.append((d, gross, stop, atr, hm))
    return np.array(rows, float) if rows else np.zeros((0, 5))

def gates(T, inp, comm, atr_now=ATR_NOW):
    d, gross, stop, atr, hm = T.T
    nostop = (~(stop > 0)).sum() > len(T) // 2
    Rof = np.where(nostop | ~(stop > 0), 0.5 * atr, stop)
    clock = (hm == 600) | (hm == 601); stopped = (stop > 0) & (gross <= -0.95 * stop)
    cn = comm + 0.45 + np.where(clock, 0.010, 0.002) * atr_now + np.where(stopped, 0.5, 0.0)
    z = gross / atr - cn / atr_now; r = z * atr / Rof; zs = z - cn / atr_now
    def st(a, b):
        m = (d >= a) & (d <= b); return z[m], r[m], zs[m]
    def pf(x): w = x[x > 0].sum(); l = -x[x <= 0].sum(); return w / l if l > 0 else 99.0
    wz, wr, wzs = st(20110701, 20241231); n = len(wz)
    wfexp = wr.mean() if n else 0; mean = wz.mean() if n else 0; sd = math.sqrt(max(0, (wz ** 2).mean() - mean ** 2)) if n > 1 else 0
    t = mean / sd * math.sqrt(n) if sd > 0 else 0
    e0 = st(20110701, 20151231)[1]; e1 = st(20160101, 20201231)[1]; e2 = st(20210101, 20241231)[1]
    e0, e1, e2 = (x.mean() if len(x) else 0 for x in (e0, e1, e2))
    yr = collections.defaultdict(float)
    for di, zi in zip(d, z):
        if di <= 20241231: yr[int(di) // 10000] += zi
    yp = sum(1 for v in yr.values() if v > 0)
    hz, hr, _ = st(20250101, 20261023); hn = len(hz)
    hm_ = hz.mean() if hn else 0; hsd = math.sqrt(max(0, (hz ** 2).mean() - hm_ ** 2)) if hn > 1 else 0; ht = hm_ / hsd * math.sqrt(hn) if hsd > 0 else 0
    num = lambda k: float(inp[k])
    g = {}
    g['R1'] = 'PASS' if num('screen') > 0 else 'FAIL'
    g['R2'] = 'PASS' if n >= 150 and pf(wz) >= 1.15 and wfexp >= 0.08 else 'FAIL'
    need = num('need')
    if num('dir_pct') < 0 or num('dir_pct') < need: g['R3'] = 'FAIL'
    elif num('time_pct') >= need: g['R3'] = 'PASS'
    elif num('day_pct') >= need: g['R3'] = 'WARN'
    else: g['R3'] = 'FAIL'
    g['R4'] = 'PASS' if e1 > 0 and e2 > 0 and e0 > -0.05 and yr and yp >= 0.6 * len(yr) else 'FAIL'
    g['R5'] = 'PASS' if wzs[wzs > 0].sum() > -wzs[wzs <= 0].sum() and pf(wzs) >= 1.05 else 'FAIL'
    g['R6'] = 'PASS' if num('confirm_ok') > 0 else 'FAIL'
    g['R7'] = 'FAIL' if num('robust_ok') <= 0 else ('PASS' if num('late_ok') > 0 and num('plateau_ok') > 0 else 'WARN')
    g['R8'] = 'FAIL' if ht < -1 else ('WARN' if hn < 30 else ('PASS' if hz.sum() > 0 else 'WARN'))
    g['R9'] = 'PASS' if t >= 3 else ('WARN' if t >= 2.5 else 'FAIL')
    lvl = 'RESEARCH-READY' if all(g[f'R{k}'] != 'FAIL' for k in range(1, 10)) else 'NOT READY'
    stats = dict(n=n, pf=pf(wz), exp=wfexp, t=t, p=(e0, e1, e2), yp=f'{yp}/{len(yr)}', spf=pf(wzs), hn=hn, hexp=hr.mean() if hn else 0, ht=ht)
    return g, lvl, stats

if __name__ == '__main__':
    inputs = list(csv.DictReader(open(f'{ROOT}/data/readiness/all/inputs.tsv'), delimiter='\t'))
    sc = {r['id']: r for r in csv.DictReader(open(f'{ROOT}/data/readiness/all/scorecard.csv'))}
    res = {}; mism = collections.Counter(); nchk = 0
    for inp in inputs:
        T = load(inp['wf_file'])
        res[inp['id']] = {s: gates(T, inp, c) for s, c in SCEN.items()}
        g, lvl, stt = res[inp['id']]['MNQ']; ref = sc.get(inp['id'])
        if ref:
            nchk += 1
            for k in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8', 'R9'):
                if g[k] != ref[k]: mism[k] += 1
            if lvl != ref['level'] and not (ref['level'] in ('BUILD-READY', 'LIVE-READY') and lvl == 'RESEARCH-READY'): mism['level'] += 1
            if abs(stt['pf'] - float(ref['wf_pf'])) > 0.002 or abs(stt['t'] - float(ref['t'])) > 0.02: mism['stats'] += 1
    print(f'validation vs stored scorecard at MNQ cost: {nchk} setups, mismatches {dict(mism) or "none"}')
    ok = all(v <= 0.01 * nchk for v in mism.values())
    print('VALIDATION', 'OK' if ok else 'FAILED — re-score not trusted'); sys.stdout.flush()
    for s in ('NQ_hi', 'NQ_lo'):
        up = [i for i in res if res[i]['MNQ'][1] == 'NOT READY' and res[i][s][1] == 'RESEARCH-READY']
        down = [i for i in res if res[i]['MNQ'][1] == 'RESEARCH-READY' and res[i][s][1] == 'NOT READY']
        print(f'\n{s} (commission {SCEN[s]} pt/MNQ-eq): research-ready {sum(1 for i in res if res[i][s][1] == "RESEARCH-READY")} '
              f'(MNQ {sum(1 for i in res if res[i]["MNQ"][1] == "RESEARCH-READY")}); NOT READY → RESEARCH-READY: {up or "none"}; lost: {down or "none"}')
        for k in sorted(COST_ONLY):
            print(f'   {k} PASS: MNQ {sum(1 for i in res if res[i]["MNQ"][0][k] == "PASS")} → {s} {sum(1 for i in res if res[i][s][0][k] == "PASS")}')
    near = [i for i in res if res[i]['MNQ'][1] == 'NOT READY'
            and {k for k, v in res[i]['MNQ'][0].items() if v == 'FAIL'} <= COST_ONLY]
    print(f'\ncost-only near-misses at MNQ cost (every R1-R9 FAIL is among R2/R4/R5/R8/R9): {len(near)}')
    for i in sorted(near, key=lambda i: -res[i]['MNQ'][2]['t']):
        line = f'  {i:40}'
        for s in SCEN:
            g, lvl, stt = res[i][s]; fails = ','.join(k for k, v in g.items() if v == 'FAIL') or '-'
            line += f' | {s}: n {stt["n"]} PF {stt["pf"]:.3f} {stt["exp"]:+.3f}R t {stt["t"]:+.2f} stressPF {stt["spf"]:.3f} FAIL[{fails}]'
        print(line)
    print('\nplan legs:')
    for i in ('pdm_mom', 'pdm_gap', 'gap_or_retest', 'hw_gap_or_retest_rr075_s1', 'so_cascade', 'vwd_pdm_mom'):
        if i in res:
            print(f'  {i:28} ' + ' | '.join(f'{s}: {res[i][s][1]} PF {res[i][s][2]["pf"]:.3f} {res[i][s][2]["exp"]:+.3f}R t {res[i][s][2]["t"]:+.2f} '
                                            f'FAIL[{",".join(k for k, v in res[i][s][0].items() if v == "FAIL") or "-"}]' for s in SCEN))
