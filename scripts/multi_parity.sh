#!/usr/bin/env bash
# multi_parity.sh — daily parity of a trend-mode `multi` executor (dry run or live) against a replay of the same session
# (2026-11-02, founder: validate the 25K plan every day before money is on it).
#
#   scripts/multi_parity.sh [account] [YYYY-MM-DD]        (defaults: prop25k_multi, today's ET date)
#
# 1. exports the last ~45 calendar days of NQ 1-minute bars (bars_1m) into a PRIVATE cache (data/multi_parity/cache — the
#    research cache data/edge_lab/cache is never touched);
# 2. replays them through research/programs/multi_replay.cpp with the account's config and phase;
# 3. reads the executor's "[TREND multi] <mode> → LONG/SHORT" lines for that ET date;
# 4. compares entries (mode, side, minute ± 1): OK, or one Telegram line via grid-notify listing the differences.
# MULTI_PARITY_QUIET=1 suppresses the Telegram line (scripts/prop_scorecard.sh runs it for past days).
# Report: data/multi_parity/<account>-<date>.txt. Read-only on Postgres; never touches the executor. Exit 1 on a mismatch.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
ACC="${1:-prop25k_multi}"; DAY="${2:-$(TZ=America/New_York date +%F)}"
CFG="config/${ACC}_config.json"; LOG="data/logs/nq_executor_${ACC}.log"
OUTD="data/multi_parity"; CACHE="$OUTD/cache"; mkdir -p "$CACHE"
REP="$OUTD/${ACC}-${DAY}.txt"
[[ -f "$CFG" ]] || { echo "no $CFG"; exit 2; }
[[ "$(jq -r '.mode // ""' "$CFG")" == multi ]] || { echo "$CFG is not a trend multi config"; exit 2; }
notify() { [[ -n "${MULTI_PARITY_QUIET:-}" ]] && return 0; for b in "$HOME/.local/bin/grid-notify" "$HOME/.config/ecosystem/bin/grid-notify"; do
             [[ -x "$b" ]] && { "$b" "$1" >/dev/null 2>&1 || true; return; }; done; }

