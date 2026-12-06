#!/usr/bin/env bash
# gor_earn_settle_randkeep.sh (2026-11-29) — random-keep twin for desk_regime_gor_earn
# (research/preregistered/2026-11-29_gor_earn_settle.md, test b). In-sample only (the desk's sealed cut, 2010-07 → 2024-12).
# Pool = every session the gap-retest signal fires without the earnings condition (screen trade days of gor_earn ∪ gor_earn_not).
# Each seed keeps K random pool days (K = real earnings signal days) as the `earn` set and runs the UNCHANGED spec with
# edge_lab --quick (walk-forward only). Writes one line per seed: seed,oos_n,oos_avg,oos_net_total.
# usage: gor_earn_settle_randkeep.sh <scratch dir> <seeds> <workers>
#   <scratch>/sealed (symlinked sealed cache), <scratch>/spec/desk_regime_gor_earn.json, <scratch>/earn_days.txt, not_days.txt
set -euo pipefail
S="$1"; N="${2:-200}"; W="${3:-4}"
B="$HOME/.local/share/rithmic-desk/edge/bin/edge_lab"
cd "$HOME/Desktop/rithmic_engine"          # edge_lab reads data/regime relative to the repo
K=$(wc -l < "$S/earn_days.txt")
sort -u "$S/earn_days.txt" "$S/not_days.txt" > "$S/pool_days.txt"
: > "$S/randkeep.csv"
one() {
  local seed=$1 d="$S/rk/s$1"   # one dir per seed (symlinks + a few KB of reports)
  mkdir -p "$d/data" "$d/out"
  for f in NQ.csv NQ.bin ES.csv ES.bin NQ.book.csv fomc.txt macro.csv releases.csv; do ln -sf "$S/sealed/$f" "$d/data/$f"; done
  python3 -c "import random,sys; p=[l.strip() for l in open('$S/pool_days.txt')]; r=random.Random($seed); print('\n'.join(f'{x},earn' for x in sorted(r.sample(p,$K))))" > "$d/data/events.csv"
  jq --arg id "rk_$seed" '.id = $id' "$S/spec/desk_regime_gor_earn.json" > "$d/spec.json"
  nice -n 10 "$B" run "$d/spec.json" --data "$d/data" --out "$d/out" --threads 2 --quick > "$d/log" 2>&1
  jq -r --arg s "$seed" '[$s, .oos.n, .oos.avg_pts, (.oos.n * .oos.avg_pts)] | @csv' "$d/out/reports/rk_$seed.json"
}
export -f one; export S K B
seq 1 "$N" | xargs -P "$W" -I{} bash -c 'one {}' >> "$S/randkeep.csv"
echo "pool $(wc -l < "$S/pool_days.txt") days, K=$K, seeds $(wc -l < "$S/randkeep.csv")"
