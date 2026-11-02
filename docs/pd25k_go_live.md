# Going live on a Tradeify Select Daily 25K — the 10:00 pair (2026-11-01)

Founder: "want to take live 25k daily payouts" → "it has to be at least one trade a day" → "set the 25K dry run to 2 MNQ only"
→ "prepare the 25K to go live". Going live stays the founder's decision; this is the checklist that makes it a 15-minute job.

## What goes live

ONE executor: `nq-executor-local@tradeify_pd25k` (`config/tradeify_pd25k_config.json`, engine `trend`, mode `path_dir`):

- At the 1-minute close ending 10:00 ET: a straight path since 09:30 (efficiency ≥ 0.55) on the GAP side (|gap| ≥ 0.1 ATR, off in the
  quarterly roll window) or the 45-min MOMENTUM side → market entry, **2 MNQ**, stop 0.25 × daily ATR, target 1R, flat 15:55.
- No such trade → **presence trade**: 1 MNQ in the direction of the move since 09:30, stop / target 10 pts (no edge, ≈ −$8/day; it
  exists only so every session has a trade — `pd_presence_qty 0` turns it off).
- At most one trade a day. Risk: $1,000 trailing cap, −$500 daily loss limit, broker high-water mark guard (`[BROKER-HWM]`).

The gap-retest instance (`tradeify_pd25k_gor`) stays a DRY RUN: the account-wide lock refuses a second live executor on the same
account, and the payout sim says it raises funded blow-ups (34 % → 60 %).

## Honest expectations (research/README.md 2026-11-01)

- ≈ 1 qualifying trade a week, 63-67 % win, ≈ +16 pts/trade; ≈ $15-20/day expected at 2 MNQ.
- Over every start 2020-26: evaluation failed 32 %, first payout within 4 months 11 %, within 6 months 27 %. Daily payouts start
  only after the evaluation ($1,500) AND the funded buffer (~$1,100).
- No forward trades yet; 2025-26 was seen while designing. Wait for at least one real dry-run signal that fired and filled right.

## Checklist

1. **Buy** the Tradeify Select 25K evaluation and confirm on tradeify.co: target $1,500, $1,000 EOD trailing, 40 % consistency
   (evaluation), funded daily loss limit $500, daily payout cap, max contracts, fee. Edit `starting_balance`, `daily_loss_limit`,
   `trailing_drawdown_cap` in the config if any differ.
2. **Credentials** (founder adds them — never paste them into chat): in `.env`, a NEW prefix for the new login, e.g.
   `RITHMIC_TRADEIFY25K_USER / _PASSWORD / _SYSTEM / _URL / _ACCOUNT`; unquoted values with `<` are fine (the backend loads `.env`
   literally — see the env-quoting memory). In the config: `order_env_prefix` → `RITHMIC_TRADEIFY25K`, `account_id` → the RTG… id of
   the new account (the login can only trade the accounts RequestAccountList returns — a wrong id = `1088 no permission`).
   `.env.tradeify_pd25k` keeps `RITHMIC_MD_PROVIDER=pg` (no market-data session; the collector feeds it).
3. **Validate**: `build/nq_executor --config config/tradeify_pd25k_config.json --check-config` (never run the executor bare).
4. **Readiness, outside 09:25-10:35 ET**: `scripts/order_probe.sh tradeify_pd25k` (1 limit order far from market → accepted →
   cancelled; proves the order path with no fill) and read the broker balance / drawdown it prints.
5. **Flip**: set `"dry_run": false` in the config (the label stops getting `_dry`), then
   `systemctl --user restart nq-executor-local@tradeify_pd25k` and check its log for `[BROKER]` + flat.
6. **Safety timers** for the new account (templates installed 2026-11-01, `deploy/*@.{service,timer}`):
   `systemctl --user enable --now pre-rth-check@tradeify_pd25k.timer execution-watch@tradeify_pd25k.timer execution-audit@tradeify_pd25k.timer`
7. **First week**: read the 16:10 ET audit every day; a red pre-RTH line before 09:30 means do not expect fills.

## Turning it off

`systemctl --user stop nq-executor-local@tradeify_pd25k` (SIGTERM flattens), set `"dry_run": true`, disable the three timers.

## 2026-11-02 — the new 25K uses ONE combined executor (supersedes the single-strategy plan above)

Account: the founder's new 25K (Rithmic, bots allowed; $59 eval / $60 reset, $1,500 target, $1,000 EOD trail, $600 daily loss
limit, no eval consistency; funded payout every 5 days with a 35 % consistency rule). Config `config/prop25k_multi_config.json`,
unit `nq-executor-local@prop25k_multi`, trend mode `multi`:

