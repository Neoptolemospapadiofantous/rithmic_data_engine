#!/usr/bin/env bash
# mm_trade_list.sh — the daily "what should we be trading" list for the Lighter market maker (2026-11-03, founder:
# "everyday we should have a list of what we should be trading").
#
#   scripts/mm_trade_list.sh            writes data/mm_gates/trade_list/{latest.md,latest.json,<day>.md} + one Telegram line
#   MM_TL_NOTIFY=0 scripts/mm_trade_list.sh     no Telegram
#
# Rule, fixed before its data (change it = a new dated version in this header):
#   window   the last MM_TL_DAYS (7) complete UTC days of mm_paper_daily
#   copies   the paper copies that model what live can run (MM_TL_LABELS):
#              paper_tokstd100   the stack on Tokyo Standard latency, $100 quotes
#              paper_prem44inv3  the live setting on Premium latency, $11 quotes
#              paper_bn          the live pilot's twin with the Binance pull, $11 quotes
#              paper_ai8         AI / chip stock perps, the live setting without the Binance pull (from 2026-11-03)
#   TRADE    a market that, on EVERY copy that traded it in the window: net > 0, positive on ≥ 60 % of its days,
#            ≥ 3 days, ≥ 20 fills in total — and that is not among the 8 busiest Lighter markets (mm_busy_rule's
#            pre-registered skip; read from data/mm_gates/busy/activity.tsv, the latest day it holds).
#   WATCH    net > 0 on every copy but fails a count (days, fills, positive share).
#   AVOID    net < 0 on any copy.
#   rank     TRADE by the sum over copies of net per fill per $100 of quote (sizes differ by copy).
# Paper is not live: a name on TRADE is where the live engine should be pointed next, and the live engine still needs
# its own config (scripts on the Tokyo box) and the market's leverage set in the Lighter app. Read-only. Exits 0.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 0
DAYS="${MM_TL_DAYS:-7}"
LABELS="${MM_TL_LABELS:-paper_tokstd100,paper_prem44inv3,paper_bn,paper_ai8}"
OUT="${MM_TL_OUT:-$ROOT/data/mm_gates/trade_list}"
NOTIFY="${MM_TL_NOTIFY:-1}"
mkdir -p "$OUT"
PW=$(grep -E '^PG_PASSWORD=' .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"")
[ -n "$PW" ] || { echo "mm_trade_list: no PG_PASSWORD in .env"; exit 0; }
TODAY=$(date -u +%F)
IN=$(printf "'%s'," ${LABELS//,/ }); IN=${IN%,}

# quote size per copy, for net per fill per $100
SIZE_SQL="case label when 'paper_tokstd100' then 100.0 else 14.0 end"
ROWS=$(PGPASSWORD="$PW" psql -h localhost -U rithmic_user -d rithmic -At -F $'\t' -v ON_ERROR_STOP=1 -c "
  select label, market, count(*) days, count(*) filter (where pnl > 0) pos, sum(fills) fills, round(sum(pnl)::numeric, 4) net,
         round((sum(pnl) / nullif(sum(fills), 0) * 100.0 / ($SIZE_SQL))::numeric, 5) per_fill_100
  from mm_paper_daily
  where label in ($IN) and day >= date '$TODAY' - $DAYS and day < date '$TODAY'
  group by label, market order by market, label") || { echo "mm_trade_list: query failed"; exit 0; }
[ -n "$ROWS" ] || { echo "mm_trade_list: no paper rows in the window"; exit 0; }

# the 8 busiest markets on the latest day the busy-rule cache holds
BUSY=""
ACT="$ROOT/data/mm_gates/busy/activity.tsv"
if [ -s "$ACT" ]; then
    LD=$(cut -f1 "$ACT" | sort | tail -1)
    BUSY=$(awk -F'\t' -v d="$LD" '$1 == d' "$ACT" | sort -t$'\t' -k3 -gr | head -8 | cut -f2 | paste -sd, -)
fi

echo "$ROWS" | awk -F'\t' -v busy="$BUSY" -v days="$DAYS" -v today="$TODAY" -v jf="$OUT/latest.json" '
  BEGIN { n = split(busy, b, ","); for (i = 1; i <= n; i++) isbusy[b[i]] = 1 }
  { m = $2; mk[m] = 1; cnt[m]++; det[m] = det[m] sprintf("%s %s$ %d/%dd %df; ", $1, $6, $4, $3, $5)
    if ($6 + 0 < 0) neg[m] = 1
    if ($3 < 3 || $5 < 20 || $4 < 0.6 * $3) weak[m] = 1
    score[m] += $7; net[m] += $6 }
  END {
    for (m in mk) cls[m] = neg[m] ? "AVOID" : (weak[m] ? "WATCH" : (isbusy[m] ? "BUSY" : "TRADE"))
    printf "# What to trade — Lighter market maker, %s\n\n", today
    printf "Paper, last %d complete UTC days. TRADE = net > 0, positive on >= 60 %% of days, >= 3 days and >= 20 fills on every paper copy that traded it, and not one of the 8 busiest markets (%s). Ranked by net per fill per $100 summed over copies.\n\n", days, busy == "" ? "unknown" : busy
    for (c = 1; c <= 4; c++) {
      k = c == 1 ? "TRADE" : c == 2 ? "WATCH" : c == 3 ? "BUSY" : "AVOID"
      printf "## %s\n\n| market | score | net $ (all copies) | per copy |\n|---|---|---|---|\n", k
      # selection sort by score
      delete ord; o = 0; for (m in mk) if (cls[m] == k) ord[++o] = m
      for (i = 1; i <= o; i++) for (j = i + 1; j <= o; j++) if (score[ord[j]] > score[ord[i]]) { t = ord[i]; ord[i] = ord[j]; ord[j] = t }
      for (i = 1; i <= o; i++) printf "| %s | %.4f | %.2f | %s |\n", ord[i], score[ord[i]], net[ord[i]], det[ord[i]]
      if (o == 0) printf "| — | | | |\n"
      printf "\n"
      if (k == "TRADE") { top = ""; for (i = 1; i <= o && i <= 5; i++) top = top (i > 1 ? ", " : "") ord[i]; ntr = o }
    }
    printf "{\"day\":\"%s\",\"trade\":[", today > jf
    first = 1; for (m in mk) if (cls[m] == "TRADE") { printf "%s{\"market\":\"%s\",\"score\":%.5f,\"net\":%.4f}", first ? "" : ",", m, score[m], net[m] > jf; first = 0 }
    printf "],\"busy\":\"%s\"}\n", busy > jf
    printf "TRADE %d: %s\n", ntr, top > "/dev/stderr"
  }' > "$OUT/latest.md" 2> "$OUT/line.txt"
cp "$OUT/latest.md" "$OUT/$TODAY.md"
LINE="MM what-to-trade $TODAY — $(cat "$OUT/line.txt")"
echo "$LINE"
if [ "$NOTIFY" = 1 ] && command -v grid-notify >/dev/null 2>&1; then grid-notify "$LINE" >/dev/null 2>&1 || true; fi
exit 0
