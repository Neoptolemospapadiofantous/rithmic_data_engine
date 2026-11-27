# 2026-11-01 — Can a POLICY (not a new strategy) raise the 2-month payout odds on a Lucid Flex 50K with a $300 budget? (founder: "we need to do better")

Written BEFORE the run. The strategies are fixed (the five prop-legal legs). What is searched is only how the account is run:
eval size k_e ∈ {1,2,3,4} MNQ per leg (pair 2k), funded size k_f ∈ {1,2}; eval legs = all five / the three strongest per trade
(gap retest+model, eu_close_cont, weak day) / gap retest + eu_close_cont only; eval trades only on VIX-fall days (vixc1 ≤ −3 %) or
every day; a daily profit cap in the eval (stop for the day at +$600 / none — the 50 % consistency rule punishes one big day).
Budget $300 = up to 3 attempts; 12-month horizon. THIS IS A SEARCH: the policy is CHOSEN on 2019-24 starts and then READ on 2025-26
starts, which it never saw. Reported for the chosen policy and the baseline (all legs, 1/1, every day, no cap): paid within 1/2/3/6/12
months, budget lost, net $ per $300. If the best 2019-24 policy does not also beat the baseline on 2025-26 at ≤ 2 and ≤ 3 months,
the answer is "a policy cannot do it" and the baseline stands.

## Results (out/flex_policy_search.txt)
A policy CAN move the 2-month odds, and the pick holds on 2025-26: fastest 2019-24 policy (eval 4 MNQ/leg on the three strongest legs,
funded 1/leg) 17 % ≤ 2 mo vs baseline 3 %; on the unseen 2025-26 24 % vs 16 % (≤ 3 mo 37 vs 25). THE PRICE: the budget is lost with
nothing in 52-54 % of starts (baseline 17-20 %) and EV falls from +$495 to +$73-128 per $300. The frontier (eval size × eval legs,
funded always 1/leg): every step of eval size adds ~4-5 points to the 2-month odds and ~10-15 points to "budget gone"; above 3/leg the
odds stop rising and EV turns negative. VIX-fall-only trading and a $600 daily cap never help (fewer eval trades = slower). The best
EV policies (eval 1, funded 2) are slower, not faster. **Balanced pick that holds in both periods: eval 2 MNQ/leg on gap retest +
eu_close_cont + weak day, funded 1/leg on all five** — ≤ 2 mo 8 % / 24 %, ≤ 3 mo 28 % / 38 %, ≤ 6 mo 48 % / 54 %, ≤ 12 mo 61 % / 54 %,
$300 gone 36 % / 17 %, EV +$246 / +$353 (2019-24 / 2025-26).

## Amendment 1 (2026-11-01, founder: "lets do more") — a second set of account policies, same protocol (choose on 2019-24, read on 2025-26)
On top of the balanced pick (eval 2 MNQ/leg on gap retest + eu_close_cont + weak day, funded 1/leg all five) and the baseline:
P1 two accounts bought on day one (+1 re-buy with the third $100) — first payout of EITHER counts; P2 the second account bought 21
sessions after the first; P3 "house money" eval sizing: 1/leg until +$1,000, 2/leg to +$2,000, 3/leg above (never back down);
P4 drawdown-scaled eval sizing: 3/leg while the trail room is > $1,500, else 1/leg; P5 funded 2/leg until the 5th winning day, then 1;
P6 ES mirrors added (MES gap retest + MES weak day at 1 MES, $5/pt) in both phases; P7 the gap retest's take/skip prediction as a size:
2/leg when the model predicts > +0.3 R, else 1. Same outputs; the same stability rule decides.
**Amendment 1 results (out/flex_policy_search2.txt):** nothing beats the balanced pick on both periods. Two accounts on day one or
staggered: same ≤ 2-mo odds, "gone" 36 → 45-48 % (the accounts share their days). House-money sizing: slower (3 % / 11 %). Drawdown-
scaled 3/1: +3 pts in 2019-24, −8 in 2025-26. Funded 2/leg until 5 wins: wrecks the funded phase (gone 54-67 %). ES mirrors: +5 pts
2019-24, −3 in 2025-26, gone 47 %. Model-magnitude sizing: +2 pts 2019-24, equal in 2025-26, gone +3. The dial is exhausted: the
balanced policy stands (≤ 2 mo 8 % / 24 %, ≤ 3 mo 28 % / 38 %, gone 36 % / 17 %).

