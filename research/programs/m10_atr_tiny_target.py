#!/usr/bin/env python3
"""m10_atr_tiny_target.py — research/preregistered/2026-12-16_m10_atr_tiny_target.md. Read-only research. → out/m10_atr_tiny_target.txt
m10_atr_highwr.main() unchanged, with targets of 0.05 and 0.075 ATR (stops 0.30 / 0.45 / 0.60 ATR)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m10_atr_highwr as m
m.TS = (0.05, 0.075); m.SEED = 20261216; m.OUT = f'{m.ROOT}/research/programs/out/m10_atr_tiny_target.txt'
m.main()
