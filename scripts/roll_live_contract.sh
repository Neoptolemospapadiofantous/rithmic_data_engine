#!/usr/bin/env bash
# roll_live_contract.sh — move ONE live executor to the next quarterly contract, once, before the open.
# (2026-12-06, founder: "switch the bot to MNQH7 on thursday before the open".)
#
#   scripts/roll_live_contract.sh <instance> <new contract> [--check]
#   e.g. scripts/roll_live_contract.sh lucidpro_eval_flags MNQH7
#
# Why it is not a plain edit on a date: the bot takes its prices from the collector's generic "NQ" feed and sends orders in
# `trade_contract`. Rithmic decides when the generic symbol moves to the next month. If the feed and the order contract are on
# different months the stop and entry prices are ~1 % (hundreds of points) off. So the switch is made only when the feed has moved:
#   - the feed shows the roll jump (NQ and ES both step UP by the size of the quarterly basis between two consecutive prints) → switch;
#   - no jump yet → the bot stays on the old contract (still consistent with the feed) and one alert says so; the timer tries again
#     the next weekday morning.
# It never runs inside 09:25–16:05 ET, never while the bot holds a position, validates with --check-config, keeps a backup of the
# config, and confirms the restarted bot reports the new contract. Done once: state in data/stage/roll_<instance>.json.
# --check prints what it would do and changes nothing.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"; cd "$REPO"
INST="${1:?instance}"; NEW="${2:?new contract}"; CHECK=0; [[ "${3:-}" == "--check" ]] && CHECK=1
CFG="config/${INST}_config.json"; UNIT="nq-executor-local@${INST}"; LOGF="data/logs/nq_executor_${INST}.log"
STATE="data/stage/roll_${INST}.json"; RLOG="data/logs/roll_live_contract.log"
set -a; . ./.env 2>/dev/null; set +a; export PGPASSWORD="${PG_PASSWORD:-}"
PSQL=(psql -X -Atq -h "${PG_HOST:-localhost}" -U "${PG_USER:-rithmic_user}" -d "${PG_DB:-rithmic}" -v ON_ERROR_STOP=1)
say() { echo "$(date -Is) [$INST → $NEW] $*" | tee -a "$RLOG"; }
notify() { [[ $CHECK -eq 1 ]] && return 0; command -v grid-notify >/dev/null && grid-notify "nq_executor ${INST}: $*" >/dev/null 2>&1; return 0; }

[[ -f "$CFG" ]] || { say "no $CFG"; exit 2; }
[[ -f "$STATE" ]] && grep -q "\"done\": *true" "$STATE" && { [[ $CHECK -eq 1 ]] && say "already done: $(cat "$STATE")"; exit 0; }
OLD=$(python3 -c "import json;print(json.load(open('$CFG')).get('trade_contract',''))")
[[ "$OLD" == "$NEW" ]] && { say "config already on $NEW"; exit 0; }

# the old contract's roll date must have arrived, and NEW must be the contract that follows it
IFS='|' read -r roll nxt < <("${PSQL[@]}" -c "select o.roll_date, coalesce(n.contract,'') from contracts o left join contracts n on n.symbol=o.symbol and n.first_trade=o.roll_date where o.contract='$OLD'")
[[ -n "${roll:-}" ]] || { say "contract $OLD not in the contracts table — nothing done"; exit 2; }
[[ "$nxt" == "$NEW" ]] || { say "$NEW is not the contract after $OLD (the table says ${nxt:-none}) — nothing done"; exit 2; }
today=$(TZ=America/New_York date +%F)
[[ "$today" < "$roll" ]] && { [[ $CHECK -eq 1 ]] && say "roll date $roll not reached (today $today ET) — would do nothing"; [[ $CHECK -eq 0 ]] && exit 0; }