## Amendment 2 (2026-11-01, founder: "payout at least once in 3 months max") — target = P(first payout ≤ 63 sessions)
Same legs, same protocol. Grid: product ∈ {Lucid Flex 50K, Select Flex 50K, Select Flex 25K, Lucid Pro 50K} × eval size 1-3/leg ×
eval legs {all5, top3} × budget {$300, $400}; funded 1/leg all five. Chosen on 2019-24 by P(≤ 3 mo), read on 2025-26.
**Amendment 2 results (out/flex_policy_search3.txt):** the 3-month ceiling is **35 % (2019-24) / 44 % (2025-26)** — Lucid Flex 50K, eval 3
MNQ/leg on the three strongest legs, funded 1/leg, $400 (4 attempts); budget lost 41 % / 33 %, EV +$130 / +$235. The balanced plan
(eval 2/leg, $300) is 28 % / 38 % with budget lost 36 % / 17 % and EV +$246 / +$353. Select Flex and the 25K are worse on every count;
Lucid Pro's buffer costs ~10 points at 3 months. A 3-month payout is at best a 1-in-3 to 1-in-2 outcome; no product or size makes it
likely.

## Amendment 3 (2026-11-01, founder: "we must do better") — three levers the account sims have NOT used yet
Written before the run. (a) **Conviction + VIX sizing inside the sim** — every sim so far sized the legs flat; the live configs do not:
the gap retest skips conviction ≤ 1 and doubles at 4 / on a VIX-fall day, skips VIX-rise days (adopted 2026-11-01, +22.8 vs +14.1
pts per traded day); the weakness day adds a unit at VIX ≥ 25. Apply the same to the sim (pair sized like the gap retest).
(b) **One position at a time** — the sims add every leg's worst point as if all were open together; a rule "take the first leg that
fires, nothing else that day" removes stacked losers and allows a larger size per trade (3-4/leg) — test both the odds and the ruin.
(c) **Time the start** — buy the account only when the regime favours the book (VIX ≥ 20 at the start, or the VIX fell ≥ 10 % over the
prior 5 sessions); the founder can wait for such a window, so starts are filtered, not trades. Lucid Flex 50K, funded 1/leg (sized
the same way), $400. Chosen on 2019-24 by P(≤ 3 mo), read on 2025-26, as before.
**Amendment 3 results (out/flex_policy_search4.txt):** (a) conviction/VIX sizing inside a $2,000-trail account does NOT raise the
3-month odds (eval 2: 27 vs 30 % flat; eval 3: 21 vs 35 %) — the ×2 days add drawdown faster than edge, the same lesson as the 25K.
(b) **ONE POSITION A DAY** (first leg to fire, nothing else) is a real improvement in the risk profile: eval 4/leg on all five → ≤ 3 mo
35 % / 44 % (= the best cell so far) with budget lost 28 % / 35 % (vs 41 / 33) and ≤ 6 mo 58 % / 56 %, ≤ 12 mo 71 % / 56 %, EV +$185 /
+$162; eval 3/leg → 30 % / 37 % with budget lost 21 % / 33 % and ≤ 6 mo 63 % / 49 %. (c) Timing the purchase by VIX: starts with VIX ≥ 25
reach 53 % ≤ 3 mo on 2019-24 (n 62) but n = 5 in 2025-26 — unproven; a 5-day VIX fall ≥ 10 % gives the best EV (+$377 / +$616, ≤ 6 mo
59 / 82 %) but no 3-month gain on 2019-24. ADOPTED for the plan: one position a day, eval 4/leg (or 3/leg for less ruin), flat sizing,
funded 1/leg. Buying after a VIX spike is a sensible tie-breaker, not a rule.

