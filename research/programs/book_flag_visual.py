#!/usr/bin/env python3
"""book_flag_visual.py — 2026-11-10 (founder: "orderbook stacked with the flags — I want to see how that looks on visuals").
Same features as book_lead.py Part 1 (book_1m avg_imbalance in the minute BEFORE the arm F 1m flag entry, signed to the flag's
side: + = the book is stacked WITH the flag). Writes the buckets the /flags panel draws → data/flags_forward/book_flag_research.json.
Descriptive only: the pre-registered hypothesis (fade the stack) FAILED; "with the flag" was found after the fact → forward-only."""
import json, numpy as np, pandas as pd
src = open('/home/theone/Desktop/rithmic_engine/research/programs/book_lead.py').read().split("verdicts = {}")[0]
exec(src)
x = t.dropna(subset=['IMB']).copy()
edges = list(np.quantile(x[x.d <= 20241231].IMB, [0.2, 0.4, 0.6, 0.8]))   # cut on discovery only
labels = ['strongly against', 'against', 'neutral', 'with', 'strongly with']
x['b'] = np.searchsorted(edges, x.IMB.values)
out = {'generated': pd.Timestamp.now().isoformat(timespec='minutes'), 'edges': [round(e, 4) for e in edges], 'labels': labels,
       'note': 'book_1m avg_imbalance − 0.5 in the minute before entry, signed to the flag side (+ = stacked with the flag). '
               'Quintile cuts from 2023-03..2024-12. Pre-registered fade-the-stack hypothesis FAILED; with-the-flag is post-hoc → forward-only.',
       'periods': {}}
for name, lo, hi in (('2023-03 → 2024-12', 20230301, 20241231), ('2025-01 → 2026-03', 20250101, 20260319)):
    p = x[(x.d >= lo) & (x.d <= hi)]
    out['periods'][name] = [{'bucket': labels[i], 'n': int((p.b == i).sum()), 'r': round(float(p[p.b == i].R.mean()), 3),
                             'win': round(float((p[p.b == i].R > 0).mean()), 3)} for i in range(5)]
json.dump(out, open('/home/theone/Desktop/rithmic_engine/data/flags_forward/book_flag_research.json', 'w'), indent=1)
print(json.dumps(out['periods'], indent=1)); print('edges', out['edges'])
