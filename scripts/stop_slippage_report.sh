#!/usr/bin/env bash
# stop_slippage_report.sh — what a stop would really have cost: every DRY stop exit and stop-order entry of the last N days, measured
# against the collector's own NQ ticks (2026-11-27, founder: "do all of them" — the plan's biggest unknown; every prop test assumed 1 tick).
#
#   scripts/stop_slippage_report.sh [--days 30] [--quiet]     → data/stop_slippage/report.md + trades.csv (+ one line on stdout)
#
# A dry fill is simulated at the crossing print. This asks what the market did right after: for each stop exit (and each stop-order
# entry) it takes the first NQ trade at or through the level, then the WORST trade for our side within 100 ms, 250 ms and 1 s of it.
#   at the print  = a stop resting at the exchange, filled by the next trade (the dry assumption, the floor of the cost)
#   100 / 250 ms  = the same stop when the book is thin for a moment, or a client-side stop with a fast link
#   1 s           = a client-side stop on our measured feed delay (0.1-0.5 s) plus order latency — the ceiling
# Slippage is SIGNED in ticks (+ = worse for us), 1 tick = 0.25 pt = $5 per NQ, $0.50 per MNQ.
# Rows: live_trades of every "_dry" label, exit_reason stop_loss with the exit within 1 pt of sl_price (fixed stops — trailed exits record
# a moved level and are left out), de-duplicated across books that took the same trade. Read-only. It measures the tape, not our orders:
# the only true number is a live fill, so this is an estimate until the 1-micro live probe has run.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
DAYS=30; QUIET=0
while [[ $# -gt 0 ]]; do case "$1" in --days) DAYS="${2:?}"; shift ;; --quiet) QUIET=1 ;; *) echo "unknown argument: $1"; exit 2 ;; esac; shift; done
OUT=data/stop_slippage; mkdir -p "$OUT"
env_get() { grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" || true; }
export PGPASSWORD="$(env_get PG_PASSWORD)"
PSQL=(psql -X -q -At -F, -h "$(env_get PG_HOST | sed 's/^$/127.0.0.1/')" -U "$(env_get PG_USER | sed 's/^$/rithmic_user/')" -d "$(env_get PG_DB | sed 's/^$/rithmic/')" -v ON_ERROR_STOP=1)
"${PSQL[@]}" -c "\copy (
WITH ev AS (
  SELECT DISTINCT ON (kind, dir, lvl, date_trunc('second', t0)) kind, dir, lvl, t0, account_label, (ABS(sl_price - entry_price) * 4)::int AS risk_ticks FROM (
    SELECT 'stop exit' AS kind, CASE WHEN direction = 'LONG' THEN -1 ELSE 1 END AS dir, sl_price AS lvl, exit_time AS t0, account_label, sl_price, entry_price
      FROM live_trades WHERE account_label LIKE '%\_dry' AND instrument IN ('NQ', 'MNQ') AND exit_reason = 'stop_loss' AND ABS(exit_price - sl_price) <= 1.0
       AND exit_time > now() - interval '$DAYS days'
    UNION ALL
    SELECT 'stop entry', CASE WHEN direction = 'LONG' THEN 1 ELSE -1 END, trigger_price, entry_time, account_label, sl_price, entry_price
      FROM live_trades WHERE account_label LIKE '%\_dry' AND instrument IN ('NQ', 'MNQ') AND trigger_price > 0 AND strategy ILIKE '%FLAG%'
       AND entry_time > now() - interval '$DAYS days') x
  ORDER BY kind, dir, lvl, date_trunc('second', t0), account_label)
SELECT ev.kind, to_char(ev.t0 AT TIME ZONE 'America/New_York', 'YYYY-MM-DD HH24:MI:SS.MS'), ev.account_label, ev.dir, ev.lvl, ev.risk_ticks, f.ts IS NOT NULL,
       round(((f.price - ev.lvl) * ev.dir * 4)::numeric, 0),
       round(((w1.px - ev.lvl) * ev.dir * 4)::numeric, 0), round(((w2.px - ev.lvl) * ev.dir * 4)::numeric, 0), round(((w3.px - ev.lvl) * ev.dir * 4)::numeric, 0)
  FROM ev
  LEFT JOIN LATERAL (SELECT ts_event AS ts, price FROM ticks WHERE symbol = 'NQ' AND ts_event >= ev.t0 - interval '3 seconds' AND ts_event <= ev.t0 + interval '3 seconds'
                       AND (price - ev.lvl) * ev.dir >= 0 ORDER BY ts_event, seq LIMIT 1) f ON true
  LEFT JOIN LATERAL (SELECT CASE WHEN ev.dir = 1 THEN max(price) ELSE min(price) END AS px FROM ticks WHERE symbol = 'NQ' AND ts_event >= f.ts AND ts_event <= f.ts + interval '100 milliseconds') w1 ON true
  LEFT JOIN LATERAL (SELECT CASE WHEN ev.dir = 1 THEN max(price) ELSE min(price) END AS px FROM ticks WHERE symbol = 'NQ' AND ts_event >= f.ts AND ts_event <= f.ts + interval '250 milliseconds') w2 ON true
  LEFT JOIN LATERAL (SELECT CASE WHEN ev.dir = 1 THEN max(price) ELSE min(price) END AS px FROM ticks WHERE symbol = 'NQ' AND ts_event >= f.ts AND ts_event <= f.ts + interval '1 second') w3 ON true
  ORDER BY 1, 2) TO '$OUT/trades.csv.tmp' CSV" || { echo "stop_slippage: the query failed"; exit 2; }
mv "$OUT/trades.csv.tmp" "$OUT/trades.csv"
python3 - "$OUT" "$DAYS" <<'PY'
import csv, sys, statistics as S, datetime
out, days = sys.argv[1], sys.argv[2]
rows = [r for r in csv.reader(open(f'{out}/trades.csv'))]
L = [f'# Stop slippage against the tape — dry books, last {days} days ({datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC)', '',
     'Signed ticks, + = worse for us. 1 tick = $5 per NQ, $0.50 per MNQ. A dry fill is taken at the print; the other columns are the worst',
     'trade for our side within that time of the first trade through the level. Estimates from the tape — a live fill is the only true number.', '']
line = ''
for kind in ('stop exit', 'stop entry'):
    X = [r for r in rows if r[0] == kind and r[6] == 't']; miss = sum(1 for r in rows if r[0] == kind and r[6] != 't')
    L += [f'## {"Stop exits" if kind == "stop exit" else "Stop-order entries"} — {len(X)} measured' + (f' ({miss} with no trade through the level within 3 s, left out)' if miss else ''), '']
    if not X: L += ['none in the window', '']; continue
    L += ['| fill assumed | mean | median | 9 in 10 at or under | worst | mean $ per NQ |', '|---|---|---|---|---|---|']
    for lab, c in (('at the print', 7), ('within 100 ms', 8), ('within 250 ms', 9), ('within 1 s', 10)):
        v = sorted(float(r[c]) for r in X if r[c] != ''); p90 = v[int(0.9 * (len(v) - 1))]
        L.append(f'| {lab} | {S.mean(v):+.2f} | {S.median(v):+.1f} | {p90:+.0f} | {v[-1]:+.0f} | ${S.mean(v) * 5:+.2f} |')
        if kind == 'stop exit' and c in (7, 9): line += f'{lab} {S.mean(v):+.2f} ticks (9 in 10 ≤ {p90:+.0f}) · '
    if kind == 'stop exit':
        rk = [float(r[5]) for r in X if r[5] not in ('', '0')]
        if rk: L += ['', f'Typical stop distance of these trades: median {S.median(rk):.0f} ticks, so 1 tick of slippage = {100 / S.median(rk):.1f} % of the risk.']
    L.append('')
open(f'{out}/report.md', 'w').write('\n'.join(L) + '\n')
n = sum(1 for r in rows if r[0] == 'stop exit' and r[6] == 't')
print(f'stop slippage, {n} dry stop exits in {days} days: ' + (line.rstrip(' ·') if line else 'nothing to measure') + f' → {out}/report.md')
PY