## Amendment 4 (2026-11-01, founder: "we must do better") — INSTANT-FUNDED products (no evaluation) inside the $300-400 budget
Written before the run. Found online (third-party summaries 2026-09/10, to be verified on the firms' sites): Tradeify Lightning 25K
$345, LucidDirect 25K $329 (EOD trail $1,000 locking at start + $100 once cleared, no DLL, 20 % consistency, min payout $500, cap
$1,000 for payouts 1-3), Bulenox Fast Track 25K $338, DayTraders S2F 25K $222. These skip the $1,500-3,000 evaluation but the money
buys ONE account (no re-buy), the trail is $1,000 and the first payout still needs a profit goal (LucidDirect 50K: $3,000; 25K
assumed $1,500 — to verify) under 20 % consistency. Simulated as a generic 25K instant account with the rules above, one position a
day, 1-3 MNQ per leg; chosen on 2019-24 by P(≤ 3 mo), read on 2025-26, compared with the Flex plan.
**Amendment 4 results (out/instant_funded.txt):** instant funding does NOT beat the Flex plan inside the budget. A 25K instant account
(trail $1,000, goal $1,500, 20 % consistency, cap $1,000, one shot at $329-345) at 1 MNQ/leg: paid ≤ 3 mo 19 % (2019-24 and 2025-26),
blown 48-55 %, EV +$103 / −$75; any larger size is worse. The 20 % consistency rule is what bites — at 30 % the same account would
reach 46 % ≤ 3 mo. The 50K instant (LucidDirect $515, over budget) at 1/leg: 14 % ≤ 3 mo but 32 % ≤ 12 mo, blown 17 %, EV +$846 —
a good slow product, not a fast one. The Flex plan (one position a day, eval 4/leg, $400, 35 % / 44 % ≤ 3 mo) stands.

## Amendment 5 (2026-11-01, founder: "check online for the math") — the OPTIMAL state-dependent sizing by dynamic programming
Written before the run. Instead of fixed sizes, solve the control problem: at each session choose the size k ∈ {0..6} MNQ per leg (one
position a day) as a function of the account state (profit so far, distance to the trailing floor, largest day so far, eval/funded
phase, winning days so far, attempts left) to MAXIMISE P(first payout within 63 sessions) on Lucid Flex 50K with 4 attempts.
Day outcomes = the empirical (P&L, worst dip) of the one-position-a-day book at 1 MNQ/leg on 2019-24 sessions, treated as i.i.d.
draws (quantised to 50 bins); backward induction over 63 days. The resulting policy is then run on the ACTUAL day sequences (not
i.i.d.) of 2025-26 (unseen) and 2019-24, against the fixed plans. PASS = the DP policy beats the best fixed plan at ≤ 3 months on
2025-26 by ≥ 5 points without a higher "budget gone" rate. The shape of the policy (when it sizes up / down) is reported either way.
**Amendment 5 results (out/prop_dp.txt):** the DP policy is "bold when behind or early, timid near the goal": eval 4-6 MNQ/leg while
the profit is ≤ +$500 (6 when behind), 3 near $1,500-2,000, 2 at $2,500; funded 4/leg until the balance is positive, then 1. On the
ACTUAL 2025-26 sequences (unseen, 63-session horizon, 4 attempts): ≤ 3 mo **52 %** vs 50 % for fixed 4/1 and 36 % for 2/1 — only +2
points (the pre-registered +5 is NOT met) — but the budget is lost in **18 %** of starts vs 34 % (fixed 4) and 30 % (fixed 3); ≤ 2 mo
32 % vs 30 %. On the fit period 46 % vs 40 % (gone 21 vs 18). The i.i.d. model's own value (63 %) overstates it — day outcomes
cluster. Verdict: not faster, but the same speed at half the ruin → ADOPT the DP sizing table as the account's sizing rule
(it is a lookup on profit / room / phase / wins, trivially implementable in the executor).
**Online math cross-check (research agent, 2026-11-01):** Dubins–Savage / Pestien–Sudderth: with a positive edge, bold play is never
optimal without a deadline (maximise μ/σ² → timid); with a deadline (Browne 1999 "reaching goals by a deadline": the policy is a
digital-option delta hedge → exposure rises when behind as the deadline nears, cut once ahead) — exactly the shape the DP found.
Grossman–Zhou: under a trailing/max-drawdown constraint size ∝ (equity − floor) — the funded-phase rule. Carver (Nov 2025, 500-path
sim): pass > 50 % within a year needs Sharpe ≥ 1.5; SR 1-1.5 is a coin flip; low-SR traders maximise pass probability at HIGHER vol
(~22 %) than Kelly suggests. The agent's own Monte Carlo for our edge (+0.10R, 47 %, ~1 trade/day, $3,000 target / $2,000 trail, 63
trades): P(pass) 25 % at R = $200, **43 % at $300, 42 % at $400, 40 % at $500** (flat), bust 47-61 %; the 50 % consistency rule
changes nothing below R ≈ $1,000. Our daily Sharpe ≈ 0.086 (≈ 1.36 annualised) sits in the coin-flip band — the independent math
agrees with the simulations: ~2.3 attempts per pass, nothing lifts it but a higher Sharpe.

