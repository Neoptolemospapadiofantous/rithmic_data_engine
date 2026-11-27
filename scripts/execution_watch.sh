#!/usr/bin/env bash
# execution_watch.sh — intraday EXECUTION watch for a live executor (execution-watch.timer, every 2 min).
# Outside weekday RTH (09:25–16:05 ET) it exits 0 silently. Inside it, it checks the things that make a
# session silently produce nothing: unit down, dry-run mode, broker sessions missing since the last
# start, executor log not written, feed stale, a halt that never lifted, an exchange stop lagging the
# internal stop. Each condition alerts ONCE on transition (state file) and once more when it clears.
#   scripts/execution_watch.sh [account]
#   scripts/execution_watch.sh --dry-books   every enabled-or-active nq-executor-local@<book> whose config is dry_run: true
#        (2026-11-04, prop scorecard: three dry books read no tick for five days after a reboot and nothing alerted). Per
#        book: unit active, log written, the pg feed's last state since the start (ticks flowing / STALE / no DB / waiting for
#        PostgreSQL / never a tick), and the feed symbol's tick age in Postgres. One grid-notify line per book per transition
#        (state data/.execution_watch_dry_<book>.state). Fail-open: a missing tool or file skips that check, never the run.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"

if [[ "${1:-}" == "--dry-books" ]]; then
  # WATCH_TEST=1: run outside RTH, print only (no notify, no state, no log line) — for checking the script by hand
  dow=$(TZ=America/New_York date +%u); hm=$(TZ=America/New_York date +%H%M)
  [[ "${WATCH_TEST:-0}" == 1 ]] || { (( dow <= 5 )) && [[ "$hm" > "0924" && "$hm" < "1606" ]] || exit 0; }
  set -a; . ./.env 2>/dev/null; set +a; export PGPASSWORD="${PG_PASSWORD:-}"
  PSQL=(psql -X -Atq -h "${PG_HOST:-127.0.0.1}" -U "${PG_USER:-rithmic_user}" -d "${PG_DB:-rithmic}")
  notify() { for b in "$HOME/.local/bin/grid-notify" "$HOME/.config/ecosystem/bin/grid-notify"; do
               [[ -x "$b" ]] && { "$b" "$1" >/dev/null 2>&1 || true; return; }; done; }
  ts_of() { sed -nE 's/^\[([0-9]+)\.[0-9]+\].*/\1/p' <<<"$1"; }
  now=$(date +%s); declare -A TICK_AGE
  books=$( { systemctl --user list-units 'nq-executor-local@*' --all --no-legend --plain 2>/dev/null | awk '{print $1}'
             ls "$HOME"/.config/systemd/user/*.wants/ 2>/dev/null | grep '^nq-executor-local@'; } \
           | sed -E 's/^nq-executor-local@(.*)\.service$/\1/' | sort -u)
  for b in $books; do
    cfg="config/${b}_config.json"; [[ -f "$cfg" ]] || continue
    [[ "$(python3 -c "import json; print(json.load(open('$cfg')).get('dry_run') is True)" 2>/dev/null)" == True ]] || continue
    L="data/logs/nq_executor_${b}.log"; st="data/.execution_watch_dry_${b}.state"; p=()
    if [[ $(systemctl --user is-active "nq-executor-local@$b" 2>/dev/null) != active ]]; then p+=("unit not active")
    elif [[ ! -f "$L" ]]; then p+=("log $L missing")
    else
      age=$(( now - $(stat -c %Y "$L") )); (( age <= 300 )) || p+=("log silent ${age}s")
      # tac reads from the end: the logs reach hundreds of MB, only the last start and the last feed state matter
      start=$(tac "$L" 2>/dev/null | grep -am1 'MD provider=pg: no Rithmic MD session')
      last=$(tac "$L" 2>/dev/null | grep -am1 -E '\[PG-FEED\] (ticks flowing|STALE|WARN no DB)|PostgreSQL unreachable')
      s_ts=$(ts_of "$start"); l_ts=$(ts_of "$last")
      if [[ -n "$s_ts" ]]; then
        if [[ -z "$l_ts" || "$l_ts" -lt "$s_ts" ]]; then
          (( now - s_ts > 120 )) && p+=("no tick read since the start $(( (now - s_ts) / 60 )) min ago")
        elif [[ "$last" != *"ticks flowing"* ]]; then
          p+=("feed: $(sed -E 's/^\[[0-9.]+\] //; s/ — .*//' <<<"$last" | cut -c1-100)")
        fi
      fi
    fi
    sym=$(python3 -c "import json; print(json.load(open('$cfg')).get('md_feed_symbol') or 'NQ')" 2>/dev/null); sym=${sym:-NQ}
    if [[ -z "${TICK_AGE[$sym]:-}" ]]; then
      TICK_AGE[$sym]=$("${PSQL[@]}" -c "select coalesce(round(extract(epoch from now()-max(ts_event))),9999) from ticks where symbol='$sym' and ts_event > now()-interval '10 minutes'" 2>/dev/null || true)
    fi
    [[ -n "${TICK_AGE[$sym]}" ]] && (( ${TICK_AGE[$sym]} > 45 )) && p+=("$sym ticks in Postgres ${TICK_AGE[$sym]}s old")
    cur=$(IFS='; '; echo "${p[*]:-}"); prev=$(cat "$st" 2>/dev/null || true)
    if [[ "${WATCH_TEST:-0}" == 1 ]]; then echo "dry:$b: ${cur:-ok}"; continue; fi
    if [[ "$cur" != "$prev" ]]; then
      if [[ -n "$cur" ]]; then notify "🔴 dry book $b ($(TZ=America/New_York date +%H:%M) ET): $cur"
      else notify "🟢 dry book $b ($(TZ=America/New_York date +%H:%M) ET): feed ok again"; fi
      printf '%s' "$cur" > "$st"
    fi
    echo "$(date -Is) dry:$b: ${cur:-ok}" >> data/logs/execution_watch.log
  done
  exit 0
fi

ACC="${1:-tradeify}"; U="nq-executor-local@$ACC"; L="data/logs/nq_executor_${ACC}.log"; CFG="config/${ACC}_config.json"
# During a hand-off (scripts/strategy_handoff.sh) the account belongs to <acc>_handoff — watch that one.
if [[ $(systemctl --user is-active "$U" 2>/dev/null) != active && $(systemctl --user is-active "nq-executor-local@${ACC}_handoff" 2>/dev/null) == active ]]; then
  U="nq-executor-local@${ACC}_handoff"; L="data/logs/nq_executor_${ACC}_handoff.log"; CFG="config/${ACC}_handoff_config.json"
fi
STATE="data/.execution_watch_${ACC}.state"
set -a; . ./.env 2>/dev/null; set +a; export PGPASSWORD="${PG_PASSWORD:-}"
PSQL=(psql -X -Atq -h "${PG_HOST:-127.0.0.1}" -U "${PG_USER:-rithmic_user}" -d "${PG_DB:-rithmic}")
notify() { for b in "$HOME/.local/bin/grid-notify" "$HOME/.config/ecosystem/bin/grid-notify"; do
             [[ -x "$b" ]] && { "$b" "$1" >/dev/null 2>&1 || true; return; }; done; }
j() { python3 -c "import json; c=json.load(open('$CFG')); v=c.get('$1'); print('' if v is None else v)" 2>/dev/null; }

dow=$(TZ=America/New_York date +%u); hm=$(TZ=America/New_York date +%H%M)
(( dow <= 5 )) && [[ "$hm" > "0924" && "$hm" < "1606" ]] || exit 0

problems=()
[[ $(systemctl --user is-active "$U" 2>/dev/null) == active ]] || problems+=("unit $U not active")
[[ "$(j dry_run)" == "False" ]] || problems+=("config dry_run is not false — nothing reaches Rithmic")
if [[ -f "$L" ]]; then
  start_line=$(grep -an 'Instance lock acquired' "$L" | tail -1 | cut -d: -f1); start_line=${start_line:-1}
  blk=$(tail -n +"$start_line" "$L")
  grep -aq 'ORDER_PLANT login OK' <<<"$blk" || problems+=("no ORDER_PLANT login since the last start")
  grep -aq 'PNL_PLANT position subscription OK' <<<"$blk" || problems+=("no PNL_PLANT subscription since the last start")
  grep -aq 'dry_run=TRUE' <<<"$blk" && problems+=("executor started in DRY RUN")
  age=$(( $(date +%s) - $(stat -c %Y "$L") )); (( age <= 90 )) || problems+=("executor log silent for ${age}s")
  lasthalt=$(grep -aE 'Trading (un)?halted' <<<"$blk" | tail -1)
  [[ "$lasthalt" == *"Trading halted"* && "$lasthalt" != *shutdown* ]] && problems+=("halted: ${lasthalt##*Trading halted: }")
  # an entry signal that produced neither a fill nor a logged timeout within 60 s = orders not reaching the exchange
  nsig=$(grep -a 'Entry signal' <<<"$blk" | grep -avc 'DRY_RUN'); nfill=$(grep -ac 'FILL entry' <<<"$blk"); ntmo=$(grep -ac 'PENDING_ENTRY timeout — entry cancelled' <<<"$blk")
  if (( nsig > nfill + ntmo )); then
    lastsig=$(grep -a 'Entry signal' <<<"$blk" | grep -av 'DRY_RUN' | tail -1 | sed -E 's/^\[([0-9.]+)\].*/\1/')
    python3 -c "import sys; sys.exit(0 if $(date +%s)-float('${lastsig:-0}') < 60 else 1)" || problems+=("entry signal without a fill or timeout for >60s (signals $nsig, fills $nfill, timeouts $ntmo)")
  fi
  tc=$(grep -a 'TRAIL-CHECK' <<<"$blk" | tail -1)
  if [[ -n "$tc" ]]; then sl=$(grep -oE 'sl=[-0-9.]+' <<<"$tc" | head -1 | cut -d= -f2); ex=$(grep -oE 'exch_sl=[-0-9.]+' <<<"$tc" | cut -d= -f2)
    ts=$(sed -E 's/^\[([0-9.]+)\].*/\1/' <<<"$tc"); now=$(date +%s)
    if [[ "$sl" != "$ex" ]] && ! python3 -c "import sys; sys.exit(0 if $now-float('$ts') < 20 else 1)"; then
      problems+=("exchange stop $ex != internal stop $sl for >20s"); fi
  fi
else problems+=("executor log $L missing"); fi
sym=$(j md_feed_symbol); sym=${sym:-NQ}
tick_age=$("${PSQL[@]}" -c "select coalesce(round(extract(epoch from now()-max(ts_event))),9999) from ticks where symbol='$sym' and ts_event > now()-interval '10 minutes'" 2>/dev/null)
(( ${tick_age:-9999} <= 45 )) || problems+=("$sym feed stale ${tick_age:-?}s")

cur=$(IFS='; '; echo "${problems[*]:-}"); prev=$(cat "$STATE" 2>/dev/null || true)
if [[ "$cur" != "$prev" ]]; then
  if [[ -n "$cur" ]]; then notify "🔴 execution watch ($ACC, $(TZ=America/New_York date +%H:%M) ET): $cur"
  else notify "🟢 execution watch ($ACC, $(TZ=America/New_York date +%H:%M) ET): recovered"; fi
  printf '%s' "$cur" > "$STATE"
fi
echo "$(date -Is) $ACC: ${cur:-ok}" >> data/logs/execution_watch.log
[[ -z "$cur" ]]
