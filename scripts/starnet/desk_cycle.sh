#!/usr/bin/env bash
# desk_cycle.sh — the deterministic half of one StarNet desk cycle (every 4 h, rithmic-research-sync.timer):
# judge whatever the researchers proposed last cycle through edge_lab (desk_edge.sh, since 2026-10-16 — the
# paper-variant replay desk_replay.sh is kept but no longer called), then refresh the research clone and re-export.
# A failed judge run never blocks the export.
set -uo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
"$DIR/desk_edge.sh" || echo "[desk-cycle] $(date -Is) WARN desk_edge failed (export continues)"
"$DIR/sync_research_clone.sh"; rc=$?
# the founder session's ledger is mostly uncommitted, so the clone cannot see it: copy it where the researchers read (2026-11-20)
cp -f "$DIR/../../research/README.md" "${RESEARCH_CLONE:-$HOME/starnet-work/rithmic_engine}/research_data/FOUNDER_LEDGER.md" 2>/dev/null || true
# the working trades' daily results through 2024-12 (in-sample only — the holdout stays sealed) and each desk idea's monthly points, so the
# crew can measure an idea's overlap with the founder's book (2026-11-24, founder: "new filter or uncorrelated strategy")
RD="${RESEARCH_CLONE:-$HOME/starnet-work/rithmic_engine}/research_data"
cp -f "$DIR/../../research/programs/out/founder_book_daily_insample.csv" "$RD/FOUNDER_BOOK_DAILY.csv" 2>/dev/null || true
cp -f "${DESK_EDGE_STATE:-$HOME/.local/share/rithmic-desk/edge}"/out_is/reports/*.monthly.csv "$RD/edge_lab/reports/" 2>/dev/null || true
# the pre-registered test queue: run what is queued (once each) and publish the backlog + run log to the crew (2026-11-22)
"$DIR/desk_backlog.sh" || echo "[desk-cycle] $(date -Is) WARN desk_backlog failed"
# the clone reset keeps untracked research_data/, but re-publish edge_lab/ in case the export rebuilt it
"$DIR/desk_edge.sh" >/dev/null 2>&1 || true
exit $rc
