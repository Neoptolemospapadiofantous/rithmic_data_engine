# 2026-10-31 — "How to Beat Prop Firms" (ImanTrading, YouTube _DvBJEbYR2U, 2026-10-01): the claims on real NQ paths

Founder: "test all". Transcript: session scratchpad `yt/v1.txt`. Written BEFORE any run.
Program: `research/programs/video_prop_math.cpp` → `research/programs/out/video_prop_math.txt`.

Already settled (not re-derived, cited): `project_prop_account_math` (2026-10-13) — coin-flip trades in a 40-pt / 2-3R /
NY-morning shape ≈ $70 paid per eval ≈ breakeven around a $75 fee; Tradeify Select eval has NO time limit.
What is new here: the video's specific max-aggression recipe, the DD/target ratio rule, the spectrum, the DLL, the
sizing tricks (size-up after profit, martingale), the near-breach news bet, and eval → funded EV of the recipe.

## Data and trade model (fixed before the run)
- NQ 1-min bars `data/edge_lab/cache/NQ.csv` 2010-07 → 2026-10 (RTH days with a 09:30 bar and ≥ 350 RTH bars; the
  2026-03-20 … 09-18 gap simply has no days; trades are intraday, so roll days do not matter).
- Zero edge = random direction (seeded), entry at the OPEN of the bar at the entry time, bracket stop / target, flat at the
  15:55 bar's open. Inside a bar the stop counts first; a bar opening through a level fills at its open.
- Trades are sized in MNQ ($2/pt) and costed at 1.5 pts = $3 per MNQ round trip (README prop gate). Dollar bracket:
  q = clamp(floor(risk$ / (0.25·ATR14 · $2)), 1, cap) MNQ, stop = (risk$ − cost)/(2q) pts, target = (target$ + cost)/(2q) pts,
  so a stop loses exactly risk$ and a target wins exactly target$ net. Cap = the plan's minis × 10 (50K 40, 25K 10,
  150K 120 — 150K cap ASSUMED). Sensitivity: 0.1 / 0.5 ATR, entry 10:00 / 13:00.
- Drawdown modes: STATIC (floor = start − DD, the video's arithmetic), EOD trailing (Tradeify Select / most firms; floor
  follows the end-of-day balance, locks at start + 100; touching it intraday at the trade's adverse excursion fails),
  INTRADAY trailing (floor follows equity incl. open profit, bar high/low updated favourable-first = conservative).
- Every trading day 2010-07 → 2026-09 is an eval start × 10 seeds; no time limit (cap 300 trading days).

## Claims and pass rules
| # | Claim (video) | Test | Claim holds if |
|---|---|---|---|
| C1 | 50K ($2K DD, $3K target, 50 % consistency, 2 days): $1,500 target / $2,000 stop, 1 trade a day, no edge → 32.65 % pass | the recipe, 3 DD modes, cost in | STATIC pass rate ≥ 29.65 % (within 3 pp below) |
| C2 | Bigger DD/target = easier: 25K $1,250/$1,500 → 39.06 %; 150K $4,500/$9,000 harder | same recipe (per-day target = 50 % of the target) | 25K ≥ 50K + 3 pp AND 150K ≤ 50K − 3 pp (STATIC and EOD) |
| C3 | Max aggression passes more often than slow and steady (zero edge) | risk/trade = 100 / 50 / 25 / 12.5 / 6.25 % of the DD, target 1.5R, 1 trade/day, EOD | pass rate falls as risk falls (each step ≤ the previous + 1 pp) |
| C4 | Adding a daily loss limit lowers trader results (why firms discount it) | slow: $250 risk 1.5R, up to 4 trades/day (09:30 10:30 11:30 13:00), DLL none / $1,000 / $500, EOD | pass rate with DLL < none by ≥ 2 pp |
| C5 | Size up once in profit on the day | same slow base; after day P&L ≥ +$250 the next trades risk 2× (and a "house money" version: risk = base + day P&L) | pass rate ≥ fixed + 2 pp (helps) — else "no help" |
| C6 | Martingale in the eval changes the outcome distribution | base $125 1:1, double after a loss until a win or breach | pass rate ≥ fixed + 2 pp (helps); report evals per funded |
| C7 | Near breach: gamble the rest on 08:30 news (asymmetric: losses past the floor only cost the fee) | 50K STATIC, balance = floor + $100 (needs +$4,900). Bet: q MNQ (10/20/40) at the 08:29 open on CPI/NFP days, random direction, target = +$4,900, exit 08:45; floor touch = fail; pessimistic (adverse first in a bar) and optimistic (favourable first) orders. Compare: fair-game bound 100/5,000 = 2.0 % and "keep trading" ($50 risk 1:1 1/day) | P(pass) of the bet > 2.0 % AND > keep-trading |
| C8 | ~1 in 3 pass is worth something | funded after a pass: zero-edge trades, risk $400 1:1 / 2R and $1,000, 1/day at 09:30, `payout_sim::run_account` on select_flex_50k and select_daily_50k, 250 days; take-home = paid × 0.9 | EV per eval at fee $80 = pass% × take-home − 80 > 0 |
Firm-rule check is reported, not simulated: Tradeify Select eval is 40 % consistency / 3 days (run as a second 50K line);
news/gambling-style trading may be banned (do NOT read C7 as allowed).
