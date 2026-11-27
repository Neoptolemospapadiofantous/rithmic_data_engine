#!/usr/bin/env bash
# trade_lists_refresh.sh — bring the research trade lists up to the last completed session (2026-11-27, founder: "do all of them":
# every test of that day ended on 2026-11-05 because the saved lists stop where the Databento cache stops).
#
#   scripts/trade_lists_refresh.sh [--quiet]     → $LIVE/reports/*.wf_trades.csv, $LIVE/flags_abkcfg_trades.csv, $LIVE/MANIFEST.txt
#
# What it does, on the SECOND drive (the main disk has no room for a second 500 MB cache):
#   1. cache  = the frozen hole-filled Databento cache (…/edge_lab_filled/cache, ends 2026-11-05) + the collector's own bars_1m after it
#               (NQ, ES; ET wall-clock epochs, the cache's format), rebuilt from scratch each run.
#   2. lists  = build-exp/edge_lab `run --trades` on the same specs the frozen lists came from (data/readiness/specs/{so_cascade,
#               weak_day_long,gap_or_retest,es_gap_or_retest}.json, research/programs/inputs_hold/{hold_m1_1000,hold_es}.json), and the
#               deployed flag rule through build-exp/wick_flag_replay_gate (config/abk_flags_config.json).
# It NEVER writes to research/programs/out/ or to edge_lab_filled: the frozen lists are what the registered tests of 2026-11 name and
# must stay byte-identical. New programs that want current data read $LIVE (prop_pipeline.lists(live=True)).
# A list's trades before 2026-11-06 can differ slightly from the frozen ones: walk-forward picks are re-made with the longer history.
# Refuses weekdays 09:25–16:05 ET (replays share the box with the live path). Read-only on Postgres.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
QUIET=0; [[ "${1:-}" == "--quiet" ]] && QUIET=1
DB=/media/theone/381C48C51C48803C/databento_20261110; FROZEN=$DB/edge_lab_filled/cache; LIVE="${TRADE_LISTS_LIVE:-$DB/edge_lab_live}"
dow=$(TZ=America/New_York date +%u); hm=$((10#$(TZ=America/New_York date +%H%M)))
if [[ "$dow" -le 5 && "$hm" -ge 925 && "$hm" -lt 1605 && "${TRADE_LISTS_FORCE:-0}" != 1 ]]; then echo "trade_lists_refresh: refused, weekday 09:25–16:05 ET"; exit 3; fi
[[ -d "$FROZEN" ]] || { echo "trade_lists_refresh: the second drive is not mounted ($FROZEN)"; exit 2; }
for b in build-exp/edge_lab build-exp/wick_flag_replay_gate; do [[ -x "$b" ]] || { echo "trade_lists_refresh: $b is missing"; exit 2; }; done
mkdir -p "$LIVE/cache" "$LIVE/reports"
env_get() { grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" || true; }
export PGPASSWORD="$(env_get PG_PASSWORD)"
PSQL=(psql -X -q -At -F, -h "$(env_get PG_HOST | sed 's/^$/127.0.0.1/')" -U "$(env_get PG_USER | sed 's/^$/rithmic_user/')" -d "$(env_get PG_DB | sed 's/^$/rithmic/')" -v ON_ERROR_STOP=1)
# the last session to include: the latest date with a completed 09:30-16:00 NQ session in bars_1m (an early close counts when it has ≥ 200 bars)
for f in events.csv fomc.txt macro.csv releases.csv NQ.book.csv; do [[ -e "$FROZEN/$f" ]] && cp -a "$FROZEN/$f" "$LIVE/cache/" 2>/dev/null; done
for sym in NQ ES; do
  last=$(tail -1 "$FROZEN/$sym.csv" | cut -d, -f1)
  "${PSQL[@]}" -c "\copy (SELECT extract(epoch FROM (minute AT TIME ZONE 'America/New_York'))::bigint, open, high, low, close, volume, coalesce(buy_volume, 0) FROM bars_1m WHERE symbol = '$sym' AND extract(epoch FROM (minute AT TIME ZONE 'America/New_York'))::bigint > $last AND minute < date_trunc('day', now() AT TIME ZONE 'America/New_York') AT TIME ZONE 'America/New_York' ORDER BY minute) TO '$LIVE/cache/$sym.add.csv' CSV" \
    || { echo "trade_lists_refresh: bars_1m export failed for $sym"; exit 2; }
  ncol=$(head -1 "$FROZEN/$sym.csv" | awk -F, '{print NF}')
  cat "$FROZEN/$sym.csv" <(cut -d, -f1-"$ncol" "$LIVE/cache/$sym.add.csv") > "$LIVE/cache/$sym.csv.tmp" && mv "$LIVE/cache/$sym.csv.tmp" "$LIVE/cache/$sym.csv"
  rm -f "$LIVE/cache/$sym.bin"                                   # edge_lab rebuilds its binary cache from the new CSV
done
added=$(wc -l < "$LIVE/cache/NQ.add.csv"); lastday=$(TZ=UTC date -d "@$(tail -1 "$LIVE/cache/NQ.csv" | cut -d, -f1)" +%F)
SPECS=(data/readiness/specs/so_cascade.json data/readiness/specs/weak_day_long.json data/readiness/specs/gap_or_retest.json data/readiness/specs/es_gap_or_retest.json
       research/programs/inputs_hold/hold_m1_1000.json research/programs/inputs_hold/hold_es.json)
rm -f "$LIVE/results.csv"
nice -n 19 build-exp/edge_lab run "${SPECS[@]}" --data "$LIVE/cache" --out "$LIVE" --threads 2 --trades > "$LIVE/edge_lab.log" 2>&1 || { echo "trade_lists_refresh: edge_lab failed — see $LIVE/edge_lab.log"; exit 2; }
nice -n 19 build-exp/wick_flag_replay_gate config/abk_flags_config.json "$LIVE/cache" 20100701 "$(date -d "$lastday" +%Y%m%d)" > "$LIVE/flags_abkcfg_trades.csv.tmp" 2>/dev/null \
  && mv "$LIVE/flags_abkcfg_trades.csv.tmp" "$LIVE/flags_abkcfg_trades.csv" || { echo "trade_lists_refresh: the flag replay failed"; exit 2; }
{ echo "trade lists refreshed $(date -u +%FT%TZ) · bars to $lastday ($added NQ minutes added after the frozen cache)"
  for f in "$LIVE"/reports/*.wf_trades.csv; do echo "  $(basename "$f"): $(($(wc -l < "$f") - 1)) trades, last $(tail -1 "$f" | cut -d, -f1)"; done
  echo "  flags_abkcfg_trades.csv: $(wc -l < "$LIVE/flags_abkcfg_trades.csv") trades, last $(tail -1 "$LIVE/flags_abkcfg_trades.csv" | cut -d, -f1)"
  grep -E ': (PASS|FAIL)' "$LIVE/edge_lab.log" | sed 's/  →.*//; s/^/  lab verdict · /'; } > "$LIVE/MANIFEST.txt"
[[ "$QUIET" == 1 ]] || cat "$LIVE/MANIFEST.txt"
