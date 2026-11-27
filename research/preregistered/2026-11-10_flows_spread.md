# Flows on known dates + NQ/ES spread (pre-registered 2026-11-10)

Founder: "what other strategies can we test that are not lagging" → "test all". Program research/programs/flows_spread.py →
out/flows_spread.txt. Written BEFORE the run; never edited after (dated addenda only).

Data: data/edge_lab/cache NQ.csv / ES.csv (1m, epoch = New York wall clock of the bar START), 2010-07 → 2026-11. RTH 09:30-15:59.
Cost $5 per contract round trip = NQ 0.25 pt, ES 0.10 pt (point values NQ $20, ES $50; MNQ $2, MES $5). A session is used only
with ≥ 350 RTH bars (half-days drop out).

## T1 — index rebalance close
Days: third Friday of March, June, September, December (Nasdaq-100 and S&P 500 quarterly rebalances take effect after that close;
the Nasdaq-100 annual reconstitution is the December one). No special rebalances added (dates not verified → left out).
Comparison groups: (i) other third Fridays (monthly opex), (ii) all other Fridays.
Signal D = sign of the move from the 09:30 open to the close of the bar before the window. Windows W1 = 15:00 → 15:59 close, W2 = 15:30 → 15:59 close.
Hypotheses (both reported): (a) CONTINUE — trade in D's direction over the window; (b) REVERSE — against D.
PASS (one hypothesis, either window): net per trade > 0 in 2010-17 AND 2018-26, t ≥ 2.5 over 2010-26 (NQ), ES same sign,
and the rebalance-day mean minus the other-opex-Friday mean > 0 (Welch t reported).

## T2 — VIX expiration Wednesday
VIX settlement (SOQ) is computed from SPX option opening prices on the VIX expiration day: the Wednesday 30 days before the third
Friday of the following month (CBOE VIX futures/options contract specifications). If that Wednesday is not a session in the data
(holiday), the prior session is used. Comparison: all other Wednesdays.
Outcomes: R30 = 09:30 open → 10:00 (close of the 09:59 bar), R120 = 09:30 → 11:30; range 09:30-11:30 / ATR14 (prior sessions).
Hypotheses: (a) the first 30 min CONTINUES — trade 10:00 → 11:30 in the sign of R30; (b) it REVERSES — against R30;
plus descriptive: is the 09:30-11:30 range larger than on other Wednesdays.
PASS (a or b): net > 0 in 2010-17 AND 2018-26, t ≥ 2.5 over 2010-26, ES same sign, and the VIX-day mean > the other-Wednesday mean.

## T3 — NQ vs ES intraday spread
β = slope of NQ 1m log returns on ES 1m log returns over the previous 20 sessions' RTH (known before the open).
s(t) = [log NQ(t) − log NQ(09:30 open)] − β·[log ES(t) − log ES(09:30 open)].
σ(m) = sd of s at the same minute-of-day m over the previous 20 sessions; z = s / σ(m).
Entry 09:45-15:00 when |z| ≥ Z (Z = 2.0 and 2.5) on a 1m close; trade at that close.
- MEAN REVERSION (primary): z > 0 (NQ led) → short NQ, long ES; z < 0 → long NQ, short ES.
- MOMENTUM (opposite hypothesis): follow the leader.
Sizing: 1 NQ-equivalent dollar leg = 10 MNQ vs round(β·10·NQ$/ES$ notional) MES so both legs carry equal dollars ×β;
P&L computed in $ on both legs, cost $5 × contracts on BOTH legs (MNQ and MES each $5... charged as 0.25 pt × $2 per MNQ and
0.10 pt × $5 per MES — i.e. one $0.50 per MNQ and $0.50 per MES, the $5-per-NQ-equivalent rule).
Exit: z crosses 0, |z| ≥ 4 (stop), or 15:55. One position at a time; re-entry allowed after exit.
Control: same number of entries per session at random 1m closes in 09:45-15:00 with the same side rule (sign of z at that time), same exits; 200 runs.
Periods: 2010-19 discovery, 2020-26 and 2025-26 judge (nothing fitted on them).
PASS: net $/trade > 0 in all three periods, t ≥ 3 in 2010-19, and > the control's 90th percentile in each period.

Count: T1 2 windows × 2 hypotheses, T2 2 hypotheses, T3 2 Z × 2 hypotheses = 10 tested rules.
