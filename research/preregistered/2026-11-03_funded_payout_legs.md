# 2026-11-03 — Funded-phase legs searched on the funded objective (audit item 2; founder: "test all")
Written BEFORE the run. Read-only: walk-forward trade files only, no edge_lab runs, no Postgres, nothing live.

## Question
The funded leg on the Lucid Flex 50K plan is `hw_gap_or_retest_rr075_s1` at 2 MNQ — hand-picked. A Flex payout needs 5 days ≥ $150 in a
positive cycle, so the funded leg should be chosen on P(day ≥ $150), the size of a losing day and the simulated funded outcome, directly.
Is there a better funded leg than the current one?

## Candidates (fixed now)
- Every RESEARCH-READY setup in data/readiness/all/scorecard.csv (149, all NQ), plus the incumbent hw_gap_or_retest_rr075_s1 (NOT READY
  on the scorecard; its `_pr` twin is ready) — trades = `reports/<id>__full.wf_trades.csv`, first entry of each day.
- Sizes 1 / 2 / 3 MNQ. Pairs: the 20 best singles (at their best size, by the objective below on the CHOICE window) paired with each
  other, one trade a day, earliest entry wins, same size for both legs (190 pairs × 3 sizes).

## Trade model
Today's size: points × 307 / ATR of the trade's day. Cost per MNQ round trip 1.36 pts, + 0.5 pt when the trade exits at its stop
(gross ≤ −stop). $2 per point per MNQ. Intraday dip = MAE × 307/ATR − 1.36 (breach + DLL tested on it). Edge kept 100 % and 50 %
(per-year centring: each setup's today-size net minus (1 − keep) × its own calendar-year mean), and a zero-edge control (keep 0).

## Account (payout_levers_flex.py funded rules, DLL fix included)
Fresh Lucid Flex 50K FUNDED account (no evaluation), $2,000 end-of-day trailing (dip tested against peak − 2,000 intraday), floor locks at
start + $100 once balance > start + $2,100 or after the first payout; DLL flatten at −$1,200; payout when ≥ 5 days ≥ $150 since the last
payout and the cycle is positive: 50 % of profit, cap $2,000, minimum $500, trader gets 90 %. A breach ends the account (no reset).
Horizon 12 months (252 sessions; the session calendar = NQ cache days with a 09:30 bar). A start every 5th session.

## Windows
- CHOICE: starts 2016-01-01 … 2020-12-31 (paths end by 2021-12). JUDGE: starts 2022-01-01 … 2024-12-31 (paths through 2025-12).
- OBJECTIVE (chooses; fixed now): mean $ paid to the trader per fresh funded account in 12 months, edge kept 50 %, CHOICE window.
  Ties (within $25): lower breach rate.
- Reported per candidate: P(day ≥ $150 | traded day) at size, trades/year, average losing day $, payouts/12 mo, $ paid, breach %.

## Judgement (fixed now)
The chosen leg vs the incumbent (rr075_s1 at 2 MNQ) on the JUDGE window, edge kept 100 % and 50 %: paired difference in $ paid per start,
90 % interval by block bootstrap over calendar QUARTERS of the start date (2,000 resamples). "Better" = the 50 %-edge difference's 90 %
interval is above 0 AND the breach rate is not higher by more than 10 points. Otherwise: keep the incumbent. Zero-edge control reported
for both (the lottery level of a funded account). The chosen leg is the best of ~1,000 options on the choice window, so its choice-window
number is biased up; only the judge window counts.

## Results (2026-11-03; programs/funded_payout_legs.py → out/funded_payout_legs.txt; 4 s)
- 150 candidates × 3 sizes + 190 pairs × 3 = 1,020 options. Note: `fr_vwd` and `fc5_slope` trade files are byte-identical (duplicate ids).
- CHOICE (2016-20 starts, edge 50 %): best = **vwd_pdm_gap + fr_vwd at 3 MNQ**, $2,047 paid / 12 months, 1.48 payouts, breach 85 %.
  The incumbent rr075_s1 ranks 412-431 of 450 singles there ($139-242; its P(day ≥ $150) at 2 MNQ is 56 %, the highest-ranked singles
  43-55 %): the incumbent was not chosen on 2016-20 and is weak there.
- JUDGE (2022-24 starts, paths to 2025-12), $ paid per fresh funded account [90 % quarter-block CI] / payouts / breach (before a payout):
  | edge | chosen (3 MNQ) | incumbent (2 MNQ) | chosen − incumbent |
  |---|---|---|---|
  | 100 % | $2,067 [1,346, 2,854] / 1.79 / 90 % (14 %) | $972 [659, 1,299] / 1.59 / 100 % (17 %) | +$1,095 [+286, +1,915] |
  | 50 % | $812 [413, 1,233] / 0.88 / 100 % (46 %) | $594 [382, 826] / 1.05 / 100 % (35 %) | **+$218 [−200, +667]** |
  | 0 % (control) | $274 / 0.37 / 100 % (65 %) | $453 / 0.80 / 100 % (47 %) | −$179 [−447, +50] |
  P(day ≥ $150) 2022-25: chosen 45 % on 56 trades/yr, avg loss day −$494; incumbent 59 % on 109 trades/yr, avg loss day −$380.
- **Verdict (pre-registered rule): NOT better — keep the incumbent.** At half edge the difference's interval spans 0, and the chosen pair
  loses 11 points more accounts before their first payout (46 vs 35 %). It only wins if the full measured edge survives. At zero edge the
  incumbent is the better lottery ticket (more ≥ $150 days at 2 MNQ). Context (not a second choice): incumbent at **1 MNQ** pays about the
  same at half edge ($636 vs $594) with half the breaches (51 vs 100 % within 12 months) — worth a dedicated test, since the account plan
  sized it at 2. "Breach 100 %" = every account is eventually lost within 12 months once the floor locks at +$100 after a withdrawal; money
  already paid is kept.
