#!/usr/bin/env bash
# pg_move_cold_tables.sh — move the two big write-mostly tables (mm_paper_quotes ≈ 46 GB, paper_signals ≈ 23 GB, with
# their indexes) from the main disk to a Postgres tablespace on the second drive. Nothing is deleted: Postgres copies each
# relation, switches to the copy and only then drops the old files. Queries and writers need no change.
#
# Run as root (it creates a directory owned by postgres and a tablespace, both superuser work):
#     sudo scripts/pg_move_cold_tables.sh            # only while CME is closed (Fri 17:00 → Sun 18:00 ET)
#     sudo scripts/pg_move_cold_tables.sh --now      # any time outside weekday 09:00–16:30 ET
#     sudo scripts/pg_move_cold_tables.sh --check    # preflight only, changes nothing
#     sudo scripts/pg_move_cold_tables.sh --back     # move everything back to the main disk
#
# What to know before running:
#  - each table and index is locked while it is copied (minutes). Writers to THAT table wait; the tick collector does not
#    use these tables. A lock is asked for with a 15 s timeout and retried, so a long reader can never make the whole
#    database queue behind this script.
#  - step 0 moves a small scratch table to the new tablespace, reads it and drops it — if the permissions or the drive
#    are wrong it stops there, before any real table is touched.
#  - afterwards the two tables need the second drive. It is mounted from /etc/fstab with `nofail`: if it is missing at
#    boot Postgres still starts and every other table works, but these two give errors until the drive is back.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; BOT="${BOT_REPO:-/home/theone/Desktop/bot}"
MNT=/media/theone/381C48C51C48803C; LOC="$MNT/pg_tblspc/cold_second"; SPC=cold_second
TABLES=(mm_paper_quotes paper_signals); MODE=move; NOW=0
for a in "$@"; do case "$a" in --now) NOW=1;; --check) MODE=check;; --back) MODE=back;; *) echo "unknown arg $a" >&2; exit 2;; esac; done
[[ $EUID -eq 0 ]] || { echo "run with sudo"; exit 1; }
set -a; set +eu; . "$BOT/.env" 2>/dev/null; set -eu; set +a
DB="${PG_DB:?PG_DB not found in $BOT/.env}"; PORT="${CPP_PG_PORT:-${PG_PORT:-5432}}"
Q() { sudo -u postgres psql -p "$PORT" -d "$DB" -At -v ON_ERROR_STOP=1 "$@"; }
log() { echo "$(date -Is) $*"; }

# --- preflight ---
mountpoint -q "$MNT" || { echo "second drive not mounted at $MNT"; exit 1; }
dow=$(TZ=America/New_York date +%u); hm=$((10#$(TZ=America/New_York date +%H%M)))
if (( dow <= 5 && hm >= 900 && hm < 1630 )); then echo "refusing: weekday 09:00–16:30 ET"; exit 1; fi
closed=0; { (( dow == 5 && hm >= 1700 )) || (( dow == 6 )) || (( dow == 7 && hm < 1800 )); } && closed=1
if [[ $MODE != check && $closed -eq 0 && $NOW -eq 0 ]]; then echo "CME is open — run on the weekend, or add --now to run anyway (outside 09:00–16:30 ET)"; exit 1; fi
need=0; for t in "${TABLES[@]}"; do need=$(( need + $(Q -c "select coalesce(pg_total_relation_size('public.$t'),0)") )); done
if [[ $MODE == back ]]; then free=$(df -B1 --output=avail / | tail -1); where="main disk"; else free=$(df -B1 --output=avail "$MNT" | tail -1); where="second drive"; fi
log "tables: $(( need / 1073741824 )) GB · free on the $where: $(( free / 1073741824 )) GB · wal_level=$(Q -c 'show wal_level') · replication slots=$(Q -c 'select count(*) from pg_replication_slots')"
(( free > need + 20 * 1073741824 )) || { echo "not enough room on the $where (need the tables + 20 GB)"; exit 1; }
[[ $MODE == check ]] && { log "check only — nothing changed"; exit 0; }

mv_rel() {  # kind name target-tablespace
  local i; for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
    if Q -c "set lock_timeout='15s'" -c "alter $1 public.\"$2\" set tablespace $3" >/dev/null 2>"/tmp/pgmove.err"; then log "moved $1 $2 → $3"; return 0; fi
    grep -q "lock timeout" /tmp/pgmove.err || { cat /tmp/pgmove.err; return 1; }
    log "$1 $2 busy (lock not granted in 15 s) — retry $i/12"; sleep 20
  done; echo "gave up on $1 $2 — still busy; run again later (already moved objects stay moved)"; return 1
}
move_all() {  # target tablespace
  local t ix
  for t in "${TABLES[@]}"; do
    [[ "$(Q -c "select coalesce((select spcname from pg_tablespace s where s.oid=c.reltablespace),'pg_default') from pg_class c where c.oid='public.$t'::regclass")" == "$1" ]] || mv_rel table "$t" "$1"
    while read -r ix; do [[ -n "$ix" ]] && mv_rel index "$ix" "$1"; done < <(Q -c "select i.relname from pg_index x join pg_class i on i.oid=x.indexrelid where x.indrelid='public.$t'::regclass and coalesce((select spcname from pg_tablespace s where s.oid=i.reltablespace),'pg_default') <> '$1'")
  done
}

if [[ $MODE == back ]]; then move_all pg_default; log "done — everything is back on the main disk (the empty tablespace $SPC is left in place)"; exit 0; fi

# --- tablespace on the second drive ---
setfacl -m u:postgres:x /media/theone          # postgres must be able to pass through /media/theone (it is root:root 750 + ACL)
mkdir -p "$LOC"; chown postgres:postgres "$LOC" "$(dirname "$LOC")"; chmod 700 "$LOC"
sudo -u postgres test -w "$LOC" || { echo "postgres cannot write to $LOC"; exit 1; }
[[ "$(Q -c "select count(*) from pg_tablespace where spcname='$SPC'")" == 1 ]] || { Q -c "create tablespace $SPC location '$LOC'"; log "created tablespace $SPC at $LOC"; }
Q -c "grant create on tablespace $SPC to public" >/dev/null

# --- step 0: prove it on a scratch table ---
Q -c "drop table if exists public._tblspc_probe" -c "create table public._tblspc_probe tablespace $SPC as select g as n from generate_series(1,200000) g" >/dev/null
[[ "$(Q -c "select count(*) from public._tblspc_probe")" == 200000 ]] || { echo "probe table unreadable on $SPC — stopping, nothing moved"; exit 1; }
Q -c "drop table public._tblspc_probe" >/dev/null; log "probe table written, read and dropped on $SPC — OK"

before=$(df -B1 --output=avail / | tail -1)
move_all "$SPC"
Q -c "checkpoint" >/dev/null
after=$(df -B1 --output=avail / | tail -1)
for t in "${TABLES[@]}"; do log "$t: $(Q -c "select count(*) from (select 1 from public.$t limit 1000) x") rows readable (sample), total $(Q -c "select pg_size_pretty(pg_total_relation_size('public.$t'))")"; done
log "done — main disk free $(( before / 1073741824 )) GB → $(( after / 1073741824 )) GB. Undo: sudo $0 --back"
