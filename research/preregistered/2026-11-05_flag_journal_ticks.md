# 2026-11-05 — Do the journal's "reason ticks" add to gap-side flags? (written before the run)

Founder: "test all" — the reasons a discretionary trader would tick when taking a flag, each tested on the flags the manual rule
allows (gap side). Read-only; research/programs/flag_journal_ticks.py → out/flag_journal_ticks.txt.

Trades: out/wick_flag_replay_A_feat.csv (arm A replay, all 1-5 m charts, one position at a time, 2010-07 → 2026-10), kept only when
the flag is on the side of the morning gap (K1 of 2026-11-04_flag_confluence_context.md). Net R at today's cost, the same formula as
that study. Not identical to arm D's own sequence (arm A's one-position rule decided which flags exist), stated.

Ticks (each AGREE / DISAGREE, data known before the entry minute; NQ / ES 1-minute cache):
- J1 ES with it — ES last close vs its 09:30 open on the flag's side.
- J2 pullback at a VWAP level — the flag's extreme (stop price ∓ 1 tick) within 0.15 session SD of VWAP, VWAP+1 SD or VWAP−1 SD
  (session VWAP / volume-weighted SD of typical price from 09:30 to the bar before entry).
- J3 VWAP sloping with the trade — VWAP now vs 30 minutes earlier moved ≥ 0.2 SD in the trade's direction.
- J4 J2 AND J3 (the 2026-10-31 fr_lvl_vwd candidate).
- J5 beyond the prior-day high / low. J6 beyond the overnight high / low.
- J7 fast pole — pole_bars ≤ the 2010-22 median. J8 clean pole — share of pole bars closing with the trade ≥ 0.8.
- J9 strong day — straightness ≥ the 2010-22 median.
- J10 SCORE — number of J1, J2, J3, J5-J9 that agree; groups 0-2 / 3-4 / 5+.

Pass (each of J1-J9): confirmation 2023-26 AGREE − DISAGREE ≥ +0.15 R with ≥ 40 trades a side and AGREE > 0, AND the same sign in
discovery 2010-22, AND the confirmation difference beats ≥ 19 of 20 within-year shuffles of the outcomes. J10 is reported, not judged.
Multiple testing: these are ~10 more looks on a family already searched ~250 times (2026-11-05_flag_deflated_sharpe.md); a pass is a
lead for a paper variant / the journal, never a change to a running arm.
