#!/usr/bin/env bash
# research_run.sh — run ONE pre-registered research test, once, and record the program's own verdict line.
#   scripts/research_run.sh <name> [program args…]      name = research/preregistered/<name>.md
# The pre-registration must exist; its program is research/programs/<same name>.py, else the first .py it names; the run is refused when the
# program's output already exists (one run per pre-registration; FORCE=1 to repeat) and on weekdays 09:00–16:30 ET
# (the box also runs the live path) — shorter on a CME early close, off on a CME holiday (calendar table). The verdict is the program's last line starting with VERDICT — nobody else judges it.
set -euo pipefail
cd "$(dirname "$0")/.."
name="${1:?usage: research_run.sh <pre-registration name> [args]}"; shift || true
pre="research/preregistered/$name.md"
[[ -f "$pre" ]] || { echo "no pre-registration: $pre"; exit 2; }
prog="$(echo "$name" | sed -E 's/^[0-9-]+_//').py"          # same name as the pre-registration, else the first program it names
[[ -f "research/programs/$prog" ]] || prog="$(grep -oE '[a-z0-9_]+\.py' "$pre" | head -1 || true)"
[[ -f "research/programs/$prog" ]] || { echo "no program for $name (research/programs/$prog)"; exit 2; }
out="research/programs/out/${prog%.py}.txt"
if [[ -f "$out" && "${FORCE:-0}" != 1 ]]; then echo "already run: $out"; grep -E '^VERDICT' "$out" | tail -1; exit 0; fi
dow="$(TZ=America/New_York date +%u)"; hm="$(TZ=America/New_York date +%H%M)"
# The session guard follows the CME calendar (2026-11-27: on the Thanksgiving early close the fixed 09:00–16:30 window refused every test for
# three hours after the 13:15 ET close). calendar.kind = holiday → no session today; early_close → the guard ends 30 minutes after the
# close (close_ct is Central: +1 h = ET). Anything unreadable (no database, no row, no time) keeps the full window: fail closed.
guard_end=1630
cal="$(PGPASSWORD="$(grep -E '^PG_PASSWORD=' .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"")" psql -X -q -At -F'|' -h "$(grep -E '^PG_HOST=' .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" | sed 's/^$/127.0.0.1/')" \
        -U "$(grep -E '^PG_USER=' .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" | sed 's/^$/rithmic_user/')" -d "$(grep -E '^PG_DB=' .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" | sed 's/^$/rithmic/')" \
        -c "SELECT kind, coalesce(to_char(close_ct + interval '1 hour 30 minutes', 'HH24MI'), '') FROM calendar WHERE day = (now() AT TIME ZONE 'America/New_York')::date AND kind IN ('holiday', 'early_close') ORDER BY kind DESC LIMIT 1" 2>/dev/null || true)"
case "$cal" in
  holiday\|*) guard_end=0 ;;
  early_close\|[0-9][0-9][0-9][0-9]) guard_end="$((10#${cal#*|}))" ;;
esac
# ALLOW_SESSION=1: the founder's explicit word to run inside the session (2026-12-08: the live bot was off for the day).
if [[ "${ALLOW_SESSION:-0}" != 1 && "$dow" -le 5 && "$guard_end" -gt 900 && "$((10#$hm))" -ge 900 && "$((10#$hm))" -lt "$guard_end" ]]; then
  echo "refused: weekday 09:00–$(printf '%04d' "$guard_end" | sed 's/\(..\)\(..\)/\1:\2/') ET"; exit 3; fi
nice -n 19 python3 "research/programs/$prog" "$@" > /dev/null
verdict="$(grep -E '^VERDICT' "$out" | tail -1 || true)"
mkdir -p data/research_runs
printf '{"ts":"%s","name":"%s","program":"%s","verdict":%s}\n' "$(date -u +%FT%TZ)" "$name" "$prog" \
  "$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "${verdict:-none printed}")" >> data/research_runs/runs.jsonl
echo "${verdict:-no VERDICT line in $out}"
