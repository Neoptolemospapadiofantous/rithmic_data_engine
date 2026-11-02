#!/usr/bin/env bash
# mm_twins.sh — the forward validation of the STACK (2026-10-30 findings: $11 · microprice fair · HL guard hold 1.5 s · 5 s pause ·
# 0.5-tick lean; +7.7 bps on the one judged day, 41 looks taken on it) on the paper twins that run it on live Lighter days:
#   paper_stack11  the stack at $11 from this box (what live would do with the stack today)
#   paper_prem100  stack + modify at $100 on Premium latency (15/15 ms, maker 0.4 bps), the 44 screened markets
#   paper_tokstd100  stack + modify at $100 on Standard latency from Tokyo (210/210 ms, maker 0, 300 tx/min = 5 accounts)
#   paper_premlow60 / _premlow20  low-message Premium: AVAX,DOGE,SUI, new orders ≥ 60 / 20 s apart per side, free 15 ms cancels, 0.4 bps
#   paper_prem44 / _prem44rg  the live setting on Premium, 57 markets; the twin adds the regime gate (≤ 20 trades/min, ≥ 2 bps)
#   paper_prem44inv3  the same with max 3 quotes of inventory (A/B vs paper_prem44; adopt rule in its unit file)
#   paper_prem400  the same at $400 — the $1–2k/month hypothesis
#   paper_opt / paper_bn  the live setting and its Binance-pull twin, for scale
# READ-ONLY (Postgres). Rule, written before the data (docs/market_making_plan.md §8, 2026-10-30): a twin is judged after 20
# complete UTC days — PASS = net > 0 AND positive on ≥ 55 % of its days; FAIL otherwise; COUNTING before that. The first
# day is partial and counts like any other. Day P&L as mm_ab.sh: the sum over the day's runs of each run's last '_total'
# minute equity (mark-to-market since the roll / the run start), quote fills only, bps = P&L / filled volume.
#
#   scripts/mm_twins.sh [--from ISO] [--labels a,b,c] [--json] [--notify] [--out DIR]
set -euo pipefail
cd "$(dirname "$0")/.."
FROM=2026-10-30T20:30:00Z LABELS=paper_stack11,paper_prem100,paper_prem400,paper_tokstd100,paper_premlow60,paper_premlow20,paper_prem44,paper_prem44rg,paper_prem44inv3,paper_ext_stack,paper_ext,paper_opt,paper_bn JSON=0 NOTIFY=0 OUT=data/mm_gates
while [ $# -gt 0 ]; do
    case "$1" in
        --from) FROM=$2; shift 2 ;;
        --labels) LABELS=$2; shift 2 ;;
        --json) JSON=1; shift ;;
        --notify) NOTIFY=1; shift ;;
        --out) OUT=$2; shift 2 ;;
        *) echo "usage: mm_twins.sh [--from ISO] [--labels a,b] [--json] [--notify] [--out DIR]" >&2; exit 2 ;;
    esac
done
[[ "$LABELS" =~ ^[a-z0-9_,]+$ ]] || { echo "bad --labels" >&2; exit 2; }
[[ "$FROM" =~ ^[0-9T:.Z+-]+$ ]] || { echo "bad --from" >&2; exit 2; }
IN=$(echo "$LABELS" | sed "s/[^,]*/'&'/g")
PW=$(grep -E '^PG_PASSWORD=' .env | head -1 | cut -d= -f2- | tr -d "'\"")
q() { PGPASSWORD="$PW" psql -h localhost -U rithmic_user -d rithmic -At -v ON_ERROR_STOP=1 -c "$1"; }

