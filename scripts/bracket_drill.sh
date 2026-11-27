#!/usr/bin/env bash
# bracket_drill.sh (2026-11-05) — the FULL trade path on the real account with 1 MNQ, before any money goes on a new account.
# Founder: "test this end to end on the current linked account to make sure everything will work as expected then I will buy an
# account". Runs `nq_executor --drill bracket` (executor_main.cpp) as a transient unit on a drill config built from a wick-flag config
# (no trailing, no break-even — the flag exit): once the BROKER confirms the account FLAT and the warm-up replay is over, ONE market BUY
# goes through the order manager exactly like a wick_flag entry (stop and target as PRICES, 8 pts each side), then: fill → resting
# exchange stop at the exact price → target watched on every tick (market exit on the touch) or a timed flatten after 10 min →
# PASS = position closed AND the broker reports net 0. Cost: one round trip on 1 MNQ (≈ $2-5), or the stop (≈ $16 + fees).
#
#   scripts/bracket_drill.sh [base_config] [--dry]     default base config/lucid50flex_flags_gapx_config.json
#     --dry   the same run with simulated fills and no broker (rehearsal — sends nothing)
#
# Refuses: 09:25-10:35 ET on weekdays, outside CME hours (Fri 17:00 → Sun 18:00 ET, daily 17:00-18:00 ET), NO_DEPLOY present, or any
# LIVE (dry_run false) nq_executor running (two executors on one account). Never starts or restarts any other unit. Exit 0 = PASS.
set -uo pipefail
cd "$(dirname "$0")/.."; REPO="$PWD"
BASE="config/lucid50flex_flags_gapx_config.json"; DRY=0
for a in "$@"; do case "$a" in --dry) DRY=1 ;; *) BASE="$a" ;; esac; done
[[ -f "$BASE" ]] || { echo "no $BASE"; exit 2; }
hm=$((10#$(TZ=America/New_York date +%H%M))); dow=$(TZ=America/New_York date +%u)
if (( dow <= 5 && hm >= 925 && hm < 1035 )); then echo "refusing: inside 09:25-10:35 ET"; exit 2; fi
if (( (dow == 5 && hm >= 1700) || dow == 6 || (dow == 7 && hm < 1800) || (hm >= 1700 && hm < 1800) )); then
  echo "refusing: CME is closed now ($(TZ=America/New_York date '+%a %H:%M') ET)"; exit 2; fi
(( DRY )) || [[ ! -f NO_DEPLOY ]] || { echo "refusing: NO_DEPLOY present — someone else holds the account"; exit 2; }
if (( ! DRY )); then
  while read -r cfg; do
    [[ -f "$cfg" && "$(jq -r '.dry_run' "$cfg")" == "false" ]] && { echo "refusing: a LIVE executor is running ($cfg) — stop it first"; exit 2; }
  done < <(ps -eo args | grep -o '[n]q_executor --config [^ ]*' | awk '{print $3}')
fi
ACC="$(jq -r '.order_env_prefix // "?"' "$BASE") account $(jq -r '.account_id // "?"' "$BASE")"
mkdir -p data/drills; STAMP=$(date +%Y%m%d-%H%M%S)
CFG="data/drills/bracket_${STAMP}_config.json"; LOG="data/logs/bracket_drill_${STAMP}.log"
jq --argjson dry "$( (( DRY )) && echo true || echo false )" \
   '.dry_run = $dry | .account_label = "drill_bracket" | .qty = 1 | .qty_max = 1 | .wf_risk_usd = 0' "$BASE" > "$CFG"
ENVF=".env.$(basename "$BASE" _config.json)"
echo "bracket drill: $( (( DRY )) && echo DRY REHEARSAL || echo LIVE) on $ACC, 1 $(jq -r '.trade_contract' "$CFG") — log $LOG"
(( DRY )) || touch NO_DEPLOY
UNIT="nq-bracket-drill-$STAMP"
cleanup() { systemctl --user stop "$UNIT" >/dev/null 2>&1 || true; (( DRY )) || rm -f NO_DEPLOY; }
trap cleanup EXIT
systemd-run --user --unit="$UNIT" --collect -p WorkingDirectory="$REPO" \
  -p EnvironmentFile="$REPO/.env" -p EnvironmentFile="-$REPO/$ENVF" \
  -p StandardOutput="append:$REPO/$LOG" -p StandardError="append:$REPO/$LOG" \
  "$REPO/build/nq_executor" --config "$CFG" --drill bracket >/dev/null || { echo "systemd-run failed"; exit 2; }
t=0; while (( t < 1200 )); do
  grep -aqE '\[DRILL\] (PASS|bracket FAIL)' "$LOG" 2>/dev/null && break
  systemctl --user is-active --quiet "$UNIT" || break
  sleep 2; ((t += 2))
done
echo "--- drill log ---"
grep -aE '\[DRILL\]|absolute bracket|FILL entry|FILL exit|EXIT-INITIATE|Take-profit|Signal rejected|login OK|exchange confirmed FLAT|rp_code' "$LOG" | cut -c16-220 | tail -20
if grep -aq '\[DRILL\] PASS' "$LOG"; then echo "PASS"; exit 0; fi
echo "FAIL — read $LOG; if a position may be open, CHECK RTRADER AND CLOSE IT BY HAND"; exit 2
