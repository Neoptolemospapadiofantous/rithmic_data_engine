#!/usr/bin/env python3
"""flag_stop_slippage.py — research/preregistered/2026-11-29_flag_stop_slippage.md. Read-only research.
Builds and runs flag_stop_slippage.cpp (one MBO pass per month), then summarises the real 2-contract entry and stop fills of the
deployed 1-minute flags against the model's 1 + 1 tick. → out/flag_stop_slippage.txt + .csv"""
import os, subprocess, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR)); PO = f'{PR}/out'
BIN = f'{ROOT}/build-exp/flag_stop_slippage'; CSV = f'{PO}/flag_stop_slippage.csv'; OUT = f'{PO}/flag_stop_slippage.txt'
L = []
def say(s=''): print(s, flush=True); L.append(s)

subprocess.run(['g++', '-O2', '-std=c++20', f'-I{ROOT}/src', f'{PR}/flag_stop_slippage.cpp', '-lzstd', '-o', BIN], check=True)
subprocess.run([BIN, f'{PO}/flags_abkcfg_trades_filled.csv', '/home/theone/Desktop/bot/data/raw/mbo', CSV], check=True)
D = pd.read_csv(CSV)
say('Real fills of the deployed 1-minute flags at 2 contracts, from the NQ MBO trade stream (2023-03 → 2026-03)')
say(f'flags in the window {len(D)} · status: ' + ', '.join(f'{k} {v}' for k, v in D.status.value_counts().items()))
E = D[D.entry_slip_ticks.notna()].entry_slip_ticks; S = D[D.stop_slip_ticks.notna()].stop_slip_ticks
def desc(x): return (f'n {len(x)} · mean {x.mean():+.2f} · median {x.median():+.2f} · p90 {x.quantile(.9):+.2f} · p99 {x.quantile(.99):+.2f} · '
                     f'> 2 ticks {100*(x > 2).mean():.1f} % · max {x.max():+.2f}')
say(); say('entry (buy / sell stop 1 tick past the wick), slip in ticks against us: ' + desc(E))
say('stop exit (stop 1 tick past the wick), slip in ticks against us:          ' + desc(S))
say(); say('per year: mean entry slip · mean stop slip (n)')
D['y'] = D.date // 10000
for y, g in D.groupby('y'):
    say(f'  {y}: entry {g.entry_slip_ticks.mean():+.2f} ({g.entry_slip_ticks.notna().sum()}) · stop {g.stop_slip_ticks.mean():+.2f} ({g.stop_slip_ticks.notna().sum()})')
risk = (D.entry - D.stop).abs(); stop_share = (D.reason == 'stop').mean()
extra = max(E.mean() - 1.0, 0) + stop_share * max(S.mean() - 1.0, 0)
say(); say(f'mean stop distance {risk.mean():.1f} pts; share of flags that exit at the stop {100*stop_share:.0f} %')
say(f'slip beyond the model (1 + 1 tick) per flag, averaged over all flags: {extra:+.2f} ticks = {extra*0.25:+.2f} pts '
    f'(the flags net +3.35 pts a flag after the model cost; {extra*0.25/risk.mean():+.3f} R per flag)')
ok = E.mean() <= 1.0 and S.mean() <= 1.0
say(); say(f"VERDICT: {'HONEST' if ok else 'UNDERSTATED'} — measured mean slip entry {E.mean():+.2f} / stop {S.mean():+.2f} ticks vs the model's 1 + 1 at 2 contracts")
open(OUT, 'w').write('\n'.join(L) + '\n')
