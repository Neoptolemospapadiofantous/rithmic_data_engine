#!/usr/bin/env bash
# log_rotate.sh — keep the big append-only logs in data/logs small without losing a line and without touching the writers.
# For every *.log above MIN_MB (default 100): the part older than KEEP_DAYS (default 3) is compressed to the second drive,
# verified (sha256 of the decompressed archive = sha256 of the same bytes in the log), and only then cut off the FRONT of
# the live file in place (fallocate --collapse-range). The writers hold the file open in append mode (systemd append:),
# so they keep writing to the same file and never notice; nothing is restarted.
# The cut is on a 4096-byte block, so the first line left in the log may be the tail of a line whose head is the last
# line of the archive — the two files together are the complete log.
# A log whose timestamps cannot be read ("[<epoch>.<ms>]" or "[YYYY-MM-DD HH:MM:SS]" at the start of a line) is skipped.
# Usage: scripts/log_rotate.sh [--dry-run] [--only <file name>]      env: LOG_DIR, LOG_ARCHIVE, KEEP_DAYS, MIN_MB
set -uo pipefail
cd "$(dirname "$0")/.."
LOG_DIR="${LOG_DIR:-data/logs}"; ARCH="${LOG_ARCHIVE:-/media/theone/381C48C51C48803C/rithmic_archive/logs}"
KEEP_DAYS="${KEEP_DAYS:-3}"; MIN_MB="${MIN_MB:-100}"; DRY=0; ONLY=""
while [[ $# -gt 0 ]]; do case "$1" in --dry-run) DRY=1;; --only) ONLY="$2"; shift;; *) echo "unknown arg $1" >&2; exit 2;; esac; shift; done
if [[ -z "${LOG_ARCHIVE:-}" ]]; then mountpoint -q /media/theone/381C48C51C48803C || { echo "$(date -Is) second drive not mounted — nothing done"; exit 0; }; fi
mkdir -p "$ARCH"; cutoff=$(( $(date +%s) - KEEP_DAYS * 86400 )); stamp="$(date +%Y%m%d_%H%M%S)"; BS=4096

# epoch of the first complete, timestamped line at or after byte offset $2 of file $1 (empty when none in the next 64 kB)
ts_at() {
  tail -c +"$(( $2 + 1 ))" "$1" 2>/dev/null | head -c 65536 | tail -n +2 | LC_ALL=C grep -a -m1 -oE '^\[([0-9]{10}\.[0-9]+|[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2})\]' | tr -d '[]' | {
    read -r v || exit 0
    if [[ "$v" =~ ^[0-9]{10}\. ]]; then echo "${v%%.*}"; else date -d "$v" +%s 2>/dev/null; fi; }
}

total=0; n=0; failed=0
while IFS= read -r -d '' f; do
  b="$(basename "$f")"; [[ -n "$ONLY" && "$b" != "$ONLY" ]] && continue
  size=$(stat -c %s "$f"); lo=0; hi=$(( size / BS ))
  # binary search: the largest block boundary whose next line is still older than the cutoff
  while (( hi - lo > 1 )); do
    mid=$(( (lo + hi) / 2 )); t="$(ts_at "$f" $(( mid * BS )))"
    if [[ -z "$t" ]]; then hi=$mid; elif (( t < cutoff )); then lo=$mid; else hi=$mid; fi
  done
  cut=$(( lo * BS )); (( cut < 16 * 1048576 )) && continue
  if (( DRY )); then echo "would archive $b: $(( cut / 1048576 )) MB of $(( size / 1048576 )) MB"; total=$(( total + cut )); n=$(( n + 1 )); continue; fi
  out="$ARCH/${b%.log}.$stamp.log.zst"
  if ! head -c "$cut" "$f" | nice zstd -q -T4 -9 -o "$out.part"; then echo "$(date -Is) ARCHIVE FAILED $b"; rm -f "$out.part"; failed=$(( failed + 1 )); continue; fi
  a="$(head -c "$cut" "$f" | sha256sum | cut -d' ' -f1)"; c="$(zstd -dc < "$out.part" | sha256sum | cut -d' ' -f1)"
  if [[ "$a" != "$c" ]]; then echo "$(date -Is) VERIFY FAILED $b — log left as is"; rm -f "$out.part"; failed=$(( failed + 1 )); continue; fi
  mv "$out.part" "$out" && sync "$out"
  if fallocate --collapse-range --offset 0 --length "$cut" "$f"; then total=$(( total + cut )); n=$(( n + 1 ))
  else echo "$(date -Is) CUT FAILED $b — log left whole, archive copy at $out"; failed=$(( failed + 1 )); fi
done < <(find "$LOG_DIR" -maxdepth 1 -type f -name '*.log' -size +"${MIN_MB}"M -print0 | sort -z)
echo "$(date -Is) log_rotate: $n log(s), $(( total / 1048576 )) MB $( (( DRY )) && echo 'would move' || echo 'moved' ) to $ARCH, $failed failed"
(( failed == 0 ))
