#!/usr/bin/env bash
# worktree_snapshot.sh (2026-11-22) — what the git bundles of local_backup.sh do NOT hold: the UNCOMMITTED state.
# A bundle restores commits only; on 2026-11-22 this checkout had 73 modified and 1,646 untracked files (engine sources that
# run the dry books, 340 pre-registrations, every research program) with one copy on one disk. Per repo, to the second drive:
#   worktree/<repo>_<stamp>.tar.zst   every modified + untracked-not-ignored file, plus .env* and config/ (ignored, not in git)
#   worktree/<repo>_<stamp>.txt       branch, HEAD, `git status --short` — restore = clone the bundle, checkout HEAD, untar on top
#   worktree/host_<stamp>.tar.zst     ~/.config/systemd/user units + timers and the crontab (installed by hand, in no repo)
# Newest KEEP (7) of each kept. Not copied: build dirs, data/, ~/.config/mm_live (wallet key — keep your own offline copy).
# Called by local_backup.sh; safe to run by hand. Exit 1 when the drive is missing or a tar fails.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${LOCAL_BACKUP_DIR:-/media/theone/381C48C51C48803C/rithmic_backup}/worktree"; BOT="${BOT_REPO:-/home/theone/Desktop/bot}"; KEEP="${KEEP:-7}"
mountpoint -q "$(dirname "$(dirname "$DEST")")" && mkdir -p "$DEST" || { echo "$(date -Is) worktree snapshot SKIPPED — second drive not mounted"; exit 1; }
stamp="$(date +%Y%m%d_%H%M%S)"; fail=0
for r in "$REPO" "$BOT"; do
  [[ -d "$r/.git" ]] || continue; n="$(basename "$r")"; cd "$r"
  { echo "branch $(git branch --show-current)  HEAD $(git rev-parse HEAD)  $(date -Is)"; git status --short; } > "$DEST/${n}_$stamp.txt"
  { git ls-files -m -o --exclude-standard -z; find . -maxdepth 1 -name '.env*' -type f -print0; [[ -d config ]] && find config -type f -print0; } \
    | sort -zu | ionice -c3 nice -n 15 tar --null -T - --ignore-failed-read -cf - 2>/dev/null | zstd -q -3 -o "$DEST/${n}_$stamp.tar.zst.part" \
    && mv "$DEST/${n}_$stamp.tar.zst.part" "$DEST/${n}_$stamp.tar.zst" \
    && echo "$(date -Is) worktree $n: $(du -h "$DEST/${n}_$stamp.tar.zst" | cut -f1), $(grep -c . "$DEST/${n}_$stamp.txt") status lines" \
    || { echo "$(date -Is) FAILED worktree snapshot $n"; fail=1; }
  for ext in tar.zst txt; do ls -1t "$DEST/${n}"_*."$ext" 2>/dev/null | tail -n +$((KEEP + 1)) | xargs -r rm -f; done
done
tmp="$(mktemp -d)"; crontab -l > "$tmp/crontab.txt" 2>/dev/null || true
tar -cf - -C "$HOME/.config/systemd" user -C "$tmp" crontab.txt 2>/dev/null | zstd -q -3 -o "$DEST/host_$stamp.tar.zst" \
  && echo "$(date -Is) host units + crontab: $(du -h "$DEST/host_$stamp.tar.zst" | cut -f1)" || { echo "$(date -Is) FAILED host snapshot"; fail=1; }
rm -rf "$tmp"; ls -1t "$DEST"/host_*.tar.zst 2>/dev/null | tail -n +$((KEEP + 1)) | xargs -r rm -f
exit $fail
