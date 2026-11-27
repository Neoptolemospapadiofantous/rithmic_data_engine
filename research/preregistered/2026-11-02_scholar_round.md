# 2026-11-02 — Scholar round: conditioning variables and cross-market/overnight information from the academic literature

Written BEFORE the run (founder: "Do an online research for more ideas. Check scholar papers"). Three literature agents searched
2015-2026 work on (1) intraday predictability in US index futures/ETFs, (2) foreign/overnight information → the US day session,
(3) conditioning variables for when intraday continuation works. Their reports reduce to a short list of rules computable from
data we own or can get free (NQ 1m cache, VIX, HistData Nikkei CFD 1m). Everything below is read-only Python
(`research/programs/scholar_round.py` → `research/programs/out/scholar_round.txt`), no edge_lab specs, no engine change.

## Sources (what each contributes)
- Baltussen, Da, Lammers, Martens JFE 2021 — intraday momentum exists ONLY when option dealers are net short gamma (NGE < 0:
  β 6.6, t 4.8; NGE ≥ 0: nothing). Zarattini-Barbon-Aziz 2024 use the 5-day RSI of the prior close as the free gamma proxy
  (β −3.25, p 0.001: profits higher after recent declines); their SPY system lost 2016-17 and won 2018+ — the same break as our book.
- Li, Sakkas, Urquhart JFM 2022 — intraday time-series momentum is stronger when liquidity is LOW (Amihud), volatility high,
  information discrete.
- Liu & Tse IREF 2017; Yu-Rentzler-Wolf JOIM 2005 (NQ); Fung-Mok-Lam JBF 2000; Grant-Wolf-Yu JBF 2005 — the overnight return is
  FADED in the first half-hour and continued in the last; reversal scales with |gap| and is stronger after large UP opens.
- Boyarchenko-Larsen-Whelan RFS 2023 (NY Fed SR 917) — closing selloffs reverse overnight (02:00-03:00 ET; also a smaller echo at
  the Tokyo open 20:00-21:00 ET); rallies barely reverse. Inference: an up-gap after a DOWN US day is partly dealer inventory
  rebound, not news → weaker continuation.
- Iwanaga JIS 2023 — Nikkei's own information = its session return orthogonalised against the prior US move (the raw sign is
  mostly an echo of the US day).
- Gao-Han-Li-Zhou JFE 2018 — prior close → 10:00 return predicts 15:30-16:00 (R² ≈ 1.6 %), stronger after UP first half-hours.
- Hu-Pan-Wang-Zhu JFE 2022 — a VIX spike over its EWMA (≥ 3 pts) is followed by +48 bp next day (t 2.7; close-to-close, RTH share
  unreported). Baltussen-van Bekkum-Da JFE 2019 — index-level daily REVERSAL since 1999 (S&P AR(1) −0.08, t −6.6; MAC(5) −0.14);
  Hu-Jin-Wang 2025 — the reversal is concentrated after DOWN days. Haendler et al. 2025 — same-half-hour periodicity (stocks).
- Bondarenko-Muravyev JFQA 2023 — the US day session's unconditional drift is ≈ 0 (the premium accrues 23:30-03:30 ET).

## Already in the ledger — NOT re-run
Nikkei / DAX / FTSE raw-sign agree gates (2026-11-01 cross market); VIX level / 1-day VIX change / VVIX / SKEW / term structure
gates; release-day exclusion; trend vs SMA200; last-half-hour standalone systems (dead end, 2026-10); the 10:00 momentum family.

## Objects
A. The gap retest walk-forward trades (`rank/out/reports/gap_retest.wf_trades.csv`, 1,352 trades 2011-07 → 2026-10), R = net/stop;
   also the 10:00 pair files (`pdm_mom`, `pdm_gap`) where a gate is a day-level variable. Fit period 2011-24, holdout 2025-26.
B. NQ day session from the 1m cache: 09:30 open, 10:00 / 15:30 / 15:55 / 16:00 closes, RTH volume, prior-evening 20:00 → 21:00 ET
   move, daily range ATR-14 (prior 14 RTH sessions). Cost 1 pt per round trip. 2010-18 / 2019-24 / 2025-26 and t over 2010-24.

