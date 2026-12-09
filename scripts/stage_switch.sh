#!/usr/bin/env bash
# stage_switch.sh — the evaluation → funded switch of the 2026-11-27 plan (docs/golive_plan_2026-12.md "The plan — 2026-11-27").
#
# One Lucid Pro 50K at a time. Two executor instances, never both running:
#   evaluation  nq-executor-local@lucidpro_eval_flags     config/lucidpro_eval_flags_config.json    NY flags, 1 NQ a flag since 2026-12-09 (was 2 NQ)
#   funded      nq-executor-local@lucidpro_funded_flags   config/lucidpro_funded_flags_config.json  NY flags, 1 MNQ a flag
# A funded account is a NEW account at the firm, so the switch is "stop the evaluation unit → the founder supplies the funded
# account id → start the funded unit". This script keeps the stage, watches the account's closed result against the firm's
# numbers, stops the running unit when the stage is over, and tells the founder (grid-notify → Telegram).
#
#   scripts/stage_switch.sh status                      stage, closed result since the stage began, room, distance to the target
#   scripts/stage_switch.sh watch [--quiet]             the timer's entry (deploy/stage-switch-watch.timer): acts on PASS / FAIL / BREACH
#   scripts/stage_switch.sh start-eval --yes            begin a NEW evaluation today (archives the old stage, starts the eval unit)
#   scripts/stage_switch.sh to-funded --account ID --yes   after a PASS: write the funded account id, validate, start the funded unit
#   scripts/stage_switch.sh set-login --prefix P --account ID   point BOTH configs at a firm login (order_env_prefix / account_id), re-validated;
#                                                       never touches dry_run
#   scripts/stage_switch.sh stop --yes                  stop whichever unit runs and mark the stage STOPPED
#   scripts/stage_switch.sh selftest                    the decision logic on fixed cases, no database, no systemd
#
# Rules it follows:
# - It never flips dry_run and never edits a rule. Config edits are new file + mv, then `nq_executor --config X --check-config`.
# - Starting a unit is refused on weekdays 09:25–16:05 ET (start before the session). Stopping is always allowed: a stage that is
#   over must not keep trading — but while a position is open the watch waits (SIGTERM would flatten it) unless the stage FAILED.
# - auto_stop: when true (default while the configs are dry_run) the watch stops the unit itself; when false it only alerts.
#   For a LIVE account set it deliberately:  start-eval --yes --auto-stop  (the founder's call, recorded in the state file).
# - Result = live_trades.pnl_usd of this stage's account label (and its "_dry" twin) with entry_time ≥ the stage start, closed trades
#   only. The max-loss level trails the END-OF-DAY cumulative result by $2,000 and stops rising at start + $100, as the firm's does.
#   The broker's own balance is the truth: when live, compare `status` with the Lucid dashboard every day.
# State: data/stage/lucidpro_flags.json (+ history.jsonl). Log: data/logs/stage_switch.log.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
BOOK="lucidpro_flags"; EVAL="lucidpro_eval_flags"; FUND="lucidpro_funded_flags"
# TARGET is $3,200, not Lucid's $3,000 (2026-12-08): the broker balance sat $120.50 below our own closed-trade sum (fees our rows do
# not carry), so a pass judged at $3,000 of our sum could leave the broker short. Same number as wf_pass_usd in the eval config.
TARGET=3200; ROOM=2000; LOCK=100; BUFFER=2100; MIN_PAY=500
SDIR="${STAGE_DIR:-data/stage}"; STATE="$SDIR/$BOOK.json"; HIST="$SDIR/history.jsonl"; LOG="data/logs/stage_switch.log"
SIM="${STAGE_SIM:-0}"            # selftest: no psql, no systemctl, no notify
mkdir -p "$SDIR" data/logs
say() { echo "$*"; [[ "$SIM" == 1 ]] || echo "[$(date -u +%FT%TZ)] $*" >> "$LOG"; }
notify() { [[ "$SIM" == 1 || -n "${STAGE_QUIET:-}" ]] && return 0
           for b in "$HOME/.local/bin/grid-notify" "$HOME/.config/ecosystem/bin/grid-notify"; do [[ -x "$b" ]] && { "$b" "$1" >/dev/null 2>&1 || true; return 0; }; done; }
