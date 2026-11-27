#!/usr/bin/env bash
# mbo_offload.sh — move CLOSED Bitstamp market-by-order day files from the main disk to the second drive and leave a
# symlink at the old path, so every reader keeps working. Nothing is deleted without a verified copy:
#   copy → sha256 of both sides must match → only then the original is replaced by the link. (No zstd -t: a day on
#   which the collector restarted holds a cut frame followed by new frames, so the whole-file test fails on the ORIGINAL
#   too — 35 such days found 2026-11-25; each frame after the cut still decodes from its own magic number.)
# A day file is closed when it is older than KEEP_DAYS (default 2) by modification time; the collector writes only
# today's file. If the second drive is not mounted the script does nothing.
# Usage: scripts/mbo_offload.sh [--dry-run] [--limit N]
set -uo pipefail
cd "$(dirname "$0")/.."
DST_ROOT="${MBO_ARCHIVE:-/media/theone/381C48C51C48803C/rithmic_archive/mbo/bitstamp}"
SRC_ROOT="data/mbo/bitstamp"; KEEP_DAYS="${KEEP_DAYS:-2}"; DRY=0; LIMIT=0
while [[ $# -gt 0 ]]; do case "$1" in --dry-run) DRY=1;; --limit) LIMIT="$2"; shift;; *) echo "unknown arg $1" >&2; exit 2;; esac; shift; done
mnt="$(dirname "$(dirname "$(dirname "$DST_ROOT")")")"
mountpoint -q "$mnt" || { echo "$(date -Is) second drive not mounted at $mnt — nothing done"; exit 0; }
moved=0; bytes=0; failed=0
while IFS= read -r -d '' f; do
  [[ -L "$f" ]] && continue
  pair="$(basename "$(dirname "$f")")"; b="$(basename "$f")"; d="$DST_ROOT/$pair"; t="$d/$b"
  if (( DRY )); then echo "would move $f ($(stat -c %s "$f") bytes)"; moved=$((moved + 1)); else
    mkdir -p "$d"
    if ! nice ionice -c3 cp --preserve=timestamps "$f" "$t.part"; then echo "$(date -Is) COPY FAILED $f"; rm -f "$t.part"; failed=$((failed + 1)); continue; fi
    a="$(sha256sum < "$f" | cut -d' ' -f1)"; c="$(sha256sum < "$t.part" | cut -d' ' -f1)"
    if [[ "$a" != "$c" ]]; then echo "$(date -Is) VERIFY FAILED $f — original kept"; rm -f "$t.part"; failed=$((failed + 1)); continue; fi
    mv "$t.part" "$t" && sync "$t"
    s="$(stat -c %s "$f")"; ln -s "$t" "$f.lnk" && mv -T "$f.lnk" "$f"
    moved=$((moved + 1)); bytes=$((bytes + s))
  fi
  (( LIMIT > 0 && moved >= LIMIT )) && break
done < <(find "$SRC_ROOT" -mindepth 2 -maxdepth 2 -type f -name '*.jsonl.zst' -mtime +"$((KEEP_DAYS - 1))" -print0 | sort -z)
echo "$(date -Is) mbo_offload: moved $moved file(s), $((bytes / 1048576)) MB, $failed failed (main disk free: $(df -h --output=avail / | tail -1 | tr -d ' '))"
(( failed == 0 ))
