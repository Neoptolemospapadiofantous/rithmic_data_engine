#!/usr/bin/env bash
# mm_market_scan.sh — which Lighter markets suit the stack (tiny post-only quotes ±5 ticks, HL guard, Binance pull): every
# active perp from the public API, screened on five rules — ≥ $300k/day traded, 0.5–20 trades/min (a busy tape loses in every
# period), 5 ticks < 10 bps of price, current spread ≥ 4 ticks, listed on Hyperliquid (the guard's reference). One book
# snapshot per market (~1 request/s, 4 min), so the spread column is noisy — the archive ranks markets properly over days.
# READ-ONLY, public endpoints only. Writes $OUT/markets.json + markets.md (default data/mm_scan). 2026-10-30.
set -uo pipefail
cd "$(dirname "$0")/.."
OUT=${MM_SCAN_OUT:-data/mm_scan}; mkdir -p "$OUT"
L=https://mainnet.zklighter.elliot.ai/api/v1
UA="rithmic-engine-scan/1 (research)"
DET=$(curl -s -m 20 -A "$UA" "$L/orderBookDetails") || { echo "orderBookDetails failed" >&2; exit 1; }
HL=$(curl -s -m 20 -A "$UA" -H 'Content-Type: application/json' -d '{"type":"meta"}' https://api.hyperliquid.xyz/info | jq -c '[.universe[].name]') || HL='[]'
BN=$(curl -s -m 20 -A "$UA" https://fapi.binance.com/fapi/v1/exchangeInfo | jq -c '[.symbols[] | select(.contractType == "PERPETUAL" and .status == "TRADING") | .symbol]' 2>/dev/null) || BN='[]'
TMP=$(mktemp)
echo "$DET" | jq -c '.order_book_details[] | select(.market_type == "perp" and .status == "active" and (.is_frozen | not))
  | {symbol, market_id, price: ((.last_trade_price // .mark_price // 0) | tonumber), pd: (.price_decimals | tonumber),
     min_quote_usd: ((.min_quote_amount // "0") | tonumber), daily_volume_usd: ((.daily_quote_token_volume // 0) | tonumber),
     daily_trades: ((.daily_trades_count // 0) | tonumber), imf: ((.default_initial_margin_fraction // 10000) | tonumber)}
  | select(.price > 0)' | while read -r m; do
    id=$(echo "$m" | jq -r .market_id)
    ob=$(curl -s -m 15 -A "$UA" "$L/orderBookOrders?market_id=$id&limit=5" 2>/dev/null)
    echo "$m" | jq -c --argjson ob "${ob:-null}" '
      . as $m | (if $ob != null and ($ob.bids | length) > 0 and ($ob.asks | length) > 0 then
          (($ob.bids[0].price | tonumber)) as $bb | (($ob.asks[0].price | tonumber)) as $ba
          | {bb: $bb, ba: $ba, top5_bid_usd: (([$ob.bids[0:5][] | (.remaining_base_amount | tonumber)] | add) * $bb)}
        else {bb: null, ba: null, top5_bid_usd: null} end) as $b
      | (pow(10; -$m.pd)) as $tick
      | $m + {tick: $tick, tick_bps: ($tick / $m.price * 1e4), spread_bps: (if $b.bb then (($b.ba - $b.bb) / (($b.ba + $b.bb) / 2) * 1e4) else null end),
              spread_ticks: (if $b.bb then (($b.ba - $b.bb) / $tick) else null end), top5_bid_usd: $b.top5_bid_usd,
              trades_per_min: ($m.daily_trades / 1440), max_leverage: (10000 / $m.imf)}' >> "$TMP"
    sleep 0.8
done
jq -s --argjson hl "$HL" --argjson bn "$BN" --arg at "$(date -u +'%Y-%m-%dT%H:%M:%SZ')" '
  map(. + {hl: (.symbol as $s | $hl | index($s) != null), binance: ((.symbol + "USDT") as $s | $bn | index($s) != null)})
  | map(. + {fails: ([ (if .daily_volume_usd < 300000 then "volume" else empty end),
                       (if .trades_per_min < 0.5 or .trades_per_min > 20 then "tape" else empty end),
                       (if .tick_bps * 5 > 10 then "tick" else empty end),
                       (if (.spread_ticks // 0) < 4 then "spread" else empty end),
                       (if .hl | not then "hl_guard" else empty end) ])})
  | map(. + {fit: (5 - (.fails | length))})
  | sort_by(-.fit, -(.spread_bps // 0), -.daily_volume_usd)
  | {scanned_at: $at, markets: .}' "$TMP" > "$OUT/markets.json.tmp" && mv "$OUT/markets.json.tmp" "$OUT/markets.json"
rm -f "$TMP"
{
  echo "# Lighter market scan — $(jq -r '.markets | length' "$OUT/markets.json") active perps — $(date -u +'%Y-%m-%d %H:%M') UTC"; echo
  echo "| fit | symbol | price | tick bps | spread bps | spread ticks | trades/min | \$ vol/day | top5 bid \$ | HL | Binance | lev | fails |"
  echo "|---|---|---|---|---|---|---|---|---|---|---|---|---|"
  jq -r '.markets[] | "| \(.fit)/5 | \(.symbol) | \(.price) | \(.tick_bps * 100 | round / 100) | \(if .spread_bps then (.spread_bps * 100 | round / 100) else "—" end) | \(if .spread_ticks then (.spread_ticks | round) else "—" end) | \(.trades_per_min * 100 | round / 100) | \(.daily_volume_usd | round) | \(if .top5_bid_usd then (.top5_bid_usd | round) else "—" end) | \(if .hl then "y" else "-" end) | \(if .binance then "y" else "-" end) | \(.max_leverage) | \(.fails | join(",")) |"' "$OUT/markets.json"
} > "$OUT/markets.md"
echo "scan: $(jq -r '[.markets[] | select(.fit == 5)] | length' "$OUT/markets.json") markets fit 5/5, $(jq -r '[.markets[] | select(.fit == 4)] | length' "$OUT/markets.json") fit 4/5 → $OUT/markets.md"