env_get() { grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" || true; }   # .env has shell metacharacters: never source it
psql_q() { PGPASSWORD="$(env_get PG_PASSWORD)" psql -X -q -At -F'|' -h "$(env_get PG_HOST | sed 's/^$/127.0.0.1/')" -U "$(env_get PG_USER | sed 's/^$/rithmic_user/')" \
             -d "$(env_get PG_DB | sed 's/^$/rithmic/')" -v ON_ERROR_STOP=1 -c "$1"; }
jget() { python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); v=d.get(sys.argv[2],""); print("true" if v is True else "false" if v is False else v)' "$STATE" "$1" 2>/dev/null; }
jset() { python3 - "$STATE" "$@" <<'PY'
import json, os, sys
p = sys.argv[1]; d = json.load(open(p)) if os.path.exists(p) else {}
for kv in sys.argv[2:]:
    k, v = kv.split('=', 1); d[k] = True if v == 'true' else False if v == 'false' else v
json.dump(d, open(p + '.new', 'w'), indent=1); os.replace(p + '.new', p)
PY
}
unit_of() { [[ "$1" == funded ]] && echo "$FUND" || echo "$EVAL"; }
unit_active() { [[ "$SIM" == 1 ]] && { [[ "${SIM_ACTIVE:-1}" == 1 ]]; return; }; systemctl --user is-active --quiet "nq-executor-local@$1"; }
unit_ctl() { [[ "$SIM" == 1 ]] && { echo "  (sim) systemctl --user $1 nq-executor-local@$2"; return 0; }; systemctl --user "$1" "nq-executor-local@$2"; }
in_session() { [[ "$SIM" == 1 ]] && { [[ "${SIM_SESSION:-0}" == 1 ]]; return; }; local dow hm; dow=$(TZ=America/New_York date +%u); hm=$((10#$(TZ=America/New_York date +%H%M))); [[ "$dow" -le 5 && "$hm" -ge 925 && "$hm" -lt 1605 ]]; }
is_dry() { python3 -c 'import json,sys; print("true" if json.load(open(sys.argv[1])).get("dry_run", True) else "false")' "config/${1}_config.json"; }

# closed result per ET day since the stage began → "YYYY-MM-DD|usd" lines, oldest first
day_rows() {
  [[ "$SIM" == 1 ]] && { printf '%s\n' ${SIM_DAYS:-}; return 0; }
  local lab since; lab=$(unit_of "$(jget stage)"); since=$(jget since)
  psql_q "SELECT (entry_time AT TIME ZONE 'America/New_York')::date, round(sum(pnl_usd)::numeric, 2) FROM live_trades
          WHERE account_label IN ('$lab', '${lab}_dry') AND exit_time IS NOT NULL AND entry_time >= '$since'::date GROUP BY 1 ORDER BY 1"
}
open_pos() {   # 1 when the stage's executor holds a position
  [[ "$SIM" == 1 ]] && { echo "${SIM_OPEN:-0}"; return 0; }
  local lab; lab=$(unit_of "$(jget stage)")
  local n; n=$(psql_q "SELECT count(*) FROM live_position WHERE account_label IN ('$lab', '${lab}_dry') AND state NOT IN ('FLAT', 'IDLE', '') AND last_updated > now() - interval '10 minutes'" 2>/dev/null || echo 0)
  [[ "${n:-0}" -gt 0 ]] && echo 1 || echo 0
}
# balance, max-loss level and the verdict for the stage, from the day rows:  bal|floor|peak|days|best_day|verdict
assess() {
  day_rows | python3 -c '
import sys
stage, target, room, lock, buf, minpay = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
bal = 0.0; floor = -room; peak = 0.0; best = 0.0; n = 0; verdict = "RUNNING"
for line in sys.stdin:
    line = line.strip()
    if "|" not in line: continue
    u = float(line.split("|")[1]); bal += u; n += 1; best = max(best, u); peak = max(peak, bal)
    if bal <= floor: verdict = "FAILED" if stage == "eval" else "BREACHED"; break
    if stage == "eval" and bal >= target: verdict = "PASSED"; break
    floor = max(floor, min(bal - room, lock))          # end-of-day trail, locks at start + lock
if verdict == "RUNNING" and stage == "funded" and bal > buf and bal - buf >= minpay and best <= 0.40 * bal: verdict = "PAYOUT_READY"
print(f"{bal:.2f}|{floor:.2f}|{peak:.2f}|{n}|{best:.2f}|{verdict}")' "$(jget stage)" "$TARGET" "$ROOM" "$LOCK" "$BUFFER" "$MIN_PAY"
}
check_cfg() { [[ "$SIM" == 1 ]] && return 0; build/nq_executor --config "config/${1}_config.json" --check-config 2>&1 | grep -q -- '--check-config OK'; }

cmd_status() {
  [[ -f "$STATE" ]] || { echo "no stage yet — scripts/stage_switch.sh start-eval --yes"; return 0; }
  local st; st=$(jget stage); IFS='|' read -r bal floor peak days best verdict < <(assess)
  local u; u=$(unit_of "$st"); local act="stopped"; unit_active "$u" && act="running"
  echo "stage: $st (since $(jget since)) · unit $u $act · dry_run $(is_dry "$u") · auto_stop $(jget auto_stop) · status $(jget status)"
  echo "closed result: \$$bal over $days trading day(s) · best day \$$best · max-loss level at \$$floor (room \$$(python3 -c "print(f'{$bal - $floor:.2f}')"))"
  if [[ "$st" == eval ]]; then echo "to the \$$TARGET target: \$$(python3 -c "print(f'{$TARGET - $bal:.2f}')") · verdict now: $verdict"
  else echo "withdrawable above the \$$BUFFER buffer: \$$(python3 -c "print(f'{max(0.0, $bal - $BUFFER):.2f}')") · verdict now: $verdict (the 40 % best-day rule is checked on the whole stage here, not per payout cycle — confirm on the Lucid dashboard)"; fi
}

cmd_watch() {
  [[ -f "$STATE" ]] || return 0
  local st status; st=$(jget stage); status=$(jget status)
  [[ "$status" == RUNNING || "$status" == PAYOUT_READY ]] || return 0          # PASSED / FAILED / BREACHED / STOPPED: already handled, the founder acts next
  IFS='|' read -r bal floor peak days best verdict < <(assess)
  local u; u=$(unit_of "$st")
  case "$verdict" in
    RUNNING) [[ "$status" == PAYOUT_READY ]] && jset status=RUNNING; return 0 ;;
    PAYOUT_READY)
      [[ "$status" == PAYOUT_READY ]] && return 0
      jset status=PAYOUT_READY; say "funded: payout rules look met — closed result \$$bal, \$$(python3 -c "print(f'{$bal - $BUFFER:.0f}')") above the buffer"
      notify "💰 $BOOK funded: payout rules look met (closed result \$$bal). Check the Lucid dashboard and request the payout." ; return 0 ;;
  esac
  # PASSED / FAILED / BREACHED — the stage is over
  local word="$verdict" stopnow=1
  if [[ "$verdict" == PASSED && "$(open_pos)" == 1 ]]; then stopnow=0; fi       # let an open winner finish; a failed stage stops at once
  if [[ "$stopnow" == 0 ]]; then say "$st $word (closed result \$$bal) but a position is open — waiting for it to close"; return 0; fi
  jset status="$word" ended="$(TZ=America/New_York date +%F)" final_usd="$bal"
  echo "{\"ts\":\"$(date -u +%FT%TZ)\",\"book\":\"$BOOK\",\"stage\":\"$st\",\"since\":\"$(jget since)\",\"result\":\"$word\",\"usd\":$bal,\"days\":$days}" >> "$HIST"
  if [[ "$(jget auto_stop)" == true ]]; then
    if unit_active "$u"; then unit_ctl stop "$u" && say "$st $word (closed result \$$bal over $days day(s)) — stopped nq-executor-local@$u"; else say "$st $word (closed result \$$bal) — unit already stopped"; fi
  else say "$st $word (closed result \$$bal over $days day(s)) — auto_stop is off: the unit is NOT stopped, stop it by hand"; fi
  case "$word" in
    PASSED)   notify "✅ $BOOK evaluation PASSED: closed result \$$bal in $days day(s). The evaluation unit is $([[ "$(jget auto_stop)" == true ]] && echo stopped || echo STILL RUNNING — stop it). When Lucid issues the funded account: scripts/stage_switch.sh to-funded --account <id> --yes" ;;
    FAILED)   notify "❌ $BOOK evaluation FAILED: closed result \$$bal reached the max-loss level \$$floor. Unit $([[ "$(jget auto_stop)" == true ]] && echo stopped || echo STILL RUNNING — stop it). Next: buy an evaluation, then scripts/stage_switch.sh start-eval --yes" ;;
    BREACHED) notify "❌ $BOOK funded account BREACHED: closed result \$$bal reached the max-loss level \$$floor. Unit $([[ "$(jget auto_stop)" == true ]] && echo stopped || echo STILL RUNNING — stop it). Next: a new evaluation, then scripts/stage_switch.sh start-eval --yes" ;;
  esac
}

