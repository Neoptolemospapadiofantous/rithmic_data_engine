# The 10:00 path-direction trade: does a better entry price help? (pre-registered 2026-11-10)

Founder: "after 10 we wait for direction then enter obviously on a good price if we can". Program research/programs/pd_entry_price.py
→ out/pd_entry_price.txt. Written BEFORE the run; never edited after (dated addenda only).

## The trade (pd_gap_1000, config/paper_fleet.json)
1m bars, data/edge_lab/cache NQ / ES (NY wall clock, bar start). Sessions with a full RTH (09:30-15:59, ≥ 350 bars).
ATR = 14-session mean true range of prior RTH sessions (known before the open). Gap = 09:30 open − prior RTH close; D = sign(gap)
when |gap| ≥ 0.1 ATR, else no trade. At the 10:00 one-minute close (bar starting 09:59): path eff = |close − open| / max(range
09:30-10:00, 1 tick) ≥ 0.55 and (close − open)·D > 0, else no trade. Stop = 0.25 ATR from the entry price, target 2R from the entry
price, flat at the 15:54 bar close, one trade a day.

## Entries (fixed list)
- E0 market at the 10:00 close (base)
- E1 limit at the midpoint of the 09:59 bar ((high + low) / 2)
- E2 limit at RTH VWAP over 09:30-10:00 (typical price × volume)
- E3 limit 0.1 ATR back from the 10:00 close (long: close − 0.1 ATR)
- E4 limit 0.2 ATR back
A limit is live from the 10:00 bar through the 11:29 bar. It fills only when a bar trades THROUGH it by ≥ 1 tick (long: low ≤
limit − 0.25 NQ / 0.25 ES), at the limit price. A limit that is not better than the 10:00 close (E1 / E2 on the wrong side) is
marketable: filled at the 10:00 close like E0. Unfilled = no trade that day (a missed day, $0).
Exits for every entry, conservative: on the fill bar only the stop counts; from the next bar a bar touching both stop and target is
a stop.

## Cost and money
$5/contract round trip = 0.25 pt NQ, 0.10 pt ES, once per trade. $ per 1 contract: NQ $20/pt, ES $50/pt.

## Report
Per entry and period (NQ 2010-19 / 2020-26 / 2025-26, ES 2010-26): signal days, fill rate, R/trade on filled, $/yr including missed
days, and what the missed days made at E0.

## PASS (to replace E0)
$/yr ≥ E0 in all three NQ periods, paired per-signal-day t ≥ 2 in 2010-19 (variant $ incl. 0 on a miss − E0 $), and ES $/yr ≥ E0.
4 variants → ~0.2 false passes by chance.