## Tests (exact rules, decided now)
| # | test | rule | source | useful if |
|---|---|---|---|---|
| S1 | gap sign | A split by trade direction (long = up-gap day, short = down-gap day) | Liu-Tse, Fung | one side ≥ +0.05 R better in 2011-24 (t ≥ 2 on the difference) AND the same side better in 2025-26 |
| S2 | prior-day sign × gap | A split by sign(prior RTH 09:30→16:00 return) relative to the trade: "rebound" = gap opposite the prior day, "news" = gap with the prior day | Boyarchenko | same bar as S1 |
| S3 | dealer-gamma proxy | 5-day RSI of RTH closes at the prior close; A (and pair files) split RSI < 50 vs ≥ 50 | Baltussen, Zarattini | kept half ≥ +0.05 R better, t ≥ 2, same sign 2025-26, keeps ≥ 40 % of trades |
| S4 | illiquidity | prior-day Amihud = \|RTH return\| / RTH volume vs its trailing 20-day median; A split high vs low | Li-Sakkas-Urquhart | same bar as S3 |
| S5 | Nikkei residual | Nikkei session return (ATR units, as 2026-11-01) regressed on the prior US close-to-close NQ return (ATR units, rolling 250-day β); gate A on sign(residual) agree vs the RAW sign agree already measured (+0.166 vs +0.057 R) | Iwanaga | residual-agree beats raw-agree by ≥ 0.03 R in BOTH periods, or the raw gate's edge vanishes once the US echo is removed (then the Nikkei gate is an echo, not information) |
| S6 | Tokyo-open hour | NQ 20:00→21:00 ET move of the prior evening agrees with the trade; compare with the Nikkei raw gate on the same days | Boyarchenko (20-21h imbalance echo) | if Tokyo-hour agree ≥ Nikkei agree, the Nikkei gate is proxying our own overnight tape (build the gate from NQ, no feed needed) |
| S7 | overnight → day reversal base rate | B: fade the overnight gap 09:30 → 15:55 (and 09:30 → 10:00), buckets \|gap\| 0.1-0.3 / 0.3-0.6 / ≥ 0.6 ATR, up vs down gaps | Yu-Rentzler-Wolf, Grant | reported as the base rate the continuation legs must beat; a bucket is a candidate only if t ≥ 2 (2010-24) after cost AND 2025-26 same sign |
| S8 | gamma-gated close momentum | B: sign(prior 16:00 close → 10:00) sets the side; hold 15:30 → 15:55; unconditional / RSI5 < 50 / VIX ≥ 20 / both | Gao, Baltussen | gated version t ≥ 2 after cost (2010-24), 2025-26 same sign, random-direction control ≥ 95 % (per-day sign shuffle, 500 draws) |
| S9 | sign asymmetry of S8 | S8 only when the first-half-hour return is positive (long side only) | Gao | same bar as S8 |
| S10 | VIX-spike next-day premium, day-session share | VIX_t − μ_{t−1} ≥ 3.0 with μ_t = 0.3 μ_{t−1} + 0.7 VIX_t (Hu-Pan-Wang-Zhu JFE 2022, their non-FOMC test: 48 bp close-to-close, t 2.7, ~7.6 days/yr) → long NQ the NEXT session 09:30 → 15:55; also cutoff 2.0 and 4.0 as published sensitivity | Hu-Pan-Wang-Zhu | t ≥ 2 after cost (2010-24), 2025-26 same sign, and not the weak-day/VIX ≥ 20 family (report the overlap: share of signal days that are also weak-day × VIX ≥ 20 days) |
| S11 | daily index reversal, day-session share | MAC(5) = 4r₁+3r₂+2r₃+r₄ of RTH-close returns; trade AGAINST its sign 09:30 → 15:55 (Baltussen-van Bekkum-Da JFE 2019: S&P −0.14, t −4.3, Sharpe 0.63 close-to-close); long leg and SHORT leg reported separately (the short leg after up-weeks is the untested piece) | Baltussen et al. 2019; Hu-Jin-Wang 2025 | same bar as S10 |
| S12 | same-half-hour periodicity | return of half-hour k today vs the same half-hour 1 day ago (and the 1-5 day average): trade its sign for that half-hour, 09:30-15:30, 12 half-hours; cost 1 pt per trade (Haendler et al. 2025 — single stocks only; index stats unpublished) | Haendler-Heston-Korajczyk-Sadka | t ≥ 3 (12 cells × 2 lags = 24 reads) after cost, 2025-26 same sign |

Multiple testing: 12 tests × ≤ 4 cells = ≤ 60 reads; one cell at t ≥ 2 is expected by chance — a USEFUL verdict needs the fit
period AND the holdout, as every gate here has. No threshold is tuned after the run. A gate that passes becomes a paper twin
first (fleet knob), never a live change.

## Results (appended after the run)
Run 2026-11-02 ~22:30 Cyprus, as registered (S1-S12, nothing re-tuned). Full tables: `research/programs/out/scholar_round.txt`.
3,842 sessions 2010-07 → 2026-10; Nikkei 3,559 dates (residual defined on 2,980); gap retest 1,352 trades, 10:00 mom 362, 10:00 gap 495.

