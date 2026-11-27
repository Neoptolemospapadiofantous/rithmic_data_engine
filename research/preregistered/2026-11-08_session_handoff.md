# Session hand-off reads for the NY gap-continuation setups (2026-11-08)

Founder: "what else we can analyse on the behaviour of each session to get an edge" → "test all".
Setups judged: arm F flags (1m, 09:30-11:30, gap side, ≤ 2 a day, scratch mg/R2_base_reenter_upto2.csv) and ORB 15 (gap side, midpoint
stop, hold 15:55, out/orb_new_15_hold1555.csv). R = (pts − 0.25) / initial risk. Every read is known at 09:30 ET and signed with the
GAP direction g (+1 gap up, −1 gap down; both setups trade only that side). ATR = edge_lab 14-session ATR (prior sessions).
Overnight (ON) = 18:00 → 09:29; ASIA = 18:00 → 02:59; LONDON = 03:00 → 09:29.
  H1 open_vs_on   = g × (09:30 open − ON midpoint) / (ON range / 2)  (> 1 = the open is already beyond the ON extreme on the gap side)
  H2 london_move  = g × (London close − London open) / ATR            (London went the gap's way)
  H3 ext_age      = minutes from the ON extreme on the gap side to 09:30 (small = the extreme was just made, a fresh push)
     ext_london   = 1 if that extreme was made in London, 0 if in Asia
  H4 room_pd      = g × (prior RTH high (gap up) / low (gap down) − 09:30 open) / ATR  (< 0 = already beyond the prior-day extreme)
     on_used      = ON range / ATR
  H5 asia_range   = Asia range / ATR;  asia_straight = |Asia close − Asia open| / Asia range;  asia_move = g × (Asia close − open) / ATR
Method: tercile cut points from DISCOVERY 2010-07 → 2019-12 (binary reads: the two groups); top vs bottom group mean R (Welch t);
Holm over all reads × 2 setups (20 tests); CONFIRMATION 2020-01 → 2026-11 with frozen cuts. PASS = Holm < 0.05 in discovery AND same
sign with one-sided p < 0.05 in confirmation. Reported also: reads that are same-sign in both periods but miss the bar ("consistent").
Use: a pass becomes a READ on the /flags page (and a candidate size rule), never a filter without a forward record.
