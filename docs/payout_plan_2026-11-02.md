# The prop payout plan — what we run, what we expect, and what was tested (2026-11-02)

The one document to read before buying an account. Numbers are from the pre-registered research in `research/preregistered/2026-11-01_*`
and `2026-11-02_*`, ledger rows in `research/README.md`, simulators in `research/programs/` (outputs in `research/programs/out/`).
Nothing here is live; every executor is `dry_run: true`.

## 1. The constraint and the honest number
Budget $300-400. Book edge ≈ +0.10 R per trade, ~1 trade a day, ≈ $45 per session per 1-MNQ unit, Sharpe ≈ 1.4 (2019-26); ≈ $750/yr in
2011-18 — the book is a 2018+ phenomenon. Against a $3,000 target inside a $2,000 trailing drawdown that is a coin flip per attempt
(our sims, the other terminal's sims, Carver's published simulations and the gambler's-ruin math all agree).
**First payout within 3 months: ≈ 55-60 % under Lucid's verified rules (56 % fit / 60 % 2025-26; ≈ 35 % over 2011-26); within 2
months ≈ 1 in 4 (25 % / 40 %). Chance of losing the whole stake: ≈ 6-14 % with the sizing below (≈ 35 % with fixed size, no DLL).** No tested lever moves
the first number beyond noise; the second is where the work went.

## 2. The account
**Lucid Flex 50K, Daily Loss Limit ON, 50 % consistency add-on: $129 list / $90.30 with code VAULT, reset $90 — 4 attempts in $361.**
Rules VERIFIED on Lucid's help centre 2026-11-02 (flex_policy_search amendment 7): eval $3,000 target; $2,000 END-OF-DAY max loss that
LOCKS at start + $100 once the closing balance exceeds +$2,100 (and on any payout request); soft $1,200 daily loss limit (closed and
locked out for the day, not a breach); consistency = largest day / total profit ≤ 50 % (40 % without the add-on — halves our speed);
no time limit, no minimum days; max 4 minis / 40 micros; funded: no consistency, no buffer, 5 winning days ≥ $150 per cycle, payout
50 % of profit, min $500, cap $2,000, 90/10, 5 payouts then a live account; funded size 2 minis / 20 micros until +$1,000; flat by
16:45 ET, no overnight; bots and copiers allowed; hedging across accounts banned; up to 10 evals / 5 funded per household. Why this
one: no funded buffer, 50 % consistency, EOD trail, automation, Rithmic. Re-simulated under the verified rules (DP sizing): first
payout within 3 months 56 % fit / 60 % 2025-26, stake lost 6 % / 14 % — the soft DLL is the stop the weak-day leg never had and the
lock ends the trail once +$2,100 is banked.
Rejected products (all simulated): Select Daily 25K/50K/100K/150K (buffers), TradeDay Quick Pay (30 % consistency + 50/50 split, EV < 0),
Earn2Trade, Bulenox Momentum (35-40 % consistency at payout), instant-funded 25Ks (20 % consistency, one shot), personal account (needs
~$10k — the only container where two profitable months is the normal outcome, 86 % of windows).

## 3. The trades — one position a day, first leg to fire
| order | leg | rule | evidence |
|---|---|---|---|
| 1 | weakness × VIX day long | yesterday closed weak (IBS ≤ 0.3) and VIX ≥ 20 → buy 09:30 open, sell 15:55, no stop | $53/MNQ, PF 1.6, 14/16 yrs, ≈ 33/yr |
| 2 | gap retest | gap ≥ 0.1 ATR sets the side; first 5m bar from 09:45 touching the 15-min opening range and closing beyond it; stop 0.35 ATR, 2R; retests by 11:30 only; take/skip model | +9 pts/trade base, early-only +8.5, with model +16 vs +10.5 (5/5 gates), 2025-26 +7 |
| 3 | 10:00 pair | straight path (eff ≥ 0.55) at the 10:00 close, gap side or momentum side, stop 0.25 ATR, 1R | PF 1.6-1.7, 63-67 % win at 1R |
| 4 | eu_close_cont (mode `sess_cont`) | 11:30 go with the 09:30→11:30 move ≥ 0.3 ATR, stop 0.3 ATR, flat 15:55; skip VIX-rise days | +7.7 pts/trade, PF 1.34, 2025-26 +23; corr 0.17 with the gap retest |
| 5 | 5m flag + VWAP slope | bull flag breaking with the day, VWAP up ≥ 0.2 SD / 30 min | +10.9 pts/trade, PF 1.68, 2025-26 +29 |
Precedence tested (weak → gor → pair → eu → flag is best or tied). Conviction / VIX **doubling off** on prop accounts (adds ruin faster
than edge); the skips stay. Research cost 1.0 pt; measured book cost 1.35-1.50 pts. Live execution (43 MNQ trades since 2026-09-01, `scripts/execution_costs.sh`): SIGNED
entry slippage −1.06 ticks (entries are net favourable), stop exits +2.99 ticks, commission 0.91 pt → 1.32 pts per MNQ round trip;
the "4.6-5.7 ticks" figure is UNSIGNED dispersion (price motion over a ~200 ms latency window + NQ→MNQ basis), not a cost.

## 4. Sizing — the DP table (research/programs/prop_dp.py)
Evaluation: **4-6 MNQ per leg while profit ≤ +$500 (6 when behind with room), 3 between +$1,000 and +$2,000, 2 at +$2,500.**
Funded: **4 per leg until the balance is positive, then 1.** Unseen 2025-26: ≤ 3 mo 52 % vs 50 % fixed, stake lost 18 % vs 34 %.
Volatility-scale the contract count (the other terminal's `multi_atr_ref`) so a size means the same dollar risk every day.
Optional ruin switch for a funded account you want to keep: trade only while the book's last 60 sessions are > 0 (2025-26: stake lost
42 → 18 % at −2 points of odds, −17 % of points). Never gate the evaluation (odds 32 %).

## 5. Account rules of the road
One account at a time; next attempt only after a failure, same settings; no size change after a win or a loss; no manual trades.
First payout: withdraw the minimum that counts and leave the rest as room (taking 50 % every payout loses 95 % of funded accounts in a
year; 25 % loses 17 %). Pre-RTH check 09:00 ET, execution watch in RTH, audit 16:10 ET on the account from day one.

## 6. Tested and rejected (do not re-run) — 2026-11-01/02
Bigger size anywhere · parallel or staggered accounts · house-money / drawdown-scaled / funded-2-until-5-wins sizing · take/skip on the
other legs · thesis exits on eu_close_cont · instant-funded 25Ks · bigger tiers · TradeDay / Earn2Trade / Bulenox · VIX-timed starts
(too few starts) · ES-agree, excess-gap, overnight-volume gates · release / earnings-day exclusion · partial exits · per-leg gates ·
MES fill-in on idle days · rebalancing-proxy leg (bear-year hedge only) · pre-armed entry at the account level (the pair rarely gets
the slot) · regime gate in the evaluation · the scholar round (`research/preregistered/2026-11-02_scholar_round.md`): RSI-5 dealer-gamma
proxy, Amihud illiquidity, Nikkei residual / Tokyo-hour proxy, gap fade, gamma-gated close momentum, VIX-spike premium (= the weak-day
leg), MAC(5) daily reversal, half-hour periodicity — the one stable effect (gap against yesterday) is already inside the take/skip model.

## 7. Open work, in value order
1. Execution (re-read 2026-11-02 from `live_order_events` and `bbo`): the money goes to STOP EXITS (+3 ticks) and commission, not
   entries. Do first: sign the slippage metric against the MNQ touch at signal time (the unsigned figure set paper `slippage_ticks`
   3); signal from the tick fan-out instead of the 100 ms Postgres poll; IOC + re-price instead of a resting 2-pt limit (kills the
   p90 1.9 s tail). A Chicago VPS ($30-200/mo) cuts the 207 ms send→fill to ms and the dispersion, not the mean. Do NOT join the
   touch for momentum entries (66 % adverse fills on NQ) and do NOT switch stops to stop-limit on a trailing-drawdown account.
2. Nikkei-agree gate on the gap retest (free daily close; +0.17 vs +0.06 R, 2025-26 +0.16 vs −0.12) — build + sim before switching on.
3. DP sizing + eu_close_cont into the `multi` executor; the withdrawal rule into the go-live doc.
4. Forward evidence: six paper twins since 2026-11-03 and the dry executors; ≥ 40 forward trades is the research's own bar.
5. Deferred checks: live take/skip feature parity; DP re-solved on engine-replayed sequences.
No data purchase is justified today (ZN only refines a bear-year signal; options OI has a low prior).

## 8. Go-live checklist (when the executor is ready)
Lucid rules read on Lucid's page → one Flex 50K bought → login into `.env` (`RITHMIC_ENV_LUCID_ORDER_*`), account id into the config →
`build/nq_executor --config … --check-config` → `scripts/order_probe.sh` outside 09:25-10:35 ET → timers enabled → one dry day →
`dry_run: false` on the founder's word.
