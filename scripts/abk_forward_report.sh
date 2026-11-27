#!/usr/bin/env bash
# abk_forward_report.sh — ACCOUNT-LEVEL forward test of the two launch accounts (2026-11-10, founder: "start forward test. next
# month we go live"). Each account = three dry legs (flags / weak-day / cascade), rows in live_trades under
# '<acct>_abk_<leg>_dry'. prop_scorecard.sh judges each leg on its own; this sums the legs per account and day, simulates the
# account's own rules on the summed CLOSED P&L, and compares the record with the backtest benchmark
# (data/abk_forward/benchmark.json, research/programs/abk_forward_benchmark.py, 2020-26 per-session mean / sd).
# Read-only on Postgres; never touches a unit, config or order path.
#
#   scripts/abk_forward_report.sh [--quiet]      → data/abk_forward/report.md + report.json; grid-notify on a turn to RED
#
# Accounts (rules as modelled in research/programs/launch_real_limits.py):
#   lucidflex  Lucid Pro 50K    start 50,000, EOD trailing 2,000, locks at start + 100, daily loss limit 1,200 ("DLL On" version).
#              Founder 2026-11-24: the plan is Lucid PRO, not Flex. The key 'lucidflex' stays (unit names, DB labels and the
#              benchmark use it — renaming would split the forward record). Pro adds a progress line: evaluation (+3,000, one day
#              is enough, no consistency) then funded payouts (balance above 52,100, everything above it up to 2,000 then 2,500,
#              at least 500, best day <= 40 % of the cycle, 90 % to the trader) — closed P&L only.
#   etfeod     ETF EOD 50K      start 50,000, EOD trailing 2,000, locks at start + 100, daily loss limit 1,100 (until locked)
# Verdict per account (2026-11-18, founder: "yes change the red rule"):
#   RED   = the bots are not doing what the research calculated: a leg's unit is not active, the flag leg's entries or fills differ
#           from the replay in today's flags_daily report, or the record is below mean − 2.5 sd·√n of the benchmark.
#   AMBER = the account would be blown on closed P&L (ordinary: a fresh account is blown within 6 sessions 31-53 % of the time on
#           Lucid, 11-36 % on ETF — research/programs/out/lock_then_blown.txt), < 20 sessions, or below mean − 1.5 sd·√n.
#   GREEN = otherwise.  A blow-up is still reported and counted; it no longer pages.
# A 20-session result can not prove the edge (2020-26 middle 90 %: Lucid −6.0k … +13.6k, ETF −4.2k … +9.3k); the forward test
# proves the bots trade what the research calculated.
set -euo pipefail
cd "$(dirname "$0")/.."
QUIET=0; [[ "${1:-}" == "--quiet" ]] && QUIET=1
START=2026-11-10
OUTD=data/abk_forward; mkdir -p "$OUTD"
set -a; . ./.env 2>/dev/null; set +a; export PGPASSWORD="${PG_PASSWORD:-}"
PSQL=(psql -h "${PG_HOST:-localhost}" -U "${PG_USER:-rithmic_user}" -d "${PG_DB:-rithmic}" -Atq -v ON_ERROR_STOP=1 -F '|')
BENCH="$OUTD/benchmark.json"; [[ -f "$BENCH" ]] || { echo "missing $BENCH — run research/programs/abk_forward_benchmark.py"; exit 1; }