hm=$((10#$(TZ=America/New_York date +%H%M))); dow=$(TZ=America/New_York date +%u)
if (( dow <= 5 && hm >= 925 && hm < 1605 )) && [[ $CHECK -eq 0 ]]; then say "inside the session (ET $hm) — nothing done"; exit 0; fi

# has the collector's generic feed moved to the next month?  One consecutive-print step UP of 0.45–1.40 % in NQ, with ES stepping up
# 0.35–1.30 % within two minutes of it, since two days before the roll date.
feed=$("${PSQL[@]}" -c "
with j as (select symbol, ts_event, price, lag(price) over (partition by symbol order by ts_event, seq) p0,
                  lag(ts_event) over (partition by symbol order by ts_event, seq) t0
           from ticks where symbol in ('NQ','ES') and ts_event >= ('$roll'::date - 2)),
     s as (select symbol, ts_event, t0, p0, price, (price - p0) / p0 * 100 pct from j where p0 > 0)
select a.ts_event at time zone 'America/New_York', round(a.p0::numeric,2), round(a.price::numeric,2), round(a.pct::numeric,3), round(b.pct::numeric,3),
       round(extract(epoch from a.ts_event - a.t0))
from s a join s b on b.symbol='ES' and b.pct between 0.35 and 1.30 and abs(extract(epoch from b.ts_event - a.ts_event)) <= 120
where a.symbol='NQ' and a.pct between 0.45 and 1.40 order by a.ts_event desc limit 1" 2>>"$RLOG")
# Which month is the feed on?  (2026-12-07: a plain evening gap, 2026-11-17 18:00 ET, NQ +0.94 % with ES +0.54 %, sits inside the
# step bands — a step alone can be a gap, and a roll that lands on a gap can fall outside them.)  Databento's per-contract 1-minute
# closes (available about 8 hours late, a fraction of a cent a call) are compared with the feed's own bar of the same minute:
# within 0.25 % of one contract and at least 0.5 % from the other = that month.  Any failure = "unknown" and the step decides alone.
ident=$(python3 - "$OLD" "$NEW" <<'IDPY' 2>>"$RLOG"
import sys, io, csv, datetime as dt, requests
old, new = (x[1:] if x.startswith('M') and len(x) == 5 else x for x in sys.argv[1:3])
key = None
for line in open('/home/theone/Desktop/bot/.env'):
    if line.startswith('DATABENTO_API_KEY='): key = line.split('=', 1)[1].strip().strip('"').strip("'")
try:
    U = 'https://hist.databento.com/v0/'
    end = requests.get(U + 'metadata.get_dataset_range', params=dict(dataset='GLBX.MDP3'), auth=(key, ''), timeout=40).json()['end']
    e = dt.datetime.fromisoformat(end[:19] + '+00:00') - dt.timedelta(minutes=2); s = e - dt.timedelta(hours=6)
    r = requests.post(U + 'timeseries.get_range', auth=(key, ''), timeout=90, data=dict(dataset='GLBX.MDP3', symbols=f'{old},{new}', schema='ohlcv-1m',
        stype_in='raw_symbol', start=s.strftime('%Y-%m-%dT%H:%M'), end=e.strftime('%Y-%m-%dT%H:%M'), encoding='csv', pretty_px='true', pretty_ts='true', map_symbols='true'))
    last = {}
    for x in csv.DictReader(io.StringIO(r.text)): last[x['symbol']] = (x['ts_event'][:16].replace('T', ' '), float(x['close']))
    print(f"{last[old][0]}|{last[old][1]}|{last[new][0]}|{last[new][1]}")
except Exception as ex:
    sys.stderr.write(f'identity lookup failed: {type(ex).__name__}\n')
IDPY
)
month=unknown; idnote="no per-contract prices"; t_old=""
if [[ "$ident" == *"|"*"|"*"|"* ]]; then
  IFS='|' read -r t_old c_old t_new c_new <<<"$ident"
  f_old=$("${PSQL[@]}" -c "select close from bars_1m where symbol='NQ' and minute='$t_old+00'" 2>>"$RLOG"); f_new=$("${PSQL[@]}" -c "select close from bars_1m where symbol='NQ' and minute='$t_new+00'" 2>>"$RLOG")
  if [[ -n "$f_old" && -n "$f_new" ]]; then
    month=$(awk -v fo="$f_old" -v co="$c_old" -v fn="$f_new" -v cn="$c_new" 'BEGIN{ a=(fo-co)/co*100; if(a<0)a=-a; b=(fn-cn)/cn*100; if(b<0)b=-b;
      if (a<=0.25 && b>=0.5) print "old"; else if (b<=0.25 && a>=0.5) print "new"; else print "unknown" }')
    idnote="feed $f_old vs $OLD $c_old at $t_old UTC; feed $f_new vs $NEW $c_new at $t_new UTC"
  else idnote="no feed bar at the reference minute"; fi
fi
say "feed month by price: $month ($idnote)"
if [[ "$month" == "old" && -n "$feed" ]]; then
  step_t=$(cut -d'|' -f1 <<<"$feed"); ref_et=$(TZ=America/New_York date -d "$t_old UTC" '+%F %T')
  if [[ "$step_t" < "$ref_et" ]]; then say "the step at $step_t ET is BEFORE the price check ($ref_et ET) that still shows $OLD — it was a gap, not the roll"; feed=""; fi
fi
if [[ "$month" == "new" && -z "$feed" ]]; then feed="by price|||||"; say "no step seen, but the feed's prices are the $NEW month's — treated as moved"; fi
if [[ -z "$feed" ]]; then
  say "the feed has NOT moved to the next month yet (no roll step in NQ + ES since $roll − 2 days) — bot left on $OLD"
  [[ ! -f "$STATE.warned-$today" ]] && { notify "⚠️ contract NOT switched: the price feed is still on the $OLD month, so the bot stays on $OLD (consistent). Trying again next weekday 08:00 ET."; [[ $CHECK -eq 0 ]] && touch "$STATE.warned-$today"; }
  exit 0
fi
say "feed moved: $feed  (ET time | NQ before | after | NQ % | ES % | seconds between the prints)"

# flat?  the bot's last broker line must show no position
last=$(grep -a "\[BROKER\] balance=" "$LOGF" 2>/dev/null | tail -1)
[[ "$last" == *"exchange_net=0"* ]] || { say "bot is not confirmed flat (last broker line: ${last:-none}) — nothing done"; notify "⚠️ contract NOT switched: the bot is not confirmed flat. Switch by hand: scripts/roll_live_contract.sh $INST $NEW"; exit 1; }

if [[ $CHECK -eq 1 ]]; then say "CHECK: would set trade_contract $OLD → $NEW in $CFG, validate, restart $UNIT"; exit 0; fi

bak="$CFG.bak-$(date +%Y%m%dT%H%M%S)"; cp -p "$CFG" "$bak"
python3 - "$CFG" "$OLD" "$NEW" <<'PY' || { say "edit failed"; exit 1; }
import re, sys
p, old, new = sys.argv[1:]; s = open(p).read()
s, n = re.subn(r'("trade_contract"\s*:\s*")%s(")' % re.escape(old), r'\g<1>%s\2' % new, s)
assert n == 1, n
open(p + '.new', 'w').write(s)
PY
if ! ./build/nq_executor --config "$CFG.new" --check-config >>"$RLOG" 2>&1; then
  rm -f "$CFG.new"; say "--check-config FAILED on the new config — nothing changed"; notify "🔴 contract NOT switched: the new config failed validation. Bot still on $OLD."; exit 1
fi
mv "$CFG.new" "$CFG"
systemctl --user restart "$UNIT"; sleep 40
if systemctl --user is-active -q "$UNIT" && tail -300 "$LOGF" | grep -aq "Trading contract: $NEW" && tail -300 "$LOGF" | grep -aq "\[BROKER\] balance="; then
  printf '{"done": true, "from": "%s", "to": "%s", "at": "%s", "backup": "%s"}\n' "$OLD" "$NEW" "$(date -Is)" "$bak" > "$STATE"
  say "switched $OLD → $NEW, bot restarted and reading the broker"
  notify "✅ contract switched $OLD → $NEW before the open; bot restarted and reading the broker."
else
  cp -p "$bak" "$CFG"; systemctl --user restart "$UNIT"
  say "the restarted bot did not confirm $NEW — config put back to $OLD and bot restarted"
  notify "🔴 contract switch to $NEW did NOT confirm; config put back to $OLD and the bot restarted. Check before the open."
  exit 1
fi
