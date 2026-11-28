#!/usr/bin/env bash
# prop_scorecard.sh — the DAILY DRY-RUN SCORECARD per prop book (plan item F3, docs/plan_2026-11-03.md; founder approved
# 2026-11-04): "can we execute what was calculated" before money goes on a prop account. Read-only on Postgres and on the
# executors; it never touches a unit, a config or an order path.
#
#   scripts/prop_scorecard.sh [YYYY-MM-DD] [--quiet] [--books a,b]     one day (default: today's ET date)
#   scripts/prop_scorecard.sh --backfill FROM [TO]                    every weekday FROM..TO (quiet, sets the RED baseline)
#
# Books = every nq-executor-local@<name> that is enabled or active AND whose config/<name>_config.json has dry_run true.
# Its rows are live_trades account_label '<name>_dry'. Per book per day:
#   1. ran     — log coverage of the 09:30-16:00 ET minutes, the mode the instance started in (dry_run=TRUE), feed stale /
#                halts / skipped signals / CRITICAL lines in its log, tick gaps > 30 s on its feed symbol
#   2. signals — the book's dry fills vs its paper twin (paper_trades, label tradeify, id = config paper_source, or
#                <paper_source>_pres when the config takes presence trades) by side + entry minute ± 1, or for a `multi`
#                book the replay of scripts/multi_parity.sh. A twin trade the book did not take is classed from its own log
#                around that minute: execution (feed lag / halt / not executed) = RED, rule (take/skip, VIX, no trade) = AMBER
#   3. fills   — entry vs trigger and stop exit vs stop, SIGNED in ticks (+ = worse for us; live_trades.entry_slippage_ticks /
#                entry_true_slip_ticks are UNSIGNED and are never used); dry fills are simulated at the signal print, so the
#                dry-vs-paper entry gap (+ = the dry fill was better than the paper engine's) is the honest realism number
#   4. P&L     — per trade (pnl_usd, after commission, at the configured contracts) and cumulative since the book started
#   5. prop    — the target account's rules read from src/paper/payout_sim.hpp (not restated here): an account is simulated
#                from the book's first day AS EXECUTED (no DLL flatten — the executors only halt new entries at their limit):
#                end-of-day trailing floor, locked at start + lock; a breach is equity at a trade's MAE touching the floor
#                (the account is then restarted the next day and counted); the plan's daily loss limit and best-day
#                consistency are reported. A day whose intraday worst alone is ≥ the trailing drawdown is RED, loudly.
#   6. forward — sessions run and trades so far vs the plan's ≥ 20 sessions; GREEN / AMBER / RED with the reasons.
#
# Target account per book: lucid* → lucid_pro_50k (founder 2026-11-24: Lucid Pro, was lucid_flex_50k; PROP_PLAN_<book> overrides); otherwise the Tradeify plan (growth_ / select_daily_ / select_flex_)
# whose drawdown equals the config's trailing_drawdown_cap and whose daily loss is closest to |daily_loss_limit| — the
# configs carry no account name. Override with PROP_PLAN_<book>=<plan>.
#
# Output: data/prop_scorecard/<date>.json, data/prop_scorecard/report.md (rolling, newest first). One Telegram line via
# grid-notify only when a book turns RED (state data/prop_scorecard/.verdicts; fail-open; never in --quiet / --backfill).
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
OUTD=data/prop_scorecard; mkdir -p "$OUTD"
STATE="$OUTD/.verdicts"; NEED_SESSIONS=20
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
LOG_ARCH="${LOG_ARCHIVE:-/media/theone/381C48C51C48803C/rithmic_archive/logs}"

env_get() { grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- | tr -d "'\"" || true; }   # never source .env
export PGPASSWORD="$(env_get PG_PASSWORD)"
PSQL=(psql -X -Atq -h "$(env_get PG_HOST | sed 's/^$/127.0.0.1/')" -U "$(env_get PG_USER | sed 's/^$/rithmic_user/')" -d "$(env_get PG_DB | sed 's/^$/rithmic/')")
Q() { "${PSQL[@]}" -c "$1" 2>/dev/null; }
notify() { for b in "$HOME/.local/bin/grid-notify" "$HOME/.config/ecosystem/bin/grid-notify"; do
             [[ -x "$b" ]] && { "$b" "$1" >/dev/null 2>&1 || true; return; }; done; }
et_epoch() { TZ=America/New_York date -d "$1" +%s; }

# ── args
quiet=0; only=""; DAY=""; BF_FROM=""; BF_TO=""
while (( $# )); do case "$1" in
  --quiet) quiet=1 ;;
  --books) only="$2"; shift ;;
  --backfill) BF_FROM="$2"; BF_TO="${3:-}"; [[ "$BF_TO" =~ ^20[0-9-]{8}$ ]] && shift; shift ;;
  20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]) DAY="$1" ;;
  *) sed -n 2,6p "$0"; exit 2 ;;
esac; shift; done
TODAY=$(TZ=America/New_York date +%F)

