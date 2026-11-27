# Lighter market maker — what is request capacity worth? (2026-11-04, plan G1, in-sample only)

Pre-registration: `research/preregistered/2026-11-04_mm_request_capacity.md` (written before the run).
Ideas: `research/mm_ideas/2026-11-04_request_capacity.json`. Run: `data/mm_lab/runs/cap1104/` (cards + `run.log`), judge
`build-exp/mm_lab` (not rebuilt), pinned registry, **4 looks, k = 40–43**. No holdout opened.

**Answer: capacity is worth ~+$14 / +4–5 bps over 4 days on these 10 coins, and it is all there by 5 accounts.**
1 → 2 accounts adds nothing for width 8; 5 accounts is the peak; 10 (= one account per coin) is no better.
By the pre-registered rule **5 accounts passes**, 2 and 10 do not (10 misses the t bar narrowly: 2.56 vs 2.64).
None of the four cards passes mm_lab's own bar (t ≥ 4.2 at k = 40–43), so this is an in-sample candidate, not a PASS.

## Setup
Lighter, 26 Oct 00:00 → 30 Oct 00:00 UTC (4 days, 40 coin-days, 25 Oct excluded), AVAX OP CRV BNB ETHFI AAVE DOT XLM UNI
ONDO, $14 quotes, Standard tier: 60 requests/min per account, ≤ 15 tx per batch, place 145 / cancel 445 ms, coins split
round-robin over the accounts and replayed together. Width 8 (`half_width_ticks` 8) = the ideas; frozen = each card's
same-size baseline, which runs under the idea's own limiter, so the frozen curve came without extra looks.

## The curve

| accounts | setting | fills | volume $ | P&L $ | net bps | 10 s markout bps | coins + | quotes (creates+modifies) |
|---|---|---|---|---|---|---|---|---|
| 1 | w8 | 2,392 | 31,202 | +1.24 | +0.40 | −0.88 | 5/10 | 651,573 |
| 2 | w8 | 2,397 | 31,128 | +1.45 | +0.46 | −0.84 | 7/10 | 679,244 |
| **5** | **w8** | 2,243 | 29,219 | **+15.15** | **+5.18** | **−0.56** | **8/10** | 728,270 |
| 10 | w8 | 2,169 | 28,310 | +13.28 | +4.69 | −0.59 | 7/10 | 751,332 |
| 1 | frozen | 4,254 | 54,932 | −10.66 | −1.94 | −0.81 | 2/10 | 621,713 |
| 2 | frozen | 4,286 | 55,394 | +5.51 | +0.99 | −0.66 | 6/10 | 643,547 |
| 5 | frozen | 4,407 | 56,791 | +10.94 | +1.93 | −0.46 | 7/10 | 697,211 |
| 10 | frozen | 4,307 | 55,636 | +7.05 | +1.27 | −0.46 | 7/10 | 718,185 |

Consistency checks: 1 account reproduces `cb1103_w8` / its baseline exactly (+$1.24 / −$10.66), and 10 accounts
reproduces the screen's per-market cards exactly (+$13.28 / +$7.05) — so "one account per market" in the screen and
"10 accounts" here are the same thing, and nothing in data or params moved.

**What capacity buys is fill QUALITY, not fill count**: fills barely change (w8 2,392 → 2,243), but the 10 s markout
improves from −0.88 to −0.56 bps. With more send budget, cancels of stale quotes go out on time instead of waiting their
turn, so fewer of our quotes are hit after the price has moved.

## Gain over 1 account (paired over the same 24 four-hour blocks)

| accounts | w8 gain $ | blocks + | t | frozen gain $ | blocks + | t |
|---|---|---|---|---|---|---|
| 2 | +0.21 | 12/24 | 0.03 | +16.17 | 13/24 | 1.62 |
| 5 | **+13.91** | 16/24 | **2.86** | +21.60 | 14/24 | 2.16 |
| 10 | +12.05 | 16/24 | 2.56 | +17.71 | 17/24 | 2.37 |

## Verdict vs the pre-registered rule
(1) w8 net > 0 and coins + ≥ 55 % · (2) gain > 0 for w8 AND frozen · (3) w8 block-paired t ≥ 2.64.
- **2 accounts: FAIL** (t 0.03 — width 8 gains nothing; frozen gains $16 but at t 1.62).
- **5 accounts: PASS** (+5.18 bps, 8/10 coins, gains +$13.91 / +$21.60, t 2.86).
- **10 accounts: FAIL** on (3) only (t 2.56), and no better than 5 on any measure.
- Where it flattens: at **5** (5 is within 0.5 bps of 10; 2 is not). Going past 5 does not help.
- mm_lab cards: all four FAIL their own bar (t needed 4.17–4.20); 5 and 10 have 0/4 neighbours failing (1 and 2: 4/4).
- Caveats: one 4-day window, 10 coins, $14 quotes, 4-hour blocks as units (not independent days). The frozen gains are
  positive at every N but never reach t 2.64. This is a candidate for the live layout, not a confirmed edge.

## What it means on Lighter

**Standard tier (0/0 fees, 60 requests/min per account, 300 ms cancel delay).** Use **main + 4 sub-accounts (5 in
total)**, markets split round-robin across them. That is the layout the 2026-10-25 rate-limit study already chose
(`research/preregistered/2026-10-25_mm_rate_limit.md`, 5 accounts kept 99–122 % of no-limit P&L) and the
`paper_tokstd100` twin models (`--rate-limit 300`). Cost: no fees and no subscription; each sub-account needs its own
collateral and its own API key, so capital is split five ways and the guardian/kill switch must cover all five.
Open question from 10-25, still unanswered: Lighter's docs do not say whether the 60/min limit counts per account,
per L1 address or per IP. **Confirm with Lighter support before relying on it** — if it is per L1 or IP, sub-accounts
give nothing and only separate L1 wallets (and/or IPs) would.

**Premium tier (0.4 bps maker, 2.8 taker, no cancel delay, volume quota).** mm_lab cannot judge it (fees are owned by the
judge, `per_min` cannot exceed the standard, no volume-quota field in the idea JSON) — stated, not hacked. Arithmetic
only: the fee alone would take w8 at 5 accounts from +5.18 to ~+4.78 bps, but the **quota is the problem**: this
strategy sends 650k–750k creates/modifies in 4 days, while one L1 address earns ~39k credits in that time (1,000 start
+ 5,760 free/day + $1 per $2 traded) — **16–20× too few**. The quota is SHARED by all sub-accounts of one L1 address
(docs.lighter.xyz volume-quota; CHANGES.md 2026-10-31), so more sub-accounts add nothing on Premium; only ~20 separate L1
wallets would cover it, each with its own collateral. As built, Premium is not a capacity answer for this strategy —
only a low-message variant (`min_place_gap_ms`, few markets) can run there.

**Recommendation: Standard, 5 accounts (main + 4 sub), width 8** — after Lighter confirms the limit is per account.
Confirming it out-of-sample (Lighter's sealed holdout from 30 Oct) is the founder's call: one look per id, 2 ids
(`cap1104_w8_a5`, and optionally `_a10`) would cost k = 44–45.
