#!/usr/bin/env bash
# start_eval_bot.sh — start the Lucid evaluation flag bot before the open, once, with checks (2026-12-09).
# Founder 2026-12-09: "start the bot friday". Run by start-eval-bot.timer (Fri 2026-12-11 08:45 ET) or by hand:
#   scripts/start_eval_bot.sh [--check]
# Order: (1) the contract roll script (switches the config only when the price feed has moved), (2) refuse when the config's
# contract and the feed's month disagree, (3) --check-config, (4) the collector must be up with fresh ticks, (5) start the unit,
# (6) confirm it reads the broker, is flat and on the expected contract. Any failure: the bot is left OFF and one alert says why.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
INST=lucidpro_eval_flags; UNIT="nq-executor-local@${INST}"; CFG="config/${INST}_config.json"; LOGF="data/logs/nq_executor_${INST}.log"
NEXT=NQH7; CHECK=0; [[ "${1:-}" == "--check" ]] && CHECK=1; SLOG="data/logs/start_eval_bot.log"
set -a; . ./.env 2>/dev/null; set +a; export PGPASSWORD="${PG_PASSWORD:-}"
PSQL=(psql -X -Atq -h "${PG_HOST:-localhost}" -U "${PG_USER:-rithmic_user}" -d "${PG_DB:-rithmic}")
say() { echo "$(date -Is) $*" | tee -a "$SLOG"; }
notify() { [[ $CHECK -eq 1 ]] && return 0; command -v grid-notify >/dev/null && grid-notify "nq_executor ${INST}: $*" >/dev/null 2>&1; return 0; }
fail() { say "NOT STARTED: $*"; notify "🔴 evaluation bot NOT started: $*"; exit 1; }

hm=$((10#$(TZ=America/New_York date +%H%M)))
(( hm >= 925 && hm < 1605 )) && [[ $CHECK -eq 0 ]] && fail "inside the session (ET $hm) — start it by hand if you mean it"
systemctl --user is-active -q "$UNIT" && { say "already running"; exit 0; }

[[ $CHECK -eq 0 ]] && bash scripts/roll_live_contract.sh "$INST" "$NEXT" >>"$SLOG" 2>&1
con=$(python3 -c "import json;c=json.load(open('$CFG'));print(c['trade_contract'], c['qty'], c['dry_run'], c.get('exchange_tp', False))")
read -r contract qty dry xtp <<<"$con"
# the config's month must be the month the feed is on (the roll script's own verdict in its log, last line with 'feed month by price')
fm=$(grep -a "feed month by price" data/logs/roll_live_contract.log 2>/dev/null | tail -1 | grep -oE "by price: (old|new|unknown)" | awk '{print $3}')
rolled=0; [[ -f data/stage/roll_${INST}.json ]] && grep -q '"done": *true' data/stage/roll_${INST}.json && rolled=1
if [[ "$contract" == "$NEXT" ]]; then [[ $rolled -eq 1 || "$fm" == "new" ]] || fail "config is on $NEXT but the feed is not confirmed on that month (feed: ${fm:-unknown})"
else [[ "$fm" == "new" ]] && fail "the feed moved to $NEXT but the config is still on $contract"; fi
( set -a; . ./.env.${INST} 2>/dev/null; set +a; ./build/nq_executor --config "$CFG" --check-config >>"$SLOG" 2>&1 ) || fail "--check-config failed"
systemctl --user is-active -q rithmic-collector-local || fail "the tick collector is not running"
age=$("${PSQL[@]}" -c "select coalesce(round(extract(epoch from now()-max(ts_event))),9999) from ticks where symbol='NQ' and ts_event > now()-interval '10 min'")
(( ${age:-9999} <= 30 )) || fail "the newest NQ tick is ${age}s old"
say "checks passed: contract $contract, qty $qty, dry_run $dry, exchange_tp $xtp, newest tick ${age}s"
[[ $CHECK -eq 1 ]] && { say "CHECK only — nothing started"; exit 0; }

systemctl --user start "$UNIT"; sleep 45
if systemctl --user is-active -q "$UNIT" && tail -400 "$LOGF" | grep -aq "Trading contract: $contract" && tail -400 "$LOGF" | grep -aq "\[BROKER\] balance=.*exchange_net=0"; then
  bal=$(tail -400 "$LOGF" | grep -a "\[BROKER\] balance=" | tail -1 | grep -oE "balance=[0-9.]+" | cut -d= -f2)
  say "started: $contract × $qty, broker balance $bal, flat"
  notify "▶️ evaluation bot started for today: $contract × $qty, broker balance \$$bal, flat (dry_run $dry, exchange target $xtp)."
else
  systemctl --user stop "$UNIT"
  fail "the bot did not confirm the broker / contract / flat within 45 s — stopped again"
fi
