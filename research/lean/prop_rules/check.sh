#!/usr/bin/env bash
# check.sh — prove the account rules and compare every implementation against them (research/lean/prop_rules).
#   1. lake build: PropRules.lean's theorems must all prove (a failed proof fails the build);
#   2. compare.py: Lean vs the Python chain vs src/paper/payout_sim.hpp on the real day lists + seeded random / exact-edge lists;
#   3. three deliberately wrong variants of the Python chain must each be CAUGHT (else the comparison is blind).
# Needs the Lean toolchain (~/.elan, installed 2026-11-26). Light: ~10 s. Not part of `make hermes`.
set -euo pipefail
cd "$(dirname "$0")"; REPO="$(cd ../../.. && pwd)"; export PATH="$HOME/.elan/bin:$PATH"
command -v lake >/dev/null || { echo "lean_check: SKIP — Lean toolchain not installed (~/.elan)"; exit 0; }
lake build 2>&1 | tail -1
if grep -qw sorry PropRules.lean; then echo "lean_check: FAIL — a proof is skipped (sorry)"; exit 1; fi
BIN="$REPO/build-exp/lean_cpp_oracle"; mkdir -p "$REPO/build-exp"
g++ -O2 -std=c++20 -I"$REPO/src/paper" cpp_oracle.cpp -o "$BIN.tmp" -w && mv "$BIN.tmp" "$BIN"
python3 compare.py "$BIN" | tail -5
for m in cons41 cap breach; do
  if MUTANT=$m python3 compare.py "$BIN" >/dev/null; then echo "lean_check: FAIL — wrong variant '$m' was not caught"; exit 1; fi
done
echo "lean_check: PASS — proofs hold, 4 implementations agree (Lean, the Python chain, payout_sim.hpp, prop_pipeline.py), 3 of 3 wrong variants caught"
