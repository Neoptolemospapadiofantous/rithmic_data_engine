#!/usr/bin/env bash
# gap_side_orb30_readiness.sh — scripts/readiness.sh (standard v2) restricted to the gap-side ORB30 specs and their controls
# (research/preregistered/2026-11-04_gap_side_orb30.md). Output data/readiness/gso30/{scorecard.md,scorecard.csv,reports/}.
# Same steps as scripts/readiness.sh: copy each spec without its 2024-12 cut (id <id>__full), edge_lab run --trades on the full
# history (confirm on ES), TSV of the edge_lab gates, research/programs/readiness.cpp. None is built (R10 FAIL is not a research
# gate); R12 PENDING. Read-only on market data. build-exp/edge_lab (EDGE_LAB_BIN overrides). Run under the heavy-job lock:
#   flock /tmp/mm_research_heavy.lock nice -n 10 research/programs/gap_side_orb30_readiness.sh
set -uo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$REPO"
OUT=data/readiness/gso30; mkdir -p "$OUT/specs" "$OUT/reports"
BIN="${EDGE_LAB_BIN:-build-exp/edge_lab}"; [[ -x "$BIN" ]] || { echo "no $BIN"; exit 1; }
IDS=(gso30 gso30_hold gso30_against h100_03_orb30_1r)
specs=()
for id in "${IDS[@]}"; do
  jq --arg id "${id}__full" '.id = $id | del(.to) | (if .confirm then . else .confirm = "ES" end)' "research/ideas/$id.json" > "$OUT/specs/$id.json"
  specs+=("$OUT/specs/$id.json")
done
"$BIN" run "${specs[@]}" --out "$OUT" --trades --threads "${THREADS:-4}" > "$OUT/edge_lab.log" 2>&1 || { tail -5 "$OUT/edge_lab.log"; exit 1; }
tsv="$OUT/inputs.tsv"
printf 'id\tmarket\tsealed\tscreen\tdir_pct\ttime_pct\tday_pct\tneed\trobust_ok\tlate_ok\tplateau_ok\tconfirm_ok\tbuilt\tparity\tfwd_n\tfwd_avg\tfwd_pf\twf_file\n' > "$tsv"
for id in "${IDS[@]}"; do
  j="$OUT/reports/${id}__full.json"; [[ -f "$j" ]] || { echo "no report for $id"; exit 1; }
  sealed=$(jq -r 'if .to then 1 else 0 end' "research/ideas/$id.json")
  g=$(jq -r '[ (.gates[] | select(.gate == "screen") | if .pass then 1 else 0 end),
               (.controls.dir_pct // -1), (.controls.time_pct // -1), (.controls.day_pct // -1), (.controls.need_pct // -1),
               (.gates[] | select(.gate == "robustness") | if .pass then 1 else 0 end),
               ((.robust.checks // [])[] | select(.name == "entry 1 bar late") | if .ok then 1 else 0 end) // -1,
               ((.robust.checks // [])[] | select(.name | startswith("plateau")) | if .ok then 1 else 0 end) // -1,
               ((.robust.checks // [])[] | select(.name | startswith("confirm on")) | if .ok then 1 else 0 end) // -1 ] | @tsv' "$j")
  printf '%s\tNQ\t%s\t%s\t0\t0\t0\t0\t0\t%s\n' "$id" "$sealed" "$g" "$OUT/reports/${id}__full.wf_trades.csv" >> "$tsv"
done
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
g++ -O2 -std=c++20 -Isrc -Iresearch/programs research/programs/readiness.cpp -o "$tmp/readiness" -lzstd || exit 1
"$tmp/readiness" "$tsv" "$OUT" || exit 1
echo "→ $OUT/scorecard.md"
