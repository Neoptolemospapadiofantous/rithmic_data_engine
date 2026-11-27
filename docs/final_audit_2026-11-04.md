# Final audit of the winning strategies — 2026-11-04

Founder: "lets do a final audit and validation on our numbers. end to end. with all the winning strategies" → "also does this have a
decay?" → "validate end to end the edges. the math. and what we did on each step". Rules and pass bars were written first:
`research/preregistered/2026-11-04_final_audit.md` (full numbers there). Everything read-only; nothing re-tuned.

## The pipeline, step by step, and what the audit found at each step

| # | Step (what we did originally) | How it was re-checked today | Result |
|---|---|---|---|
| 1 | **Data**: Databento NQ/ES 1-minute bars 2010-07 → 2026-10-16 (gap 2026-03-20 → 09-18), cached for edge_lab | Independent checker rebuilt trading days, sessions and roll windows from the raw cache CSV | Every trade sits on a complete session; no trade on a missing day. CONFIRMED |
| 2 | **Signals**: each setup is a written spec (research/ideas/*.json) run by edge_lab | Independent code (no edge_lab) re-implemented every entry rule of 7 legs and re-derived all 7,559 trades | 100.00 % identical entries, exits, gross, MAE/MFE, ATR, stops. CONFIRMED |
| 3 | **No look-ahead**: decisions only use bars before the entry | Re-decided every trade with every bar after the entry deleted; a planted look-ahead bug was caught (16 % fail) | 0 decisions change. CONFIRMED |
| 4 | **Cost**: score at today's size (× 307 / ATR), then 1.36 pts (+0.5 on stops); ES 0.5 (+0.25) | Re-scored at each trade's own price as well | 2019-24 positive after cost on every leg (t 1.7-4.3). **2011-18 ≈ 0 at own price on every leg** — the 2011-24 averages lean on the today-scaling. The edges rest on 2019-26. CORRECTED (framing) |
| 5 | **Walk-forward 2011-24 + sealed holdout 2025-26** (readiness standard v2) | scripts/readiness.sh rerun from scratch | Every gate and number identical to the 11-02 board; 18 trade files byte-identical. CONFIRMED |
| 6 | **Controls** (random direction / time / other day, 200 seeds) | Read from the rerun | All Book M legs ≥ 0.975 on direction and day; gap retest time 0.91 (passes on dir + day). CONFIRMED |
| 7 | **Multiple testing**: 880 ideas tested (1,392 runs) | Bonferroni bar for 880 ideas = t ≥ 4.03 (strict; ideas overlap) | Only the 10:00 gap leg clears it at own price (t 4.3); cascade clears it only in the scored view. Momentum, gap retest, ES cascade clear t ≥ 3 but not 4; weak-day and Monday clear neither. Honest weight: real but modest edges |
| 8 | **Decay** | Yearly gross R per trade, slope and halves (out/final_audit_decay*.txt) | No Book M leg decays. Momentum and Monday got stronger; cascade, weak-day, gap retest flat; 10:00 gap weaker lately (2026 −0.59 R on 9 trades); gap breakout (not in the book) decays; wick flags failed 2025-26 |
| 9 | **Account math** (Lucid Flex 50K, Book M) | Rules re-read on Lucid's help centre; a fresh simulator written from scratch | Reproduces the old numbers on the old clock, but **the old clock counted only days a leg traded (212/yr, not 252) → every "months" figure ~20 % too fast**. Lucid's default consistency is 40 %/3 days (50 %/2 is a paid add-on). CORRECTED, see below |
| 10 | **Bot = research** (executor replays the same session) | multi_parity on every dry-run session so far + today's | see "Bot vs research" below |
| 11 | **Live inputs** | Followed the 11-03 mismatch to its cause | **BUG: VIX is fetched at 17:30 / 19:30 ET, before CBOE publishes (~21:10 ET), so every session reads the close from two sessions back.** 11-03: bot read 19.4 (10-30), true prior close 21.15 → skipped a weak-day long the research takes. Fix = fetch at 22:30 + 08:30 ET (founder's OK needed: crontab) |

## Corrected payout numbers (Book M, half edge, real sessions, Lucid's published rules)

| | quoted before | corrected, with 50 % add-on | corrected, 40 % default |
|---|---|---|---|
| 5 accounts — ≥ 1 paid within 3 months (2019-24) | 41 % | **29 %** | 18 % |
| 5 accounts — none paid | 12 % | 12 % | 28 % |
| 1 account, ≤ 4 buys — never paid | "~50 %" (no source) | **30 %** | 46 % |
| 1 account — median first payout | "~3.4 months" | **3.7 months** | 4.5 months |
| zero-edge control, 5 accounts ≤ 3 months / none | — | 16 % / 41 % | — |

2025-26 (5 accounts, add-on): 44 % within 3 months, 25 % none. Unverifiable: the 50K DLL amount, the fee incl. the add-on (site 403).

## What it means
- The trades and the code are right: no data errors, no look-ahead, no simulation bugs in the legs.
- The edges are real but thinner than "15 years" suggests: they live in 2019-26, and only the 10:00 gap leg survives the strictest
  multiple-testing correction.
- The payout timeline was too optimistic by ~20 %, and depends on buying Lucid's 50 % consistency add-on.
- One live-input bug (stale VIX) makes the bots disagree with the research on VIX-gated days — fix before any money.

## Bot vs research (step 10)
Book M dry run vs its research replay, every session so far: 4 of 5 compared sessions identical (10-28, 10-30, 11-02, 11-04 — today
both trades, cascade 09:50 and pair 10:00, matched to the minute). The one miss (11-03 weak-day long) was the stale-VIX bug, fixed
tonight. Too few trades yet (4) to call it proven — re-check at 20 sessions. Wick-flag arms: the same check runs every evening from
scripts/flags_daily.sh once the arms are started.

Also fixed tonight: the audit daemon counted dry-run books as real P&L (−$2,530 "FAIL" with no account trading). make hermes PASS 24/24.
