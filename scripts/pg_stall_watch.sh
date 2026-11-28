#!/usr/bin/env bash
# pg_stall_watch.sh — name the cause of a database stall while it is happening (2026-11-27, founder: "do 2 and 3").
# On 2026-11-13 12:22 ET and 2026-11-18 15:42 / 15:46 ET the dry executors saw no ticks for 36-61 s: the collector's own
# `INSERT INTO ticks` was cancelled by its statement timeout at the same second. The Postgres log shows THAT it was slow, not WHY.
#
#   scripts/pg_stall_watch.sh            the loop (user unit pg-stall-watch, deploy/pg-stall-watch.service): one cheap look every 5 s
#   scripts/pg_stall_watch.sh --once     one look, prints what it would record
#   scripts/pg_stall_watch.sh --report   the recorded stalls, grouped by what the insert was waiting on
#
# One look = one query on pg_stat_activity. A STALL is an active statement matching PATTERN (default: the collector's inserts into
# ticks / bbo) that has been running ≥ THRESH seconds (default 3). When one is seen it records, as one JSON line in
# data/logs/pg_stall_watch.jsonl: the statement's wait_event_type / wait_event (Lock = waiting for another session; IO = the disk;
# LWLock WALWrite / BufferMapping = internal contention), the sessions BLOCKING it (pg_blocking_pids) with their statements, every
# other statement running ≥ 3 s, ungranted locks, and the box: /proc/pressure/io and memory, swap, load.
# If the look itself cannot connect or answer within 4 s, that is recorded too ("probe_failed") with the same box figures.
# Read-only. It never cancels or kills anything. Log grows only when something is wrong.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
LOG=data/logs/pg_stall_watch.jsonl; THRESH="${PG_STALL_THRESH:-3}"; EVERY="${PG_STALL_EVERY:-5}"
PATTERN="${PG_STALL_PATTERN:-INSERT INTO (ticks|bbo) }"
env_get() { grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" || true; }
export PGPASSWORD="$(env_get PG_PASSWORD)" PGCONNECT_TIMEOUT=3 PGOPTIONS="-c statement_timeout=4000 -c application_name=pg_stall_watch"
PSQL=(psql -X -q -At -h "$(env_get PG_HOST | sed 's/^$/127.0.0.1/')" -U "$(env_get PG_USER | sed 's/^$/rithmic_user/')" -d "$(env_get PG_DB | sed 's/^$/rithmic/')" -v ON_ERROR_STOP=1)
box() { python3 - <<'PY'
import json
def rd(p):
    try: return open(p).read()
    except Exception: return ''
m = {l.split(':')[0]: int(l.split()[1]) for l in rd('/proc/meminfo').splitlines() if ':' in l and l.split()[1].isdigit()}
io = {}
for l in rd('/proc/pressure/io').splitlines():
    p = l.split(); io[p[0]] = {k: float(v) for k, v in (x.split('=') for x in p[1:]) if k != 'total'}
print(json.dumps({'io_pressure': io, 'mem_available_mb': m.get('MemAvailable', 0) // 1024, 'swap_free_mb': m.get('SwapFree', 0) // 1024,
                  'swap_total_mb': m.get('SwapTotal', 0) // 1024, 'dirty_mb': m.get('Dirty', 0) // 1024, 'writeback_mb': m.get('Writeback', 0) // 1024,
                  'load': rd('/proc/loadavg').split()[:3]}))
PY
}
SQL="WITH a AS (SELECT pid, round(extract(epoch FROM now() - query_start)::numeric, 1) AS secs, state, wait_event_type, wait_event, application_name,
                       pg_blocking_pids(pid) AS blockers, left(regexp_replace(query, '\s+', ' ', 'g'), 160) AS q
                  FROM pg_stat_activity WHERE state <> 'idle' AND pid <> pg_backend_pid() AND backend_type = 'client backend' AND query_start IS NOT NULL)
