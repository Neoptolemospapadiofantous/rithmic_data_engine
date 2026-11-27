#!/usr/bin/env bash
# desk_backlog.sh (2026-11-22) — the pre-registered test queue, run by the desk cycle (desk_cycle.sh, every 4 h).
#   research/backlog_queue.txt   one test per line: <pre-registration name> [program args…]   (# = comment)
# Each queued test is run ONCE through scripts/research_run.sh (which needs the pre-registration, refuses weekdays
# 09:00–16:30 ET and never re-runs a test that has an output). New verdicts are written to the desk as
# <stamp>-BACKLOG.md, and the backlog status + the run log are published where the crew reads them:
#   research_data/BACKLOG.md          (research/backlog_*.md, newest)
#   research_data/RESEARCH_RUNS.jsonl (data/research_runs/runs.jsonl)
# The crew cannot add to the queue (its clone is read-only): tests are queued from a founder session, with a
# pre-registration and a program committed or present in this checkout. Nothing here touches Postgres, the fleet or live.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT"
CLONE="${RESEARCH_CLONE:-$HOME/starnet-work/rithmic_engine}"; DESK="${DESK_DIR:-$HOME/starnet-work/desk}"
Q="research/backlog_queue.txt"; LOG="data/research_runs/runs.jsonl"; mkdir -p data/research_runs "$DESK"
new=""
if [[ -f "$Q" ]]; then
  while IFS= read -r line; do
    line="${line%%#*}"; read -r name args <<<"$line"; [[ -z "${name:-}" ]] && continue
    grep -q "\"name\":\"$name\"" "$LOG" 2>/dev/null && continue                      # already recorded
    # shellcheck disable=SC2086
    out="$(scripts/research_run.sh "$name" ${args:-} 2>&1 | tail -1)"; rc=${PIPESTATUS[0]}
    if [[ $rc -eq 3 ]]; then echo "[desk-backlog] $(date -Is) $name waits (market hours)"; continue; fi
    if [[ "$out" == VERDICT* ]] && ! grep -q "\"name\":\"$name\"" "$LOG" 2>/dev/null; then   # ran before the log existed
      printf '{"ts":"%s","name":"%s","program":"","verdict":%s}\n' "$(date -u +%FT%TZ)" "$name" "$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$out")" >> "$LOG"
    fi
    new+="- \`$name\`: $out"$'\n'
  done < "$Q"
fi
if [[ -n "$new" ]]; then
  f="$DESK/$(date +%F-%H%M)-BACKLOG.md"
  { echo "# Pre-registered backlog tests — new verdicts"; echo; echo "Each line is the test program's own VERDICT line (nobody edits it). Details: research_data/FOUNDER_LEDGER.md (last rows) and research_data/BACKLOG.md."; echo; printf '%s' "$new"; } > "$f"
  echo "[desk-backlog] $(date -Is) wrote $f"
fi
b="$(ls -t research/backlog_*.md 2>/dev/null | head -1)"
[[ -n "$b" && -d "$CLONE/research_data" ]] && cp -f "$b" "$CLONE/research_data/BACKLOG.md"
[[ -f "$LOG" && -d "$CLONE/research_data" ]] && cp -f "$LOG" "$CLONE/research_data/RESEARCH_RUNS.jsonl"
exit 0
