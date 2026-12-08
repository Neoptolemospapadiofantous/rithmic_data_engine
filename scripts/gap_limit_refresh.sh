#!/usr/bin/env bash
# gap_limit_refresh.sh — rewrite data/regime/gap_limit.csv (the per-session opening-gap limit the flag engine reads through
# wf_gap_max_file) from Postgres bars_1m. Run after the close and again before the open (deploy/gap-limit-refresh.timer). The engine
# re-reads the file when it changes. A session with no line takes no flags, so a failure here is reported: one grid-notify line
# (the text starts "nq_executor lucidpro_" = on the Telegram allowlist). Read-only on the database.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
# the flag straightness minimum (wf_straight_file; 2026-12-08) — never fatal here: its file covers the next 10 days
echo "$(date -Is) $(python3 research/programs/straight_limit.py 2>&1 | tail -1)"
out=$(python3 research/programs/gap_limit.py --source pg 2>&1 | grep -v Warning); rc=${PIPESTATUS[0]}
echo "$(date -Is) $out"
today=$(TZ=America/New_York date +%F)
dow=$(TZ=America/New_York date +%u)
if [[ $rc -ne 0 ]] || { (( dow <= 5 )) && ! grep -q "^$today," data/regime/gap_limit.csv 2>/dev/null; }; then
  if (( dow <= 5 )); then
    echo "$(date -Is) NO gap limit for $today (rc=$rc)" >&2
    command -v grid-notify >/dev/null && grid-notify "nq_executor lucidpro_eval_flags: no gap limit for $today in data/regime/gap_limit.csv — the LIVE bot and the dry copy take no flags today (run scripts/gap_limit_refresh.sh)" >/dev/null 2>&1
  fi
  exit 1
fi