start_unit() {   # $1 = instance
  in_session && { echo "refused: weekday 09:25–16:05 ET — start a stage before the session"; return 3; }
  [[ -f NO_DEPLOY ]] && { echo "refused: NO_DEPLOY lockfile present"; return 3; }
  check_cfg "$1" || { echo "config/${1}_config.json failed nq_executor --check-config — nothing started"; return 2; }
  local other; [[ "$1" == "$EVAL" ]] && other="$FUND" || other="$EVAL"
  if unit_active "$other" && [[ "${SIM_OTHER_ACTIVE:-0}" == 1 || "$SIM" != 1 ]]; then unit_ctl stop "$other" || return 2; say "stopped nq-executor-local@$other (one stage at a time)"; fi
  unit_ctl start "$1" || { echo "could not start nq-executor-local@$1"; return 2; }
}

cmd_start_eval() {
  [[ "${YES:-0}" == 1 ]] || { echo "start-eval begins a NEW evaluation from zero today. Re-run with --yes."; return 2; }
  # every refusal comes BEFORE the stage file is touched: a refused start must leave the current stage exactly as it was
  in_session && { echo "refused: weekday 09:25–16:05 ET — start a stage before the session"; return 3; }
  [[ -f NO_DEPLOY ]] && { echo "refused: NO_DEPLOY lockfile present"; return 3; }
  check_cfg "$EVAL" || { echo "config/${EVAL}_config.json failed nq_executor --check-config — nothing changed"; return 2; }
  [[ -f "$STATE" ]] && { cp "$STATE" "$SDIR/$BOOK.$(date -u +%Y%m%dT%H%M%SZ).json"; }
  local auto; auto=$(is_dry "$EVAL"); [[ "${AUTO_STOP:-}" == 1 ]] && auto=true
  rm -f "$STATE.new"; echo '{}' > "$STATE"
  jset stage=eval since="$(TZ=America/New_York date +%F)" status=RUNNING auto_stop="$auto" account="$(python3 -c 'import json; print(json.load(open("config/'"$EVAL"'_config.json")).get("account_id",""))')"
  # a new evaluation = a new cycle: the engine's pass exit (wf_pass_usd) counts closed profit from this moment, not an earlier attempt's
  python3 - "config/${EVAL}_config.json" <<'PY' || { echo "could not write cycle_start_epoch — nothing started"; jset status=STOPPED; return 2; }
import json, sys, collections, time, os
p = sys.argv[1]; c = json.load(open(p), object_pairs_hook=collections.OrderedDict)
c["cycle_start_epoch"] = int(time.time())
json.dump(c, open(p + ".new", "w"), indent=2, ensure_ascii=False); os.replace(p + ".new", p)
PY
  check_cfg "$EVAL" || { echo "config/${EVAL}_config.json failed --check-config after the cycle start was written"; jset status=STOPPED; return 2; }
  start_unit "$EVAL" || { jset status=STOPPED; return 2; }
  say "evaluation started: nq-executor-local@$EVAL (dry_run $(is_dry "$EVAL"), auto_stop $auto), target +\$$TARGET, max loss \$$ROOM"
  notify "▶️ $BOOK evaluation started (dry_run $(is_dry "$EVAL")): NY flags, target +\$$TARGET."
}

