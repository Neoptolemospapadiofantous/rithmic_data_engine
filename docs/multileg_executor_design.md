# Multi-leg netting executor — design (2026-11-10)

Founder 2026-11-10: independent legs (flags / weak-day / cascade) on ONE Rithmic account, each leg exactly as if alone, the broker
sees the net. Design by a read-only review of the executor; nothing implemented yet.

## Recommendation
- **New `"engine": "legs"` book config** listing the three UNCHANGED leg configs (config/lucidflex_abk_{flags,weak,cascade}_config.json).
  One process runs **one TrendStrategy + one RiskManager + one OrderManager + one OrbDB (leg label) per leg** — the exact code the
  dry books run today, zero strategy changes. Do NOT extend trend mode `multi` (one shared in_position gate, no wick_flag; rewriting
  its dispatch in a 3,700-line file is riskier).
- **One resting exchange STOP per leg** (not virtual stops + one net stop): each leg's stop closes exactly that leg's quantity, so the
  exchange net always equals the sum of open legs, stops never move (no trail/BE in these legs), and every leg keeps its researched
  stop through a disconnect. Targets stay software (touch → marketable limit), as today. No internal crossing: each leg's orders go
  out as-is (own fills, own commission = the research).
- Leg identity in the basket id / Rithmic user_tag (`MNQ-F-<ms>-<seq>`) so fills, cancels, rejects and restart snapshots route to the leg.
- Reconciler compares the broker net with the SUM of the legs' allowed ranges (partial-fill aware); account-level broker checks
  (tid=451 day P&L, HWM / trailing drawdown, daily loss limit) read the BOOK config and act on all legs.
- Restart v1: flatten everything on restart (as single-leg today). v2 (later): rebuild legs from live_position + snapshot.
- New files: src/execution/leg_book.hpp, legs_config.hpp, tests/execution/test_leg_book.cpp (FakeNetBroker), research/programs/legs_replay.cpp,
  scripts/legs_parity.sh, scripts/legs_shadow_parity.sh. Changes: order_manager.hpp (basket tag, net_range, unwind by fill qty,
  stale-guarded-fill unwind), notification_router.hpp (plan_unwind_legs, leg-aware unowned fills), executor_main.cpp (run over a
  LegBook, N=1 for every existing config), orb_db.hpp (instance lock keyed on account_id), log.hpp (leg tag in every log line).

## Problems found in the current code (fix first — phase 0)
1. **The "account-wide" instance lock is keyed on account_label, not the account** (orb_db.hpp ~1069): two labels on one Rithmic
   account are not excluded and their reconcilers would unwind each other. tradeify + tradeify_handoff share RTG25785042011.
   **All lucidflex/etfeod/abk leg configs point at RTG25785042011 (the Tradeify account) with Tradeify's order_env_prefix** —
   harmless while dry; flipping any of them live would trade Tradeify.
2. A fresh-start restart can cancel protective stops before the broker position (tid=451) is confirmed (defer_snapshot_cancels only on reconnect).
3. "net == 0 means flat" is assumed in several places (snapshot drain of deferred cancels, confirm_exchange_flat, broker_flat_bal) —
   with opposite legs at net 0 this would cancel live stops.
4. net_qty_consistent is exact for LONG/SHORT → a partially filled stop reads as a mismatch.
5. Every OM unwind sends cfg_.qty, not the filled quantity.
6. No account-level guard; tid=451 checks read one config.
7. Dry exits fill at the tick that breached the level, not the stop price (dry books already differ from research this way).
8. The wick_flag "stop entry" is a touch + marketable limit at +4 ticks, not a resting stop entry — keep for parity.
9. run_executor is a ~3,500-line coroutine with no integration tests → leg logic must live in leg_book.hpp to be testable.

## Test plan
1. FakeNetBroker unit tests (partials, rejects, Cancellation Failed + late fill, late server id, duplicate events, disconnect replay,
   restart snapshot); invariants: broker net inside net_range() after every event, exact when settled, no unowned working order;
   opposite legs at net 0 surviving a reconnect; 15:55 triple exit; existing OM tests pass with N=1.
2. Replay parity: legs_replay over the edge_lab cache — each leg's trades IDENTICAL to its single-leg replay.
3. Shadow dry book `nq-executor-local@lucidflex_abknet` beside the three running single-leg books ≥ 10 sessions, 100 % trade match.
4. Live probe outside RTH (Globex evening, route "simulator", never "Rithmic Order Routing"): `--drill legs` — leg F long 1 + leg W
   short 1 → net 0 with two opposite stops working (does Lucid's RMS accept it?), software exits, then kill -9 with both open → restart flatten.

## Effort (honest)
| phase | work | time |
|---|---|---|
| 0 | lock on account_id, fresh-start deferral, unwind by fill qty, partial-aware range | 1-2 days (valuable on its own) |
| 1 | leg_book / legs_config / OM tag + range / log tag / router + FakeNetBroker tests | 4-5 days |
| 2 | run_executor onto LegBook with N=1 compatibility (highest regression risk — every executor runs it) | 6-8 days |
| 3 | replay parity + shadow run | 2-3 days + ≥ 2 weeks calendar |
| 4 | live probe + review | 1-2 days |
| 5 (optional) | restart adoption v2 | 3-5 days |
≈ 3-4 engineering weeks + 2 weeks shadow → realistic go-live for the 3-leg account ≈ mid/late January 2027, not 2026-12-14.
Zero-code alternative: one leg per prop account (each its own drawdown — not the combined economics the research priced).