# ── books
list_books() {
  { systemctl --user list-units 'nq-executor-local@*' --all --no-legend --plain 2>/dev/null | awk '{print $1}'
    ls "$HOME"/.config/systemd/user/*.wants/ 2>/dev/null | grep '^nq-executor-local@'; } \
  | sed -E 's/^nq-executor-local@(.*)\.service$/\1/' | sort -u | while read -r n; do
      [[ -n "$n" && -f "config/${n}_config.json" ]] || continue
      [[ "$(jq -r '.dry_run // false' "config/${n}_config.json")" == true ]] || continue
      [[ -z "$only" || ",$only," == *",$n,"* ]] && echo "$n"
    done
}

# ── plan rules from src/paper/payout_sim.hpp: name,start,dd,lock,dl,wmin,wneed,minp,cons,share,caps,intraday,buffer,mult,
#    minpay,max_minis,eval_target,eval_cons,eval_min_days,eval_dl[,cash]
PLANS=$(sed -nE 's/^\s*\{"([a-z0-9_]+)",(.*)\},?\s*(\/\/.*)?$/\1,\2/p' src/paper/payout_sim.hpp | sed -E 's/\{[^}]*\}/caps/' | tr -d ' ')
plan_row() { awk -F, -v n="$1" '$1 == n' <<<"$PLANS"; }
plan_for() {   # book dd dll
  local ov="PROP_PLAN_$1"; [[ -n "${!ov:-}" ]] && { echo "${!ov}|override PROP_PLAN_$1"; return; }
  case "$1" in lucid*) echo "lucid_pro_50k|book name (Lucid Pro 50K, founder 2026-11-24)"; return ;; esac
  awk -F, -v dd="$2" -v dl="$3" 'BEGIN{dl = dl < 0 ? -dl : dl; best = 1e18}
      $1 ~ /^(growth|select_daily|select_flex)_/ && $3 + 0 == dd + 0 { d = $5 - dl; d = d < 0 ? -d : d; if (d < best) { best = d; n = $1 } }
      END { if (n != "") print n "|inferred: trailing_drawdown_cap " dd " + daily_loss_limit " dl }' <<<"$PLANS"
}

# ── the log lines of one window [a, b] (epoch) — grep on the second-resolution prefixes first: the logs reach 700 MB
win_lines() {   # log a b
  local p pats=(); for ((p = $2 / 1000; p <= $3 / 1000; p++)); do pats+=(-e "[$p"); done
  LC_ALL=C grep -aF "${pats[@]}" "$1" 2>/dev/null | LC_ALL=C awk -F'[][]' -v a="$2" -v b="$3" '$2 + 0 >= a && $2 + 0 <= b'
}
hm() { TZ=America/New_York date -d "@$1" +%H:%M; }
mins() { local h=${1%%:*} m=${1##*:}; echo $(( 10#$h * 60 + 10#${m:0:2} )); }

# The session's END for a day (ET "HH:MM") from the CME calendar (2026-11-27: on Thanksgiving and the day after, the hours after the 13:00 /
# 13:15 ET close were scored as feed gaps, stale lines and missing log minutes — every book AMBER for a closed market). early_close →
# close_ct + 1 h; holiday → 09:30 (no session: the day scores n/a); no row / no database → 16:00.
declare -A SESS_END
sess_end() {
  if [[ -z "${SESS_END[$1]:-}" ]]; then
    local r; r=$(Q "select kind||'|'||coalesce(to_char(close_ct + interval '1 hour','HH24:MI'),'') from calendar where day='$1' and kind in ('holiday','early_close') order by kind desc limit 1" 2>/dev/null)
    case "$r" in holiday\|*) SESS_END[$1]="09:30" ;; early_close\|[0-9][0-9]:[0-9][0-9]) SESS_END[$1]="${r#*|}" ;; *) SESS_END[$1]="16:00" ;; esac
  fi; echo "${SESS_END[$1]}"
}
declare -A FEED_CACHE
feed_gaps() {   # symbol day → "count|max_s"
  local k="$1|$2"; if [[ -z "${FEED_CACHE[$k]:-}" ]]; then
    FEED_CACHE[$k]=$(Q "with t as (select ts_event, lag(ts_event) over (order by ts_event) prev from ticks where symbol='$1' and ts_event >= ('$2 09:30'::timestamp at time zone 'America/New_York') and ts_event < ('$2 $(sess_end "$2")'::timestamp at time zone 'America/New_York')) select count(*) filter (where ts_event-prev > interval '30 seconds')||'|'||coalesce(max(round(extract(epoch from ts_event-prev)::numeric)) filter (where ts_event-prev > interval '30 seconds'),0)||'|'||count(*) from t")
  fi; echo "${FEED_CACHE[$k]}"
}

# ── one book, one day → JSON on stdout
score_book() {
  local b="$1" D="$2"; local cfg="config/${b}_config.json" L="data/logs/nq_executor_${b}.log" lab="${b}_dry"
  local sym pv comm qty qmax dll dd psrc fsym mode pres
  IFS=$'\t' read -r sym pv comm qty qmax dll dd psrc fsym mode pres < <(jq -r '[.symbol, .point_value, (.commission_rt // 0), .qty,
      (.qty_max // .qty), (.daily_loss_limit // 0), (.trailing_drawdown_cap // 0), (.paper_source // "-"), (.md_feed_symbol // "NQ"),
      (.mode // .engine // "-"), (.pd_presence_qty // 0)] | @tsv' "$cfg")
  local tick=0.25; case "$sym" in MCL|CL) tick=0.01 ;; MGC|GC) tick=0.1 ;; esac
  local pinfo plan psrcn; pinfo=$(plan_for "$b" "$dd" "$dll"); plan=${pinfo%%|*}; psrcn=${pinfo#*|}
  local P; P=$(plan_row "$plan")
  # 2026-11-27: a book whose limits match no prop plan (the own-account-style dry books: trailing_drawdown_cap 15,000) used to die here on
  # an empty plan row ("scorecard error: awk … exit !( <= 0)") — 13 of 33 books were never scored. They are scored on their OWN limits.
  if [[ -z "$P" ]]; then
    plan="own_limits"; psrcn="no prop plan matches: scored on the config's own trailing_drawdown_cap / daily_loss_limit"
    P="own_limits,$(jq -r '.starting_balance // 50000' "$cfg"),${dd:-0},0,${dll#-},0,0,0,0,0,caps,false,0,0,0,9999,0,0,1,0"   # max_minis 9999: no size limit of its own
  fi
  local p_start p_dd p_lock p_dl p_maxmin p_evt p_evc p_evdl
  IFS=, read -r _ p_start p_dd p_lock p_dl _ _ _ _ _ _ _ _ _ _ p_maxmin p_evt p_evc _ p_evdl _ <<<"$P"
  local plan_dll=$p_evdl; awk "BEGIN{exit !($plan_dll <= 0)}" && plan_dll=$p_dl

  # days older than the live log: scripts/log_rotate.sh moved the front of the log to the second drive — read both together
  local live_ep; live_ep=$(LC_ALL=C head -c 2000000 "$L" 2>/dev/null | grep -aoE '^\[[0-9]{10}' | head -1 | tr -d '[')
  if [[ -n "$live_ep" ]] && (( $(et_epoch "$D -1 day 18:00") < live_ep )) && compgen -G "$LOG_ARCH/nq_executor_${b}.*.log.zst" >/dev/null; then
    { for a in $(ls "$LOG_ARCH"/nq_executor_${b}.*.log.zst | sort); do zstd -dc < "$a"; done; cat "$L"; } > "$TMP/full.log" 2>/dev/null && L="$TMP/full.log"
  fi

  # book start = first timestamped line of its log (or its first row)
  local first_ep start_day
  first_ep=$(LC_ALL=C head -c 2000000 "$L" 2>/dev/null | grep -aoE '^\[[0-9]{10}' | head -1 | tr -d '[')
  start_day=$( [[ -n "$first_ep" ]] && TZ=America/New_York date -d "@$first_ep" +%F)
  local first_row; first_row=$(Q "select min(trade_date) from live_trades where account_label='$lab'")
  [[ -n "$first_row" && ( -z "$start_day" || "$first_row" < "$start_day" ) ]] && start_day=$first_row
  # a book whose first log line is after that day's close had not started that day
  [[ -n "$first_ep" && "$start_day" == "$(TZ=America/New_York date -d "@$first_ep" +%F)" ]] && (( first_ep >= $(et_epoch "$start_day 16:00") )) \
    && start_day=$(TZ=America/New_York date -d "$start_day +1 day" +%F)
  if [[ -z "$start_day" || "$D" < "$start_day" ]]; then
    jq -n --arg b "$b" --arg d "$D" --arg s "${start_day:-}" '{book:$b, date:$d, status:"not_started", start:$s, verdict:"n/a", reasons:["book not started yet"]}'; return; fi

  local rth0 rth1 w0 w1; rth0=$(et_epoch "$D 09:30"); rth1=$(et_epoch "$D $(sess_end "$D")")
  local rthmin=$(( (rth1 - rth0) / 60 )); (( rthmin < 1 )) && rthmin=1          # 390 on a full day, 225 on a 13:15 close
  w0=$(et_epoch "$D -1 day 18:00"); w1=$(et_epoch "$D 16:05")
  win_lines "$L" "$w0" "$w1" > "$TMP/log"
  local cov; cov=$(LC_ALL=C awk -F'[][]' -v a="$rth0" -v b="$rth1" '$2 + 0 >= a && $2 + 0 < b { m[int(($2 - a) / 60)] = 1 } END { print length(m) }' "$TMP/log")
  local covp; covp=$(awk -v c="$cov" -v n="$rthmin" 'BEGIN{printf "%.3f", c / n}')
  local startline; startline=$(LC_ALL=C grep -a 'Session date:' "$L" 2>/dev/null | LC_ALL=C awk -F'[][]' -v b="$w1" '$2 + 0 <= b' | tail -1)
  local mode_log=unknown; [[ "$startline" == *"dry_run=TRUE"* ]] && mode_log=dry; [[ "$startline" == *"dry_run=FALSE"* ]] && mode_log=LIVE
  local rthlog="$TMP/rth"; LC_ALL=C awk -F'[][]' -v a="$rth0" -v b="$rth1" '$2 + 0 >= a && $2 + 0 < b' "$TMP/log" > "$rthlog"
  local stale halts skips crit unit=null
  stale=$(grep -ac 'STALE: no tick' "$rthlog")
  halts=$(grep -a 'halted: ' "$rthlog" | grep -avE 'halted: shutdown|unhalted' | sed -E 's/.*halted: ([^ ]+).*/\1/' | sort | uniq -c | awk '{printf "%s%s×%s", (NR>1?", ":""), $2, $1}')
  # signals the executor refused to send (feed lag, …): an execution failure unless a trade was entered within 10 minutes after
  local skips; skips=$(grep -a 'Signal SKIPPED' "$rthlog" | sed -E 's/^\[([0-9]+)\.[0-9]*\] .*SKIPPED — ([^:(]*).*/\1|\2/' | grep -E '^[0-9]+\|' \
      | jq -R 'split("|") | {ep:(.[0]|tonumber), why:(.[1] | sub(" +$"; ""))}' | jq -s .)
  [[ -n "$skips" ]] || skips='[]'
  # an instance that started without a database connection never reads ticks (the pg feed does not retry it at start) — say so
  local nodb=""; local sl_ep; sl_ep=$(sed -E 's/^\[([0-9]+)\..*/\1/' <<<"$startline"); [[ "$sl_ep" =~ ^[0-9]+$ ]] || sl_ep=0
  nodb=$(LC_ALL=C grep -a 'no DB connection' "$L" 2>/dev/null | LC_ALL=C awk -F'[][]' -v a="$sl_ep" -v b="$w1" '$2 + 0 >= a && $2 + 0 <= b' | head -1 | sed -E 's/^\[([0-9]+)\..*/\1/')
  [[ -n "$nodb" ]] && nodb="started $(TZ=America/New_York date -d "@$nodb" '+%m-%d %H:%M') ET without a DB connection (\"[PG-FEED] WARN no DB connection — cannot read ticks\") and never read ticks"
  crit=$(grep -a 'CRITICAL' "$TMP/log" | grep -avc 'duplicate delivery')
  [[ "$D" == "$TODAY" ]] && unit="\"$(systemctl --user is-active "nq-executor-local@$b" 2>/dev/null)\""
  local fg; fg=$(feed_gaps "$fsym" "$D"); local fgn=${fg%%|*} fgr=${fg#*|}; local fgm=${fgr%%|*} nticks=${fgr##*|}
  local nsig; nsig=$(grep -a 'Entry signal' "$TMP/log" | grep -ac 'DRY_RUN')

  # ── the day's dry trades (signed in ticks, + = worse for us)
  local trades; trades=$(Q "select coalesce(json_agg(json_build_object('id',id,'strategy',strategy,'dir',direction,'qty',qty,
      'entry',to_char(entry_time at time zone 'America/New_York','HH24:MI:SS'),'exit',to_char(exit_time at time zone 'America/New_York','HH24:MI:SS'),
      'hold_s',extract(epoch from exit_time-entry_time)::int,'trigger',trigger_price,'fill',coalesce(fill_price,entry_price),
      'entry_slip_ticks',round(((coalesce(fill_price,entry_price)-coalesce(trigger_price,entry_price))*(case when direction='LONG' then 1 else -1 end)/$tick)::numeric,2),
      'exit_reason',exit_reason,'stop',case when be_sl_price>0 then be_sl_price else sl_price end,'exit_px',exit_price,
      'stop_slip_ticks',case when exit_reason like 'stop%' then round((((case when be_sl_price>0 then be_sl_price else sl_price end)-exit_price)*(case when direction='LONG' then 1 else -1 end)/$tick)::numeric,2) end,
      'pnl_pts',pnl_points,'pnl_usd',round(pnl_usd::numeric,2),'mae_pts',mae_pts,'mfe_pts',mfe_pts,
      'worst_usd',round((-greatest(coalesce(mae_pts,0),-coalesce(pnl_points,0))*$pv*qty - $comm*qty)::numeric,2)) order by entry_time),'[]')
      from live_trades where account_label='$lab' and trade_date='$D'")
  [[ -n "$trades" ]] || trades='[]'
  local ntr; ntr=$(jq length <<<"$trades")
  # each skipped signal: its ET minute, and whether a trade was entered within 10 minutes after it
  local ns k2; ns=$(jq length <<<"$skips")
  for ((k2 = 0; k2 < ns; k2++)); do
    local sep st sm; sep=$(jq ".[$k2].ep" <<<"$skips"); st=$(hm "$sep"); sm=$(mins "$st")
    skips=$(jq --argjson k "$k2" --arg t "$st" --argjson m "$sm" --argjson tr "$trades" '.[$k].at = $t
        | .[$k].refilled = ([$tr[] | .entry[0:5] | split(":") | ((.[0]|tonumber) * 60 + (.[1]|tonumber)) | select(. >= $m and . <= $m + 10)] | length > 0)
        | del(.[$k].ep)' <<<"$skips")
  done

  # ── twin / replay comparison
  local twin="-" twin_kind=none twin_trades='[]' missing='[]' extra='[]' matched=0 twin_note=""
  if [[ "$mode" == multi ]]; then
    twin_kind=replay; twin="multi_replay"
    local rep="data/multi_parity/${b}-${D}.txt"
    if [[ ! -s "$rep" || "$D" == "$TODAY" ]]; then MULTI_PARITY_QUIET=1 scripts/multi_parity.sh "$b" "$D" >/dev/null 2>&1; fi
    if [[ -s "$rep" ]]; then
      local want; want=$(sed -n 's/^replay entries: *//p' "$rep")
      twin_trades=$(tr ' ' '\n' <<<"$want" | grep -v '^none$' | grep . | jq -R 'split(",") | {mode:.[0], dir:.[1], entry:.[2]}' | jq -s .)
      if grep -q 'NOT COMPARED' "$rep"; then twin_note="not compared (executor not running)"
      else
        local l; while IFS= read -r l; do
          case "$l" in
            "MISMATCH: replay only: "*) local w=${l#MISMATCH: replay only: }; IFS=, read -r wm ws wt <<<"$w"
                missing=$(jq --arg m "$wm" --arg s "$ws" --arg t "$wt" '. + [{mode:$m, dir:$s, entry:$t}]' <<<"$missing") ;;
            "MISMATCH: executor only: "*) local g=${l#MISMATCH: executor only: }; IFS=, read -r gm gs gt <<<"$g"
                extra=$(jq --arg m "$gm" --arg s "$gs" --arg t "$gt" '. + [{mode:$m, dir:$s, entry:$t}]' <<<"$extra") ;;
          esac; done < "$rep"
        matched=$(( $(jq length <<<"$twin_trades") - $(jq length <<<"$missing") ))
      fi
    else twin_note="multi_parity produced no report"; fi
  else
    local t="$psrc"
    if [[ "$t" != "-" && "${pres:-0}" != 0 ]] && [[ "$(Q "select count(*) from paper_strategies where strategy_id='${t}_pres'")" == 1 ]]; then t="${t}_pres"; fi
    if [[ "$t" != "-" && "$(Q "select count(*) from paper_strategies where strategy_id='$t'")" == 1 ]]; then
      twin="$t"; twin_kind=paper
      twin_trades=$(Q "select coalesce(json_agg(json_build_object('dir',direction,'qty',qty,'entry',to_char(entry_time at time zone 'America/New_York','HH24:MI:SS'),
          'price',entry_price,'exit_reason',exit_reason,'pnl_pts',round(pnl_pts::numeric,2)) order by entry_time),'[]') from paper_trades
          where account_label='tradeify' and strategy_id='$t' and entry_time >= to_timestamp($w0) and entry_time < ('$D 18:00'::timestamp at time zone 'America/New_York')")
      [[ -n "$twin_trades" ]] || twin_trades='[]'
      # match side + minute ± 1, attach the dry-vs-paper entry gap in ticks (+ = the dry fill was better than the paper engine's)
      local used=" " i j nt; nt=$(jq length <<<"$twin_trades")
      for ((i = 0; i < nt; i++)); do
        local td tm tp hit=-1; td=$(jq -r ".[$i].dir" <<<"$twin_trades"); tm=$(jq -r ".[$i].entry" <<<"$twin_trades"); tp=$(jq -r ".[$i].price" <<<"$twin_trades")
        for ((j = 0; j < ntr; j++)); do
          [[ "$used" == *" $j "* ]] && continue
          local dd_ dm; dd_=$(jq -r ".[$j].dir" <<<"$trades"); dm=$(jq -r ".[$j].entry" <<<"$trades")
          local df=$(( $(mins "${dm:0:5}") - $(mins "${tm:0:5}") ))
          if [[ "$dd_" == "$td" ]] && (( df >= -1 && df <= 1 )); then hit=$j; break; fi
        done
        if (( hit >= 0 )); then used+="$hit "; matched=$((matched + 1))
          trades=$(jq --argjson j "$hit" --argjson p "$tp" --argjson tk "$tick" '.[$j].twin_price = $p
              | .[$j].twin_gap_ticks = ((($p - .[$j].fill) * (if .[$j].dir == "LONG" then 1 else -1 end) / $tk) * 100 | round / 100)' <<<"$trades")
        else missing=$(jq --argjson i "$i" '. + [$t[0][$i]]' --slurpfile t <(echo "$twin_trades") <<<"$missing"); fi
      done
      for ((j = 0; j < ntr; j++)); do [[ "$used" == *" $j "* ]] || extra=$(jq --argjson j "$j" '. + [$t[0][$j] | {dir, entry, strategy}]' --slurpfile t <(echo "$trades") <<<"$extra"); done
    elif [[ "$psrc" == "-" ]]; then twin_note="no paper twin configured (no paper_source)"
    else twin_note="no paper twin (paper_source '${psrc}' is not a paper strategy)"; fi
  fi
  # classify each missing trade from the book's own log around that minute
  local nm; nm=$(jq length <<<"$missing"); local k
  for ((k = 0; k < nm; k++)); do
    local me mep why cls
    me=$(jq -r ".[$k].entry" <<<"$missing"); mep=$(et_epoch "$D ${me:0:5}")
    why=$(LC_ALL=C awk -F'[][]' -v a=$((mep - 180)) -v b=$((mep + 360)) '$2 + 0 >= a && $2 + 0 <= b' "$TMP/log" \
          | grep -aE 'SKIPPED|not_executed|halted: |STALE|→ SKIP|no trade|no entry|VIX|cutoff|disagree' | grep -av 'halted: shutdown' \
          | sed -E 's/^\[[0-9.]+\] //' | cut -c1-140 | awk '!s[$0]++' | head -2 | paste -sd ';' -)
    if (( cov < rthmin / 2 )); then cls=not_running; why="${why:-executor log covered $cov of $rthmin RTH minutes}"
    elif grep -qE 'SKIPPED|not_executed|halted: |STALE' <<<"$why"; then cls=execution
    elif [[ -n "$why" ]]; then cls=rule
    else cls=unexplained; fi
    missing=$(jq --argjson k "$k" --arg c "$cls" --arg w "$why" '.[$k].class = $c | .[$k].why = $w' <<<"$missing")
  done

  # ── account simulation, as executed, from the book's start through D
  local rows sim
  rows=$(Q "select trade_date||'|'||round(pnl_usd::numeric,2)||'|'||round((-greatest(coalesce(mae_pts,0),-coalesce(pnl_points,0))*$pv*qty - $comm*qty)::numeric,2)||'|'||qty
            from live_trades where account_label='$lab' and trade_date between '$start_day' and '$D' and exit_time is not null order by trade_date, entry_time")
  sim=$(awk -F'|' -v D="$D" -v st="$p_start" -v dd="$p_dd" -v lk="$p_lock" -v dl="$plan_dll" '
    function eod(   ) { if (cur == "") return
        if (br) { resets++; last = cur; bal = st; peak = st; fl = st - dd; best = 0 }
        else { bal += dp; if (bal > peak) peak = bal; f = peak - dd; if (f > st + lk) f = st + lk; if (f > fl) fl = f; if (dp > best) best = dp }
        if (cur == D) { tdp = dp; tw = dw; tbr = br; tbal = bal; tfl = fl } }
    BEGIN { bal = st; peak = st; fl = st - dd; resets = 0; best = 0; tdp = 0; tw = 0; tbr = 0; tbal = st; tfl = st - dd; cum = 0; n = 0 }
    $1 == "" { next }
    { if ($1 != cur) { eod(); cur = $1; dp = 0; dw = 0; br = 0; fl0 = fl }
      w = dp + $3; if (w < dw) dw = w; if (bal + w <= fl0) br = 1
      dp += $2; if (dp < dw) dw = dp; cum += $2; n++ }
    END { eod(); if (cur != D) { tbal = bal; tfl = fl }
      prof = tbal - st; cons = (prof > 0 && best > 0) ? best / prof : 0
      printf "{\"day_usd\":%.2f,\"day_worst_usd\":%.2f,\"breach_today\":%s,\"balance\":%.2f,\"floor\":%.2f,\"room\":%.2f,\"restarts\":%d,\"last_breach\":\"%s\",\"profit_since_restart\":%.2f,\"best_day\":%.2f,\"best_day_share\":%.3f,\"cum_usd\":%.2f,\"trades_total\":%d}",
        tdp, tw, (tbr ? "true" : "false"), tbal, tfl, tbal - tfl, resets, last, prof, best, cons, cum, n }' <<<"$rows")

  # ── forward count: sessions this book ran, from the earlier daily files + today
  local prev_sess; prev_sess=$(cat "$OUTD"/20*.json 2>/dev/null | jq -s --arg b "$b" --arg d "$D" '[.[] | select(.date < $d) | .books[]? | select(.book == $b and .ran.ran == true)] | length' 2>/dev/null)
  local prev_red; prev_red=$(ls "$OUTD"/20*.json 2>/dev/null | sort | while read -r f; do jq -c --arg b "$b" --arg d "$D" 'select(.date < $d) | .books[]? | select(.book == $b and .status == "scored" and .ran.trading_day == true) | .day_verdict' "$f"; done | tail -n $((NEED_SESSIONS - 1)) | grep -c RED)

  jq -n --arg b "$b" --arg d "$D" --arg plan "$plan" --arg psrc "$psrcn" --argjson pstart "$p_start" --argjson pdd "$p_dd" --argjson plock "$p_lock" \
     --argjson pdll "$plan_dll" --argjson pmaxmin "$p_maxmin" --argjson pevt "$p_evt" --argjson pevc "$p_evc" \
     --argjson cov "$cov" --argjson covp "$covp" --argjson rthmin "$rthmin" --arg mlog "$mode_log" --argjson unit "$unit" --argjson stale "$stale" --arg halts "$halts" --argjson skips "$skips" --arg nodb "$nodb" \
     --argjson crit "$crit" --arg fsym "$fsym" --argjson fgn "${fgn:-0}" --argjson fgm "${fgm:-0}" --argjson nticks "${nticks:-0}" --argjson nsig "$nsig" \
     --argjson trades "$trades" --arg twin "$twin" --arg tk "$twin_kind" --arg tnote "$twin_note" --argjson tt "$twin_trades" --argjson miss "$missing" \
     --argjson extra "$extra" --argjson matched "$matched" --argjson sim "$sim" --argjson prev "${prev_sess:-0}" --argjson prevred "${prev_red:-0}" \
     --argjson cfgdll "$dll" --argjson qmax "$qmax" --arg start "$start_day" --argjson need "$NEED_SESSIONS" --arg mode "$mode" --arg sym "$sym" '
    ($nticks > 20000 * $rthmin / 390) as $tday |
    ($tday and $cov >= $rthmin / 2) as $ran |
    { book:$b, date:$d, status:"scored", start:$start, mode:$mode, symbol:$sym,
      ran:{ trading_day:$tday, ran:$ran, rth_log_coverage:$covp, rth_minutes_logged:$cov, started_as:$mlog, unit_now:$unit,
            feed_stale_lines:$stale, halts:$halts, skipped_signals:$skips, no_db_at_start:$nodb, critical_lines:$crit,
            feed:{symbol:$fsym, gaps_over_30s:$fgn, max_gap_s:$fgm, rth_ticks:$nticks} },
      signals:{ entry_signals:$nsig, dry_trades:($trades|length), twin:$twin, twin_kind:$tk, twin_note:$tnote,
                twin_trades:$tt, matched:$matched, missing:$miss, extra:$extra },
      fills:{ simulated:true, note:"dry fills are simulated at the signal print — entry slip is 0 by construction; twin_gap_ticks (+ = dry better than the paper engine) is the realism check", trades:$trades },
      pnl:{ day_usd:$sim.day_usd, cum_usd:$sim.cum_usd, trades_total:$sim.trades_total },
      prop:({ plan:$plan, plan_source:$psrc, start:$pstart, trailing_drawdown:$pdd, lock_above_start:$plock, daily_loss_limit:$pdll,
             max_micros:($pmaxmin * 10), eval_target:$pevt, eval_consistency:$pevc, config_daily_loss_limit:$cfgdll, config_qty_max:$qmax } + $sim),
      forward:{ sessions:($prev + (if $ran then 1 else 0 end)), trades:$sim.trades_total, need_sessions:$need, red_days_last_20:$prevred } }
    | . as $r
    | ([ (if $tday and ($cov < $rthmin / 2) then "did not run in RTH (log covered \($cov)/\($rthmin) minutes)\(if $nodb != "" then " — " + $nodb else "" end)" else empty end),
         ($skips[] | select(.refilled | not) | select(.why | startswith("gate") | not) | "signal skipped at \(.at) ET (\(.why)) and never taken — an execution miss"),
         # a configured entry gate (book / regime: "gate 'imbalance_inv'") skipping a signal is the book working as designed, not a miss (2026-11-06)
         (if $mlog == "LIVE" then "instance started LIVE (dry_run=FALSE) — not a dry run" else empty end),
         (if $crit > 0 then "\($crit) CRITICAL log line(s)" else empty end),
         ($miss[] | select(.class == "execution" or .class == "not_running") | "missed \(.dir) \(.entry) the \($r.signals.twin_kind) took — \(.class): \(.why)"),
         (if $sim.breach_today then "ACCOUNT BLOWN as executed: worst intraday $\($sim.day_worst_usd) took equity to the \($plan) trailing floor" else empty end),
         (if (-$sim.day_worst_usd) >= $pdd then "one day lost $\(-$sim.day_worst_usd) at its worst — more than the whole \($plan) trailing drawdown ($\($pdd))" else empty end),
         ($trades[] | select(.qty > ($pmaxmin * 10)) | "\(.qty) contracts > the plan limit \($pmaxmin * 10) micros") ] | unique) as $red
    | ([ (if $tday and $cov >= $rthmin / 2 and $cov < 0.9 * $rthmin then "log covered only \($cov)/\($rthmin) RTH minutes" else empty end),
         (if $stale > 0 then "\($stale) feed-stale line(s) in RTH" else empty end),
         (if $halts != "" then "halts: \($halts)" else empty end),
         ($skips[] | select(.refilled) | "signal skipped at \(.at) (\(.why)), re-entered within 10 min"),
         (if $fgn > 0 then "\($fgn) \($fsym) tick gap(s) > 30 s in RTH (max \($fgm) s)" else empty end),
         (if $tk == "none" then $tnote elif $tnote != "" then "\($tk): \($tnote)" else empty end),
         ($miss[] | select(.class == "rule" or .class == "unexplained") | "\($r.signals.twin_kind) took \(.dir) \(.entry), the book did not — \(.class)\(if .why != "" then ": " + .why else "" end)"),
         ($extra[] | "book traded \(.dir) \(.entry), the \($r.signals.twin_kind) did not"),
         (if $nsig > ($trades|length) then "\($nsig) entry signal(s) but \($trades|length) trade row(s)" else empty end),
         ($trades[] | select(.exit == null) | "trade \(.id) still open"),
         ($trades[] | select((.stop_slip_ticks // 0) > 2) | "stop exit \(.stop_slip_ticks) ticks past the stop (trade \(.id))"),
         ($trades[] | select((.hold_s // 99) <= 2) | "trade \(.id) entered and exited within \(.hold_s) s — a simulated fill a real account would not get"),
         (if $pdll > 0 and (-$sim.day_worst_usd) >= $pdll and ($sim.breach_today | not) then "worst intraday $\($sim.day_worst_usd) hit the plan daily loss limit $\($pdll) — the executor does not flatten there" else empty end),
         empty
       ] | unique) as $amber
    | .day_verdict = (if ($red|length) > 0 then "RED" elif ($amber|length) > 0 then "AMBER" elif $tday then "GREEN" else "n/a" end)
    | .reasons = ($red + $amber)
    | .verdict = (if .day_verdict == "RED" then "RED"
                  elif .day_verdict == "AMBER" or .forward.sessions < $need or $prevred > 0 or $sim.restarts > 0 then "AMBER" else "GREEN" end)
    | .verdict_reasons = (.reasons + [ (if .forward.sessions < $need then "forward \(.forward.sessions)/\($need) sessions, \(.forward.trades) trades" else empty end),
                                       (if $prevred > 0 then "\($prevred) RED day(s) in the previous \($need - 1) sessions" else empty end),
                                       (if $pevc > 0 and $sim.best_day_share > $pevc then "best day \($sim.best_day_share * 100 | round)% of the profit since the (re)start > the \($pevc * 100 | round)% eval consistency" else empty end),
                                       (if $sim.restarts > 0 then "simulated account blown \($sim.restarts)× since \($start) (last \($sim.last_breach))" else empty end) ])
    | if ($tday | not) then .day_verdict = "n/a" | .verdict = "n/a" | .verdict_reasons = ["market closed / no \($fsym) ticks"] else . end'
}

# ── one day
run_day() {
  local D="$1" b out="$OUTD/$1.json"; local -a parts=()
  while read -r b; do [[ -n "$b" ]] || continue
    score_book "$b" "$D" > "$TMP/$b.json" 2> "$TMP/$b.err" && jq -e . "$TMP/$b.json" >/dev/null 2>&1 \
      || jq -n --arg b "$b" --arg d "$D" --arg e "$(head -c 400 "$TMP/$b.err")" '{book:$b, date:$d, status:"error", verdict:"n/a", reasons:["scorecard error: " + $e]}' > "$TMP/$b.json"
    parts+=("$TMP/$b.json")
  done < <(list_books)
  (( ${#parts[@]} )) || { echo "no dry-run books"; return 1; }
  # --books rescoring keeps the other books already in that day's file
  if [[ -n "$only" && -s "$out" ]]; then jq -c --arg o ",$only," '.books[] | select(($o | contains("," + .book + ",")) | not)' "$out" > "$TMP/keep.json"; parts+=("$TMP/keep.json"); fi
  jq -s --arg d "$D" --arg at "$(date -Is)" '{date:$d, generated:$at, books:(sort_by(.book))}' "${parts[@]}" > "$out.tmp" && mv "$out.tmp" "$out"
  jq -r '.books[] | "\(.book)\t\(.verdict)\t\(.day_verdict // "-")\t\((.verdict_reasons // .reasons) | join("; "))"' "$out" \
    | awk -F'\t' -v d="$D" '{ printf "  %-20s %-5s (day %-5s) %s\n", $1, $2, $3, substr($4, 1, 220) }'
}

# ── the rolling report, newest first
render_report() {
  { echo "# Prop dry-run scorecard"
    echo
    echo "Rolling, newest first — \`scripts/prop_scorecard.sh\` (plan F3). Verdict = book as of that day (GREEN needs ≥ $NEED_SESSIONS"
    echo "sessions, no RED day in the last $NEED_SESSIONS and an unblown simulated account); **day** = that session alone. Dry fills are"
    echo "simulated at the signal print; *gap* = dry entry vs the paper twin in ticks (+ = dry better). Prop: account simulated as"
    echo "executed against the plan's rules from src/paper/payout_sim.hpp."
    echo
    local f; for f in $(ls "$OUTD"/20*.json 2>/dev/null | sort -r); do
      jq -r '
        "## \(.date)\n",
        "| book | verdict | day | ran | trades (twin) | day $ | cum $ | worst $ | plan · room | fwd | reasons |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
        (.books[] | if .status != "scored" then "| \(.book) | \(.verdict) | — | — | — | — | — | — | — | — | \(.reasons | join("; ")) |" else
          "| \(.book) | **\(.verdict)** | \(.day_verdict) | \(if .ran.trading_day then ((.ran.rth_log_coverage * 100 | round | tostring) + "%") else "closed" end) | \(.signals.dry_trades) (\(.signals.twin_trades | length) \(.signals.twin_kind)\(if ([.fills.trades[] | .twin_gap_ticks // empty] | length) > 0 then ", gap " + ([.fills.trades[] | .twin_gap_ticks // empty] | map(tostring) | join("/")) else "" end)) | \(.pnl.day_usd) | \(.pnl.cum_usd) | \(.prop.day_worst_usd) | \(.prop.plan) · \(.prop.room) | \(.forward.sessions)/\(.forward.need_sessions) | \(.verdict_reasons | join("; ") | gsub("\\|"; "/")) |" end),
        ""' "$f"
    done; } > "$OUTD/report.md.tmp" && mv "$OUTD/report.md.tmp" "$OUTD/report.md"
}

# ── RED transitions → one Telegram line (fail-open); quiet runs only move the baseline
transitions() {
  local f="$OUTD/$1.json" line="" b v old
  while IFS=$'\t' read -r b v r; do [[ -n "$b" && "$v" != "n/a" ]] || continue
    old=$(awk -F'\t' -v k="$b" '$1 == k { print $2 }' "$STATE" 2>/dev/null)
    [[ "$v" == RED && "$old" != RED ]] && line+="${line:+ · }$b: ${r:0:180}"
    awk -F'\t' -v k="$b" '$1 != k' "$STATE" 2>/dev/null > "$STATE.tmp"; printf '%s\t%s\n' "$b" "$v" >> "$STATE.tmp"; mv "$STATE.tmp" "$STATE"
  done < <(jq -r '.books[] | "\(.book)\t\(.verdict)\t\(.reasons | join("; "))"' "$f")
  [[ -n "$line" && $2 == 0 ]] && notify "🔴 prop scorecard $1 — turned RED: $line (data/prop_scorecard/report.md)"
  return 0
}

if [[ -n "$BF_FROM" ]]; then
  d="$BF_FROM"; to="${BF_TO:-$TODAY}"
  while [[ ! "$d" > "$to" ]]; do
    if (( $(date -d "$d" +%u) <= 5 )); then echo "== $d"; run_day "$d" && transitions "$d" 1; fi
    d=$(date -d "$d +1 day" +%F)
  done
  render_report; echo "report → $OUTD/report.md"; exit 0
fi
DAY="${DAY:-$TODAY}"
echo "=== prop scorecard $DAY ($(date -Is))"
run_day "$DAY" || exit 1
transitions "$DAY" "$quiet"
render_report
echo "→ $OUTD/$DAY.json · $OUTD/report.md"