write_cfg() {    # $1 instance, then key=value pairs (strings) — new file + mv, validated; the old file is kept as .bak-<stamp>
  local f="config/${1}_config.json"; shift
  python3 - "$f" "$@" <<'PY' || return 2
import json, sys, collections, shutil, time
p = sys.argv[1]; c = json.load(open(p), object_pairs_hook=collections.OrderedDict)
if any(kv.split('=', 1)[0] == 'dry_run' for kv in sys.argv[2:]): sys.exit('this script never changes dry_run')
shutil.copy(p, p + '.bak-' + time.strftime('%Y%m%dT%H%M%S'))
for kv in sys.argv[2:]:
    k, v = kv.split('=', 1); c[k] = v
json.dump(c, open(p + '.new', 'w'), indent=2, ensure_ascii=False)
PY
  mv "$f.new" "$f"
}

cmd_to_funded() {
  [[ -n "${ACCOUNT:-}" ]] || { echo "to-funded needs --account <the funded account id Lucid issued>"; return 2; }
  [[ "${YES:-0}" == 1 ]] || { echo "to-funded writes account $ACCOUNT into config/${FUND}_config.json and starts the funded unit. Re-run with --yes."; return 2; }
  [[ -f "$STATE" && "$(jget stage)" == eval && "$(jget status)" == PASSED ]] || { echo "refused: the evaluation stage is not marked PASSED (status: $(jget status 2>/dev/null || echo none)). Use 'status' to see why."; return 2; }
  in_session && { echo "refused: weekday 09:25–16:05 ET — switch before the session"; return 3; }
  unit_active "$EVAL" && { unit_ctl stop "$EVAL" || return 2; say "stopped nq-executor-local@$EVAL"; }
  if [[ "$SIM" != 1 ]]; then write_cfg "$FUND" "account_id=$ACCOUNT" || return 2; check_cfg "$FUND" || { echo "funded config failed --check-config after the edit — restore the .bak file; nothing started"; return 2; }; fi
  cp "$STATE" "$SDIR/$BOOK.eval-passed.$(date -u +%Y%m%dT%H%M%SZ).json" 2>/dev/null || true
  local auto; auto=$(is_dry "$FUND"); [[ "${AUTO_STOP:-}" == 1 ]] && auto=true
  jset stage=funded since="$(TZ=America/New_York date +%F)" status=RUNNING auto_stop="$auto" account="$ACCOUNT"
  start_unit "$FUND" || { jset status=STOPPED; return 2; }
  say "funded stage started: nq-executor-local@$FUND, account $ACCOUNT (dry_run $(is_dry "$FUND"), auto_stop $auto), 1 MNQ a flag"
  notify "▶️ $BOOK FUNDED stage started (dry_run $(is_dry "$FUND")): flags at 1 MNQ, account $ACCOUNT. The other funded legs are not on this account by bot."
}

