# 2026-11-01 — The take/skip model on EVERY leg of the book (founder: "we need to do more")

Written BEFORE the run. The only lever that raised a leg's expectancy by half today was the take/skip model on the gap retest (+16.1 vs
+10.5 pts/trade on the live-computable feature set, 5/5 gates). The clock to a prop payout is set by $ per session, so the one thing
that can still move it is the same model on the other four legs: eu_close_cont (full history), weak_day_long, pdm_mom / pdm_gap (the
10:00 pair), fr_vwd (5m flag + slope). Each runs `edge_lab meta SPEC --features <live set>` on its full-history spec; the five meta
gates decide (better per trade · beats random skip ≥ 95 % · beats shuffled labels ≥ 95 % · better in ≥ 2 of 3 eras incl. the latest
· higher prop break-even fee). A PASS is exported (`--export`) and goes into the live/paper configs the way the gap retest's did; the
Flex-account simulation is then re-run with the filtered legs. A FAIL leaves that leg as it is. Also run: `edge_lab exits` on
eu_close_cont (thesis exits) — adopted only if its own gates pass.

## Results (scratchpad full/reports/<id>__full__meta_live.md)
ALL FOUR FAIL the gates — the model's lift is specific to the gap retest. eu_close_cont: +14.8 vs +10.2 pts/trade on 392 of 808, but
beats random skipping only 72.7 % and shuffled labels 88 % (both need 95 %) — the improvement is mostly "fewer trades", not information;
weak_day_long: +19.6 vs +19.0, random skip 44 % (nothing to learn — the entry is the whole edge); pdm_mom: takes 96 of 151, +44 vs
+31 but the prop break-even fee FALLS ($11.7k vs $13.7k — the skipped trades were paying) and shuffled labels 88 %; pdm_gap: +24 vs
+19, shuffled 87 %, latest era worse; fr_vwd: worse per trade. Nothing exported; the legs stay unfiltered.
**Exits on eu_close_cont:** FAIL — no exit rule passes; base (stop + 15:55) +7.65 pts/trade is best or equal (the 09:30-open exit +7.80, inside noise); VWAP, stall, trail and level targets all lower.