| # | result (fit 2011-24 → holdout 2025-26) | verdict |
|---|---|---|
| S1 gap sign | long +0.170 / short +0.070 R, Welch t 1.4; 2025-26 long +0.023 / short +0.059 (reversed) | FAIL |
| S2 prior-day sign × gap | rebound (gap against yesterday) +0.224 vs news +0.030 R, **t −2.8**; 2025-26 +0.073 vs +0.002; by era +6.1/+6.9/+23.3 vs +1.7/+3.4/+13.3 pts; 10:00 gap leg +0.372 vs +0.094 (t −2.3), 2025-26 +0.232 vs −0.227 | **PASSES the bar — with the OPPOSITE sign to Boyarchenko's inventory inference** (rebound gaps are the better ones). Follow-up: the live take/skip model's feature `pret` = dir·(prior close-to-close)/ATR is exactly this variable; inside the model's TAKEN trades rebound +19.5 vs news +12.8 pts, t 1.1 (skipped: +1.2 vs −2.1) and it already takes 70 % of rebound vs 65 % of news trades → the information is in the model, no new knob |
| S3 RSI-5 < 50 | gap retest +0.206 vs +0.071 R, t 1.9; 2025-26 −0.009 vs +0.077 (reversed); 10:00 gap +0.352 vs +0.124 (t 1.8), 2025-26 reversed; 10:00 mom no difference | FAIL (holdout reverses) |
| S4 Amihud | gap retest illiquid WORSE in fit (+0.088 vs +0.163, t −1.1), better in 2025-26; pair legs the reverse | FAIL (no stable sign) |
| S5 Nikkei residual | β (Nikkei session on prior US close-to-close, ATR units) median −0.03, range −0.15..+0.07 → the Nikkei CFD session is NOT a US echo; residual-agree +0.185 / +0.112 vs raw-agree +0.182 / +0.160 → nothing gained; echo/own split flips between periods | FAIL (the raw gate stands as measured on 2026-11-01; its information is Nikkei's own) |
| S6 Tokyo-open hour | NQ 20:00→21:00 agree +0.212 (fit) → −0.281 (holdout) on 33 trades; Nikkei agree on the same days +0.187 → +0.160; both-agree +0.284 → −0.316 | FAIL — the Nikkei gate is not proxying our own overnight tape; it needs the Nikkei close |
| S7 overnight → day reversal | fading the gap loses 2010-24 in all six buckets to 15:55 (t −1.5 … +0.1) and to 10:00 (t −1.2 … +1.4): the base rate is weak CONTINUATION; 2025-26 big gaps (≥ 0.6 ATR) faded +61 / +86 pts on 43 / 37 days (the tariff whipsaws) — this is why the gap legs are weaker in the holdout, not a rule | not a candidate (base rate recorded) |
| S8 close momentum | unconditional −1.0/−1.3/−1.7 pts, t −2.7 (loses more than cost); RSI5 < 50 t −0.9; VIX ≥ 20 t −0.6; both t −0.3 (2025-26 +8.3 on 60 days); controls 39-62 % | FAIL — gating does not rescue the last half-hour |
| S9 long-only | t −3.1 unconditional, −1.7 / −0.8 / −0.4 gated; control 11-48 % | FAIL |
| S10 VIX spike | ≥ 3: +14.7/+24.2/+243.6 pts, t 1.75, control 97 %, 98 of 152 days are weak-close × VIX ≥ 20; ≥ 4: t 2.0, control 99 %, 56/86 overlap; the NON-overlap remainder: 26 days in 14 years (t 2.2-2.4) with a NEGATIVE 2025-26 (−13 / −104 on 6 / 4 days) | FAIL the "not the known family" clause — it is the weak-day × VIX leg under another name; nothing to add |
| S11 MAC(5) / lag-1 reversal | both sides t 0.4; long after down-weeks +1.0/+5.9/+12.9, t 1.0 (control 91 %); SHORT after up-weeks −1.2/−0.8/+3.4, t −0.5; lag-1 long after a down day t 1.4 (control 97 %), short after an up day t −0.1 | FAIL — the long leg is the weak-day family in weak form; the short leg (the untested piece) has nothing |
| S12 half-hour periodicity | 24 cells, every mean ≤ 0 after cost (t −1.1 … −4.3); gross ≈ 0 | FAIL |

**Net: nothing new to build.** The literature's one strong untested conditioner (dealer net gamma, Baltussen et al. 2021) needs
options open interest — paid, and its free proxy (RSI-5) does not hold out-of-sample here. The published overnight-reversal and
close-momentum effects do not survive our cost in NQ's day session; the VIX-spike premium and the daily-reversal long leg are the
weak-day × VIX leg we already run. The gap-against-yesterday effect is real, stable and already inside the live take/skip model.
