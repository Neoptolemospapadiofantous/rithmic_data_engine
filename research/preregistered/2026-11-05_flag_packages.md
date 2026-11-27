# 2026-11-05 — Strategy packages through prop accounts (written before the run)

Founder: "lets optimize each level first and then lets create the packages" → "continue". Built ONLY from the level results and
their overfitting checks (2026-11-05_flag_level_opt.md + flag_level_overfit amendment): robust = drop non-A-day flags after 10:00,
skip mega-cap earnings; mild = split half 1× pole / half to 15:55; mechanical = stop floor 0.10 ATR; era-dependent = no target
(labelled RUNNER); the gap-size filter is NOT used (likely overfit). Read-only; research/programs/flag_packages.py → out/flag_packages.txt.

Packages: P1 baseline (gap-side flags, wick stop, measured move) · P2 STEADY (0.10 ATR floor, measured move, skip earnings) ·
P3 STEADY FILTERED (P2 + drop non-A-day flags after 10:00) · P4 RUNNER (wick, no target) · P5 RUNNER FILTERED (P4 + both filters) ·
P6 BALANCED (0.10 ATR floor, split 1× / 15:55, both filters) · P7 BALANCED WICK (P6 on the wick stop) · P8 10:00 RULE (pd_gap_1000:
|gap| ≥ 0.1 ATR, straight ≥ 0.55 on the gap side at the 10:00 close, stop 0.25 ATR, 2 R, flat 15:55) · P9 10:00 RULE + P6 flags.
Risk per trade $130 / $165 / $200 / $300 (contracts as a continuous size = risk ÷ stop; real sizes round).
Accounts: Tradeify Select Flex 50K (eval $3,000, $2,000 EOD trailing locked at start + $100, best day ≤ 40 %, ≥ 3 days; funded: 5 days
≥ $150 then 50 % of profit, cap $2,500) and Lucid Pro 50K (eval $3,000, $2,000 EOD locked at start + $100, DLL $1,200, 1 day; funded:
$2,100 buffer + $500 cycle, best day ≤ 40 % of the cycle, cap $2,000, 90 % to the trader). Breach tested on the day's worst intraday
equity (trade MAE on 1-min bars). One account started every 2nd session, horizon 252 sessions, starts 2019-01 → 2026-10 (the 2010-18
era is not used here: the R levels were chosen there). Reported: eval pass / fail %, median sessions to pass, paid within 21 / 63 / 126
sessions %, never paid %, median sessions to the first payout (paid accounts), first payout $, fee per payout. Reported only — the
founder chooses; nothing is applied to a running arm. The same trade lists as the level study, so all its approximations carry over.
