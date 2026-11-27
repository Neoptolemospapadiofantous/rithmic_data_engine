# 2026-11-04 — Lighter market maker: what is REQUEST CAPACITY worth? (plan G1, founder-approved 2026-11-04)
Written BEFORE any run of this test. Source: `research/mm_market_screen_2026-11-03.md`, section "The one thing that moved
P&L: request budget on Lighter" — same 10 coins, same 26–29 Oct window, $14: one shared account −$10.66 / −1.94 bps vs one
account per market +$7.05 / +1.27 bps (frozen); w8 +$1.24 vs +$13.28 (+4.69 bps). That was an in-sample side observation,
not a judged idea. This test measures the curve in between.

## Spec (fixed now)
- Judge: `build-exp/mm_lab run research/mm_ideas/2026-11-04_request_capacity.json --out data/mm_lab/runs/cap1104 --threads 3`
  (existing binary, not rebuilt). PINNED registry (`data/mm_lab/registry.jsonl`): this spends registry looks.
- Venue `lighter`, in-sample only (26 Oct 00:00 → 30 Oct 00:00 UTC, epoch 3; 25 Oct excluded). **No `--holdout`.**
- Markets: AVAX OP CRV BNB ETHFI AAVE DOT XLM UNI ONDO (the 10 in-sample coins with data in cb1103 / the screen).
- `size_usd` 14 (rounded up to the venue minimum by the judge), `params.half_width_ticks` 8 (w8), everything else frozen.
- `rate_limit`: `per_min` 60 (Lighter Standard, the venue standard) × `accounts` 1, 2, 5, 10. Coins are split round-robin
  over the accounts (mm_lab), every coin of a day replayed together, books cut to 10 levels, latency 145/445 ms.
- Ideas (4): `cap1104_w8_a1`, `cap1104_w8_a2`, `cap1104_w8_a5`, `cap1104_w8_a10`.
- **The frozen curve comes free**: mm_lab's same-size baseline runs under the idea's OWN limiter (same per_min × accounts,
  same coins), so each card's baseline IS "frozen at N accounts". No frozen ideas are registered (they would equal their
  baseline, Δ = 0, a wasted look).
- Per-market reference (no new run, no new look): the screen's per-market cards `data/mm_lab/runs/screen1103_lighter_*`.
  `accounts` 10 over 10 coins is one account per coin by construction, so it should reproduce +$7.05 / +$13.28; any
  difference is reported (it is the same judge, so a difference would point at changed params or data).

## Registry looks
4 looks on the pinned registry. The registry holds 39 entries now, so these are k = 40 … 43 (t_needed ≈ 4.2 each).
The mm_lab card verdict (PASS vs the same-size baseline) is reported, but it is NOT this test's question: since the baseline
shares the limiter, a card's Δ measures width 8 at that capacity, not capacity itself.

## Pass rule for the CAPACITY effect (this test's own, fixed now)
For each N ∈ {2, 5, 10}, capacity N is worth it in-sample if ALL hold:
1. w8 at N: net bps > 0 and P&L > 0 on ≥ 55 % of the coins that traded;
2. the gain over 1 account (P&L $) is > 0 for BOTH settings — w8 (the ideas) and frozen (the baselines);
3. paired t of the per-4h-block P&L difference (w8 at N − w8 at 1, same 24 blocks) ≥ 2.64 — one-sided α 0.025 Bonferroni
   over 6 comparisons (3 N × 2 settings). The task suggested "gain larger than its neighbour-check spread"; mm_lab never
   publishes neighbour numbers (by design, so the grid cannot be tuned), so the block-paired t replaces it. The neighbour
   failing count is reported.
Where the gain flattens = the smallest N whose w8 net bps is within 0.5 bps of N = 10.
Also reported per N: fills, $ volume, P&L, net bps, coins positive, 10 s markout, quotes (creates + modifies).
In-sample only: a pass is a candidate for the live account layout; confirming it on the sealed holdout is the founder's call.

## Premium tier — checked against mm_lab before writing this
mm_lab cannot judge Lighter Premium and this test does not hack it: the idea's `params` refuse fee fields (the judge owns
fees: Lighter maker 0), `rate_limit.per_min` may not exceed the venue standard, and the idea JSON has no volume-quota field
(`hl::VolumeQuota` exists in the simulator and in mm_paper, but mm_lab does not expose it); `--scenario` only allows a
lower latency on a scratch registry. So no Premium card. Instead, two labelled ARITHMETIC estimates from the cards, not
judged: (i) fee: net bps − 0.4 (Premium maker fee on all maker volume; flattens 2.8 taker ignored); (ii) quota:
credits needed ≈ the run's quotes (each create / modify = 1 credit; cancels free) vs credits one L1 address earns over the
4 days = 1,000 start + 5,760 free/day × 4 + volume $ / 2. The Premium quota is SHARED by every sub-account of one L1
address (docs.lighter.xyz volume-quota; CHANGES.md 2026-10-31), so on Premium more sub-accounts add NO capacity.
