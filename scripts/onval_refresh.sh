#!/usr/bin/env bash
# onval_refresh.sh — write today's overnight value-area low into data/regime/onval_ahead.csv (read by the DRY flag copy
# lucidpro_eval_vaskip through wf_ahead_file) just before the open (deploy/onval-refresh.timer, 09:29:20 ET). A missing line only
# means the dry copy skips nothing that day, so a failure is logged, not alerted. Read-only on the database.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
echo "$(date -Is) $(python3 research/programs/onval_level.py 2>&1 | grep -v Warning | tail -1)"
