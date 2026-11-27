# 10:00 momentum, 1 NQ, take $300-400 and stop for the day (pre-registered 2026-11-11, before any run)

Founder: "I want after momentum 10 am to trade it with 1 NQ get around 300-400 a day max and close it. now if we lose some days its
fine. as long as we get more wins we good."

## Rule
Side = the 10:00 momentum read (allflags_mscalp.side_of: 45-min er ≥ 0.3, price on that side of the 09:30-09:59 VWAP and the open).
No side → no trade. 1 NQ ($20/pt), $5 = 0.25 pt. ONE trade a day: hit the target → done (the "$300-400 and close"); stopped → done
(losing day). Neither by 15:54 → close at the 15:54 bar close.
Entry (2): E10 = market at the 10:00 bar open; FLAG = the first "all flags" 1m break on the side, 10:00-11:00 (none → no trade).
Target (2): T = 15.25 pts (+$300 net) and 20.25 pts (+$400 net). Stop (4): S = 15, 30, 45, 60 pts. Same bar = stop first. 16 cells.
Program research/programs/m10_daily_target.py (imports allflags_mscalp) → out/m10_daily_target.txt; hole-filled NQ cache 2010-07 → 2026-11.

## Read-outs per cell and period (2010-19, 2020-26, 2025-26)
trade days/yr, winning-day %, $/day, $/yr, t, worst day, max drawdown, longest losing-day streak. NOTE: a fixed $300 target is
≈ 0.3 ATR in 2010-19 (52-pt days) but ≈ 0.04 ATR today (450-pt days) — it is a different trade in each era, so 2020-26 is the period
that resembles today; 2010-19 is shown for completeness.

## Control
Same cell on the SAME days with a coin-flip side (50 seeds): does the 10:00 side matter?

## Verdict (fixed now)
A cell PASSES if in 2020-26: winning days > losing days, $/day > 0 with t ≥ 2, above the control's 90th percentile; and 2025-26
$/day > 0. 16 cells → a lone pass with t < 2.9 is a candidate only. t > 10 means a bug.

## Result 2026-11-11 (after the run; rules unchanged) — E10 8/8 PASS, FLAG 0/8
out/m10_daily_target.txt, 596 side days (≈ 40 a year, ~3 a month), 1 NQ, $5. Entry at the 10:00 open (E10), 2020-26:
| target / stop | win days | $/day | $/yr | t | max DD | longest losing run | 2010-19 $/day (t) | 2025-26 $/day (t) |
|---|---|---|---|---|---|---|---|---|
| $300 / 15 pts | 60 % | +59 | +2,287 | 3.29 | 6,125 | 13 | +28 (1.8) | +12 (0.4) |
| $300 / 30 pts | 77 % | +89 | +3,475 | 3.89 | 3,655 | 4 | +26 (1.3) | +57 (1.3) |
| $300 / 45 pts | 84 % | +115 | +4,476 | 4.43 | 6,045 | 4 | +28 (1.3) | +80 (1.5) |
| $300 / 60 pts | 87 % | +111 | +4,314 | 3.73 | 5,740 | 3 | +27 (1.2) | +98 (1.7) |
| $400 / 15-60 pts | 53-81 % | +64 to +118 | +2,486 to +4,601 | 2.84-3.69 | 5,065-10,455 | 7-20 | +28-33 (1.2-1.9) | +5 to +87 (0.1-1.3) |
All above the coin-side control (p90 −8 to +37 $/day). FLAG entry (first all-flags break 10:00-11:00): 0/8, 2025-26 negative in 7/8 —
waiting for the flag again costs the edge. Caveats: 2010-19 t 1.2-1.9 (not significant alone); 2025-26 t 0.1-1.7; split 2025 / 2026
for $300/30: +$4,455 (79 % win) / +$235 (68 %); $300/45: +$7,780 / −$1,255; $400/45: +$8,970 / −$2,270. The parameters were the
founder's ($ target), not fitted; the 10:00 side was chosen on data that includes 2020-26 (scalp_m1_1000 sealed ≤ 2024, 2025-26 seen today).
**Verdict: PASS for E10 — forward test before any money (2026 is flat).**

## Addendum 2026-11-11 (founder: "so buy a daily gap side? and 10 momentum?") — written before this split was run
The validated $300 / 30-pt plan split by the morning gap (09:30 open − prior 15:59 close, |gap| ≥ 0.1 ATR = a gap side): AGREE (signal
side = gap side), AGAINST, NO GAP. Reported 2011-19 / 2020-26 / 2011-26: days, green %, $/day, t. Read-out only — the plan is not
changed unless AGREE beats the plan with t ≥ 2 on the difference in both periods (then it is a NEW pre-registration, not an edit).
Result (rules unchanged): AGREE 262 days 72.5 % green +$91/day t 4.21 (2011-19 +$59 t 2.0, 2020-26 +$124 t 3.9); AGAINST 228 days
71.5 % +$60 t 2.44 (+$59 / +$62); NO GAP 93 days 54.8 % −$23 t −0.6 (2011-19 −$91, 2020-26 +$52); ALL +$61 t 4.0. AGREE ≈ AGAINST in
2011-19, so the gap's SIDE adds nothing provable; the plan is unchanged. Noted, not tested: the no-gap days are the weak ones — a
"skip no-gap days" rule would need its own pre-registration.
