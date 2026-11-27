# Implied volatility indexes added to HAR for NQ's day-session volatility (pre-registered 2026-11-11)

Founder: "test all" (online round 4 named VIX1D; Albers 2025 reports adjusted VIX1D beats HAR for next-day S&P volatility).
Program: research/programs/implied_vol_forecast.py → out/implied_vol_forecast.txt. Written before any run; only the three files'
headers, first and last rows were seen. The ledger's quant tier list found VIX ALONE loses to HAR; HAR PLUS an implied index, and the
Nasdaq index VXN and the 1-day index, were not tested.

## Data
Cboe daily histories (public): VXN (Nasdaq-100 30-day, 2009-09 →), VIX9D (2011-01 →), VIX1D (2022-05-13 →). Only the PRIOR session's
close is used (known before the open). NQ realised volatility: sqrt(sum of squared 1-minute log returns 09:30 → 15:59), cache_filled.

## Models (target y = log RV of day d)
HAR: y on y(d−1), mean y(d−5…d−1), mean y(d−22…d−1).
HAR + X: the same plus log X(d−1), X ∈ {VXN, VIX9D, VIX1D}, one at a time; and HAR + VXN + VIX9D.
Fit / judge: VXN and VIX9D — fit 2011-02 → 2018-12, frozen, judged 2019-01 → 2026-11 (also refit yearly, expanding).
VIX1D — fit 2022-06 → 2024-06, judged 2024-07 → 2026-11 (short: reported as weak evidence whatever it says).

## PASS (each model)
Out-of-sample R² gain over HAR ≥ 0.01, squared-error difference t ≥ 2.5 (Newey-West, 5 lags), coefficient on log X > 0 on the fit
period and on a judge-period refit.
A pass is a better range forecast. It is NOT a trading rule: sizing flags by volatility already failed at the account level
(2026-11-11_flag_vol_sizing). Its only use would be the day's expected range on the plan page.

## Addendum 2026-11-11 — the form shown on /flags (founder: "can we add this on the flags page. 9day vix")
The page needs points of RANGE, not realised volatility, and has only session_stats (daily range) to work from. So the displayed model
is: y = log(RTH high − low) − log(09:30 open) on its own HAR terms (y of d−1, mean d−5…d−1, mean d−22…d−1) + log VIX9D(prior close).
Checked before it goes on the page (programs/range_forecast_check.py → out/range_forecast_check.txt), fit 2011-02 → 2018-12 frozen and
yearly refit, judged 2019-01 → 2026-11: (1) out-of-sample R² and mean absolute error of HAR-range + VIX9D vs HAR-range alone vs the
page's current yardstick ATR14 (log of the prior 14 sessions' mean range / open); (2) calibration of the bands the page will show: the
share of judge sessions whose range falls inside the 25-75 % and 10-90 % residual bands (residual quantiles from the data before each
year). Shown on the page only if (1) beats ATR14 on mean absolute error with t ≥ 2.5 and (2) the bands cover within ± 5 points of
50 % and 80 %.