cmd_set_login() {
  [[ -n "${PREFIX:-}" && -n "${ACCOUNT:-}" ]] || { echo "set-login needs --prefix <ENV prefix, e.g. RITHMIC_LUCID> and --account <id>"; return 2; }
  [[ -n "$(env_get "${PREFIX}_USER")" || -n "$(grep -E "^${PREFIX}_USER=" .env.* 2>/dev/null | head -1)" ]] || { echo "refused: ${PREFIX}_USER is not in the env files — the founder adds the login first"; return 2; }
  for u in "$EVAL" "$FUND"; do
    unit_active "$u" && { echo "refused: nq-executor-local@$u is running — stop it first"; return 2; }
  done
  for u in "$EVAL" "$FUND"; do write_cfg "$u" "order_env_prefix=$PREFIX" "account_id=$ACCOUNT" || return 2; check_cfg "$u" || { echo "$u failed --check-config after the edit — restore its .bak file"; return 2; }; done
  say "login set on both stage configs: order_env_prefix=$PREFIX account_id=$ACCOUNT (dry_run untouched: eval $(is_dry "$EVAL"), funded $(is_dry "$FUND"))"
}

cmd_stop() {
  [[ "${YES:-0}" == 1 ]] || { echo "stop ends the running stage's unit. Re-run with --yes."; return 2; }
  for u in "$EVAL" "$FUND"; do unit_active "$u" && { unit_ctl stop "$u"; say "stopped nq-executor-local@$u on request"; }; done
  [[ -f "$STATE" ]] && jset status=STOPPED
}

