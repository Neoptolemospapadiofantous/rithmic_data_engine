# 2026-11-09 — Arm F 1m flags in each busy / named session window (written before the run)

Founder: "check historically which times of the day has a lot of volume … first 2 hours of New York, pre market, London, first hour of
asia" → (out/volume_by_time.txt) → "test those".
Rule: arm F unchanged (config/lucid50flex_flags_wide_config.json: 1m wick flag, pole ≥ 3×, wick ≥ 0.3, pullback 5-70 %, target
wf_tgt_k × pole, wick stop, ≤ 2 a day, no green stop). Each window is its OWN session for the rule: session open, high/low and VWAP start at
the window's first bar, side D = price vs the window open (and beyond the window VWAP). Gap side = D agrees with (window open − the last
NY 16:00 close before it) — for NY 09:30 this is the usual gap. Both "gap side" and "both sides" (wf_gap off) are tested.
Overnight windows are replayed by relabelling their bars to start at 09:30 (wick_flag_replay SESS_START / SESS_LEN, the prior NY close
fed as the previous session's close); the news/earnings skip is off in every window (its clock check needs real NY times) — NY 09:30
is also reported with the skip as configured, for reference.
Windows (entry window → flat):
  Asia open 18:00-19:00 → 00:24 (the engine's 384-min cap) · China/HK open 21:30-22:30 → 02:55 · London open 03:00-04:00 → 09:25 ·
  London 03:00-05:00 → 09:25 · NY pre-market 07:00-09:25 → 09:25 · NY data 08:30-09:25 → 09:25 ·
  NY first hour 09:30-10:30 → 15:55 · NY first 2 hours 09:30-11:30 → 15:55 (= arm F) · NY midday 11:30-15:00 → 15:55 ·
  NY last hour 15:00-15:50 → 15:55  (in-RTH windows use the real engine with wf_from / wf_to: session open stays 09:30).
R = (pts − 0.25) ÷ risk; stress 1.0 pt (overnight spreads are wider — read the stress line for overnight windows). ES = the same.
PASS for a window × side mode (all): R/flag > 0 in 2010-19 and 2020-26; 2020-26 t ≥ 2.5 (20 looks); 2020-26 still > 0 at 1.0 pt;
ES R/flag > 0 in both periods; ≥ 30 flags a year. Arm F (NY 09:30-11:30 gap side) is the reference, already known to pass the R bars.

## Result (2026-11-09, programs/flag_sessions.py → out/flag_sessions.txt; wick_flag_replay SESS_START/SESS_LEN — base trades unchanged
byte for byte; the relabel path reproduces the normal NY run except 37 holiday-adjacent days, where it takes the early close as the
prior close) — NO WINDOW PASSES; arm F (NY 09:30-11:30 gap side) stays the only window with R > 0 in both periods.
R/flag 2010-19 | 2020-26 (gap side / both sides):
  Asia open 18:00 −0.43 | −0.01 / −0.37 | −0.10 · China/HK 21:30 −0.36 | +0.09 / −0.29 | +0.03 · London 03:00-04:00 −0.14 | −0.05 /
  −0.17 | −0.04 · London 03:00-05:00 −0.19 | −0.03 / −0.23 | −0.00 — all overnight windows ≤ 0, ES negative everywhere.
  NY pre-market 07:00-09:25 −0.05 | +0.29 (t 3.0) / −0.12 | +0.19 · NY 08:30-09:25 −0.07 | +0.60 (t 4.0) / +0.01 | +0.61 (t 5.9,
  +0.46 at 1.0 pt, ES +0.24, every year 2020-26 positive) — fail on 2010-19 (and ES 2010-19).
  NY first hour 09:30-10:30 +0.25 | +0.54 / +0.04 | +0.19 · NY 09:30-11:30 +0.31 | +0.40 / +0.07 | +0.16 (news skip on: +0.37 | +0.43)
  — the gap filter doubles to quadruples R; ES ≈ 0 (fails bar ES as before).
  NY midday 11:30-15:00 −0.09 | +0.03 / −0.10 | +0.07 · NY last hour 15:00-15:50 −0.10 | −0.17 / −0.08 | −0.07 (1-2 % targets hit —
  too little time left).
Volume alone does not make a flag window: the last hour is the third-busiest slot and loses; London open is the overnight peak and
loses. Flags pay where the day's direction is being set (the open and the hour before it).
LEAD, not a pass: NY 08:30-09:25, both sides, 2020-26 +0.61 R on 1,782 flags, all 7 years +0.28…+0.86, 2026 +0.63, not carried by
release days (CPI/NFP/PPI +0.36 vs other days +0.65). Its 2010-19 failure coincides with 1.0-1.5-pt median stops (0.25 pt = 17-25 % of
the risk; since 2020 4-9 pts) — the edge may be real but cost-bound, or a recent regime. The real pre-market fill cost is unknown
(spread wider than RTH). Next: forward paper / dry record + measured pre-market fills, not a new grid.

## Correction (2026-11-09, founder: "cost is 5 usd per contract")
The pass bars above wrongly used a 1.0-pt NQ stress and charged ES 0.25 pt. At the real cost ($5 = NQ 0.25 pt, ES 0.10 pt):
0.5 R trail, both sides, NQ 2020-26 is positive in EVERY window and every year 2020-26 in Asia open / China-HK / London open /
pre-market / 08:30 (1 NQ $/trade +9…+46, +$2.9k…+$13.9k/yr; still positive with 1 tick slippage on every stop exit). 2010-19 is ≤ 0
except Asia open (+0.04 R) and 08:30 (+0.08 R) — stops were 1-1.5 pts then, so $5 was 17-25 % of the risk. ES at 0.10 pt: 08:30 positive
2020-26, every other window ≈ 0 to negative. Status: candidate for a forward paper test, not a pass of the both-periods bar.