| Phase (`multi_phase`) | Trades | Size |
|---|---|---|
| `eval` | 10:00 pair (1R) · weak-day long 09:30 → 15:55 after IBS ≤ 0.3 & VIX ≥ 20 (no stop) · cascade 09:50 / 10:30 / 11:00 / 11:30 (stop 0.25 ATR, 3R) — one position at a time | 4 · 4 · 4 MNQ (was 4 · 2 · 2; 2026-11-02 sizes test: median first payout 3.0 → 2.1 months) |
| `funded` | gap retest only (gap ≥ 0.1 ATR sets the side; first 5-min bar 09:45-13:55 touching the 15-min opening range and closing beyond it; stop 0.35 ATR; **0.75R** target; flat 15:55; none in the roll window) | 2 MNQ (2026-11-02, founder 'yes build it': median first payout 1.6 mo vs 2.1 for the pair, 83 % within 3 months, ~$2,650/yr; engine replay = research on 1,604 of 1,605 trades) |

Sizes are at a day ATR of 307 pts: `multi_atr_ref` 307 scales every entry by 307 / that day's ATR (nearest contract, ≥ 1, capped at `qty_max` 10) so each trade risks about the same dollars. Realistic replay 2020-26: median first payout 2.0 months, 74 % within 3 (fixed contracts: 2.3 months).

Expectation (2020-26 replay of this exact config): first payout median ~3 months, ~50 % within 3, ~77-80 % within 6, ~8 evals a
year, ~$1,800-2,000/yr net per account. weak-day and cascade are readiness NOT READY at live cost — they speed up the
evaluation only.

Go-live steps (same as above, applied to this config):
1. New login in `.env` under `RITHMIC_PROP25K_*` (founder); set `order_env_prefix` `RITHMIC_PROP25K`, `account_id`, `fcm_id` /
   `ib_id` from RequestAccountList; `cp .env.prop25k_multi` stays `RITHMIC_MD_PROVIDER=pg`.
2. `build/nq_executor --config config/prop25k_multi_config.json --check-config` → `multi phase=eval sizes: path_dir=4 opening_drive=4 hold=4`.
3. `scripts/order_probe.sh prop25k_multi` outside 09:25-10:35 ET.
4. Founder says go → `"dry_run": false`, `systemctl --user restart nq-executor-local@prop25k_multi`, enable the three safety timers
   for `prop25k_multi`.
5. The day the evaluation passes: `"multi_phase": "funded"`, `--check-config`, restart (after 16:05 ET).
6. Open question before step 4: does touching the $600 daily loss limit FAIL the account? The weak-day hold has no stop and a
   4-MNQ pair stop is ~$640 — if it fails the account, lower the eval sizes (pair 3).

## Monitoring for the multi bot (2026-11-02)

| Check | What | Install (founder — a recurring job) |
|---|---|---|
| Daily parity, 16:20 ET | `scripts/multi_parity.sh <acct>`: replays the session through `research/programs/multi_replay.cpp` and compares the executor's entries (mode, side, minute ±1); alerts on a mismatch, report `data/multi_parity/<acct>-<date>.txt` | `cp deploy/multi-parity@.{service,timer} ~/.config/systemd/user/ && systemctl --user daemon-reload && systemctl --user enable --now multi-parity@prop25k_multi.timer` — useful NOW, during the dry run |
| Readiness, 09:00 ET | `scripts/pre_rth_check.sh <acct>` (multi-aware summary; flags a contract past its roll date) | at go-live: `systemctl --user enable --now pre-rth-check@<acct>.timer` (red every day while dry — by design) |
| Watch, every 2 min in RTH | `scripts/execution_watch.sh <acct>` | at go-live: `systemctl --user enable --now execution-watch@<acct>.timer` |
| Audit, 16:10 ET | `scripts/execution_audit.sh <acct>` (multi: qty checked within 1 … qty_max; report `data/execution_audit/<acct>-<date>.json`) | at go-live: `systemctl --user enable --now execution-audit@<acct>.timer` |
| Trade alerts | `live-trade-alerts` already watches every `config/*_config.json` with `dry_run` false — nothing to install | — |

**Contract roll: NQ/MNQ roll to the March contract on 2026-12-10.** Before the 2026-12-10 session set `"trade_contract": "MNQH7"` in
`config/prop25k_multi_config.json` (and `lucid50_multi`), run `--check-config`, restart after 16:05 ET the day before. The 09:00 ET
readiness check reports "past roll date" if this was missed.
