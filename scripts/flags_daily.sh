#!/usr/bin/env bash
# flags_daily.sh — the evening check of the wick-flag forward test (2026-11-04, founder: "how can we overview validate and optimize"
# the flags → "do all"; research/preregistered/2026-11-04_wick_flag_forward.md + _wick_flag_variants.md).
#
#   scripts/flags_daily.sh [YYYY-MM-DD]          (default: today's ET date; weekdays 16:40 ET via deploy/flags-daily.timer)
#
# 1. VALIDATE: exports the session's NQ 1-minute bars (bars_1m, 6 days back so wf_gap has the prior session) into a private cache, replays each dry arm's config through the
#    same bot code (research/programs/wick_flag_replay.cpp) and compares the entries (chart, side, minute ± 1, price) with the
#    arm's log ("[TREND wick_flag] LONG/SHORT signal @px (wick_flag_Nm)"). Arm C's book-gate skips ("gate 'imbalance_inv'") come
#    from its log: a replay entry skipped by the gate is GATED, not a mismatch (C diverges from the replay after a skip).
# 2. OVERVIEW (since the start, from Postgres): per dry arm (live_trades '<arm>_dry') and per paper variant (paper_trades wf_*):
#    trades, flag-days, $, net R per trade at today's cost ((pts − 1.36 − 0.5 on stops) ÷ stop), target-hit %, 1-minute flags
#    stopped inside their first minute, and where cumulative net R per flag-day sits in data/flags_forward/band.csv (2019-24
#    bootstrap; regenerate with research/programs/wick_flag_band.py).
# Report: data/flags_forward/<date>.txt + report.md (newest first). One Telegram line (grid-notify) only on a parity mismatch of
# arm A/B, or a forward path under the band's 5th percentile. Read-only on Postgres; never touches an executor.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
DAY="${1:-$(TZ=America/New_York date +%F)}"; D8=${DAY//-/}
OUTD="data/flags_forward"; CACHE="$OUTD/cache"; mkdir -p "$CACHE"; REP="$OUTD/$DAY.txt"
ARMS=(lucid50flex_flags lucid50flex_flags_risk lucid50flex_flags_book lucid50flex_flags_gap lucid50flex_flags_gapx lucid50flex_flags_1nq
      abk_flags lucidflex_abk_flags etfeod_abk_flags)
# 2026-11-18: the three *_abk_flags books (arm F rule, running since 2026-11-10) are the flag books now — the lucid50flex_flags*
# arms stopped. They take the SAME flags at 10 / 3 / 2 MNQ: read one of them, never sum the three. band.csv was bootstrapped from
# the old arm-A rule, so for the abk books the band is not shown and never alerts.
notify() { [[ -n "${FLAGS_DAILY_QUIET:-}" ]] && return 0; for b in "$HOME/.local/bin/grid-notify" "$HOME/.config/ecosystem/bin/grid-notify"; do
             [[ -x "$b" ]] && { "$b" "$1" >/dev/null 2>&1 || true; return; }; done; }
# .env holds secrets with shell metacharacters — grep the PG keys out, never source it
env_get() { grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" || true; }
export PGPASSWORD="$(env_get PG_PASSWORD)"
PSQL=(psql -X -q -At -F, -h "$(env_get PG_HOST | sed 's/^$/127.0.0.1/')" -U "$(env_get PG_USER | sed 's/^$/rithmic_user/')" -d "$(env_get PG_DB | sed 's/^$/rithmic/')" -v ON_ERROR_STOP=1)

"${PSQL[@]}" -c "\copy (SELECT extract(epoch FROM (minute AT TIME ZONE 'America/New_York'))::bigint, open, high, low, close, volume FROM bars_1m WHERE symbol = 'NQ' AND minute >= ('$DAY'::date - 6) AND minute < ('$DAY'::date + 1) ORDER BY minute) TO '$CACHE/NQ.csv.tmp' CSV" \
  || { echo "bars_1m export failed"; exit 2; }
mv "$CACHE/NQ.csv.tmp" "$CACHE/NQ.csv"
BIN="$OUTD/wick_flag_replay"
if [[ ! -x "$BIN" || research/programs/wick_flag_replay.cpp -nt "$BIN" || src/execution/trend_strategy.hpp -nt "$BIN" ]]; then
  g++ -O2 -std=c++20 -Isrc/execution -Isrc research/programs/wick_flag_replay.cpp -o "$BIN.tmp" -w 2>/dev/null && mv "$BIN.tmp" "$BIN" \
    || { echo "wick_flag_replay build failed"; exit 2; }
fi
mins() { local h=${1%%:*} m=${1##*:}; echo $(( 10#$h * 60 + 10#$m )); }
# D0 is also used by the 1 NQ plan below: set it here, not only inside the arm loop (2026-11-18: with every arm skipped it stayed
# empty and the plan recorded 0 trades on every day from 2026-11-06 to 11-17 — those days were re-run)
D0=$(date -d "$DAY - 6 days" +%Y%m%d)
alerts=(); out=()
out+=("flags daily — $DAY")
for acc in "${ARMS[@]}"; do
  cfg="config/${acc}_config.json"; log="data/logs/nq_executor_${acc}.log"
  [[ -f "$cfg" ]] || continue
  if ! systemctl --user is-enabled "nq-executor-local@$acc" >/dev/null 2>&1 && ! systemctl --user is-active "nq-executor-local@$acc" >/dev/null 2>&1; then
    out+=("  $acc: not running — skipped"); continue; fi
  D0=$(date -d "$DAY - 6 days" +%Y%m%d)
  mapfile -t want < <("$BIN" "$cfg" "$CACHE" "$D0" "$D8" 2>/dev/null | awk -F, -v d="$D8" '$1 == d { print $2","$3","$4","$5 }')
  lo=$(TZ=America/New_York date -d "$DAY 00:00" +%s); hi=$(TZ=America/New_York date -d "$DAY 23:59:59" +%s)
  # executor lines of that ET date, outside a restart's warm-up replay
  mapfile -t lines < <(LC_ALL=C awk -v lo="$lo" -v hi="$hi" '/\[PG-FEED\] warm-up: replaying/ {w=1} /warm-up complete/ {w=0; next}
      !w && /\[TREND wick_flag\] (LONG|SHORT) signal|Signal SKIPPED — gate .imbalance_inv/ && match($0, /^\[([0-9]+)\./, m) { e = m[1] + 0; if (e >= lo && e <= hi) print }' "$log" 2>/dev/null)
  # (2026-11-05: only the two line kinds the loop below reads — the loop forks sed + date per line, and a live day's log carries
  # ~10^5 TRAIL-CHECK lines per arm: the unfiltered loop ran for over 20 minutes)
  if ! LC_ALL=C awk -v lo="$lo" -v hi="$hi" 'match($0, /^\[([0-9]+)\./, m) { e = m[1] + 0; if (e >= lo && e <= hi) { f = 1; exit } } END { exit !f }' "$log" 2>/dev/null; then
    out+=("  $acc: NOT COMPARED — no log line on $DAY (not running)"); continue; fi
  # 2026-11-27: on a CME holiday / early close the executor halts entries by its own calendar check (executor_main.cpp "CME early
  # close before the flatten time") — the replay has no calendar, so its flags that day are NOT a mismatch (false RED on 2026-11-26).
  if LC_ALL=C awk -v lo="$lo" -v hi="$hi" '/HALTED:CME (holiday|early close)/ && match($0, /^\[([0-9]+)\./, m) { e = m[1] + 0; if (e >= lo && e <= hi) { f = 1; exit } } END { exit !f }' "$log" 2>/dev/null; then
    out+=("  $acc: CALENDAR HALT — CME holiday / early close, entries halted by design · replay flags not taken: ${#want[@]} (not a mismatch)"); continue; fi
  got=(); gated=()
  for l in "${lines[@]}"; do
    ep=$(sed -E 's/^\[([0-9]+)\..*/\1/' <<<"$l"); t=$(TZ=America/New_York date -d "@$ep" +%H:%M)
    if [[ "$l" =~ \[TREND\ wick_flag\]\ (LONG|SHORT)\ signal\ @([0-9.]+)\ \((wick_flag_[0-9]+m)\) ]]; then
      got+=("${BASH_REMATCH[3]},${BASH_REMATCH[1]},$t,${BASH_REMATCH[2]}")
    elif [[ "$l" == *"Signal SKIPPED — gate 'imbalance_inv'"* ]]; then gated+=("$t"); fi
  done
  miss=(); used=(); ngated=0
  for w in "${want[@]}"; do
    IFS=, read -r wy ws wt wp <<<"$w"; hit=0
    for i in "${!got[@]}"; do
      [[ " ${used[*]} " == *" $i "* ]] && continue
      IFS=, read -r gy gs gt gp <<<"${got[$i]}"
      d=$(( $(mins "$gt") - $(mins "$wt") ))
      if [[ "$gy" == "$wy" && "$gs" == "$ws" ]] && (( d >= -1 && d <= 1 )) && awk -v a="$gp" -v b="$wp" 'BEGIN{exit !((a-b)^2 < 1e-4)}'; then
        used+=("$i"); hit=1; break; fi
    done
    # the executor logs the strategy's signal BEFORE a book gate skips it — a matched signal that was then gated is gated, not filled
    if (( hit == 1 )); then
      for g in "${gated[@]:-}"; do [[ -n "$g" ]] || continue; d=$(( $(mins "$g") - $(mins "$wt") )); (( d >= -1 && d <= 1 )) && { ngated=$((ngated + 1)); break; }; done
    fi
    if (( ! hit )); then
      for g in "${gated[@]:-}"; do [[ -n "$g" ]] || continue; d=$(( $(mins "$g") - $(mins "$wt") )); (( d >= -1 && d <= 1 )) && { hit=2; break; }; done
      (( hit == 2 )) && ngated=$((ngated + 1)) || miss+=("replay only: $w")
    fi
  done
  for i in "${!got[@]}"; do [[ " ${used[*]} " == *" $i "* ]] || miss+=("executor only: ${got[$i]}"); done
  # fills, not only signals (2026-11-05): the book's live_trades rows that ET day vs the replay's trades
  # fills matched one by one (side + minute ± 1) — a missed fill and an extra fill must not net to OK; psql down = "unavailable"
  if fl=$("${PSQL[@]}" -c "SELECT CASE WHEN direction ILIKE 'L%' OR direction ILIKE 'B%' THEN 'LONG' ELSE 'SHORT' END, to_char(entry_time AT TIME ZONE 'America/New_York', 'HH24:MI')
          FROM live_trades WHERE account_label = '${acc}_dry' AND (entry_time AT TIME ZONE 'America/New_York')::date = '$DAY' ORDER BY entry_time" 2>/dev/null); then
    mapfile -t fills <<<"$fl"; [[ -z "${fills[0]:-}" ]] && fills=()
    fu=(); fmiss=()
    for w in "${want[@]}"; do
      IFS=, read -r wy ws wt wp <<<"$w"; hit=0
      for i in "${!fills[@]}"; do
        [[ " ${fu[*]} " == *" $i "* ]] && continue
        IFS=, read -r fs ft <<<"${fills[$i]}"; d=$(( $(mins "$ft") - $(mins "$wt") ))
        if [[ "$fs" == "$ws" ]] && (( d >= -1 && d <= 1 )); then fu+=("$i"); hit=1; break; fi
      done
      (( hit )) || fmiss+=("replay $wy $ws $wt not filled")
    done
    for i in "${!fills[@]}"; do [[ " ${fu[*]} " == *" $i "* ]] || fmiss+=("fill ${fills[$i]} without a replay trade"); done
    out+=("  $acc: replay ${#want[@]} · executor signals ${#got[@]} · fills ${#fills[@]} · book-gated ${ngated}")
    if (( ${#fmiss[@]} > ngated )); then
      for m in "${fmiss[@]}"; do out+=("      FILL MISMATCH: $m"); done
      [[ "$acc" != lucid50flex_flags_book ]] && alerts+=("$acc fills: ${fmiss[*]}")
    fi
  else out+=("  $acc: replay ${#want[@]} · executor signals ${#got[@]} · fills unavailable (Postgres)"); fi
  for w in "${want[@]}"; do out+=("      replay   $w"); done
  for g in "${got[@]}"; do out+=("      executor $g"); done
  if (( ${#miss[@]} )); then
    for m in "${miss[@]}"; do out+=("      MISMATCH $m"); done
    # arm C follows the replay only until its first gate skip — its mismatches after one are expected
    if [[ "$acc" != lucid50flex_flags_book || $ngated -eq 0 ]]; then alerts+=("$acc parity: ${miss[*]}"); fi
  else out+=("      OK — identical entries"); fi
done

# OVERVIEW since the start: net R per trade at today's cost; flag-day = an ET date with a trade
kpi_sql() {  # $1 = FROM ... WHERE ... (rows: day, pts, stop_pts, usd, reason, secs)
  echo "WITH t AS ($1) SELECT count(*), count(DISTINCT day), round(coalesce(sum(usd),0)::numeric,0),
    round(avg((pts - 1.36 - CASE WHEN reason ILIKE '%stop%' THEN 0.5 ELSE 0 END) / nullif(stop_pts,0))::numeric,3),
    round(100.0 * avg(CASE WHEN reason ILIKE '%target%' OR reason ILIKE '%tp%' OR reason ILIKE '%take_profit%' THEN 1 ELSE 0 END)::numeric,0),
    sum(CASE WHEN reason ILIKE '%stop%' AND secs < 60 THEN 1 ELSE 0 END),
    round(coalesce(sum((pts - 1.36 - CASE WHEN reason ILIKE '%stop%' THEN 0.5 ELSE 0 END) / nullif(stop_pts,0)),0)::numeric,2) FROM t"; }
band_at() {  # $1 flag-days, $2 cumulative net R → position in the band
  awk -F, -v n="$1" -v r="$2" 'NR>1 && $1+0 <= n+0 { row=$0 } END { if (row == "") { print "band: < 5 flag-days"; exit }
    split(row, b, ","); pos = r < b[2] ? "BELOW p05" : r < b[3] ? "p05-p25" : r < b[5] ? "p25-p75" : r < b[6] ? "p75-p95" : "ABOVE p95";
    printf "band @%d days: p05 %s · p50 %s · p95 %s · 2025-26 path %s → %s", b[1], b[2], b[4], b[6], b[7], pos }' "$OUTD/band.csv"; }
# forward watch (2026-11-06, research/preregistered/2026-11-05_flag_day_drivers.md T3 — failed on history, p 0.28, but positive in every
# rolling year): the 09:30-09:44 range ÷ its mean over the previous 20 sessions; WIDE = ≥ 1.14 (the 2010-18 top-tercile cut). Logged
# per day so flag results on wide vs other mornings can be compared forward. bars_1m, RTH sessions with a 09:30 bar.
wide=$("${PSQL[@]}" -c "WITH s AS (SELECT (minute AT TIME ZONE 'America/New_York')::date AS d, max(high) - min(low) AS r
          FROM bars_1m WHERE symbol = 'NQ' AND minute >= ('$DAY'::date - 45) AND minute < ('$DAY'::date + 1)
            AND (minute AT TIME ZONE 'America/New_York')::time >= '09:30' AND (minute AT TIME ZONE 'America/New_York')::time < '09:45'
          GROUP BY 1 HAVING count(*) >= 14),
        t AS (SELECT d, r, avg(r) OVER (ORDER BY d ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING) AS m,
                     count(*) OVER (ORDER BY d ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING) AS n FROM s)
        SELECT round(r::numeric, 2), round((r / nullif(m, 0))::numeric, 2), n FROM t WHERE d = '$DAY'" 2>/dev/null)
IFS=, read -r or15 wratio wn <<<"$wide"
if [[ -n "${wratio:-}" && "${wn:-0}" -ge 20 ]]; then
  out+=("" "opening 09:30-09:44 range ${or15} pts = ${wratio} × its 20-session mean → $(awk -v x="$wratio" 'BEGIN{print (x >= 1.14 ? "WIDE" : "normal")}') (forward watch, 2026-11-05 T3)")
else out+=("" "opening range ratio unavailable (bars_1m)"); fi
out+=("" "overview since the start (net R at today's cost; band = 2019-24 bootstrap of cumulative net R per flag-day)")
for acc in "${ARMS[@]}"; do
  q=$(kpi_sql "SELECT (entry_time AT TIME ZONE 'America/New_York')::date AS day, pnl_points AS pts, abs(entry_price - sl_price) AS stop_pts,
      pnl_usd AS usd, exit_reason AS reason, extract(epoch FROM exit_time - entry_time) AS secs FROM live_trades WHERE account_label = '${acc}_dry'")
  IFS=, read -r n nd usd rpt hit fast cum < <("${PSQL[@]}" -c "$q" 2>/dev/null) || continue
  [[ -n "${n:-}" ]] || continue
  # dry fills are at the signal price and pnl_usd carries only the config's commission_rt (1.82 / MNQ): the "$ at live cost" figure
  # charges what the research and a live account pay — 1.36 pts round trip (= $2.72 / MNQ) and 0.5 pt more on a stop exit (2026-11-06)
  ulive=$("${PSQL[@]}" -c "SELECT round(coalesce(sum(pnl_usd - qty * (2 * 1.36 - 1.82) - CASE WHEN exit_reason ILIKE '%stop%' THEN qty * 2 * 0.5 ELSE 0 END),0)::numeric,0)
          FROM live_trades WHERE account_label = '${acc}_dry'" 2>/dev/null)
  if [[ "$acc" == *abk_flags ]]; then b="band: n/a (band.csv is the old rule's)"; else b=$(band_at "$nd" "$cum"); fi; out+=("  $acc: $n trades / $nd flag-days · \$$usd (dry) · \$${ulive:-–} at live cost · net R/trade ${rpt:-–} · target hit ${hit:-–}% · 1-min stop-outs $fast · cum ${cum}R · $b")
  [[ "$b" == *"BELOW p05"* ]] && alerts+=("$acc below the band's 5th percentile after $nd flag-days")
done
for sid in wf_base wf_book wf_2to5 wf_first_pb wf_one_day wf_be1r wf_gap wf_gap_1300 wf_gap_t125 wf_gap_book wf_gap_2to5 wf_gap_firstpb wf_gap_be1r wf_gap_oneday wf_gap_noearn sig_wick_flag_gap; do
  q=$(kpi_sql "SELECT (entry_time AT TIME ZONE 'America/New_York')::date AS day, pnl_pts AS pts,
      NULL::numeric AS stop_pts, pnl_usd AS usd, exit_reason AS reason,
      extract(epoch FROM exit_time - entry_time) AS secs FROM paper_trades WHERE strategy_id = '$sid' AND account_label = 'tradeify'")
  # paper_trades carry no stop price → $, counts and target hits only (compare variants with wf_base, never with the dry arms in $)
  IFS=, read -r n nd usd _ hit fast _ < <("${PSQL[@]}" -c "$q" 2>/dev/null) || continue
  [[ -n "${n:-}" ]] && out+=("  paper $sid: $n trades / $nd flag-days · \$$usd (1 MNQ) · target hit ${hit:-–}% · 1-min stop-outs $fast")
done
# 1 NQ plan (2026-11-07, docs/plan_1nq_2026-11-07.md): the day's gap-side flags replayed at a fixed 1 NQ with each exit, appended
# to data/flags_forward/plan_1nq.csv (day,exit,trades,usd — the day's lines are replaced on a re-run) and summed since the start.
P1="config/lucid50flex_flags_1nq_config.json"; PL="$OUTD/plan_1nq.csv"
if [[ -f "$P1" ]]; then
  p1_run() {  # $1 exit name, then env assignments / trailing args after "--"
    local name="$1"; shift; local envs=() args=()
    while [[ $# -gt 0 && "$1" != "--" ]]; do envs+=("$1"); shift; done; [[ "${1:-}" == "--" ]] && shift; args=("$@")
    env "${envs[@]}" "$BIN" "${CFG:-$P1}" "$CACHE" "$D0" "$D8" "${args[@]}" 2>/dev/null \
      | awk -F, -v d="$D8" -v n="$name" -v w="${W:-1}" '$1 == d { k++; u += $11 * w } END { printf "%s,%s,%d,%.2f\n", d, n, k, u }'
  }
  tmp=$(mktemp); [[ -f "$PL" ]] && grep -v "^$D8," "$PL" > "$tmp" || true
  { p1_run measured_move
    p1_run break_even_1R EXIT_BE=1
    p1_run trail -- trail
    p1_run split_1x_1.5x EXIT_TGT=split
    p1_run scaleout_0.5R_betrail SPLIT_FIRST=0.5 SPLIT_REST=betrail
    p1_run ladder_1_1.25_1.5_2 LADDER=1,1.25,1.5,2            # 2026-11-07_flag_ladder_addon.md L1 (near-miss, forward watch)
    p1_run addon_at_0.5R ADD=strength ADD_AT=0.5              # same file, B1: a second NQ once the flag is +0.5 R
    # grid: 1/3 at the break + 1/3 wick-candle-middle limit + 1/3 flag-middle limit (needs micros: ≈ 3 + 3 + 4 MNQ for 1 NQ)
    g=0; gn=0
    for e in break wickmid flagmid; do
      jq --arg e "$e" '. + {wf_entry: $e}' "$P1" > "$CACHE/p1_$e.json"
      IFS=, read -r _ _ k u < <(CFG="$CACHE/p1_$e.json" W=0.3333333 p1_run grid_leg)
      g=$(awk -v a="$g" -v b="$u" 'BEGIN { printf "%.2f", a + b }'); gn=$((gn + k))
    done
    echo "$D8,grid_3_levels,$gn,$g"; } >> "$tmp"
  sort -t, -k1,1 -k2,2 "$tmp" > "$PL"; rm -f "$tmp"
  out+=("" "1 NQ plan — the day's gap-side flags at 1 NQ by exit (\$ at the config's fee; since the start; docs/plan_1nq_2026-11-07.md)")
  while IFS= read -r line; do out+=("  $line"); done < <(awk -F, -v d="$D8" '
      { n[$2] += $3; u[$2] += $4; if ($4 + 0 != 0 || $3 > 0) days[$2]++; if ($1 == d) { td[$2] = $3; tu[$2] = $4 } ; seen[$1] = 1 }
      END { for (k in n) printf "%-24s today %d trades $%+.0f | since start %d trades $%+.0f over %d sessions\n", k, td[k], tu[k], n[k], u[k], length(seen) }' "$PL" | sort)
fi
# order book in the minute before each forward flag (2026-11-18, research/preregistered/2026-11-18_flag_book_forward.md): a count
# toward the ONE judgement at 100 flags; rebuilt from Postgres every run → data/flags_forward/book_log.csv. Never fatal, never alerts.
out+=("")
if bk=$(python3 research/programs/flag_book_log.py 2>/dev/null); then while IFS= read -r line; do out+=("$line"); done <<<"$bk"
else out+=("order book at the flag break: log unavailable (flag_book_log.py failed)"); fi
printf '%s\n' "${out[@]}" | tee "$REP"
{ echo "# Wick-flag forward test — daily (scripts/flags_daily.sh)"; echo; for f in $(ls -r "$OUTD"/20*.txt 2>/dev/null | head -30); do
    echo '```'; cat "$f"; echo '```'; echo; done; } > "$OUTD/report.md"
if (( ${#alerts[@]} )); then notify "🟠 flags $DAY: $(IFS='; '; echo "${alerts[*]}") — see $REP"; exit 1; fi
exit 0
