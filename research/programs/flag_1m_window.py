import csv, json, statistics as st, subprocess, sys, os
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; BIN = '/tmp/wfr_test'; CACHE = f'{ROOT}/data/edge_lab/cache'
OUT = f'{ROOT}/research/programs/out/flag_1m_window'; os.makedirs(OUT, exist_ok=True)
BASE = json.load(open(f'{ROOT}/config/lucid50flex_flags_gap_config.json'))
CELLS = {'1m_0930_1130': dict(wf_tfs='1', wf_from=0, wf_to=120),
         '1m_base_window': dict(wf_tfs='1'),
         'base_tfs_0930_1130': dict(wf_from=0, wf_to=120)}
NQ = G.load('NQ'); ATR = G.atr_series(NQ); NOW = ATR[max(ATR)]
SESS = [d for d in sorted(ATR) if d >= 20100701]
def run(cfg, tag):
    path = f'{OUT}/{tag}.csv'
    if not os.path.exists(path):
        cp = f'{OUT}/{tag}.json'; json.dump(cfg, open(cp, 'w'))
        with open(path, 'w') as f:
            subprocess.run([BIN, cp, CACHE, '20100701', '20261231'], stdout=f, stderr=subprocess.DEVNULL,
                           cwd=ROOT, check=True)
    S = dict.fromkeys(SESS, 0.0); n = 0
    for a in csv.reader(open(path)):
        d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
        if d not in ATR or R <= 0: continue
        c = 1.36 + (0.5 if a[11] == 'stop' else 0.0)
        S[d] += float(a[9]) / R - c / (R * NOW / ATR[d]); n += 1
    return S, n
B, nb = run(BASE, 'base')
rng = np.random.default_rng(20261108)
print(f'base {nb} trades | per-session R 2019-22 {st.mean([B[d] for d in SESS if 20190101<=d<=20221231]):+.4f} 2023-26 {st.mean([B[d] for d in SESS if 20230101<=d<=20261231]):+.4f}')
for nm, ov in CELLS.items():
    cfg = dict(BASE); cfg.update(ov)
    V, n = run(cfg, nm)
    e = [st.mean([V[d]-B[d] for d in SESS if lo <= d <= hi]) for lo, hi in ((20190101,20221231),(20230101,20261231))]
    dd = np.array([V[d]-B[d] for d in SESS if d >= 20190101])
    boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)]); p = float((boot <= 0).mean())
    v = 'PASS' if e[0] > 0 and e[1] > 0 and p <= 0.05 else 'FAIL'
    print(f'{nm:20} {n} trades ({n/16/252:.2f}/day) | vs base/session 2019-22 {e[0]:+.4f} 2023-26 {e[1]:+.4f} | p {p:.4f} → {v}')
