#!/usr/bin/env bash
# mm_replica.sh <variant>_<MARKET> — one LIVE-REPLICA paper account (founder 2026-11-05: "make the tests look as much as real
# life — all ticks, expenses"). Started by deploy/mm-replica@.service (instance = <variant>_<MARKET>, e.g. ctl_TIA).
#
# Every replica is ONE live Lighter Premium account on ONE market, with the live TIA config's numbers
# (config/mm_live_tia_tokyo.json as deployed on Tokyo, 2026-11-05):
#   $14 quotes, max 1 quote of inventory, maker 0.4 bps / taker 2.8 bps (Lighter Premium, 0 LIT staked),
#   order + cancel 45 ms in exchange time (Tokyo live journal 11-04/05, 2,574 creates / 2,558 cancels: ack p50 37 ms,
#   + ~8 ms feed), jump pause 5 ticks / 4 s, min spread 5 ticks, Binance pull 500 ms / 4 bps / 1 s, requote band 3,
#   new orders ≥ 10 s apart per side, the volume quota with no credits (one create per 16 s free slot, dead-man re-arm
#   every 100 s — mm_paper --live-replica), live exits, hourly funding, stops: day −$2.50, total −$5 (halts for good),
#   position −$0.50 (= 357 bps of $14), max hold 2 h, cooldown 15 min.
# Variants (the 2026-11-05 A/B, max_improve_ticks — docs/market_making_plan.md):
#   ctl = the live setting · j0 = never improve the best price · j1 = improve by at most 1 tick · w15 = half width 15 ticks
# Label rep_<variant>_<MARKET>; scripts/mm_replica_report.sh judges them.
set -euo pipefail
cd "$(dirname "$0")/.."
inst="${1:?usage: mm_replica.sh <ctl|j0|j1|w15>_<MARKET>}"
variant="${inst%%_*}"; market="${inst#*_}"
case "$variant" in
  ctl) extra=() ;;
  j0)  extra=(--max-improve-ticks 0) ;;
  j1)  extra=(--max-improve-ticks 1) ;;
  w15) extra=(--half-width-ticks 15) ;;
  *) echo "unknown variant '$variant' (ctl|j0|j1|w15)" >&2; exit 2 ;;
esac
[[ "$market" =~ ^[A-Z0-9]+$ ]] || { echo "bad market '$market'" >&2; exit 2; }
label="rep_${variant}_${market}"
exec build/mm_paper --live-replica --label "$label" --symbols "$market" \
  --order-usd 14 --max-inv 1 --maker-fee-bps 0.4 --taker-fee-bps 2.8 \
  --latency-ms 45 --place-latency-ms 45 --cancel-latency-ms 45 \
  --pause-move-ticks 5 --pause-ms 4000 --min-spread-ticks 5 --bn-pull 500,4,1000 --requote-ticks 3 --min-place-gap-ms 10000 \
  --quota-free-gap-ms 16000 --deadman-rearm-ms 100000 \
  --daily-loss 2.5 --total-stop 5 --pos-stop-bps 357 --pos-max-hold-ms 7200000 --pos-cooldown-ms 900000 \
  --tick-rule hl --status "data/mm_paper/status_${label}.json" \
  "${extra[@]}"
