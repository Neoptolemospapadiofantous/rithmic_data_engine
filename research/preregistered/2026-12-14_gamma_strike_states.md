# Gamma strikes by the kind of gamma (pre-registered 2026-12-14, before any run of the program)

Founder 2026-12-14, after `2026-12-14_gamma_strike_entries` (FAIL 0 of 3): "what about specific gamma". Read as: the dealer-gamma story
says a strike behaves differently by the KIND of gamma — long gamma pins price (fade the touch), short gamma lets it run (trade through
the touch); a call-heavy node resists, a put-heavy node gives way; only a big node matters.

## Known before the run
The first test's table has been seen: fading the king node loses in 2011-18, 2019-24 and 2025-26, the placebo strike is about flat.
These five cells are conditional cuts of the same touches, chosen after that result. A pass is a candidate for a forward record only.
Same data limit: quarterly NQ options only.

## Definitions (levels, touch, stop 0.20 ATR, target 0.40 ATR, cost, periods: exactly as `gamma_strike_entries.py`)
FADE = the first test's trade (against the approach). THROUGH = the mirror: enter at the level in the direction of the approach when the
bar trades through it by one tick, stop 0.20 ATR back, target 0.40 ATR on.
Day states known at 09:00: NET = (Σ call gamma×OI − Σ put gamma×OI) / (Σ both) over the whole option set; LONG-GAMMA day = NET in the top
third of the prior 250 sessions' NET, SHORT-GAMMA day = bottom third. Node states: CALL-HEAVY = at the king strike call gamma×OI > put
gamma×OI; BIG = the king's share of the band's gamma in the top third of the prior 250 sessions' shares.

## Cells (5 judged)
- S1 FADE the king node on LONG-GAMMA days.     - S2 THROUGH the king node on SHORT-GAMMA days.
- S3 FADE a CALL-HEAVY king node.               - S4 THROUGH a put-heavy king node.
- S5 FADE a BIG king node.
Reference, not judged: the placebo strike traded the same way under the same day state (for S3-S5: all placebo touches, FADE / THROUGH).

## Verdict per cell — PASS needs all, else FAIL
≥ 40 trades in P1 (2011-18) and P2 (2019-24), ≥ 10 in P3; mean R > 0 in P1, P2 and P3; P1 + P2 pooled t ≥ 2.8 (about 0.0025 one-sided,
5 cells); mean R above the matching placebo's in P1 and P2. Program verdict: PASS when at least one cell passes.

Program research/programs/gamma_strike_states.py → out/gamma_strike_states.txt. One run.

## Addendum before the run — founder, same minute: "a range"
Read as: is there a specific RANGE of gamma in which the strike works. Added to the same single run, written before it:
rank of today's NET among the prior 250 sessions, and rank of the king's share of the band's gamma among the prior 250, each cut into
five ranges (0-20 %, 20-40 %, 40-60 %, 60-80 %, 80-100 %); king-node touches traded FADE and THROUGH in each: 20 range cells.
Range cell PASS: ≥ 30 trades in P1 and P2, ≥ 8 in P3, mean R > 0 in P1, P2 and P3, P1 + P2 pooled t ≥ 3.3 (25 cells in the run, about
0.0005 one-sided each). The program verdict counts the 5 state cells and the 20 range cells.
