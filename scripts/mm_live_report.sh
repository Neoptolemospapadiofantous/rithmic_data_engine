#!/usr/bin/env bash
# mm_live_report.sh — the daily record of the LIVE Lighter market maker, read from its own journal (2026-10-31).
#
# Why: the account went to Lighter PREMIUM on 2026-10-31 (~11:17 UTC, run 18) to test one thing — do instant, free
# cancels stop us being picked off? On Standard 24 of 32 live fills (75 %) hit an order whose cancel was already in
# flight, and a cancel took 334 ms to land. This report puts the numbers that decide it in one row per run per day.
#
#   scripts/mm_live_report.sh [YYYY-MM-DD]        default: yesterday (UTC); prints the table, appends JSON rows
#   scripts/mm_live_report.sh today               the UTC day so far (not appended)
#
# Reads the journal over ssh from the Tokyo engine (MM_REPORT_SSH, default ubuntu@13.231.28.5; journal dir
# MM_REPORT_JOURNAL, default ~/rithmic_engine/data/mm_live/journal). Writes data/mm_live_report/rows.jsonl (one row
# per run per day, replaced when a day is re-run) and data/mm_live_report/report.md (every day, newest first).
# READ-ONLY on the engine side. Needs jq.
#
# Per run (a restart = a new run, so Standard and Premium never mix):
#   fills, maker volume $, races (fills whose cancel was already sent: the journal's cancel_race) and their share,
#   cancel tx → "cancelled" median / p90 ms, create tx → ack median ms, volume quota first / last / spent
#   (Lighter's sendTx reply "N volume quota remained"), collateral first → last $ (REST reconcile).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SSH_TARGET="${MM_REPORT_SSH:-ubuntu@13.231.28.5}"
JDIR="${MM_REPORT_JOURNAL:-~/rithmic_engine/data/mm_live/journal}"
OUT="$ROOT/data/mm_live_report"
mkdir -p "$OUT"
APPEND=1
case "${1:-}" in
    "") DAY=$(date -u -d yesterday +%F) ;;
    today) DAY=$(date -u +%F); APPEND=0 ;;
    *) DAY="$1"; [[ "$DAY" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { echo "usage: $0 [YYYY-MM-DD|today]" >&2; exit 2; } ;;
esac

TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
# the journal is one file per UTC day per label (<label>-<day>.jsonl); run ids restart per state dir, so each label
# is read and grouped on its own and the label is carried into every row
LABELS=$(ssh -o BatchMode=yes -o ConnectTimeout=15 "$SSH_TARGET" "cd $JDIR && ls *-$DAY.jsonl 2>/dev/null" | sed "s/-$DAY\.jsonl\$//") || true
[ -n "$LABELS" ] || { echo "no journal for $DAY on $SSH_TARGET" >&2; exit 1; }
: > "$TMP/rows.jsonl"
for LABEL in $LABELS; do
ssh -o BatchMode=yes -o ConnectTimeout=15 "$SSH_TARGET" "cat $JDIR/$LABEL-$DAY.jsonl" > "$TMP/j.jsonl" || continue
jq -s -c --arg day "$DAY" --arg label "$LABEL" '
  def median: sort | if length == 0 then null else .[(length / 2 | floor)] end;
  def p90: sort | if length == 0 then null else .[((length - 1) * 0.9 | floor)] end;
  group_by(.run)[] | . as $e | sort_by(.t) |
  ([.[] | select(.ev == "tx" and .kind == "cancel") | {key: (.ref | tostring), value: .t}] | from_entries) as $ctx |
  ([.[] | select(.ev == "tx" and .kind == "create") | {key: (.ref | tostring), value: .t}] | from_entries) as $mtx |
  [.[] | select(.ev == "cancelled" and ($ctx[.coi | tostring] != null)) | .t - $ctx[.coi | tostring] | select(. >= 0)] as $clat |
  [.[] | select(.ev == "ack" and ($mtx[.coi | tostring] != null)) | .t - $mtx[.coi | tostring] | select(. >= 0)] as $alat |
  [.[] | select(.ev == "send") | (.msg // "") | capture("(?<q>[0-9]+) volume quota remained")? | .q | tonumber] as $q |
  [.[] | select(.ev == "fill")] as $f |
  ([.[] | select(.ev == "cancel_race") | .coi] | unique) as $racecoi |
  [.[] | select(.ev == "reconcile" and .collateral_micro != null) | .collateral_micro / 1e6] as $col |
  {day: $day, label: $label, run: .[0].run, from: (.[0].t / 1000 | todate), to: (.[-1].t / 1000 | todate),
   hours: (((.[-1].t - .[0].t) / 3600000) * 100 | round / 100),
   fills: ($f | length),
   races: ([$f[] | select(.coi as $c | $racecoi | index($c))] | length),
   race_share: (if ($f | length) > 0 then ((([$f[] | select(.coi as $c | $racecoi | index($c))] | length) / ($f | length)) * 1000 | round / 1000) else null end),
   creates: ([.[] | select(.ev == "tx" and .kind == "create")] | length),
   cancels: ([.[] | select(.ev == "tx" and .kind == "cancel")] | length),
   cancel_ms_median: ($clat | median), cancel_ms_p90: ($clat | p90), ack_ms_median: ($alat | median),
   quota_first: ($q | first), quota_last: ($q | last),
   quota_spent: (if ($q | length) > 0 then ($q | first) - ($q | last) else null end),
   collateral_first: ($col | first), collateral_last: ($col | last),
   collateral_change: (if ($col | length) > 0 then ((($col | last) - ($col | first)) * 1e4 | round / 1e4) else null end)}
' "$TMP/j.jsonl" >> "$TMP/rows.jsonl"
done

[ -s "$TMP/rows.jsonl" ] || { echo "journal for $DAY has no runs" >&2; exit 1; }

echo "## $DAY — live Lighter market maker (per run)"
echo
echo "| label | run | hours | fills | races | race share | cancel ms (med/p90) | ack ms | creates | quota spent (left) | collateral \$ change |"
echo "|---|---|---|---|---|---|---|---|---|---|---|"
jq -r '"| \(.label) | \(.run) | \(.hours) | \(.fills) | \(.races) | \(.race_share // "—") | \(.cancel_ms_median // "—")/\(.cancel_ms_p90 // "—") | \(.ack_ms_median // "—") | \(.creates) | \(.quota_spent // "—") (\(.quota_last // "—")) | \(.collateral_change // "—") |"' "$TMP/rows.jsonl"

if [ "$APPEND" = 1 ]; then
    ROWS="$OUT/rows.jsonl"
    touch "$ROWS"
    { jq -c --arg d "$DAY" 'select(.day != $d)' "$ROWS"; cat "$TMP/rows.jsonl"; } > "$TMP/all" && mv "$TMP/all" "$ROWS"
    {
        echo "# Live Lighter market maker — daily record (scripts/mm_live_report.sh)"
        echo
        echo "Decides the Premium test (2026-10-31): Standard = 75 % races, 334 ms cancels. Target on Premium: races well under 30 %,"
        echo "quota spent inside the free ~5,760/day, collateral change > 0 after the 0.4 bps maker fee."
        echo
        echo "| day | label | run | hours | fills | races | race share | cancel ms (med/p90) | ack ms | creates | quota spent (left) | collateral \$ change |"
        echo "|---|---|---|---|---|---|---|---|---|---|---|---|"
        jq -s -r 'sort_by(.day, .label // "", .run) | reverse[] | "| \(.day) | \(.label // "lighter_main") | \(.run) | \(.hours) | \(.fills) | \(.races) | \(.race_share // "—") | \(.cancel_ms_median // "—")/\(.cancel_ms_p90 // "—") | \(.ack_ms_median // "—") | \(.creates) | \(.quota_spent // "—") (\(.quota_last // "—")) | \(.collateral_change // "—") |"' "$ROWS"
    } > "$OUT/report.md"
fi
