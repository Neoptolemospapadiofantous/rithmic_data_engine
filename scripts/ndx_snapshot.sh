#!/bin/bash
# ndx_snapshot.sh — one snapshot of all Nasdaq-100 members (last price, % change, market cap) from Nasdaq.com's public
# list endpoint, appended as ONE JSON line to data/ndx_snapshots/<ET date>.jsonl. Fired every minute 09:30–16:00 ET by
# ndx-snapshot.timer (deploy/). Research data for the intraday breadth tests (research/preregistered/2026-11-04_ndx_breadth_daily.md):
# breadth vs the index during the session, megacaps vs the rest, a big stock moving before NQ. Read-only on the web, never
# touches Postgres or the executors. One request a minute; a failed fetch writes nothing and exits 0 (logged to stderr).
set -u
ROOT=/home/theone/Desktop/rithmic_engine
DIR="$ROOT/data/ndx_snapshots"; mkdir -p "$DIR"
DAY=$(TZ=America/New_York date +%F); NOW=$(date -u +%FT%TZ)
TMP=$(mktemp); trap 'rm -f "$TMP"' EXIT
if ! curl -s -m 20 -A 'rithmic-engine-research/1.0' 'https://api.nasdaq.com/api/quote/list-type/nasdaq100' -o "$TMP"; then
    echo "ndx_snapshot: fetch failed at $NOW" >&2; exit 0
fi
LINE=$(jq -c --arg ts "$NOW" '{ts: $ts, asof: .data.date,
    r: [.data.data.rows[] | [.symbol,
        (.lastSalePrice | gsub("[$,]"; "") | tonumber? // null),
        (.percentageChange | gsub("[%,+]"; "") | tonumber? // null),
        (.marketCap | gsub(","; "") | tonumber? // null)]]}' "$TMP" 2>/dev/null)
if [ -z "$LINE" ] || [ "$(jq '.r | length' <<<"$LINE")" -lt 90 ]; then
    echo "ndx_snapshot: bad payload at $NOW" >&2; exit 0
fi
echo "$LINE" >> "$DIR/$DAY.jsonl"
