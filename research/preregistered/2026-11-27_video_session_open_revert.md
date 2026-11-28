# Video: session-open continuation, then revert to the pre-open price (pre-registered 2026-11-27, before any run)

Founder: "get the transcript and try the ideas on the video" — YouTube -lxNWJGWtbg (Titans Of Tomorrow, prop trader, 20-30 NQ trades a day).
Transcript: research/external/video_2026-11-27_titans_30_trades_transcript.txt.

## What the video says
1. At every session open (08:30 news, 09:30, 14:00, 18:00, 20:00 ET) take ONE continuation trade of the first candle.
2. Then 3-4 trades back toward the "fair price" = the price just before the open (09:29 for New York), entered when price has
   consolidated and breaks structure toward that price, on a 1-minute close; New York only before 11:00.
3. At 11:00 one longer trade held to 14:00 (direction not stated).
4. Stop and target are static amounts, not chart levels ("infinitely better" than a stop past the high). Never move to break-even.

Known before the run (ledger): 08:30 news continuation loses every way and the post-hoc fade failed its holdout (2026-11-02);
Globex / London open ORB breaks and fades lose; "follow the session move" fails controls; lunch moves fail. Expected result: FAIL.

## Data
Hole-filled 1-minute caches (edge_lab_filled), NQ and ES, 2010-07 → 2026-11, ET. Cost $5 a contract = NQ 0.25 pt, ES 0.10 pt, charged in
points on the real trade. ATR = mean RTH range of the 14 sessions before the trading day (18:00 → 17:00). R = the static stop distance.
Periods P1 2010-19, P2 2020-26, L2 2024-11-06 →. Static stop = f × ATR rounded to a tick (min 1 pt), f = 0.05 / 0.10 / 0.20;
target = 1 R or 2 R. Stop checked before the target inside a bar. Entries at the next 1-minute open.

Sessions (open T · last entry · flat): 08:30 · 09:25 · 09:29 | 09:30 · 10:59 · 12:00 | 14:00 · 15:29 · 15:55 | 18:00 · 19:29 · 20:00 |
20:00 · 21:29 · 22:00. Fair price F = last close before T (within 5 min; 18:00 uses the 16:59 close, Sundays excluded).

## A — open continuation
Bar T closes up → long at the open of T+1 (down → short; flat bar → no trade). Static stop / target; flat at T+60 min or the session flat.
30 cells = 5 sessions × 3 stops × 2 targets. PRIMARY: 09:30, stop 0.10 ATR, 1 R.
Also printed: 08:30 only when bar T's range ≥ 0.10 ATR (a news candle).

## B — revert to the pre-open price
From T+10 min: box = the last 10 one-minute bars (all after T), box range ≤ 0.10 ATR, box entirely ≥ 0.10 ATR beyond F
(box low − F ≥ 0.10 ATR for a short). A 1-minute bar closing back through the box edge toward F → enter toward F at the next open.
One position at a time, up to 3 trades a session, flat at the session flat. Same 30 cells. PRIMARY: 09:30, stop 0.10 ATR, 1 R.
Printed without a verdict (09:30 only): box range ≤ 0.15 ATR; extension ≥ 0.20 ATR; chart stop 1 tick past the box's far edge with
1 R / 2 R (the video's "static is better" claim); the primary 2 R cell with the stop moved to entry after +1 R (the "never break even" claim).

## C — the 11:00 trade to 14:00
At the 11:00 open, toward F (09:29 close) when |open − F| ≥ 0.05 ATR; stop 0.20 ATR; flat at the 13:59 close. Cells: no target (PRIMARY), 2 R target.
The opposite direction (with the morning move) is printed.

## Controls
- C1 breakout mirror for B: same box and extension, bar closes through the box edge AWAY from F → trade away from F.
- C2 false opens for A and B: the same rules with T = 07:40, 10:45, 12:30, 19:10, 21:15 (last entry T+89, flat T+120), pooled.

## Verdict, separately for A, B and C on the NQ primary cell — PASS needs all, else FAIL
1. ≥ 150 trades in P1 and in P2.
2. Mean net R > 0 with t ≥ 2 in P1 (one-sided p Holm-adjusted over the idea's NQ cells ≤ 0.05), > 0 with t ≥ 1 in P2, ≥ 0 in L2.
3. A and B: above C2 (2010-26), Welch one-sided p ≤ 0.05; B also above C1 (mean R).
4. ES primary cell: mean net R > 0 in P1 and in P2.
Another cell passing 1-2 is a lead to confirm, not a PASS. A PASS is a paper candidate, not a trade.
The video's prop-account claim (many accounts, static risk) is not tested here: without a positive mean R per trade the account math is the
coin-flip case already in the ledger (prop account math, 2026-10-13).

Program research/programs/video_session_open_revert.py → out/video_session_open_revert.txt. One run (SMOKE=1: trade counts only).
No rule changes after.
