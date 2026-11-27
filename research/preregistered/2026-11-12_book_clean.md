# The book rebuilt from the audit's KEEP set (pre-registered 2026-11-12, before any run)

Founder: "do both" (rebuild the book from the 8 clean strategies; build the 10:00 scale-out dry). KEEP set from
2026-11-12_false_discovery_audit_and_hold.md: gap_or_retest, cascade_noon, so_cascade, gap_breakout, es_cascade, es_gap_or_retest,
M10 and HOLD. M10 and HOLD are the SAME 10:00 signal, so they enter as ONE leg: the scale-out (H3: 1 contract takes +15.25, 1 holds
with the stop to entry, common stop 0.15 ATR). Book C = 7 legs. Book O = the 12-leg mix of path_to_300.py / payout_in_a_month.series().
Program research/programs/book_clean.py → out/book_clean.txt. Information for the plan, no PASS gate.

1. Per leg 2011-26 daily $ (walk-forward trades as stored, $5 NQ / ES costs; scale-out at 2 MNQ $2/pt, 0.91 pt a contract), weights
   = equal risk on 2011-19 (1/sd), as path_to_300 P1. Correlations.
2. Both books scaled to the SAME 2011-26 daily standard deviation (book O at its $300/day size = the reference): $/day per period
   (2011-19 / 2020-24 / 2025-26), Sharpe, max drawdown, worst day, losing months. Also book C's own $300/day scale (2020-24) and the NQ
   count it needs.
3. Accounts: account_size_sim.py's runs (Topstep / Lucid Flex 50K / 100K / 150K, funded size 0.15 × trail / 2,000 of the equal-risk
   book, eval 2×, 12 months per slot, 2020-26 starts) for book C next to the stored book O results.

## Result 2026-11-12 (after the run) — out/book_clean.txt
Book C legs 2011-19 / 2020-24 / 2025-26 ($/day per unit): gap_breakout is NEGATIVE in 2025-26 (−5.3); the rest positive; median daily
correlation +0.25 (max +0.76, the cascade family). At book O's risk: book C +$30 / +$288 / +$143 a day (Sharpe 0.97 / 2.20 / 1.19)
vs book O +$35 / +$300 / +$208 (1.17 / 2.35 / 1.57); max drawdown 2025-26 $18.3k vs $27.2k; losing months 2020-24 18 % vs 27 %, 2025-26
48 % vs 43 %. Book C at its own $300/day (2020-24) carries 1.04× book O's risk. Accounts (now using each day's intraday low — the
2026-11-11 account_size_sim used the close, so book O there read $6.3k per Topstep 50K slot; here $5.3k): book C ≈ book O within ~10 %,
fewer blow-ups (Topstep 50K 1.46 vs 1.88 a year), Topstep 150K $12.7k vs $11.2k a slot a year, ~6 × 150K for $300/day either way.
Reading: dropping the WATCH legs costs ~$65/day in 2025-26 (they did well recently) and buys a book whose every leg survives the
false-discovery checks, with a lower recent drawdown. Use C as the core; WATCH legs only small, and only with a forward record.

## Addendum 2026-11-12 — hole-filled data (out/book_clean_filled.txt)
On the hole-filled reports book C (same 7 legs) at book O's risk: +$29 / +$274 / +$112 a day (Sharpe 0.97 / 2.20 / 0.80), 2025-26 max
DD $33.6k; accounts ≈ $11.9k a year per Topstep 150K slot (6.4 slots for $300/day). Book O here still reads the old hole reports, so its
2025-26 row is not like-for-like. The cascades carry most of the 2025-26 shortfall (2026 YTD walk-forward: so_cascade −3.3, gap_or_retest
−0.3 pts/trade to 10-15). Forward paper check 10-16 → 11-05: the engine reproduces the research trade by trade on the 11 common
so_cascade days (sum +59 pts); paper's −20 pts/trade comes from 3 extra days taken by its older parameters (k1 0.25 vs the walk-forward's
0.30). gap_or_retest paper +13.0 vs research +16.5 pts/trade on the same 10 days.