# .env holds secrets with shell metacharacters — grep the PG keys out, never source it
env_get() { grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" || true; }
export PGPASSWORD="$(env_get PG_PASSWORD)"
PGH="$(env_get PG_HOST)"; PGU="$(env_get PG_USER)"; PGD="$(env_get PG_DB)"
PSQL=(psql -X -q -h "${PGH:-127.0.0.1}" -U "${PGU:-rithmic_user}" -d "${PGD:-rithmic}" -v ON_ERROR_STOP=1)

from=$(date -d "$DAY - 45 days" +%F)
"${PSQL[@]}" -c "\copy (SELECT extract(epoch FROM (minute AT TIME ZONE 'America/New_York'))::bigint, open, high, low, close, volume, coalesce(buy_volume, 0) FROM bars_1m WHERE symbol = 'NQ' AND minute >= '$from' AND minute < ('$DAY'::date + 2) ORDER BY minute) TO '$CACHE/NQ.csv.tmp' CSV" \
  || { echo "bars_1m export failed"; exit 2; }
mv "$CACHE/NQ.csv.tmp" "$CACHE/NQ.csv"

BIN="$OUTD/multi_replay"
if [[ ! -x "$BIN" || research/programs/multi_replay.cpp -nt "$BIN" || src/execution/trend_strategy.hpp -nt "$BIN" ]]; then
  g++ -O2 -std=c++20 -Isrc -Isrc/research -Iresearch/programs research/programs/multi_replay.cpp -o "$BIN.tmp" -lzstd -lpq -w 2>/dev/null \
    && mv "$BIN.tmp" "$BIN" || { echo "multi_replay build failed"; exit 2; }
fi
phase=$(jq -r '.multi_phase // "eval"' "$CFG")
d0=${from//-/}; d1=${DAY//-/}
mapfile -t want < <("$BIN" "$CFG" "$CACHE" "$d0" "$d1" "$phase" "$d1" 2>/dev/null | awk -F, '{ print $2","($3>0?"LONG":"SHORT")","$4 }')

# executor entries for the ET date: "[<epoch>] [TREND multi] <mode> → LONG: …"
# 2026-11-04: lines between "[PG-FEED] warm-up: replaying" and "warm-up complete" are a restart replaying old ticks (signals
# ignored, no orders) — they are not entries (a 03:16 restart on 11-02 logged five old SHORT signals as executor entries).
mapfile -t got < <(LC_ALL=C awk '/\[PG-FEED\] warm-up: replaying/ {w=1} /warm-up complete/ {w=0; next} !w && /\[TREND multi\] .* → (LONG|SHORT)/' "$LOG" 2>/dev/null | while IFS= read -r l; do
  ep=$(sed -E 's/^\[([0-9]+)\..*/\1/' <<<"$l"); [[ "$ep" =~ ^[0-9]+$ ]] || continue
  [[ "$(TZ=America/New_York date -d "@$ep" +%F)" == "$DAY" ]] || continue
  mode=$(sed -E 's/.*\[TREND multi\] ([a-z_]+) → .*/\1/' <<<"$l"); side=$(grep -oE '→ (LONG|SHORT)' <<<"$l" | cut -c5-)
  echo "$mode,$side,$(TZ=America/New_York date -d "@$ep" +%H:%M)"; done)

# no executor log line at all that ET day = it was not running: say so, do not compare (pre-rth-check / execution-watch own that)
ran=$(awk -v lo="$(TZ=America/New_York date -d "$DAY 00:00" +%s)" -v hi="$(TZ=America/New_York date -d "$DAY 23:59:59" +%s)" \
      'match($0, /^\[([0-9]+)\./, m) { e = m[1] + 0; if (e >= lo && e <= hi) { print 1; exit } }' "$LOG" 2>/dev/null)
if [[ -z "$ran" ]]; then
  { echo "multi parity — $ACC $DAY (phase $phase)"; echo "replay entries:   ${want[*]:-none}"
    echo "NOT COMPARED — the executor wrote no log line on $DAY (not running)"; } | tee "$REP"; exit 3
fi
mins() { local h=${1%%:*} m=${1##*:}; echo $(( 10#$h * 60 + 10#$m )); }
# 2026-11-05 (final audit G): a logged signal is not a trade — 11-04 the executor signalled path_dir at 10:00 but the risk manager
# refused it (daily_loss_limit) and the old check said "identical". FILLS = the book's live_trades rows that ET day (label <acc>_dry for a
# dry run), compared with the replay entries by side and minute ± 1; a replay entry without a fill names the executor's refusal.
lab="$ACC"; [[ "$(jq -r '.dry_run // false' "$CFG")" == true ]] && lab="${ACC}_dry"
fills_ok=1
mapfile -t fills < <("${PSQL[@]}" -At -F, -c "SELECT CASE WHEN direction ILIKE 'L%' OR direction ILIKE 'B%' THEN 'LONG' ELSE 'SHORT' END,
    to_char(entry_time AT TIME ZONE 'America/New_York', 'HH24:MI') FROM live_trades WHERE account_label = '$lab'
    AND (entry_time AT TIME ZONE 'America/New_York')::date = '$DAY' ORDER BY entry_time" 2>/dev/null || echo "__PSQL_FAILED__")
if [[ "${fills[*]:-}" == *__PSQL_FAILED__* ]]; then fills=(); fills_ok=0; fi
fmiss=(); fused=()
for w in "${want[@]}"; do
  (( fills_ok )) || break
  IFS=, read -r wm ws wt <<<"$w"; hit=0
  for i in "${!fills[@]}"; do
    [[ " ${fused[*]} " == *" $i "* ]] && continue
    IFS=, read -r fs ft <<<"${fills[$i]}"
    if [[ "$fs" == "$ws" ]] && (( $(mins "$ft") - $(mins "$wt") >= -1 && $(mins "$ft") - $(mins "$wt") <= 1 )); then fused+=("$i"); hit=1; break; fi
  done
  if (( ! hit )); then
    why=$(LC_ALL=C awk -v lo="$(TZ=America/New_York date -d "$DAY $wt" +%s)" '/\[PG-FEED\] warm-up: replaying/ {w=1} /warm-up complete/ {w=0; next}
          !w && match($0, /^\[([0-9]+)\./, m) { e = m[1] + 0;
          if (e >= lo - 90 && e <= lo + 150 && /rejected by risk|Signal SKIPPED|no_order/) { sub(/^\[[0-9.]+\] /, ""); print; exit } }' "$LOG" 2>/dev/null)
    fmiss+=("replay entry not filled: $w${why:+ — $why}")
  fi
done
for i in "${!fills[@]}"; do [[ " ${fused[*]} " == *" $i "* ]] || fmiss+=("fill without a replay entry: ${fills[$i]}"); done
miss=(); used=()
for w in "${want[@]}"; do
  IFS=, read -r wm ws wt <<<"$w"; hit=0
  for i in "${!got[@]}"; do
    [[ " ${used[*]} " == *" $i "* ]] && continue
    IFS=, read -r gm gs gt <<<"${got[$i]}"
    # the replay enters on the signal minute's print; the executor logs the signal at that bar's close (≤ 1 minute later)
    if [[ "$gm" == "$wm" && "$gs" == "$ws" ]] && (( $(mins "$gt") - $(mins "$wt") >= -1 && $(mins "$gt") - $(mins "$wt") <= 1 )); then
      used+=("$i"); hit=1; break; fi
  done
  (( hit )) || miss+=("replay only: $w")
done
for i in "${!got[@]}"; do [[ " ${used[*]} " == *" $i "* ]] || miss+=("executor only: ${got[$i]}"); done

{ echo "multi parity — $ACC $DAY (phase $phase)"
  echo "replay entries:   ${want[*]:-none}"
  echo "executor entries: ${got[*]:-none}"
  if (( fills_ok )); then echo "executor fills:   ${fills[*]:-none}  (live_trades '$lab')"; else echo "executor fills:   unavailable (Postgres) — not compared"; fi
  if (( ${#miss[@]} )); then printf 'MISMATCH: %s\n' "${miss[@]}"; else echo "OK — identical entries"; fi
  if (( ${#fmiss[@]} )); then printf 'FILL MISMATCH: %s\n' "${fmiss[@]}"; else echo "OK — every replay entry filled"; fi; } | tee "$REP"
miss+=("${fmiss[@]}")
if (( ${#miss[@]} )); then
  notify "🟠 multi parity $ACC $DAY: $(IFS='; '; echo "${miss[*]}") — see $REP"; exit 1
fi
exit 0