SELECT json_build_object(
  'stalled', (SELECT coalesce(json_agg(a), '[]'::json) FROM a WHERE q ~ '$PATTERN' AND secs >= $THRESH),
  'blockers', (SELECT coalesce(json_agg(b), '[]'::json) FROM (SELECT DISTINCT x.pid, x.secs, x.state, x.wait_event_type, x.wait_event, x.application_name, x.q
                 FROM a s, unnest(s.blockers) bp JOIN a x ON x.pid = bp WHERE s.q ~ '$PATTERN' AND s.secs >= $THRESH) b),
  'other_slow', (SELECT coalesce(json_agg(o), '[]'::json) FROM (SELECT pid, secs, state, wait_event_type, wait_event, application_name, q FROM a WHERE secs >= 3 AND NOT (q ~ '$PATTERN') ORDER BY secs DESC LIMIT 8) o),
  'waiting_locks', (SELECT coalesce(json_agg(l), '[]'::json) FROM (SELECT pid, locktype, mode, relation::regclass::text AS rel FROM pg_locks WHERE NOT granted LIMIT 10) l),
  'active', (SELECT count(*) FROM a))"
look() {   # prints a JSON record when there is something to record, nothing otherwise
  local out rc; out=$("${PSQL[@]}" -c "$SQL" 2>&1); rc=$?
  if [[ $rc -ne 0 ]]; then printf '{"ts":"%s","kind":"probe_failed","error":%s,"box":%s}\n' "$(date -u +%FT%TZ)" "$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1][:200]))' "$out")" "$(box)"; return 0; fi
  [[ "$out" == *'"stalled" : []'* ]] && return 0
  printf '{"ts":"%s","kind":"stall","pg":%s,"box":%s}\n' "$(date -u +%FT%TZ)" "$out" "$(box)"
}
case "${1:-loop}" in
  --once) r=$(look); if [[ -n "$r" ]]; then echo "$r"; else echo "no stall right now (no statement matching /$PATTERN/ running ≥ ${THRESH}s)"; fi ;;
  --report)
    [[ -s "$LOG" ]] || { echo "no stall recorded yet ($LOG is empty)"; exit 0; }
    python3 - "$LOG" <<'PY'
import json, sys, collections
ev = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]; st = [e for e in ev if e['kind'] == 'stall']; pf = [e for e in ev if e['kind'] == 'probe_failed']
print(f'{len(st)} stall record(s), {len(pf)} failed look(s), {ev[0]["ts"]} → {ev[-1]["ts"]}')
why = collections.Counter(); blk = collections.Counter(); days = collections.Counter()
for e in st:
    days[e['ts'][:10]] += 1
    for s in e['pg']['stalled']: why[f'{s.get("wait_event_type") or "running (no wait)"} / {s.get("wait_event") or "-"}'] += 1
    for b in e['pg']['blockers']: blk[f'{b.get("application_name") or "?"}: {b["q"][:90]}'] += 1
print('waiting on:'); [print(f'  {n:4d}  {k}') for k, n in why.most_common(8)]
print('blocked by:' if blk else 'blocked by: nobody recorded (not a lock wait)'); [print(f'  {n:4d}  {k}') for k, n in blk.most_common(8)]
print('by day:', dict(sorted(days.items())))
if st: b = st[-1]['box']; print('box at the last stall:', {k: b[k] for k in ('mem_available_mb', 'swap_free_mb', 'dirty_mb', 'load')}, 'io some avg10', b['io_pressure'].get('some', {}).get('avg10'))
PY
    ;;
  loop) echo "[$(date -u +%FT%TZ)] pg_stall_watch started: pattern /$PATTERN/, threshold ${THRESH}s, every ${EVERY}s → $LOG"
        while true; do r=$(look); [[ -n "$r" ]] && echo "$r" >> "$LOG"; sleep "$EVERY"; done ;;
  *) sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
