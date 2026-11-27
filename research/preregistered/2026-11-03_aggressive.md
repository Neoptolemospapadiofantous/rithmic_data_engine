# 2026-11-03 — aggressive sizing grid on the corrected simulator (Lucid Flex and PRO)

Written BEFORE the run. Founder: "has to be more aggressive, this doesn't look too good". Program `research/programs/aggressive.py`
(speed_levers.py simulator for PRO, ev_levers.py-style books for Flex; half edge + full edge + zero edge; start every 5th session).
Grid: Lucid Flex eval {3, 4, 5, 6} MNQ × funded {G2, G3, G4, G2E1, G3E1(3 + extra 1), G4E2} ; Lucid PRO eval {5, 8} × funded {G4, G6}
(PRO 8/6 = config/lucid50_multi). Fees $45 Flex / $62 PRO, 4 attempts.
Reported: first cash ≤ 2 / ≤ 3 months, never paid, MEAN and MEDIAN net $ per account in 12 months, and for the top 3 by mean the 5-account
total (mean / median / no payout at all). Read: the founder chooses risk; the table shows what each step of aggression buys and costs.

## Results (appended after the run)
Run 2026-11-03 ~16:20 ET as written. Output `research/programs/out/aggressive.txt`.

**Aggression buys a bigger AVERAGE and a worse TYPICAL outcome.** Half edge, per account (mean / median net $, never paid):
- Evaluation size above 3 MNQ makes everything worse (eval 4-6: lower mean AND median, never paid 49-80 %) — the $2,000 trail and the
  50 % consistency rule punish size in the evaluation.
- Funded size is where aggression pays on average: FLEX eval 3 / G2 (plan) +$627 / +$311, never 31 % (2019-24), +$579 / +$361, 24 %
  (2025-26) · G2E1 +$1,204 / +$297, 45 % · +$1,962 / +$325, 32 % · G3E1 +$1,070 / −$181, 52 % · +$2,280 / +$879, 44 % · G4E2 +$1,461 /
  −$181, 66 % · +$2,963 / −$181, 74 %.
- PRO 8/6 (config/lucid50_multi), corrected: +$908 / −$250, never 64 % · +$1,484 / −$250, 59 %.
5 accounts a week apart (total, half edge): plan mean +$3,104 / median +$1,733 / none paid 10 % (2019-24), +$3,165 / +$1,795 / 10 %
(2025-26); G2E1 +$5,797 / +$1,359 / 29 %, +$10,121 / +$1,627 / 24 %; G3E1 +$5,063 / +$673 / 31 %, +$11,623 / +$2,166 / 43 %; G4E2
+$6,862 / −$903 / 53 %, +$17,711 / −$903 / 57 %. Zero-edge controls rise with aggression too (payoff shape). A median of −$181 per account
(or −$903 for five) means MORE THAN HALF the time the fees are simply lost.
