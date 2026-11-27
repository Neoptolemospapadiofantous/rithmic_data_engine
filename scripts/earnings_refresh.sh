#!/usr/bin/env bash
# earnings_refresh.sh (2026-11-05) — keeps research/programs/inputs_earnings/megacap_earnings_edgar.txt current: every 8-K with
# item 2.02 (results of operations) of AAPL MSFT AMZN META GOOGL TSLA NVDA from SEC EDGAR's submissions API, acceptance time in ET.
# The file is read by TrendStrategy wf_skip_news (paper variant wf_gap_noearn; research/preregistered/2026-11-05_flag_earnings_gaps.md),
# which re-reads it at the next session start when it changed. A release accepted after 16:00 ET is therefore known hours before the
# 09:30 it affects; run this after 16:30 ET and again before 09:00 ET (before-open releases).
# Merges with the existing file (never drops a line), writes atomically, and keeps the old file untouched when any fetch fails.
# usage: scripts/earnings_refresh.sh [--dry-run]     exit 0 ok · 1 a fetch/parse failed (old file kept)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="research/programs/inputs_earnings/megacap_earnings_edgar.txt"
UA="rithmic-research-bot/1.0 (research script)"   # SEC asks automated clients to declare themselves; a generic name is used
DRY=0; [[ "${1:-}" == "--dry-run" ]] && DRY=1
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
declare -A CIK=([AAPL]=0000320193 [MSFT]=0000789019 [AMZN]=0001018724 [META]=0001326801 [GOOGL]=0001652044 [TSLA]=0001318605 [NVDA]=0001045810)
: > "$TMP/new"
for t in "${!CIK[@]}"; do
  if ! curl -sf --max-time 30 -A "$UA" -o "$TMP/$t.json" "https://data.sec.gov/submissions/CIK${CIK[$t]}.json"; then
    echo "[earnings] fetch failed for $t — file left unchanged"; exit 1
  fi
  # recent filings only (the full history is already in the file); acceptanceDateTime is UTC
  jq -r '.filings.recent as $r | range(0; $r.form | length) | select($r.form[.] == "8-K" and ($r.items[.] | test("2\\.02"))) | $r.acceptanceDateTime[.]' \
     "$TMP/$t.json" > "$TMP/$t.utc" || { echo "[earnings] parse failed for $t — file left unchanged"; exit 1; }
  [[ -s "$TMP/$t.utc" ]] || { echo "[earnings] no results filings parsed for $t — file left unchanged"; exit 1; }
  while read -r u; do
    printf '%s,%s\n' "$(TZ=America/New_York date -d "${u%%.*}Z" '+%Y-%m-%d %H:%M')" "$t" >> "$TMP/new"
    # NOTE: ${u%%.*} drops ".000Z"; the trailing Z puts date(1) in UTC before converting to ET
  done < "$TMP/$t.utc"
  sleep 0.3   # SEC fair-access: well under 10 requests a second
done
{ grep '^#' "$OUT"; { grep -v '^#' "$OUT"; cat "$TMP/new"; } | sort -u; } > "$TMP/merged"
added=$(( $(grep -vc '^#' "$TMP/merged") - $(grep -vc '^#' "$OUT") ))
latest=$(grep -v '^#' "$TMP/merged" | sort | tail -1)
if (( DRY )); then echo "[earnings] dry run: $added new release(s); latest $latest"; exit 0; fi
if (( added > 0 )); then mv "$TMP/merged" "$OUT.tmp" && mv "$OUT.tmp" "$OUT"; fi
echo "[earnings] $(date -u '+%Y-%m-%dT%H:%M:%SZ') $added new release(s); latest $latest"
