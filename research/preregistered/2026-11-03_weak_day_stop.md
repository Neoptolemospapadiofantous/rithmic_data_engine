# 2026-11-03 — the weak-day long with a stop (queue item 12)
Written BEFORE the run. weak_day_long (buy 09:30 after a weak close, VIX ≥ v, hold to 15:55, NO stop) is the plan's biggest earner but
NOT READY: t 1.83, R11 FAIL (no stop ⇒ ~1 ATR of risk), and the methodology audit flagged "plan leg 1 has no stop". The 2026-10-11 search
said every stop lowered the edge; that was measured in pts, not in R with today's cost and readiness gates.
Spec weak_day_stop: same grid (x ∈ {0.2, 0.3, 0.5}, v ∈ {0, 15, 20, 25}) × sk ∈ {0.35, 0.5, 0.75, 1.0} ATR stop, no target, flat 15:55.
Bar: readiness RESEARCH-READY, or at least R11 PASS with wf R ≥ the no-stop version's 0.0985 and t ≥ 2.

## Results (appended) — data/readiness/all/reports/weak_day_{stop,long}__full.md
**FAIL — a stop makes it worse, as on 2026-10-11.** With stops (walk-forward picks among 0.35-1.0 ATR): 0.0515 R, t 1.43, PF 1.13, 2011-15
negative, R11 still FAIL (the walk-forward mostly keeps the wide stop). Without a stop: 0.0985 R, t 1.83. The money is concentrated in the
rebound years (with stops: 2020 +3,495 pts and 2025 +2,981 pts out of ~+6,900 total). The weak-day long is a crash-rebound bet. It has no
stop that keeps its edge, so in a prop account the daily loss limit is its only stop. Item 13 (plan with a stopped weak-day leg) is
dropped: there is no usable stop to plug in.
