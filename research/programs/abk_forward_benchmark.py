#!/usr/bin/env python3
"""abk_forward_benchmark.py — 2026-11-10 (founder: "start forward test. next month we go live"). Per-session benchmark of the two
launch accounts (Lucid Flex 3/1/3, ETF EOD 2/1/2 MNQ) from the same engine as abk_allfirms.py (MODE=path, deployed flag config's
trades, legs at today's ATR) → data/abk_forward/benchmark.json, read by scripts/abk_forward_report.sh. Research only."""
import os, json, numpy as np
os.environ.setdefault('FLAGS_CSV', 'flags_abkcfg_trades.csv')
exec(open('/home/theone/Desktop/rithmic_engine/research/programs/abk_allfirms.py').read().split("plans = NEW")[0])
out = {}
for name, c in (('lucidflex', (3, 1, 3)), ('etfeod', (2, 1, 2))):
    if c not in books: books[c] = book(*c); wbooks[c] = pworst(*c)
    s, w = books[c], wbooks[c]; r = {}
    for k, (lo, hi) in P.items():
        x = s[(s.index >= lo) & (s.index <= hi)].values; wx = w[(w.index >= lo) & (w.index <= hi)].values
        n20 = np.array([x[i:i + 20].sum() for i in range(0, len(x) - 20)])
        r[k] = dict(sessions=int(len(x)), mean=float(x.mean()), sd=float(x.std()), active_share=float((x != 0).mean()),
                    worst_day=float(x.min()), worst_intraday=float(wx.min()),
                    p20_q05=float(np.percentile(n20, 5)), p20_q25=float(np.percentile(n20, 25)), p20_q50=float(np.percentile(n20, 50)),
                    p20_q75=float(np.percentile(n20, 75)), p20_q95=float(np.percentile(n20, 95)))
    out[name] = dict(units=c, periods=r)
os.makedirs('/home/theone/Desktop/rithmic_engine/data/abk_forward', exist_ok=True)
json.dump(out, open('/home/theone/Desktop/rithmic_engine/data/abk_forward/benchmark.json', 'w'), indent=1)
print(json.dumps({k: {p: {q: round(v, 1) for q, v in d.items()} for p, d in o['periods'].items()} for k, o in out.items()}, indent=1))
