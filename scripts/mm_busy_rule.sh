#!/usr/bin/env bash
# mm_busy_rule.sh — forward check of "skip the busiest Lighter markets" on the Premium paper copies (2026-10-31).
#
#   scripts/mm_busy_rule.sh                      label paper_prem44inv3, writes data/mm_gates/busy/{report.md,days.json}
#   MM_BUSY_LABEL=paper_prem44 scripts/mm_busy_rule.sh
#
# Why: the walk-forward market-choice test (CHANGES 2026-10-31; choose on 26–27 Oct, score 28–29) found past P&L does not
# persist, but the 8 busiest Lighter markets lost in both halves (train +$9.68, test −$51.73) while the 15 quieter ones
# made money in both (+$37.66 / +$28.41). 4 days and 23 markets — could be chance — so it is checked forward here.
#
# Rule, fixed before its data: for each complete UTC day d of the label's paper rows (mm_paper_daily), the BUSY set is the
# MM_BUSY_TOP (8) markets with the most Lighter trades on day d−1 (counted from the recorder archive, update/trade
# messages only). KEPT = every other market the copy traded on d. Score: KEPT net $ vs ALL net $ on day d.
# ADOPT (pre-registered): over the first 10 scored days, KEPT > ALL on ≥ 7 days AND KEPT total > ALL total.
#
# Read-only on Postgres and the archive. Trade counts are cached in data/mm_gates/busy/activity.tsv (day, market, trades).
# Always exits 0 (called from mm_gates.sh). Env: MM_BUSY_LABEL, MM_BUSY_TOP (8), MM_BUSY_ARCHIVE
# (/media/theone/381C48C51C48803C/rithmic_dex/lighter), MM_BUSY_OUT (data/mm_gates/busy).
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 0
LABEL="${MM_BUSY_LABEL:-paper_prem44inv3}"
TOP="${MM_BUSY_TOP:-8}"
ARCH="${MM_BUSY_ARCHIVE:-/media/theone/381C48C51C48803C/rithmic_dex/lighter}"
OUT="${MM_BUSY_OUT:-$ROOT/data/mm_gates/busy}"
mkdir -p "$OUT"
CACHE="$OUT/activity.tsv"; touch "$CACHE"

PW=$(grep -E '^PG_PASSWORD=' .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"")
[ -n "$PW" ] || { echo "mm_busy_rule: no PG_PASSWORD in .env"; exit 0; }
q() { PGPASSWORD="$PW" psql -h localhost -U rithmic_user -d rithmic -At -F $'\t' -v ON_ERROR_STOP=1 -c "$1"; }
TODAY=$(date -u +%F)

# the label's complete days and per-market P&L
ROWS=$(q "select day, market, pnl from mm_paper_daily where label = '$LABEL' and day < '$TODAY' order by day, market") || {
    echo "mm_busy_rule: query failed"; exit 0; }
[ -n "$ROWS" ] || { echo "mm_busy_rule: no complete days for $LABEL yet"; echo "# Busy-market rule — $LABEL: no complete paper days yet" > "$OUT/report.md"; exit 0; }
echo "$ROWS" > "$OUT/rows.tsv"

# trade counts for every (d−1, market) needed, cached
for D in $(cut -f1 "$OUT/rows.tsv" | sort -u); do
    P=$(date -u -d "$D -1 day" +%F)
    for M in $(cut -f2 "$OUT/rows.tsv" | sort -u); do
        grep -q "^$P	$M	" "$CACHE" && continue
        F="$ARCH/$M/$P.jsonl.zst"
        [ -f "$F" ] || continue
        N=$(zstdcat "$F" 2>/dev/null | grep '"update/trade"' | grep -o '"trade_id"' | wc -l)
        printf '%s\t%s\t%s\n' "$P" "$M" "$N" >> "$CACHE"
    done
done

awk -F'\t' -v top="$TOP" -v label="$LABEL" '
  FNR == NR { act[$1 FS $2] = $3; next }                       # activity.tsv: day, market, trades
  { pnl[$1 FS $2] = $3; days[$1] = 1; mk[$1] = mk[$1] FS $2 }  # rows.tsv: day, market, pnl
  END {
    n = asorti(days, ds)
    printf "# Busy-market rule — forward check on %s\n\n", label
    printf "Rule (pre-registered 2026-10-31): skip the %d markets with the most Lighter trades the day before. ", top
    printf "ADOPT if, over the first 10 scored days, kept > all on >= 7 days AND in total.\n\n"
    printf "| day | busy (skipped) | all $ | kept $ | kept better |\n|---|---|---|---|---|\n"
    scored = 0; better = 0; ta = 0; tk = 0; json = "["
    for (i = 1; i <= n; i++) {
      d = ds[i]; cmd = "date -u -d \"" d " -1 day\" +%F"; cmd | getline p; close(cmd)
      m = split(substr(mk[d], 2), ms, FS)
      # rank markets of day d by trades on p
      k = 0; delete ord
      for (j = 1; j <= m; j++) if ((p FS ms[j]) in act) { k++; ord[k] = act[p FS ms[j]] FS ms[j] }
      if (k < top + 1) { printf "| %s | (no archive counts for %s) | | | |\n", d, p; continue }
      # sort descending by trades
      for (a = 1; a <= k; a++) for (b = a + 1; b <= k; b++) { split(ord[a], x, FS); split(ord[b], y, FS); if (y[1] + 0 > x[1] + 0) { tmp = ord[a]; ord[a] = ord[b]; ord[b] = tmp } }
      delete busy; bl = ""
      for (a = 1; a <= top; a++) { split(ord[a], x, FS); busy[x[2]] = 1; bl = bl (a > 1 ? ", " : "") x[2] }
      all = 0; kept = 0
      for (j = 1; j <= m; j++) { v = pnl[d FS ms[j]] + 0; all += v; if (!(ms[j] in busy)) kept += v }
      scored++; if (scored <= 10) { ta += all; tk += kept; if (kept > all) better++ }
      printf "| %s | %s | %.2f | %.2f | %s |\n", d, bl, all, kept, (kept > all ? "yes" : "no")
      json = json (scored > 1 ? "," : "") sprintf("{\"day\":\"%s\",\"all\":%.4f,\"kept\":%.4f}", d, all, kept)
    }
    json = json "]"
    s10 = scored < 10 ? scored : 10
    verdict = scored < 10 ? sprintf("COUNTING %d/10", scored) : ((better >= 7 && tk > ta) ? "ADOPT" : "REJECT")
    printf "\nFirst %d scored days: kept better on %d; all $ %.2f vs kept $ %.2f → **%s**\n", s10, better, ta, tk, verdict
    printf "%s\n", json > "/dev/stderr"
  }' "$CACHE" "$OUT/rows.tsv" > "$OUT/report.md" 2> "$OUT/days.json"
tail -1 "$OUT/report.md"
