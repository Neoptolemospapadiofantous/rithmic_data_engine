# 2026-11-02 — One combined take/skip model over the whole 25K plan + pyramid on agreement + funded payout lock

Written BEFORE any run (founder: "test ONE combined model that grades every morning signal of the plan and skips the weak ones —
plus two cheap ideas"). NQ only. Scratch: `/tmp/claude-1000/…/scratchpad/combmodel/` (nothing in src/, config/, scripts/).

Already done and NOT repeated: per-leg take/skip models (2026-11-01_takeskip_all_legs.md — gap retest PASS, the other legs FAIL),
conviction sizing, momentum selection, general pyramiding (2026-11-02_execution_momentum.md I2 — FAIL).

## Signals (fixed, no parameter search)
One edge_lab run per leg with ONE variant, 2010-07 → 2026-10 (all signals, not walk-forward picks):
pair = path×direction 10:00 momentum side + gap side (T=600 b=2 s=1, stop 0.25 ATR, 1R; gap side wins a shared day) ·
cascade = soc_r3 (09:50 > 0.2 ATR, then 10:30/11:00/11:30 > 0.35 ATR, stop 0.25 ATR, 3R) · weak = wdl_fixed (pibs ≤ 0.3 & VIX ≥ 20,
buy 09:30, hold to 15:55) · gor = gor075_s35 (gap retest, stop 0.35 ATR, 0.75R).
Target y = today-cost R: (gross × 307/atr − cost(307)) / (stop × 307/atr), cost as passers.py load_wf; the weak leg (no stop) uses
0.25 × 307 as its R unit.

## Test 1 — combined model
Features, all known at the entry bar (computed from data/edge_lab/cache NQ/ES 1m bars + VIX; bar of the entry minute contributes only
its open): leg id (one-hot), dir, entry minute, move, gap, on_rng, on_pos, on_break, vwap, room_pd, pullback, rng_sofar, pret, pibs,
trend50, prng, vix, vixc1, vixpct, es_move, dow, earnings-week flag. Model: gradient-boosted depth-2 trees, 150 rounds, shrink 0.05,
≥ 60 samples a leaf (meta.hpp settings). Walk-forward: for each year Y ≥ 2014 fit on all signals of years < Y only.
Threshold: from {−0.2, −0.1, 0, +0.1, +0.2} R, the one that maximised summed taken net over years < Y using those years' own
walk-forward predictions (needs ≥ 2 such years, else 0). Skip = signal not taken; in the plan a skipped first signal leaves the day
empty (no fall-through).
Compared on 2014-2024 (development) per leg: unfiltered · combined · per-leg models (same settings, one per leg) · shuffled labels
(labels shuffled within year, whole walk-forward refit, 50 seeds) · random skip (same count per year/leg, 1000 seeds).
PASS (per leg): combined better per trade than unfiltered AND beats shuffled ≥ 95 % AND random skip ≥ 95 % AND not worse than the
per-leg model. Holdout 2025-26 read once, after, reported as is.

## Test 2 — pyramid on agreement (eval only)
When the cascade signals in the same direction while a pair trade is open (or the pair while a cascade trade is open), add +2 MNQ at the
second signal's entry; the add exits with the original (same stop price, same target, same exit). Adopt only if the 25K sim beats the
reference on median AND net/yr, and the add's own trades net > 0 in 2014-24.

## Test 3 — funded payout lock (account sim only)
Under the sim's instant payout (paid the first day the conditions hold) a lock cannot bind; tested under a stricter "request only every
5th trading day of the cycle" model: (a) stop trading once the conditions hold until the request day, (b) 1 MNQ instead of 2 then.
Adopt only if it beats the same model without the lock on median AND net/yr.

## 25K
passers.py machinery; reference = engine eval 4/4/4 + funded gap retest 0.75R ×2 (1.6 mo median, 83 % ≤ 3 mo, $2,655/yr). Report median
first payout, % ≤ 2 / ≤ 3 mo, blow-up, net/yr, and by start-year group (2020-21, 2022-23, 2024, 2025-26).

## Results (scratch combmodel/: build.py, model.py, evalq.py, acct.py; test1/2/3.txt, holdout.txt)
Signals rebuilt with one-variant edge_lab runs (cm_*), features recomputed in scratch (ATR matches the engine/wf exports to 1e-5).
Shuffled labels were shuffled within year × leg (stricter than "within year": the shuffled model still knows each leg's mean).
Thresholds chosen on prior years drifted to the grid floor −0.2 R from 2018 on → the model skips little after 2021.

**Test 1 — model quality, development 2014-24 (today-cost pts/trade, unfiltered → combined → per-leg; vs shuffled / random skip)**
pair +13.2 → +14.0 (570/627) → +15.6; beats shuffled 80 %, random skip 91 % — FAIL ·
cascade +12.0 → +16.0 (1492/1728, total +23.9k vs +20.7k) → +12.0; shuffled 100 %, random skip 100 % — PASS (skips 2014-21 lose in 7 of 8 years; ~no skips 2022+) ·
weak +33.4 → +29.9 → +39.3; 42 % / 27 % — FAIL · gap retest +7.2 → +6.2 → +6.9; 12 % / 16 % — FAIL.
Holdout 2025-26 (read once): the model skips 7 of 450; cascade +14.7 → +14.9, shuffled 42 % — no measurable effect.
25K (ref 1.6 mo / 83 % ≤3 mo / 63 % ≤2 mo / blow-up 61 % / $2,655): combined eval+funded 1.7 / 78 / 59 / 61 % / $2,239; eval only
1.6 / 82 / $2,581; funded only 1.7 / 79 / $2,220; per-leg models 2.0 / 73 / $1,998; cascade-only filter (post-hoc) 1.6 / 83 / $2,638.
By start years (combined): 2020-21 2.1 mo $1,820 (ref 1.8, $2,398) · 2022-23 1.8 $1,937 ($2,081) · 2024 1.4 $3,640 ($4,655) ·
2025-26 0.9 $2,344 ($1,559). **NO — not adopted.**

**Test 2 — pyramid +2 MNQ on cascade/pair agreement.** The add itself earns: research 2014-24 450 adds (41/yr) +25.1 pts each
(win 52 %), 2025-26 +24.1; engine 2020-26 237 adds +33.7. 25K: 1.6 mo / 88 % ≤3 mo / 65 % ≤2 mo / blow-up 62 % / $2,260 (ref
$2,655); 2020-21 $2,392, 2022-23 $1,669, 2024 $3,622, 2025-26 $840 (blow-up 74 %). Faster pass odds, lower net (more resets).
**NO** (gate needs median AND net).

**Test 3 — funded payout lock.** With the sim's rule (paid the first day the conditions hold) a lock cannot bind: identical
($2,655). Under a stricter "request only every 5th cycle day" model: no lock 2.0 mo / 73 % / $2,464; STOP once met 1.7 / 82 % /
$2,761 (2025-26 $1,369 vs $1,803); 1 MNQ once met 1.8 / 76 % / $2,599. Passes its gate only under that stricter model, and only
because it restores what requesting on the day already gives. **NO change needed — request the payout the day the conditions hold;
if the firm only pays on fixed dates, stop trading once they hold.**
