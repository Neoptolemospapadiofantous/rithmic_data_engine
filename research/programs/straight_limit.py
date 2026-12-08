#!/usr/bin/env python3
"""straight_limit.py — writes data/regime/straight_limit.csv, the per-session minimum the flag engine reads through wf_straight_file
(research/preregistered/2026-12-08_straight_size_eval.md arm B90; founder's call 2026-12-08 on a test that failed its bar on speed).
Minimum = the 75th percentile of the STRAIGHT values (calm_ema_flags.py, window = wf_straight_bars, default 90) of the last 250 flags
of the refreshed arm F list. The number moves slowly (250 flags ≈ 15 months), so the same value is written for the next 10 calendar
days: a missed refresh does not stop the bot, a file older than that does (no line = flags skipped). Read-only on everything else."""
import os, sys, datetime as dt, numpy as np
PR = os.path.dirname(os.path.abspath(__file__)); W = int(sys.argv[1]) if len(sys.argv) > 1 else 90
src = open(f'{PR}/calm_ema_flags.py').read(); exec(src[:src.index("say('# Flags taken while")])
v = np.array([(lambda m: m[0] if m else np.nan)(measures(epoch(t.date, t.hhmm), t.sg, W)) for t in F.itertuples()]); v = v[~np.isnan(v)]
if len(v) < WIN: raise SystemExit(f'only {len(v)} flags with a value — nothing written')
lim = float(np.quantile(v[-WIN:], 1 - Q)); out = f'{ROOT}/data/regime/straight_limit.csv'; today = dt.date.today()
old = {}
if os.path.exists(out):
    for l in open(out):
        if l[:1].isdigit(): d, x = l.strip().split(','); old[d] = x
for k in range(0, 11): old[(today + dt.timedelta(days=k)).isoformat()] = f'{lim:.4f}'
tmp = out + '.tmp'
open(tmp, 'w').write(f'# date,min straightness over {W} one-minute bars — 75th percentile of the last {WIN} flags (list to {int(F.date.max())}); straight_limit.py\n'
                     + ''.join(f'{d},{x}\n' for d, x in sorted(old.items())))
os.replace(tmp, out)
print(f'straight limit {lim:.4f} (window {W}, last {WIN} of {len(v)} flags, list to {int(F.date.max())}) written for {today} … {today + dt.timedelta(days=10)}')