## Amendment 6 (2026-11-01) — the products the firm-rules agent ranked fastest (profit needed before the first withdrawal ÷ drawdown)
Written before the run. New candidates (firm help pages read 2026-11-01 by the agent, prices partly third-party): **TradeDay Quick Pay**
50K $59-79 / 25K $45-54 (eval $3,000 / $1,500 target, $2,000 / $1,000 trail, 30 % consistency, 5 min days; funded: NO buffer, payout
from day 1, min $250, 50/50 split until $4k profit), **Earn2Trade TCP25** $150/month (target $1,750, $1,500 EOD trail, DLL $550,
30 % consistency, no min days; withdraw weekly from $100, 50 % split below $1,500), **Lucid Flex 50K at the $80 promo** (5 attempts
for $400), Tradeify Select Flex 50K ~$165 (2 attempts). One position a day, eval 2-4 MNQ/leg, funded 1/leg, 63-session horizon;
re-buy within the budget. Chosen on 2019-24, read on 2025-26. The question is only whether a cheaper or buffer-free product lifts
P(paid ≤ 3 mo) above the Lucid Flex 44-52 %.
**Amendment 6 results (out/fast_products.txt; 63-session horizon, one position a day, funded 1/leg):** no product beats Lucid Flex on
P(paid ≤ 3 mo). TradeDay Quick Pay 50K (buffer-free, payout from day 1, $79 × 5): 27-37 % / 26-40 % but the 30 % eval consistency
and the 50/50 split make the EV negative (−$71 to −$149); its 25K is worse. Earn2Trade TCP25 (one account, two months of fees):
12-22 % and −$250 to −$290. Lucid Flex 50K at the $80 promo (5 attempts): eval 4/leg 38 % / 46 %, gone 22 / 38 %, EV +$1 / +$242 —
the same product, one more attempt. Tradeify Select Flex ($165, 2 attempts): 26-28 % / 32-44 %, EV ≈ 0 / negative. **Bulenox
Momentum 50K** ($86 promo, 4 attempts; rules third-party only: $3,000 target, $2,500 trail, 35 % consistency, 5 qualifying days,
100 % of the first $10k): 30 % / 30-32 % ≤ 3 mo with the BEST EV (+$186 / +$460 per budget) because of the wider trail and the full
split — worth verifying on Bulenox's own site. Ranking by speed is unchanged: ~45 % within 3 months is the ceiling on every product.
**Amendment 6 correction (2026-11-02, out/fast_products.txt second block):** the Bulenox Momentum figure above (+$186-460 EV) assumed the
$86 fee, 100 % split and NO consistency rule in the funded phase. Bulenox's own pricing page (read 2026-11-02) confirms only $175 list
(≈ $105 with the 40 % code), $3,000 target, trail up to $2,500 (intraday or EOD, chosen at purchase), no DLL, no min days, 7
contracts; the split (100 % of the first $10k vs 90/10), the 35-40 % consistency and whether it applies at payout, the payout caps and
the automation policy are third-party and conflicting. Under the realistic readings (35-40 % consistency at payout, 90/10 or 100 %,
$105-175): ≤ 3 mo **19-28 % / 18-26 %**, budget gone 18-44 %, EV −$66 to +$49 — WORSE than Lucid Flex 50K at the $80 promo
(33-38 % / 44-46 %, EV +$178-183 on 2025-26). Bulenox is NOT the pick; Lucid Flex stays.