# NY RTH sessions since START that have bars (the forward clock)
SESSIONS=$("${PSQL[@]}" -c "SELECT count(DISTINCT (minute AT TIME ZONE 'America/New_York')::date) FROM bars_1m
  WHERE symbol='NQ' AND minute >= '$START'::date AND (minute AT TIME ZONE 'America/New_York')::time BETWEEN '09:30' AND '15:59'")

json_accts=()
md="# ABK forward test — account level ($(date -u +%F' '%H:%M) UTC)\n\nForward since $START · $SESSIONS NY sessions with bars. Legs summed per account; closed P&L.\n"
alert=""
for acct in lucidflex etfeod; do
  case $acct in lucidflex) DLL=1200; NAME="Lucid Pro 50K 3/1/3";; etfeod) DLL=1100; NAME="ETF EOD 50K 2/1/2";; esac
  legs=""; for leg in flags weak cascade; do
    n="${acct}_abk_${leg}"
    st=$(systemctl --user is-active "nq-executor-local@$n" 2>/dev/null || true)
    row=$("${PSQL[@]}" -c "SELECT count(*), COALESCE(round(sum(pnl_usd)::numeric,2),0) FROM live_trades WHERE account_label='${n}_dry' AND trade_date >= '$START'")
    legs+="| $leg | $st | ${row%%|*} | ${row##*|} |\n"
  done
  daily=$("${PSQL[@]}" -c "SELECT trade_date, round(sum(pnl_usd)::numeric,2), count(*) FROM live_trades
    WHERE account_label IN ('${acct}_abk_flags_dry','${acct}_abk_weak_dry','${acct}_abk_cascade_dry') AND trade_date >= '$START'
    GROUP BY 1 ORDER BY 1")
  # account sim on closed daily P&L
  sim=$(awk -F'|' -v dll="$DLL" -v always="$([[ $acct == lucidflex ]] && echo 1 || echo 0)" 'BEGIN{st=50000; dd=2000; eq=st; hwm=st; lock=0; blown=0; dllhit=0; worst=0; tot=0; n=0}
    NF>=2 { p=$2+0; n++; tot+=p; if (p<worst) worst=p; if (dll>0 && (always || !lock) && p<=-dll) dllhit++
            eq+=p; floor = lock ? st+100 : hwm-dd; if (eq<=floor) { blown++; eq=st; hwm=st; lock=0; next }
            if (eq>hwm) hwm=eq; if (hwm>=st+dd+100) lock=1 }
    END { floor = lock ? st+100 : hwm-dd; printf "%d|%.2f|%.2f|%d|%d|%.2f|%.2f", n, tot, worst, blown, dllhit, eq-floor, eq-st }' <<<"$daily")
  IFS='|' read -r ndays tot worst blown dllhit room eqd <<<"$sim"
  pro=""
  if [[ $acct == lucidflex ]]; then   # Lucid Pro progress on the same closed daily P&L: evaluation → funded → payouts
    pro=$(awk -F'|' 'BEGIN{st=50000; eq=st; hwm=st; lock=0; stage="evaluation"; ev=1; pass=0; blown=0; np=0; cash=0; cyc=0; best=0}
      NF>=2 { p=$2+0; eq+=p; floor = lock ? st+100 : hwm-2000
              if (eq<=floor) { blown++; eq=st; hwm=st; lock=0; stage="evaluation"; ev++; cyc=0; best=0; next }
              if (eq>hwm) hwm=eq; if (hwm>=st+2100) lock=1
              if (stage=="evaluation") { if (eq-st>=3000) { pass++; stage="funded"; eq=st; hwm=st; lock=0; cyc=0; best=0 } next }
              cyc+=p; if (p>best) best=p
              amt=eq-52100; cap=(np==0)?2000:2500; if (amt>cap) amt=cap
              if (amt>=500 && cyc>0 && best<=0.4*cyc) { eq-=amt; cash+=0.9*amt; np++; cyc=0; best=0 } }
      END { if (stage=="evaluation") need=sprintf("%.0f to the 3,000 target", 3000-(eq-st)); else need=sprintf("%.0f to the 52,100 payout line", (52100-eq>0)?52100-eq:0)
            printf "stage %s · evaluations started %d · passed %d · blown %d · payouts %d ($%.0f to the trader) · %s", stage, ev, pass, blown, np, cash, need }' <<<"$daily")
  fi
  read -r mean sd < <(jq -r ".${acct}.periods[\"2020-26\"] | \"\(.mean) \(.sd)\"" "$BENCH")
  # divergence from the replay: an inactive leg, or a (FILL) MISMATCH under this account's flag book in today's flags_daily report
  # (scripts/flags_daily.sh runs 16:40 ET, this report 16:45; no report for today = not judged)
  div=""
  for leg in flags weak cascade; do
    [[ "$(systemctl --user is-active "nq-executor-local@${acct}_abk_${leg}" 2>/dev/null || true)" == "active" ]] || div+="leg $leg not active; "
  done
  FD="data/flags_forward/$(TZ=America/New_York date +%F).txt"
  if [[ -f "$FD" ]] && awk -v a="  ${acct}_abk_flags:" 'index($0, a) == 1 { on = 1; next } on && /^  [^ ]/ { on = 0 } on && /MISMATCH/ { f = 1 } END { exit !f }' "$FD"; then
    div+="flag entries differ from the replay ($FD); "
  fi
  verdict=$(awk -v n="$SESSIONS" -v t="$tot" -v m="$mean" -v s="$sd" -v b="$blown" -v div="${div%; }" 'BEGIN{
    if (n<1) {print "AMBER|no sessions yet"; exit}
    z=(t-n*m)/(s*sqrt(n)); lo=n*m-2.5*s*sqrt(n)
    if (div != "") {printf "RED|%s|%.2f\n", div, z; exit}
    if (t<lo) {printf "RED|record %.0f below the benchmark band (z %.2f)|%.2f\n", t, z, z; exit}
    if (b>0) {printf "AMBER|account blown %d× on closed P&L — ordinary at this size, see lock_then_blown.txt (z %.2f)|%.2f\n", b, z, z; exit}
    if (z<-1.5) {printf "AMBER|record below expectation (z %.2f)|%.2f\n", z, z; exit}
    if (n<20) {printf "AMBER|%d of 20 sessions|%.2f\n", n, z; exit}
    printf "GREEN|on track (z %.2f)|%.2f\n", z, z}')
  vv=${verdict%%|*}; vr=$(cut -d'|' -f2 <<<"$verdict"); z=$(cut -d'|' -f3 <<<"$verdict")
  [[ "$vv" == "RED" ]] && alert+="$NAME: $vr. "
  exp=$(awk -v n="$SESSIONS" -v m="$mean" 'BEGIN{printf "%.0f", n*m}')
  md+="\n## $NAME — **$vv** ($vr)\n\n| leg | unit | trades | net \$ |\n|---|---|---|---|\n$legs\n"
  md+="Days with trades $ndays · net **\$$tot** (benchmark expectation \$$exp over $SESSIONS sessions, 2020-26 mean \$$(printf %.0f "$mean")/session, sd \$$(printf %.0f "$sd")) · worst day \$$worst"
  md+=" · account blown $blown× · daily-loss-limit days $dllhit · room to the floor \$$room${pro:+\n\nLucid Pro progress (closed P and L): $pro}\n\n| day | net \$ | trades |\n|---|---|---|\n$(sed -E 's/^([^|]*)\|([^|]*)\|(.*)$/| \1 | \2 | \3 |/' <<<"$daily")\n"
  json_accts+=("$(jq -n --arg a "$acct" --arg name "$NAME" --arg v "$vv" --arg why "$vr" --argjson sessions "$SESSIONS" \
     --argjson net "$tot" --argjson worst "$worst" --argjson blown "$blown" --argjson dll "$dllhit" --argjson room "$room" \
     --argjson exp "$exp" '{account:$a, name:$name, verdict:$v, why:$why, sessions:$sessions, net:$net, expected:$exp,
       worst_day:$worst, blown:$blown, dll_days:$dll, room:$room}')")
done
printf '%b' "$md" > "$OUTD/report.md"
jq -s '{generated:(now|todate), accounts:.}' <<<"$(printf '%s\n' "${json_accts[@]}")" > "$OUTD/report.json.new" && mv "$OUTD/report.json.new" "$OUTD/report.json"
prev=$(cat "$OUTD/.last_alert" 2>/dev/null || true)
if [[ -n "$alert" && "$alert" != "$prev" ]]; then
  command -v grid-notify >/dev/null && grid-notify "ABK forward test RED: $alert(data/abk_forward/report.md)" || true
fi
printf '%s' "$alert" > "$OUTD/.last_alert"
# the same trades by day category and watch label (docs/macro_plan_2026-11-18.md) → research/programs/out/forward_trade_tags.txt; never fatal
python3 research/programs/forward_trade_tags.py >/dev/null 2>&1 || true
[[ $QUIET -eq 1 ]] || cat "$OUTD/report.md"
