# Evaluation: flags + the 10:00 momentum trade as ONE bot could trade it (2026-11-30)

Founder 2026-11-30: "add momentum as well" · "to pass" · "2 trades a day max".
2026-11-29_eval_flags_plus_m10.md (near miss, 53 → 56–58 %) let the 10:00 trade run NEXT TO up to two flags (two positions at once,
up to three trades a day). The engine holds one position at a time (its multi mode) and the founder's limit is two trades a day.
This run tests that arrangement before any engine work.

Program research/programs/eval_flags_m10_seq.py → out/eval_flags_m10_seq.txt. Account, flag list, costs, starts and the LIVE check
(52 % / 48 %) as 2026-11-30_eval_entry.md. The 10:00 trade: list hold_m1_1000 (refreshed), entered at the open of the 10:00 bar,
its own stop (`stop_pts`), exit at the list's exit minute or at the pass price, followed on 1-minute bars; MNQ = round(risk ÷
(stop × $2)), 1–40; cost 1.16 pt (+0.25 on a stop). Parity: its replayed mean within 1.0 pt of the list, else INVALID.
One position at a time: the 10:00 trade is taken only when the bot is flat at 10:00 and a trade is left; a flag that appears
while any trade is open is not seen.

Variants: M300-2 / M600-2 = $300 / $600 risk, two trades a day in total (flags and the 10:00 trade share the limit);
M300-3 / M600-3 = the 10:00 trade on top of two flags (three trades a day), for comparison.

Decision rule, fixed before the run: RECOMMENDED only if pass rate ≥ LIVE + 5 points on MAIN and on RECENT, median sessions ≤
LIVE + 5, pass rate ≥ LIVE in at least 4 of the 5 start years 2022–2026 (today's bar; Sunday's run used +3). A pass is a
candidate for the engine build (the flag rule inside the multi mode), not a config change.