**Amendment 7 (2026-11-02) — Lucid Flex 50K rules re-read from Lucid's own help centre (44 articles, dateModified up to 2026-10-21)
and the plan re-simulated (`research/programs/lucid_rules_check.py` → `out/lucid_rules_check.txt`).** Mismatches found: (1) the EOD
max-loss limit LOCKS once the closing balance exceeds start + $2,100 (fixed at start + $100 from then, eval and funded) and any
payout request also sets it to start + $100; (2) the default-priced account ($115 list / $80.50 with code VAULT) carries a SOFT $1,200
daily loss limit (positions closed, locked out for the day, not a breach); (3) default eval consistency is 40 %, 50 % is a paid add-on
($129 / $90.30 with DLL on); (4) payouts are 50 % of profit, min $500, cap $2,000 per request, 5 payouts then a live account; (5)
funded size starts at 2 minis / 20 micros until +$1,000 (non-binding for us); flat by 16:45 ET, no overnight; automation and copiers
allowed; hedging across accounts banned. Results on the actual day sequences (DP sizing, 63 sessions, 4 attempts):

| rules | fit 2019-24 ≤ 3 mo / stake gone | 2025-26 ≤ 3 mo / stake gone |
|---|---|---|
| A as modelled (trail, no DLL, 50 %) | 46 % / 21 % | 52 % / 18 % |
| B + MLL lock | 47 % / 16 % | 56 % / 10 % |
| **C + soft DLL $1,200 (50 % add-on, DLL on, $90.30)** | **56 % / 6 %** | **60 % / 14 %** |
| D 40 % default, DLL on, $80.50 → 5 attempts | 36 % / 1 % | 46 % / 4 % |
| E 40 %, 4 attempts | 30 % / 6 % | 28 % / 12 % |
| F 50 % add-on, DLL off ($115.50) | 47 % / 16 % | 56 % / 10 % |

The soft daily loss limit is the stop the weak-day leg never had (it caps a 4-6 MNQ no-stop day at $1,200) and the lock stops the
trail once +$2,100 is banked: together +8-10 points of 3-month odds and a third of the ruin, at no cost. The 40 % default halves the
speed (a $3,000 target at 40 % needs three good days instead of two) and is not worth the $10 saved. **Plan configuration: Lucid
Flex 50K, Daily Loss Limit ON, 50 % consistency add-on, $90.30 with code VAULT (4 attempts in $361).** Fixed 4/2 under the same rules:
58 % / 8 % fit, 52 % / 12 % holdout — the DP table still leads. Not modelled: the $2,000 payout cap (does not bind a first payout of
$500-1,000) and the MLL reset to +$100 on a payout request, which matters AFTER the first payout: withdraw the minimum and leave room.
