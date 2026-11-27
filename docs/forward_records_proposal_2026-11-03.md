# Forward paper records + Claude second opinion — PROPOSAL (2026-11-03, not deployed)

Why forward: every backtest here has been seen; only future sessions are fully clean. The near-misses below are real before cost but
unproven after it — 40+ forward trades each decide them without look-ahead. Nothing here is deployed: the paper engine is not restarted in
market hours, and the Claude schedule uses the shared subscription — both are the founder's go.

## 1. Near-miss setups to record on paper (label `fwd_nm`, 1 MNQ / 1 MES each)
| id (proposed) | rule (as tested today) | engine today? | evidence so far |
|---|---|---|---|
| `nm_vwap3sd_pdlvl_nq` / `_es` | fade the first ±3 SD VWAP touch (bar closes back inside) when the band is within 0.10 ATR of the prior day's POC/VAH/VAL; stop 1 SD, target 2 SD | **no** — needs a `vwap_band_fade` trend mode (VWAP/SD already in trend_strategy: vwap(), vwap_sd()) + prior-day profile levels (paper_levels.hpp LevelState has prior-day value area) | gross +0.07 / +0.12 R (NQ/ES 2011-24), 2025-26 +0.2-0.3 / +0.14 R; cost eats it |
| `nm_comp80_nq` | open outside the 10-session composite value area, two 5m closes back inside → trade to the far edge; stop 0.10 ATR beyond the near edge | **no** — needs a composite-profile level set (multi-session) | direction beats random 100 %, PF 1.08 |
| `m3_volctl_close` | session after an \|move\| ≥ 1-1.5 ATR day, short 14:00/15:30 → 15:59 | likely yes via existing time-window short configs — to check | passes R1-R8, fails only R9 (t 1.6) |
Build cost: one new trend mode + a composite level set, with tests (`tests/execution/test_trend_strategy.cpp`), built in build-exp and
added to the paper fleet after 16:05 ET with a backfill replay (the CLAUDE.md research rule).

## 2. Claude as a discretionary second opinion (paper only, never orders)
- At 09:45 and 10:00 ET on weekdays: a small script assembles the Plan page context (data/plan/<day>.json: the day's setups, levels incl.
  overnight POC/VA, VWAP, profile, VIX, gap) and asks Claude (via claude-bridge, one call each) for TAKE / SKIP / direction + confidence 0-1
  on each setup that fires, with a one-line reason. The answer is written to data/claude_opinion/<day>.jsonl BEFORE the outcome.
- Scoring after ≥ 40 decisions: Claude-filtered trades vs the same setups taken mechanically vs a coin-flip filter at the same take rate.
- Cost: ~2 bridge calls a day (≈ 10 a week) on the shared subscription — small, but a new scheduled consumer (SHARED.md §3.2 caller list
  would gain an entry). Honest limit: Claude's answers are not reproducible and its training data covers past years, so ONLY this forward
  record counts.

## Founder decisions
1. Build the `vwap_band_fade` mode + composite levels for the near-miss paper records? (code work, after-hours build)
2. Run the Claude second-opinion schedule? (bridge consumer)
