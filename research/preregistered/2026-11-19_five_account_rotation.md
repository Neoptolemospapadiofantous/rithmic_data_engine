# How to rotate five accounts (pre-registered 2026-11-19)

Founder: "lets say I have 5 accounts how would I rotate". Lucid Pro 50K verified rules (everything closes when one account
takes a 5th payout), one evaluation a week, 5 alive at most, pessimistic bound, book N2 = flags $130 + 10:00 $600 + cascade 2
+ gap retest NQ 2 + ES 2 (funded: half), no weak-day long. Cross-account hedging is banned, so every scheme is same-direction.

## Schemes (fixed before the run)
- COPY   every account takes every trade (the baseline).
- SPLIT  accounts alternate two books: odd accounts flags + 10:00, even accounts cascade + gap retests.
- DAYS   funded accounts alternate days (account k trades when session index % 2 == k % 2) at FULL size; evaluations copy.
- HOLD5  copy, but an account with 4 payouts does not take its 5th until every other funded account has ≥ 2 payouts
         (it keeps trading); delays the close-all.
- STOP4  copy, but an account with 4 payouts stops trading and is kept (never takes the 5th; its slot stays occupied).
## Read-out (150 staggered 252-session starts + the full run 2020-26)
Median first payout, share paid within 3 months, months with payouts > fees (all / 2024-26), net $/yr 2020-23 and 2024-26,
12-month net median and its worst tenth.
A scheme "beats COPY" only if net $/yr is higher in BOTH periods and the share of positive months is not lower.
