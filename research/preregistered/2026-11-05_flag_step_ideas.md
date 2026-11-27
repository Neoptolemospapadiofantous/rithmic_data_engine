# 2026-11-05 — Untested improvements, step by step (written before the run)

Founder: "what can we improve on each step" → "test all". Same trades and conventions as 2026-11-05_flag_level_opt.md (gap-side flags,
1-min bars from the bar after the fill, cost "today"), base = wick stop + measured move. Read-only;
research/programs/flag_step_ideas.py → out/flag_step_ideas.txt. NOT run here (stated): tick-level entries (needs MBO, after the
close), structure stop at the flag's extreme (the replay file does not carry it), the gap's cause (the 2026-11-05 news-day test
found no difference).

TRADE-LEVEL ideas (each vs base; filters also vs a random drop of the same number per year, 500 draws):
- C1 strong A-day: the 10:00 move ≥ 0.25 ATR on the gap side (A-day flags after 10:00 only) vs other A-days.
- C2 prior 10 sessions NOT a straight trend (10-session efficiency < 0.429, 2026-10-18 daily path) — keep only those.
- C3 opening drive: 09:30 → 10:00 move on the gap side ≥ 0.25 ATR (any flag of that day).
- W1 window by day type: A-days 09:45-11:00 + nothing more is possible here (the replay stops at 11:00) → instead: non-A days stop at
  10:00, A-days keep 09:45-11:00 (= the robust context lead in window form).
- S1 pole ≥ 0.5 ATR / S2 pole ≥ 0.75 ATR (pole measured against the day's ATR).
- S3 1-minute flags only when the last 30 minutes moved with the trade (higher-timeframe alignment); 2-5 m flags unchanged.
- S4 later flags of the day (re-entry after a stop-out): A-days only vs all days.
- E1 skip a flag whose fill bar is > 3 × the session's average 1-min bar.
- ST1 stop = max(wick, 1.5 × the session's average 1-min bar).
- X1 target = the ATR left in the day (ATR − the range so far), at least 1× the stop. X2 non-A days: exit at 11:30 if not done.
- D1 day stop at −2 R (stop after two losses' worth).
Pass for a trade-level idea: better than base by ≥ +0.05 R in 2010-18 AND 2019-24 (filters: also beat ≥ 90 % of random drops in
both), ≥ 10 of 17 years better; 2025-26 reported once.

ACCOUNT-LEVEL ideas (package P3 = 0.10 ATR floor + drop non-A after 10:00 + skip earnings, measured move; the 2026-11-05 package
simulator; Tradeify Select Flex 50K full path and funded-only, Lucid Pro 50K funded-only; base risk $165):
- A1 size by account state: risk = (balance − floor) / 12, between $60 and $400.
- A2 runner with a cushion: no target (hold to 15:55) while balance ≥ floor + $1,500 (+ $2,100 on Lucid funded), else the measured move.
- A3 conviction: 2 × risk on strong A-days (C1).
- A4 after 3 losses in a row, half risk until a winner.
Pass for an account idea: paid within 3 months AND never-paid both better than P3 at $165 on Tradeify Select funded-only and on
the full Tradeify path. ~15 more looks on the family (≈ 330).