cmd_selftest() {
  local T; T=$(mktemp -d); local fail=0
  t() {   # name, stage, auto_stop, days…, expected status, expected action substring, [SIM_OPEN]
    local name="$1" stage="$2" auto="$3" days="$4" want="$5" act="$6" op="${7:-0}"
    echo "{\"stage\":\"$stage\",\"since\":\"2026-01-01\",\"status\":\"RUNNING\",\"auto_stop\":$auto}" > "$T/$BOOK.json"
    local out; out=$(STAGE_SIM=1 STAGE_DIR="$T" SIM_DAYS="$days" SIM_OPEN="$op" "$0" watch 2>&1); local got; got=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["status"])' "$T/$BOOK.json")
    if [[ "$got" == "$want" && ( -z "$act" || "$out" == *"$act"* ) ]]; then echo "  ok   $name → $got"; else echo "  FAIL $name: status $got (want $want), output: $out"; fail=1; fi
  }
  echo "stage_switch selftest"
  t "eval, below the target"                 eval   true  "d1|1200 d2|-400 d3|900"            RUNNING ""
  t "eval, target reached"                   eval   true  "d1|1200 d2|2100"                   PASSED  "stop nq-executor-local@$EVAL"
  t "eval, target reached exactly"           eval   true  "d1|3200"                           PASSED  "stop nq-executor-local@$EVAL"
  t "eval, target reached, position open"    eval   true  "d1|3400"                           RUNNING "waiting for it to close" 1
  t "eval, max loss from zero"               eval   true  "d1|-1100 d2|-900"                  FAILED  "stop nq-executor-local@$EVAL"
  t "eval, trailing max loss after a gain"   eval   true  "d1|1500 d2|-1100 d3|-900"          FAILED  "stop nq-executor-local@$EVAL"
  t "eval, lock at +100 holds the line"      eval   true  "d1|2500 d2|-1100 d3|-1100 d4|-150" RUNNING ""
  t "eval, falls to the locked line"         eval   true  "d1|2500 d2|-1100 d3|-1100 d4|-200" FAILED  "stop nq-executor-local@$EVAL"
  t "eval, a later gain does not undo a fail" eval  true  "d1|-2000 d2|5000"                  FAILED  "stop nq-executor-local@$EVAL"
  t "eval passed, auto_stop off"             eval   false "d1|3300"                           PASSED  "auto_stop is off"
  t "funded, building"                       funded true  "d1|400 d2|300 d3|-200"             RUNNING ""
  t "funded, breach"                         funded true  "d1|-1100 d2|-1000"                 BREACHED "stop nq-executor-local@$FUND"
  t "funded, above the buffer but one big day" funded true "d1|2400 d2|300"                   RUNNING ""
  t "funded, payout rules met"               funded true  "d1|900 d2|800 d3|700 d4|400"       PAYOUT_READY "payout rules look met"
  t "funded, does not stop on the target"    funded true  "d1|1200 d2|1200 d3|1200 d4|1200"   PAYOUT_READY ""
  rm -rf "$T"; [[ "$fail" == 0 ]] && echo "selftest: PASS (15 cases)" || { echo "selftest: FAIL"; return 1; }
}

sub="${1:-status}"; shift || true
YES=0; ACCOUNT=""; PREFIX=""; AUTO_STOP=""
while [[ $# -gt 0 ]]; do case "$1" in
  --yes) YES=1 ;; --quiet) STAGE_QUIET=1 ;; --auto-stop) AUTO_STOP=1 ;;
  --account) ACCOUNT="${2:?--account needs a value}"; shift ;; --prefix) PREFIX="${2:?--prefix needs a value}"; shift ;;
  *) echo "unknown argument: $1"; exit 2 ;; esac; shift; done
case "$sub" in
  status) cmd_status ;; watch) cmd_watch ;; start-eval) cmd_start_eval ;; to-funded) cmd_to_funded ;; set-login) cmd_set_login ;;
  stop) cmd_stop ;; selftest) cmd_selftest ;;
  *) sed -n '2,24p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
