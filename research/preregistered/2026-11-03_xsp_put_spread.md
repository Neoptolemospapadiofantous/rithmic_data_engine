# XSP put credit spread — $200 account (pre-registered 2026-11-03, before any result)

**Question (founder):** can a $200 own-broker account earn steady income by selling defined-risk
index put spreads (the premium-selling side of the covered-call idea), with the risk known in advance?

**Why (who pays us):** buyers of index puts pay for crash insurance; implied volatility (VIX) has sat above
the volatility that followed on most days since 1990 (the variance risk premium). The seller is paid for
carrying the crash risk — so the test must include 2000-02, 2008, 2020 and 2022.

## Data (all owned or free, nothing live touched)
- S&P 500 daily OHLC 2000-01 → 2026-10 (`data/regime/SPX_yahoo.csv`, Yahoo ^GSPC). XSP = SPX / 10.
- VIX close (`data/regime/VIX_History.csv`, Cboe), 3-month T-bill (`data/regime/DTB3_fred.csv`, FRED).
- **No real option prices.** Every option is priced with Black-Scholes from that day's VIX plus a skew model
  (below). VIX is computed from SPX option prices, so the level is real; the strike-by-strike shape is modelled.

## Base rule (the one that is judged)
- Check once a day at the close. One spread open at a time, 1 contract ($100 multiplier).
- Entry: no position and VIX ≥ 13 → sell the XSP put with delta ≈ 0.15 (strike on the $1 XSP grid), buy the
  put $1 lower, expiry = first trading day ≥ 35 calendar days out. Max loss = $100 − credit.
- Exit (first that happens, checked at the close): spread worth ≤ 50 % of the credit → buy back;
  loss ≥ 2 × credit → buy back; expiry → cash-settled at the SPX close (no closing cost).
- Costs: $0.65 commission per contract per leg per side (IBKR-like) and $0.03 per leg per side off the model
  price (half the bid-ask). Expiring spreads pay no closing cost.
- Pricing: ATM IV = 0.90 × VIX; put IV = ATM + 2.5 vol points per standard deviation out of the money;
  dividend yield 1.5 %; rate = T-bill.

## Pass rule (base rule only; the grid is reported for sensitivity, never used to pick)
1. Net P&L > 0 over 2000-2026 after costs.
2. Net > 0 in each era: 2000-09, 2010-18, 2019-26.
3. Max drawdown of the 1-contract equity curve ≤ $150 (a $200 account survives).
4. Still net > 0 under the pessimistic case: ATM IV = 0.80 × VIX, skew 1.5 pts/SD, costs × 1.5.

A PASS earns a forward paper test on real XSP quotes; it is not a go-live.

## Result (2026-11-03) — **FAIL** on every pass check
Program `research/programs/xsp_put_spread.py`, output `research/programs/out/xsp_put_spread.txt`.

- Base rule 2000-2026: 669 trades, **−$9,059** (−$339/yr), negative in every era and every single year.
- Cause: the $1-wide spread collects ≈ $13 of premium, ≈ $7 after the half-spread, while a managed round trip
  costs ≈ $8–9 (four $0.65 commissions + the half-spread again on the way out). Take-profit at 50 % therefore loses
  on every trade, and a 2×-credit stop on a $7 credit is hit by ordinary noise.
- Diagnosis (post hoc, NOT a verdict): with zero costs the same rule makes only +$33/yr — the premium is there but
  thin. The only setting positive in all three eras is **$10 wide, held to expiry, no stop, combo fills**: +$286/yr
  per spread, 92 % winners, but worst trade −$937 and max drawdown −$1,801 — it needs a ≈ $2,000+ account, and it was
  picked from a grid after seeing results, so it is a hypothesis for its own pre-registration, not a pass.
- Caveat: no real option prices — Black-Scholes from VIX with a modelled skew; real XSP fills may differ.

## Addendum A — greeks (pre-registered 2026-11-03, before the greek run)
Founder: "use greeks to backtest". Program `research/programs/xsp_greeks.py` (same data and pricing model).

**Attribution:** each held day the model P&L of the open spread is split by its own greeks at the prior close —
delta·ΔS + ½·gamma·ΔS² + theta·Δdays + vega·ΔVIX — and the unexplained rest; costs are a separate line.

**Greek-managed rules** (entry: short put delta 0.15, 45 DTE, one spread at a time, check at the close):
- H0 hold to expiry (reference, no management)
- G1 delta stop: close when the short put's delta reaches 0.30
- G2 G1 + gamma exit: close when ≤ 21 days are left
- G3 G1 + enter only when VIX > the 20-day realised volatility of SPX (positive variance premium at entry)
- G4 G2 + G3
Costs: $0.65/contract/leg/side, 2c per leg per side (spread order); expiry free.
Widths: $1 (the $200 account) and $10 (a ≈ $2,500 account).

**Pass (per rule and width):** net > 0 2000-2026; net > 0 in each era (2000-09, 2010-18, 2019-26); still > 0 when
pessimistic (0.80 × VIX, skew 1.5, 3c/leg); max drawdown ≤ half the account ($100 at $1 wide, $1,250 at $10 wide).
Ten rule × width cells are tested, so a single PASS is weaker than it looks — any pass goes to real XSP prices
(historical chain data) before paper.

### Addendum A result — **all 10 cells FAIL**
Output `research/programs/out/xsp_greeks.txt`.
- $1 wide (the $200 account): best is hold-to-expiry, +$101 over 27 years, negative in every era, −$633 when
  pessimistic. Every greek management rule loses more (−$1,210 to −$4,135): each early exit pays costs the
  $8 credit cannot carry.
- $10 wide (≈ $2,500 account): hold-to-expiry nets +$8,428 (94 % winners) and survives the pessimistic case,
  but 2010-18 is flat (−$5) and the result depends on the start day: 22 start days within the first two months
  give +$3,270 … +$8,703 (median +$5,005 ≈ $187/yr, ≈ 7 %/yr on $2,500, with single losses near −$930).
  The delta stop cuts the worst trade to ≈ −$400 but loses most of the edge and fails pessimistic.
- Attribution, $10 wide hold-to-expiry: theta +$16.5k, delta +$7.0k (the market's drift up), gamma −$12.2k,
  vega +$0.4k, residual −$2.2k, costs −$1.1k. The income is theta; gamma (the crash moves) takes ≈ 3/4 of it back.
