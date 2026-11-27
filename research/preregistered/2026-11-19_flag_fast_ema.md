# Arm F flags alongside a fast EMA — filter or exit? (pre-registered 2026-11-19, written before the run)
Founder: "test flags alongside a fast ema" (after EMA 9 / 20 were drawn on the /flags chart). Program research/programs/flag_fast_ema.py
→ out/flag_fast_ema.txt. Trades: out/flags_abkcfg_trades.csv (config/abk_flags_config.json replayed, 3,068 arm F trades 2010-26 — the
trade list is FIXED; a skipped or earlier-closed trade does not let another flag in). Bars: data/edge_lab/cache/NQ.csv, 1m.
Fast EMA = EMA 9 of 1-minute closes, slow = EMA 20, both run over all hours. Everything is read at the close of the minute BEFORE the
entry minute (known before the order). R = |entry − stop|, net R = (pts − 0.25) / R ($5 a contract). d = +1 long, −1 short.

Filters (each judged alone; "skip" = the trades the rule would not take):
- E1 WRONG SIDE: last close on the wrong side of EMA 9 (d·(close − EMA9) ≤ 0) → skip
- E2 SLOPE AGAINST: EMA 9 now vs 3 minutes earlier is against the trade (d·(EMA9 − EMA9[−3]) ≤ 0) → skip
- E3 NOT STACKED: EMA 9 is not beyond EMA 20 in the trade's direction (d·(EMA9 − EMA20) ≤ 0) → skip
- E4 STRETCHED: last close is more than 1 R beyond EMA 9 in the trade's direction (chasing) → skip
- E5 NO TOUCH: none of the last 5 one-minute bars' ranges contains its EMA 9 (the pullback never came back to the fast EMA) → skip
Filter PASS (same rule as 2026-11-10_flag_room_zones): skipped trades' net R/trade < 0 in 2010-19 AND 2020-26, kept trades' R/trade
higher than all trades in both, 2025-26 kept ≥ all, and total R kept ≥ 90 % of all trades' total in 2020-26.

Exits (same entries and stops, re-simulated on 1m bars from the entry minute; in one minute the stop is checked before the target, an
EMA exit is at that minute's close; flat at the 15:54 close):
- X0 BASE: stop / target (re-simulated the same way, so X1-X2 are compared like for like; its mean vs the replay's own pts is printed)
- X1 EMA 9 EXIT: also close the trade at the first 1m close on the wrong side of EMA 9
- X2 EMA 20 EXIT: the same with EMA 20
- X3 EMA 9 EXIT AFTER +1 R: the EMA 9 exit only once the trade has been 1 R in profit (high/low basis)
Exit PASS: net R/trade above X0 in 2010-19 AND 2020-26, 2025-26 ≥ X0, and total R ≥ X0's in 2020-26.

Nine looks; about half a false PASS is expected by chance, so a single isolated PASS is read as a lead, not a rule. Description only
(no verdict): R by distance from EMA 9 in R, win rate and median winner per exit.
