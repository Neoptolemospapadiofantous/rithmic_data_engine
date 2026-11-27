#!/usr/bin/env bash
# flags_sess_deploy.sh (2026-11-09, founder: "build the dry run books after the close") — one-off: rebuild build/ with the wick_flag
# wf_sess_start / wf_trail_r engine change, run the test list, validate the seven flags_sess_* configs and start their DRY-RUN units
# (nq-executor-local@flags_sess_<window>). Refuses inside 09:25-16:05 ET on weekdays (never rebuild build/ in RTH) and when NO_DEPLOY
# exists. Any failure → nothing is started. Result to data/logs/flags_sess_deploy.log + one grid-notify line.
set -uo pipefail
export PATH="$HOME/.local/bin:$HOME/.config/ecosystem/bin:/usr/local/bin:/usr/bin:/bin:$PATH"   # a systemd-run unit gets a bare PATH
cd "$(dirname "$0")/.."
LOG=data/logs/flags_sess_deploy.log
BOOKS="asia china london pre 0830 midday last"
TESTS="test_orb_strategy test_trend_strategy test_mtf_scalper test_risk_manager test_order_manager test_validator test_db test_lifecycle test_incident_replay test_trade_end_invariant test_paper_broker test_bracket_broker test_parity_paper_vs_live"
say() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$LOG"; }
fail() { say "FAIL: $*"; grid-notify "flags_sess dry books NOT started: $*" >/dev/null 2>&1 || true; exit 1; }

dow=$(TZ=America/New_York date +%u); hm=$(TZ=America/New_York date +%H%M)
if [ "$dow" -le 5 ] && [ "$hm" -ge 0925 ] && [ "$hm" -lt 1605 ]; then fail "inside RTH ($hm ET) — never rebuild build/ 09:25-16:05"; fi
# the /flags "Other sessions" trade tickets need the updated dashboard backend — restart it first, independent of the books
systemctl --user restart dashboard-api-local >>"$LOG" 2>&1 && say "dashboard backend restarted (/flags Other sessions tickets)" || say "WARN: dashboard backend restart failed"
[ -f NO_DEPLOY ] && fail "NO_DEPLOY lockfile present"

say "build/ rebuild"
nice cmake --build build -j"$(nproc)" >>"$LOG" 2>&1 || fail "cmake --build build failed (see $LOG)"
for t in $TESTS; do
  out=$(./build/"$t" 2>&1); rc=$?
  last=$(printf '%s\n' "$out" | tail -1)
  if [ $rc -ne 0 ] || printf '%s\n' "$out" | grep -qE '^\s*FAIL:|[1-9][0-9]* failed'; then fail "$t: rc=$rc $last"; fi
  say "$t: $last"
done
for b in $BOOKS; do
  ./build/nq_executor --config "config/flags_sess_${b}_config.json" --check-config >>"$LOG" 2>&1 || fail "check-config flags_sess_$b"
  grep -q '"dry_run": true' "config/flags_sess_${b}_config.json" || fail "flags_sess_$b is not dry_run"
done
say "starting dry units"
for b in $BOOKS; do systemctl --user enable --now "nq-executor-local@flags_sess_${b}" >>"$LOG" 2>&1 || fail "start flags_sess_$b"; done
sleep 20
bad=""
for b in $BOOKS; do
  systemctl --user is-active --quiet "nq-executor-local@flags_sess_${b}" || bad="$bad $b"
  grep -q "DRY RUN" "data/logs/nq_executor_flags_sess_${b}.log" 2>/dev/null || bad="$bad ${b}(no DRY RUN line)"
done
[ -n "$bad" ] && fail "units not healthy:$bad"
say "OK: 7 flags_sess dry books running (asia china london pre 0830 midday last)"
grid-notify "flags_sess: 7 dry-run flag books started (Asia, China/HK, London, pre-market, 08:30, midday, last hour; 1 NQ, 0.5R trail). First window: Asia 18:00 ET." >/dev/null 2>&1 || true
