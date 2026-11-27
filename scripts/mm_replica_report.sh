#!/usr/bin/env bash
# mm_replica_report.sh [OUT_DIR] — judge the live-replica paper accounts (scripts/mm_replica.sh, labels rep_<variant>_<MARKET>).
# Reads complete UTC days from mm_paper_daily (the simulator's own numbers: P&L marked to market incl. maker + taker fees
# and funding; capture and the 10 s after-fill markout, $-weighted) and the start / stop events, and writes
# OUT_DIR/report.md + OUT_DIR/report.json (default data/mm_gates/replica). Read-only on Postgres.
#
# Running cost: a live start runs on the Tokyo server (AWS t3.medium, ap-northeast-1): on-demand $0.0544/h + 80 GB gp3
# $0.096/GB-month + public IPv4 $0.005/h ≈ $1.68/day — PUBLIC list prices, not the bill (SERVER_USD_DAY overrides).
# It is charged once per live start, so the table shows each account's net per day before and after it.
#
# Judging rule (pre-registered 2026-11-05, docs/market_making_plan.md): over >= 3 complete days, a variant may restart
# live only if, summed over its markets, net $ > the control's AND net per account-day > 0 after the server cost, AND its
# 10 s markout is not worse than the control's. A day with a restart is counted (the account was flat-started, as live).
set -uo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-data/mm_gates/replica}"; mkdir -p "$OUT"
SERVER="${SERVER_USD_DAY:-1.68}"
PW=$(grep -E '^PG_PASSWORD=' .env | head -1 | cut -d= -f2- | tr -d "'\"")
q() { PGPASSWORD="$PW" psql -h localhost -U rithmic_user -d rithmic -At -F $'\t' -v ON_ERROR_STOP=1 -c "$1"; }

BASE="with d as (select split_part(label,'_',2) variant, split_part(label,'_',3) market, day, pnl, funding, fees, fills, volume,
                       capture_bps, mk10_bps, flattens
                  from mm_paper_daily where label like 'rep\_%' and day < (now() at time zone 'utc')::date)"
BYVAR=$(q "$BASE
  select variant, count(distinct day), count(distinct market), round(sum(pnl)::numeric,2), round(sum(funding)::numeric,3),
         round(sum(fees)::numeric,3), sum(fills), round(sum(volume)::numeric,0),
         coalesce(round((sum(capture_bps*volume)/nullif(sum(volume),0))::numeric,2)::text,'-'),
         coalesce(round((sum(mk10_bps*volume)/nullif(sum(volume),0))::numeric,2)::text,'-'),
         sum(flattens), round((sum(pnl)/count(*))::numeric,3)
  from d group by variant order by variant") || { echo "mm_replica_report: query failed" >&2; exit 1; }
BYMKT=$(q "$BASE
  select market, variant, count(*), round(sum(pnl)::numeric,2), round(sum(funding)::numeric,3), sum(fills),
         coalesce(round((sum(mk10_bps*volume)/nullif(sum(volume),0))::numeric,2)::text,'-'), sum(case when pnl > 0 then 1 else 0 end)
  from d group by market, variant order by market, variant") || exit 1
STOPS=$(q "select label, kind, count(*) from mm_paper_events
           where label like 'rep\_%' and kind in ('start','loss_stop','total_stop','kill','reflatten')
           group by 1,2 order by 1,2") || exit 1
NOW=$(date -u +%FT%TZ)
{
  echo "# Live-replica paper accounts — $NOW"
  echo
  echo "One account per market, the live TIA rules (scripts/mm_replica.sh). Complete UTC days only. Net = marked-to-market"
  echo "P&L including maker + taker fees and funding. Server ≈ \$${SERVER}/day (public AWS prices), charged once per live start."
  echo
  echo "## By variant (summed over markets)"
  echo
  echo "| variant | days | markets | net \$ | funding \$ | fees \$ | fills | volume \$ | capture bps | 10 s markout bps | taker exits | net per account-day \$ | after server \$ |"
  echo "|---|---|---|---|---|---|---|---|---|---|---|---|---|"
  while IFS=$'\t' read -r v dd nm net fu fe fi vo ca mk fl pad; do
    [ -n "$v" ] || continue
    after=$(awk -v a="$pad" -v s="$SERVER" 'BEGIN { printf "%.3f", a - s }')
    echo "| $v | $dd | $nm | $net | $fu | $fe | $fi | $vo | $ca | $mk | $fl | $pad | $after |"
  done <<< "$BYVAR"
  echo
  echo "## By market"
  echo
  echo "| market | variant | days | net \$ | funding \$ | fills | 10 s markout bps | days > 0 |"
  echo "|---|---|---|---|---|---|---|---|"
  while IFS=$'\t' read -r m v n net fu fi mk pos; do
    [ -n "$m" ] && echo "| $m | $v | $n | $net | $fu | $fi | $mk | $pos |"
  done <<< "$BYMKT"
  echo
  echo "## Starts and stops (all time)"
  echo
  echo "| account | event | count |"
  echo "|---|---|---|"
  while IFS=$'\t' read -r l k n; do [ -n "$l" ] && echo "| $l | $k | $n |"; done <<< "$STOPS"
} > "$OUT/report.md.tmp"
mv -f "$OUT/report.md.tmp" "$OUT/report.md"
jq -Rn --arg now "$NOW" --argjson server "$SERVER" '
  [inputs | split("\t") | select(length >= 12) |
   {variant: .[0], days: (.[1]|tonumber), markets: (.[2]|tonumber), net: (.[3]|tonumber), funding: (.[4]|tonumber),
    fees: (.[5]|tonumber), fills: (.[6]|tonumber), volume: (.[7]|tonumber),
    capture_bps: (.[8]|tonumber? // null), mk10_bps: (.[9]|tonumber? // null),
    taker_exits: (.[10]|tonumber), net_per_account_day: (.[11]|tonumber)}]
  | {updated: $now, server_usd_day: $server, variants: .}' <<< "$BYVAR" > "$OUT/report.json.tmp"
mv -f "$OUT/report.json.tmp" "$OUT/report.json"
echo "$OUT/report.md"