ROWS=$(q "
  with starts as (select label, ts from mm_paper_events where label in ($IN) and kind = 'start'),
       eq as (select e.label, e.ts, e.equity,
                     (select max(s.ts) from starts s where s.label = e.label and s.ts <= e.ts) run_start
              from mm_paper_equity e
              where e.label in ($IN) and e.market = '_total' and e.ts >= '$FROM'::timestamptz),
       last as (select distinct on (label, day, run_start) label, (ts at time zone 'UTC')::date as day, run_start, equity
                from eq order by label, day, run_start, ts desc),
       pnl as (select label, day, sum(equity) pnl, count(*) runs from last group by 1, 2),
       fl as (select label, (ts at time zone 'UTC')::date as day, count(*) fills, sum(price * qty) vol
              from mm_paper_fills where label in ($IN) and not taker and ts >= '$FROM'::timestamptz group by 1, 2)
  select coalesce(json_agg(json_build_object('label', p.label, 'day', p.day, 'pnl', p.pnl, 'runs', p.runs,
                                             'fills', coalesce(f.fills, 0), 'vol', coalesce(f.vol, 0)) order by p.day, p.label), '[]')
  from pnl p left join fl f using (label, day);")

TODAY=$(date -u +%F)
RESULT=$(echo "$ROWS" | jq -c --arg from "$FROM" --arg today "$TODAY" --arg labels "$LABELS" '
  ($labels | split(",")) as $L
  | . as $rows
  | {generated: (now | todate), from: $from, rule: "20 complete UTC days; PASS = net > 0 and positive days >= 55 %", twins:
      [ $L[] as $l
        | ($rows | map(select(.label == $l))) as $r
        | ($r | map(select(.day < $today))) as $done
        | ($done | length) as $n
        | ($r | map(.pnl) | add // 0) as $net
        | ($r | map(.vol) | add // 0) as $vol
        | ($done | map(select(.pnl > 0)) | length) as $pos
        | { label: $l, days_total: ($r | length), days_complete: $n, net_usd: ($net * 100 | round / 100),
            fills: ($r | map(.fills) | add // 0), volume_usd: ($vol | round),
            net_bps: (if $vol > 0 then ($net / $vol * 1e4 * 100 | round / 100) else null end),
            positive_days: $pos, positive_share: (if $n > 0 then ($pos / $n * 100 | round / 100) else null end),
            mean_day_usd: (if $n > 0 then (($done | map(.pnl) | add) / $n * 100 | round / 100) else null end),
            worst_day_usd: (if $n > 0 then ($done | map(.pnl) | min * 100 | round / 100) else null end),
            today_usd: (($r | map(select(.day == $today)) | .[0].pnl // null) as $t | if $t == null then null else ($t * 100 | round / 100) end),
            verdict: (if $n < 20 then "COUNTING \($n)/20" elif $net > 0 and ($pos / $n) >= 0.55 then "PASS" else "FAIL" end),
            days: $r } ] }')

mkdir -p "$OUT"
echo "$RESULT" | jq . > "$OUT/twins.json.tmp" && mv "$OUT/twins.json.tmp" "$OUT/twins.json"
{
  echo "# Paper twins of the stack — $(date -u +'%Y-%m-%dT%H:%M:%SZ') (from $FROM)"; echo
  echo "| twin | days (complete) | net \$ | net bps | fills | volume \$ | +days | mean day | worst day | today | verdict |"
  echo "|---|---|---|---|---|---|---|---|---|---|---|"
  echo "$RESULT" | jq -r '.twins[] | "| \(.label) | \(.days_total) (\(.days_complete)) | \(.net_usd) | \(.net_bps // "—") | \(.fills) | \(.volume_usd) | \(.positive_days)/\(.days_complete) | \(.mean_day_usd // "—") | \(.worst_day_usd // "—") | \(.today_usd // "—") | \(.verdict) |"'
} > "$OUT/twins.md"
LINE=$(echo "$RESULT" | jq -r '"MM twins: " + ([.twins[] | "\(.label) \(.net_usd)$ \(.net_bps // "—")bps \(.verdict)"] | join(" · "))')
[ "$JSON" = 1 ] && echo "$RESULT" | jq . || echo "$LINE"
if [ "$NOTIFY" = 1 ] && command -v grid-notify >/dev/null 2>&1; then grid-notify "$LINE" >/dev/null 2>&1 || true; fi
