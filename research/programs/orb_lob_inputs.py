#!/usr/bin/env python3
"""orb_lob_inputs.py — research/preregistered/2026-11-09_orb_lob_fake_break.md. Read-only. Writes the ORB 15 / ORB 5 trades (gap side,
midpoint stop, hold) in the MBO period: trades_<orb>.csv for mbo_flag_break.cpp and outcomes_<orb>.csv for the scorer."""
import numpy as np, pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo
P = '/home/theone/Desktop/rithmic_engine/research/programs'
src = open(f'{P}/orb_new.py').read().split('def t(x)')[0].replace('@njit(cache=True)', '@njit'); exec(src)
NY = ZoneInfo('America/New_York')
for orm in (15, 5):
    out = np.zeros((len(starts), 8)); n = run(o, h, l, c, m, starts, ends, gap, sk, orm, 1, 1, 0.0, out)
    T = pd.DataFrame(out[:n], columns=['k', 'd', 'pts', 'risk', 'flip', 'kind', 'entry_m', 'exit_m']); T['date'] = dd[T.k.astype(int)].astype(int)
    T = T[(T.date >= 20230301) & (T.date <= 20260319)]
    rows, oc = [], []
    for r in T.itertuples():
        a = starts[int(r.k)]; seg = slice(a, a + orm); hi, lo = h[seg].max(), l[seg].min()
        trig = hi + 0.25 if r.d > 0 else lo - 0.25
        em = int(r.entry_m); t = datetime(r.date // 10000, r.date // 100 % 100, r.date % 100, em // 60, em % 60, tzinfo=NY)
        us = int(t.timestamp() * 1_000_000); mon = f'{r.date // 10000}-{r.date // 100 % 100:02d}'
        rows.append(f'{r.date},{int(r.d)},{us},{trig:.2f},{mon}')
        oc.append(f'{r.date},{int(r.d)},{us},{(r.pts - 0.25) / r.risk:.4f},{int(r.kind == 1)},{r.pts:.2f},{r.risk:.3f}')
    open(f'{P}/out/orb_lob/trades_{orm}.csv', 'w').write('\n'.join(rows) + '\n'); open(f'{P}/out/orb_lob/outcomes_{orm}.csv', 'w').write('\n'.join(oc) + '\n')
    print(f'ORB {orm}: {len(rows)} trades in the MBO period')
