#!/usr/bin/env bash
# histdata_download.sh — 2026-10-31: free HistData.com 1-minute ASCII bars, one zip per instrument-year (monthly for the current
# year). research/preregistered/2026-10-31_gap_retest_untouched_markets.md. Resumable, one request at a time.
# usage: histdata_download.sh OUTDIR YEAR0 YEAR1 PAIR…   (pairs lower-case, e.g. grxeur)
out=$1; y0=$2; y1=$3; shift 3; mkdir -p "$out"; cur=$(date +%Y)
fetch() {   # pair, yearpath, date, datemonth, file
  [ -s "$out/$5" ] && return
  local U="https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/$1/$2"
  local tk; tk=$(curl -s -m 30 -A "Mozilla/5.0" -c "$out/.ck" "$U" | grep -oE 'id="tk" value="[^"]+' | head -1 | sed 's/.*value="//')
  [ -z "$tk" ] && { echo "no token $1 $2"; return; }
  curl -s -m 120 -A "Mozilla/5.0" -b "$out/.ck" -e "$U" -d "tk=$tk&date=$3&datemonth=$4&platform=ASCII&timeframe=M1&fxpair=${1^^}" -o "$out/$5.tmp" https://www.histdata.com/get.php
  if file "$out/$5.tmp" | grep -q Zip; then mv "$out/$5.tmp" "$out/$5"; echo "ok $5"; else rm -f "$out/$5.tmp"; echo "none $5"; fi
  sleep 1
}
for p in "$@"; do
  for y in $(seq $y0 $y1); do
    if [ "$y" = "$cur" ]; then for m in $(seq 1 $(date +%-m)); do mm=$(printf %02d $m); fetch $p "$y/$m" $y "$y$mm" "${p}_$y$mm.zip"; done
    else fetch $p $y $y $y "${p}_$y.zip"; fi
  done
done
