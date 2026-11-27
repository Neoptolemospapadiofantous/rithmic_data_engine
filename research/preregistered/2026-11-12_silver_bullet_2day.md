# ICT Silver Bullet, two a day (pre-registered 2026-11-12, before any run)

Founder: "2 silver bullet trades a day". Prior: wi_silver_bullet (10:00-10:59 only, 2010-24) FAILED at screen, PF 0.90, −0.06 R
(2026-11-02_web_ideas.md); SMC FVG fills failed 2026-10-18. This run: the same rule (overnight extreme swept since 09:30, price back
inside the latest unfilled FVG on 1 / 5 min, stop 0.25 ATR, target 2R, flat 15:55) in BOTH ICT windows 10:00-10:59 AND 14:00-14:59,
max 2 trades a day, full history 2010-07 → 2026-11, edge_lab gates (screen / walk-forward / controls / robustness / prop) unchanged.
Spec research/programs/inputs_hold/sb_2day.json → out/sb_2day/. PASS = edge_lab PASS. No rule changes after the run.

## Result 2026-11-12 (after the run; rules unchanged) — out/sb_2day/reports/sb_2day.md
FAIL at SCREEN and every gate: walk-forward 835 trades (51/yr) −6.76 pts/trade net, PF 0.71, t −3.49, win 37 %; beats random direction /
time / day in 0 % of seeds; 0/7 robustness. Two windows lose faster than one.
