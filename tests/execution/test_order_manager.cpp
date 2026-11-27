/*  ═══════════════════════════════════════════════════════════════════════════
    test_order_manager.cpp — Unit tests for OrderManager

    Standalone: no external test framework, no DB, no Rithmic connection.
    All network calls are replaced by mock lambdas.

    Build (from repo root):
        g++ -std=c++20 -I src/execution -I src/ \
            tests/execution/test_order_manager.cpp \
            src/execution/order_manager.cpp \
            src/execution/risk_manager.cpp \
            -o build/test_order_manager && ./build/test_order_manager

    CMake target suggestion (add to CMakeLists.txt):
        add_executable(test_order_manager
            tests/execution/test_order_manager.cpp
            src/execution/order_manager.cpp
            src/execution/risk_manager.cpp)
        target_include_directories(test_order_manager PRIVATE src/execution src/)
        target_compile_features(test_order_manager PRIVATE cxx_std_20)
        add_test(NAME order_manager_tests COMMAND test_order_manager)

    State machine under test:
        FLAT → PENDING_ENTRY → LONG/SHORT → PENDING_EXIT → FLAT
    ═══════════════════════════════════════════════════════════════════════════ */
#include <iostream>
#include <cassert>
#include <stdexcept>
#include <cmath>
#include <string>
#include <vector>
#include <functional>

#include "../../src/execution/order_manager.hpp"

// ─── Minimal test harness ─────────────────────────────────────────────────────
static int tests_run = 0, tests_failed = 0;

#define TEST(name) void test_##name()
#define RUN(name) do { \
    ++tests_run; \
    try { test_##name(); std::cout << "PASS " #name "\n"; } \
    catch (std::exception& e) { ++tests_failed; std::cout << "FAIL " #name ": " << e.what() << "\n"; } \
} while(0)
#define ASSERT(cond) do { if (!(cond)) throw std::runtime_error("Assert failed: " #cond); } while(0)
#define ASSERT_EQ(a, b) do { if ((a) != (b)) throw std::runtime_error("ASSERT_EQ failed: " #a " != " #b); } while(0)
#define ASSERT_NEAR(a, b, eps) do { if (std::abs((a)-(b)) > (eps)) throw std::runtime_error("ASSERT_NEAR failed: " #a " vs " #b); } while(0)

// ─── Helper: build a minimal OrbConfig for testing ───────────────────────────
// dry_run=false so callbacks are exercised; override in individual tests as needed.
static OrbConfig make_cfg(bool dry_run = false) {
    OrbConfig c;
    c.symbol               = "MNQ";
    c.exchange             = "CME";
    c.qty                  = 1;
    c.sl_points            = 10.0;   // tight SL for easy arithmetic
    c.trail_be_trigger     = 5.0;    // activate trailing at +5 pts MFE
    c.trail_step           = 3.0;    // trail stop 3 pts below current price
    c.trail_be_offset      = 1.0;    // move SL to entry+1 at BE trigger
    c.trail_delay_secs     = 0;      // no delay — activate trailing immediately in tests
    c.point_value          = 2.0;    // MNQ: $2/point
    c.daily_loss_limit     = -5000.0;
    c.trailing_drawdown_cap = 99999.0;
    c.consistency_cap_pct  = 0.99;   // effectively disabled
    c.dry_run              = dry_run;
    return c;
}

// ─── OrderManager fixture ─────────────────────────────────────────────────────
// Bundles OrderManager with its dependencies and mock callbacks.
struct Fixture {
    OrbConfig     cfg;
    RiskManager   risk;
    LatencyLogger lat;
    OrderManager  om;

    // Captured order sends: each element is the basket_id
    std::vector<std::string> sent_baskets;
    // Captured cancel calls
    std::vector<std::string> cancelled_baskets;
    // Captured order sizes (parallel to sent_baskets)
    std::vector<int> sent_qty;
    // Return value for the send callback (simulate send success/failure)
    bool send_ok = true;

    explicit Fixture(bool dry_run = false)
        : Fixture(make_cfg(dry_run)) {}

    explicit Fixture(OrbConfig custom_cfg)
        : cfg(std::move(custom_cfg))
        , risk(cfg, 50000.0)
        , lat()
        , om(cfg, risk, lat)
    {
        om.set_order_callback([this](
                const std::string& basket_id,
                const std::string& /*symbol*/,
                const std::string& /*exchange*/,
                int  qty,
                int  /*order_type*/,
                bool /*is_buy*/,
                double /*price*/,
                const std::string& /*user_tag*/) -> bool {
            sent_baskets.push_back(basket_id);
            sent_qty.push_back(qty);
            return send_ok;
        });

        om.set_cancel_callback([this](const std::string& basket_id) {
            cancelled_baskets.push_back(basket_id);
        });

    }
};

// ─── Helper: complete a full entry fill for a live (non-dry-run) fixture ──────
// After on_signal(), the entry order is in PENDING_ENTRY with a known basket_id.
// We simulate the exchange sending a fill back.
static void sim_entry_fill(Fixture& f, double fill_price) {
    auto snap = f.om.position_snapshot();
    f.om.on_fill_notification(snap.basket_id_entry, fill_price, snap.qty,
                               /*is_entry_fill=*/true);
}

// ─── Helper: complete an exit fill for a live fixture ─────────────────────────
static void sim_exit_fill(Fixture& f, double fill_price) {
    auto snap = f.om.position_snapshot();
    // Use basket_id_exit; if empty, the stop may have been the exit
    std::string basket = snap.basket_id_exit.empty()
                        ? snap.basket_id_stop
                        : snap.basket_id_exit;
    f.om.on_fill_notification(basket, fill_price, snap.qty,
                               /*is_entry_fill=*/false);
}

// ═══════════════════════════════════════════════════════════════════════════════
// Tests
// ═══════════════════════════════════════════════════════════════════════════════

// 1. Initial state is FLAT; is_flat() returns true
TEST(initial_state_is_flat) {
    Fixture f;
    ASSERT(f.om.is_flat());
    ASSERT_EQ(f.om.state(), PosState::FLAT);
}

// 2. on_signal(BUY) when FLAT queues an entry (triggers send callback in live mode)
TEST(buy_signal_when_flat_triggers_send) {
    Fixture f;   // dry_run=false

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");

    // The send callback must have been called exactly once for the entry order
    // (plus possibly a stop order — but stop is only submitted after the fill,
    //  so at PENDING_ENTRY stage only one send should have happened)
    ASSERT(f.sent_baskets.size() >= 1);
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);
    ASSERT(!f.om.is_flat());
}

// 3. on_fill_notification() when entry pending transitions to LONG
TEST(entry_fill_transitions_to_long) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);

    sim_entry_fill(f, 19001.0);

    ASSERT_EQ(f.om.state(), PosState::LONG);
}

// 4. on_fill_notification() records entry price correctly
TEST(entry_fill_records_price) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19002.5);

    auto snap = f.om.position_snapshot();
    ASSERT_NEAR(snap.entry_price,       19002.5, 0.001);
    ASSERT_NEAR(snap.fill_price_actual, 19002.5, 0.001);
}

// 4b. SELL entry fill transitions to SHORT and records entry price
TEST(sell_entry_fill_transitions_to_short) {
    Fixture f;

    f.om.on_signal(OrbSignal::SELL, 18900.0, "orb_breakdown");
    sim_entry_fill(f, 18899.0);

    ASSERT_EQ(f.om.state(), PosState::SHORT);
    auto snap = f.om.position_snapshot();
    ASSERT_NEAR(snap.entry_price, 18899.0, 0.001);
}

// 5. check_trail_and_stop() moves stop when MFE exceeds trail_be_trigger
//    cfg: trail_be_trigger=5.0, trail_be_offset=1.0, trail_delay_secs=0
//    Entry at 19000. After MFE >= 5 pts, SL should move from 18990 to 19001.
TEST(trail_activates_and_moves_stop) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    auto snap_before = f.om.position_snapshot();
    ASSERT_NEAR(snap_before.sl_price, 18990.0, 0.001);   // sl_points=10

    // Price rises 5+ pts above entry (trail_be_trigger=5.0)
    f.om.check_trail_and_stop(19005.5);

    auto snap_after = f.om.position_snapshot();
    ASSERT(snap_after.trailing_active);
    // SL should have moved to at least entry+trail_be_offset (19001)
    ASSERT(snap_after.sl_price > snap_before.sl_price);
    ASSERT(snap_after.sl_price >= 19001.0 - 0.001);
}

// 6. flatten_now() from IN_TRADE (LONG) sends an exit order and moves to PENDING_EXIT
TEST(flatten_now_from_long_sends_exit) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    std::size_t sends_before = f.sent_baskets.size();
    f.om.flatten_now("kill_switch", 19010.0);

    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    // A new exit order should have been sent
    ASSERT(f.sent_baskets.size() > sends_before);
}

// 7. on_signal() when RiskManager is halted does nothing
TEST(signal_rejected_when_risk_halted) {
    Fixture f;

    // Force the risk manager to halt
    f.risk.on_trade_pnl(f.cfg.daily_loss_limit - 1.0);  // breach daily limit
    ASSERT(f.risk.halted());

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");

    // Still flat — no order sent
    ASSERT(f.om.is_flat());
    ASSERT(f.sent_baskets.empty());
}

// 7b. on_signal() is ignored when already in a position (not FLAT)
TEST(signal_ignored_when_not_flat) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    std::size_t sends_before = f.sent_baskets.size();
    f.om.on_signal(OrbSignal::SELL, 19000.0, "orb_signal_2");

    // No additional order should have been sent; state unchanged
    ASSERT_EQ(f.om.state(), PosState::LONG);
    ASSERT_EQ(f.sent_baskets.size(), sends_before);
}

// 8. on_order_rejected() — entry rejection reverts to FLAT
TEST(entry_rejection_reverts_to_flat) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);

    auto snap = f.om.position_snapshot();
    f.om.on_order_rejected(snap.basket_id_entry, "margin_insufficient");

    ASSERT(f.om.is_flat());
    ASSERT_EQ(f.om.state(), PosState::FLAT);
}

// 8b. on_order_rejected() — exit rejection retries up to 3 times (rejected_exit_count_ <= 3),
//     then on the 4th rejection entry_halted_ is set.
//     After halt, on_signal() is blocked even when position is not flat.
//     The entry_halted_ guard fires BEFORE the FLAT check in on_signal().
TEST(exit_rejection_halts_after_three_retries) {
    Fixture f;

    // Get into a LONG position
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Trigger the first exit attempt
    f.om.flatten_now("test_exit", 19005.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);

    // Reject 3 times → rejected_exit_count_ reaches 3; each time retries (count <= 3)
    // and lands back in PENDING_EXIT via initiate_exit_locked.
    for (int i = 0; i < 3; ++i) {
        auto snap = f.om.position_snapshot();
        f.om.on_order_rejected(snap.basket_id_exit, "exchange_reject");
        // Retried → back to PENDING_EXIT each time (since count 1,2,3 all <= 3)
        ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    }

    // 4th rejection: rejected_exit_count_ becomes 4 (> 3) → entry_halted_ = true.
    // State reverts to LONG (initiate_exit_locked is NOT called this time).
    {
        auto snap = f.om.position_snapshot();
        f.om.on_order_rejected(snap.basket_id_exit, "exchange_reject");
    }
    ASSERT_EQ(f.om.state(), PosState::LONG);  // NOT PENDING_EXIT — halt path skips retry

    // entry_halted_ is checked BEFORE the FLAT check in on_signal().
    // So even if we tried a signal now (still LONG), it would be blocked by entry_halted_,
    // not by the FLAT guard. Confirm by recording sends count before and after.
    std::size_t sends_before = f.sent_baskets.size();
    f.om.on_signal(OrbSignal::BUY, 19010.0, "new_signal_post_halt");
    // entry_halted_ fires first → no new order dispatched
    ASSERT_EQ(f.sent_baskets.size(), sends_before);
}

// 9. pop_trade_completed() returns true exactly once after a trade closes,
//    then returns false on the next call
TEST(pop_trade_completed_returns_true_once) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    f.om.flatten_now("test", 19010.0);
    sim_exit_fill(f, 19010.0);

    Position out;
    ASSERT(f.om.pop_trade_completed(out));   // first call: true
    ASSERT(!f.om.pop_trade_completed(out));  // second call: false (flag cleared)
}

// 10. Correct PnL calculation on exit fill (LONG)
//     entry=19000, exit=19010, point_value=2.0, MNQ commission=$0.50/side
//     pnl_points = 10.0
//     pnl_usd    = 10.0 * 2.0 - 2 * 0.50 = 20.0 - 1.0 = 19.0
TEST(pnl_calculation_long_correct) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    f.om.flatten_now("test", 19010.0);
    sim_exit_fill(f, 19010.0);

    Position out;
    ASSERT(f.om.pop_trade_completed(out));

    ASSERT_NEAR(out.pnl_points, 10.0, 0.001);
    ASSERT_NEAR(out.pnl_usd,    19.0, 0.001);   // 10 pts * $2 - $1 round-turn comm
}

// 10b. Correct PnL calculation on exit fill (SHORT — losing trade)
//      entry=19000, exit=19010 (SHORT at 19000, closed higher → loss)
//      pnl_points = 19000 - 19010 = -10.0
//      pnl_usd    = -10.0 * 2.0 - 1.0 (round-turn) = -21.0
TEST(pnl_calculation_short_loss_correct) {
    Fixture f;

    f.om.on_signal(OrbSignal::SELL, 19000.0, "orb_breakdown");
    sim_entry_fill(f, 19000.0);
    f.om.flatten_now("test", 19010.0);
    sim_exit_fill(f, 19010.0);

    Position out;
    ASSERT(f.om.pop_trade_completed(out));

    ASSERT_NEAR(out.pnl_points, -10.0, 0.001);
    ASSERT_NEAR(out.pnl_usd,    -21.0, 0.001);
}

// 11. dry_run mode: on_signal processes entry and immediately self-fills via
//     on_fill_notification_locked (no send callback needed), landing in LONG
TEST(dry_run_auto_fills_on_signal) {
    Fixture f(/*dry_run=*/true);   // no order_cb needed

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");

    // In dry_run the fill is immediate inside send_market_order
    ASSERT_EQ(f.om.state(), PosState::LONG);
    auto snap = f.om.position_snapshot();
    ASSERT_NEAR(snap.entry_price, 19000.0, 0.001);
    // No real network send in dry_run
    ASSERT(f.sent_baskets.empty());
}

// 12. flatten_now() when already FLAT is a no-op (no crash, state stays FLAT)
TEST(flatten_now_when_already_flat_is_noop) {
    Fixture f;
    ASSERT(f.om.is_flat());

    f.om.flatten_now("spurious_eod", 19000.0);

    ASSERT(f.om.is_flat());
    ASSERT(f.sent_baskets.empty());
}

// 13. flatten_now() when PENDING_ENTRY cancels the entry and reverts to FLAT
TEST(flatten_now_cancels_pending_entry) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);

    f.om.flatten_now("eod_flatten", 0.0);

    ASSERT(f.om.is_flat());
    // The cancel callback should have been called
    ASSERT(!f.cancelled_baskets.empty());
}

// 14. Software SL fallback: when no exchange stop is active (basket_id_stop empty),
//     check_trail_and_stop() exits immediately if price crosses the SL
TEST(software_sl_fires_when_no_exchange_stop) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    // Manually verify exchange stop was set (send count increased after fill)
    auto snap = f.om.position_snapshot();
    ASSERT(!snap.basket_id_stop.empty());  // exchange stop was submitted

    // Simulate stop rejection — clears basket_id_stop so software SL activates
    f.om.on_order_rejected(snap.basket_id_stop, "stop_order_rejected");
    auto snap2 = f.om.position_snapshot();
    ASSERT(snap2.basket_id_stop.empty());  // software SL now active

    // Price drops below SL (entry=19000, sl_points=10 → sl=18990)
    std::size_t sends_before = f.sent_baskets.size();
    f.om.check_trail_and_stop(18989.0);  // below SL

    // Should have transitioned to PENDING_EXIT and sent an exit order
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    ASSERT(f.sent_baskets.size() > sends_before);
}

// 15. MFE and MAE are tracked correctly by check_trail_and_stop
TEST(mfe_and_mae_tracked_correctly) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    // Price moves in favour then against
    f.om.check_trail_and_stop(19004.0);   // +4 pts above entry → mfe=4
    f.om.check_trail_and_stop(18997.0);   // -3 pts below entry → mae=3

    auto snap = f.om.position_snapshot();
    ASSERT_NEAR(snap.mfe, 4.0, 0.001);
    ASSERT_NEAR(snap.mae, 3.0, 0.001);
}

// 16. unknown_exit_cancels_stop: a fill arriving with an unrecognised basket_id
//     (neither entry nor stop) while LONG triggers exit_reason="unknown_exit",
//     causes the stop basket to be cancelled, and leaves the position FLAT.
TEST(unknown_exit_cancels_stop) {
    Fixture f;

    // Get into LONG with an active exchange stop
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    auto snap = f.om.position_snapshot();
    ASSERT(!snap.basket_id_stop.empty());   // exchange stop was submitted after entry fill

    std::string stop_basket = snap.basket_id_stop;

    // Simulate a fill arriving with a completely unknown basket_id (not entry, not stop)
    // This represents an exchange fill for a basket we don't recognise.
    f.om.on_fill_notification("UNKNOWN-BASKET-999", 18995.0, 1, /*is_entry_fill=*/false);

    // exit_reason should be "unknown_exit" (basket didn't match basket_id_stop)
    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    ASSERT_EQ(out.exit_reason, std::string("unknown_exit"));

    // The stop basket should have been cancelled (basket_id_stop != fill basket_id)
    bool stop_cancelled = false;
    for (const auto& b : f.cancelled_baskets) {
        if (b == stop_basket) { stop_cancelled = true; break; }
    }
    ASSERT(stop_cancelled);

    // Position must be FLAT after the unknown fill resolved
    ASSERT(f.om.is_flat());
}

// 17. all_exit_paths_cancel_stop: exchange_stop, stop_loss_timeout, and unknown_exit
//     all result in at least one cancel call for the stop basket.
TEST(all_exit_paths_cancel_stop) {
    // ── Path A: exchange_stop ──────────────────────────────────────────────────
    // The stop basket itself fills → cancel_stop_locked is NOT called (basket matches),
    // but the stop basket is no longer relevant. What matters for exchange_stop is that
    // when the stop fills, any OTHER pending stop is cancelled. Here we verify the
    // basic path: stop basket fills → position goes FLAT without extra cancel needed.
    // We confirm cancelled_baskets is empty (no extra cancel sent for a clean stop fill).
    {
        Fixture f;
        f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
        sim_entry_fill(f, 19000.0);
        ASSERT_EQ(f.om.state(), PosState::LONG);

        auto snap = f.om.position_snapshot();
        std::string stop_basket = snap.basket_id_stop;
        ASSERT(!stop_basket.empty());

        // Fill arrives for the stop basket itself → exchange_stop path
        f.om.on_fill_notification(stop_basket, 18990.0, 1, /*is_entry_fill=*/false);

        Position out;
        ASSERT(f.om.pop_trade_completed(out));
        ASSERT_EQ(out.exit_reason, std::string("exchange_stop"));
        ASSERT(f.om.is_flat());
        // No cancel should have been sent (the stop itself was the filler)
        ASSERT(f.cancelled_baskets.empty());
    }

    // ── Path B: stop_loss_timeout ──────────────────────────────────────────────
    // Exchange stop active but unresponsive → software SL timeout fires initiate_exit_locked,
    // which calls cancel_stop_locked → cancel_cb_ is triggered for the stop basket.
    {
        Fixture f;
        // Override kSLFireTimeoutMs by forcing the timeout path:
        // We can't change the constant, but we can advance time by calling
        // check_trail_and_stop twice. The first call starts the breach timer;
        // since kSLFireTimeoutMs=3000ms we cannot fast-forward real time in a unit test.
        // Instead we simulate the timeout path by rejecting the stop (software SL tier 1)
        // and verifying a cancel was issued for the stop basket before it was cleared.
        f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
        sim_entry_fill(f, 19000.0);
        ASSERT_EQ(f.om.state(), PosState::LONG);

        auto snap = f.om.position_snapshot();
        std::string stop_basket = snap.basket_id_stop;
        ASSERT(!stop_basket.empty());

        // Use flatten_now with reason "stop_loss_timeout" to exercise the cancel path
        // directly: initiate_exit_locked calls cancel_stop_locked before sending exit.
        f.om.flatten_now("stop_loss_timeout", 18989.0);

        // cancel_cb_ should have been called for the stop basket
        bool stop_cancelled = false;
        for (const auto& b : f.cancelled_baskets) {
            if (b == stop_basket) { stop_cancelled = true; break; }
        }
        ASSERT(stop_cancelled);
        ASSERT(!f.cancelled_baskets.empty());
    }

    // ── Path C: unknown_exit ───────────────────────────────────────────────────
    // Fill arrives with unrecognised basket_id → cancel_stop_locked fires for stop basket.
    {
        Fixture f;
        f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
        sim_entry_fill(f, 19000.0);
        ASSERT_EQ(f.om.state(), PosState::LONG);

        auto snap = f.om.position_snapshot();
        std::string stop_basket = snap.basket_id_stop;
        ASSERT(!stop_basket.empty());

        f.om.on_fill_notification("UNKNOWN-BASKET-42", 18995.0, 1, /*is_entry_fill=*/false);

        bool stop_cancelled = false;
        for (const auto& b : f.cancelled_baskets) {
            if (b == stop_basket) { stop_cancelled = true; break; }
        }
        ASSERT(stop_cancelled);
        ASSERT(!f.cancelled_baskets.empty());
    }
}

// 18. seed_cancelled_stops() populates the unconfirmed-cancel guard
TEST(seed_cancelled_stops_populates_guard) {
    Fixture f;

    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 0);

    f.om.seed_cancelled_stops("BASKET-RESTART-1", /*was_buy=*/true);
    f.om.seed_cancelled_stops("BASKET-RESTART-2", /*was_buy=*/false);

    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 2);
}

// 19. on_cancel_confirmed() removes the basket from the unconfirmed-cancel guard
//     and fires cancel_remove_cb_ exactly once for that basket
TEST(on_cancel_confirmed_removes_from_guard) {
    Fixture f;

    std::vector<std::string> removed;
    f.om.set_cancel_persist_callbacks(
        [](const std::string&, bool) {},          // persist: no-op
        [&removed](const std::string& id) { removed.push_back(id); }  // remove
    );

    f.om.seed_cancelled_stops("BASKET-A", true);
    f.om.seed_cancelled_stops("BASKET-B", false);
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 2);

    f.om.on_cancel_confirmed("BASKET-A");

    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 1);
    ASSERT_EQ(removed.size(), std::size_t(1));
    ASSERT_EQ(removed[0], std::string("BASKET-A"));

    // BASKET-B still in guard
    f.om.on_cancel_confirmed("BASKET-B");
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 0);
}

// 20. recancel_pending_stops() re-fires cancel_cb_ for every unconfirmed stop
TEST(recancel_pending_stops_resends_cancels) {
    Fixture f;

    f.om.seed_cancelled_stops("STOP-OLD-1", true);
    f.om.seed_cancelled_stops("STOP-OLD-2", false);

    f.cancelled_baskets.clear();  // reset capture from seed (seed doesn't call cancel_cb_)
    ASSERT(f.cancelled_baskets.empty());

    f.om.recancel_pending_stops();

    // cancel_cb_ must have been called once per pending stop
    ASSERT_EQ(f.cancelled_baskets.size(), std::size_t(2));
    bool found1 = false, found2 = false;
    for (const auto& b : f.cancelled_baskets) {
        if (b == "STOP-OLD-1") found1 = true;
        if (b == "STOP-OLD-2") found2 = true;
    }
    ASSERT(found1);
    ASSERT(found2);

    // Guard still intact after recancel (stops not yet confirmed)
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 2);
}

// 21. on_cancel_confirmed_by_server_basket clears guard for external cancellations
// RTrader cancellations arrive as cancel ACKs with empty user_tag; we resolve
// the client basket via the server_basket → client_basket reverse map.
TEST(on_cancel_confirmed_by_server_basket_resolves_external_cancel) {
    Fixture f;
    std::vector<std::string> removed;
    f.om.set_cancel_persist_callbacks(
        [](const std::string&, bool) {},
        [&removed](const std::string& id) { removed.push_back(id); }
    );

    // Get into LONG so a stop basket exists
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    auto snap = f.om.position_snapshot();
    const std::string stop_basket = snap.basket_id_stop;
    ASSERT(!stop_basket.empty());

    // Register the exchange-assigned server basket_id (arrives via tid=351 NEW notification)
    f.om.set_stop_server_basket("SERVER-12345");

    // flatten_now triggers cancel_stop_locked which:
    //   - adds stop_basket to cancelled_stops_
    //   - saves server_to_client_cancelled_["SERVER-12345"] = stop_basket
    f.om.flatten_now("stop_loss_timeout", 18989.0);

    // Guard should now have exactly one pending cancelled stop
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 1);
    ASSERT(removed.empty());

    // Simulate external cancel ACK with empty user_tag — resolved via server basket
    f.om.on_cancel_confirmed_by_server_basket("SERVER-12345");

    // Guard should be cleared and cancel_remove_cb_ should have fired
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 0);
    ASSERT_EQ(removed.size(), std::size_t(1));
    ASSERT_EQ(removed[0], stop_basket);

    // Calling again with the same server basket is a no-op (already resolved)
    f.om.on_cancel_confirmed_by_server_basket("SERVER-12345");
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 0);
}

// ─────────────────────────────────────────────────────────────────────────────
// Ghost-fill recovery tests
// Scenario: stale stop from a prior session fires after executor restarts.
// ─────────────────────────────────────────────────────────────────────────────

// 22. Unknown fill while FLAT sets ghost_halted_, blocking new signals.
TEST(ghost_fill_halts_entries) {
    Fixture f;
    ASSERT(f.om.is_flat());
    ASSERT(!f.om.is_entry_halted());

    // Exchange delivers fill for a basket we've never seen (stale stop from prior session)
    f.om.on_fill_notification("STALE-STOP-PRIOR-SESSION", 19000.0, 1, /*is_entry=*/false);

    ASSERT(f.om.is_flat());
    ASSERT(f.om.is_entry_halted());  // ghost_halted_ set

    // Signal must be rejected while halted
    size_t before = f.sent_baskets.size();
    f.om.on_signal(OrbSignal::BUY, 19100.0, "orb_breakout");
    ASSERT_EQ(f.sent_baskets.size(), before);
    ASSERT(f.om.is_flat());
}

// 23. confirm_exchange_flat() clears ghost_halted_ and re-enables entries.
//     Simulates the tid=451 snapshot arriving after operator closes via RTrader.
TEST(confirm_exchange_flat_clears_ghost_halt) {
    Fixture f;

    f.om.on_fill_notification("GHOST-BASKET", 19000.0, 1, /*is_entry=*/false);
    ASSERT(f.om.is_entry_halted());

    // tid=451 fires with net_qty=0 — exchange confirmed flat
    f.om.confirm_exchange_flat();
    ASSERT(!f.om.is_entry_halted());

    // Entries should now be unblocked
    f.om.on_signal(OrbSignal::BUY, 19100.0, "orb_breakout");
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);
}

// 24. A second unknown fill while ghost_halted_ is MANUAL-CLOSE-DETECTED —
//     it must NOT escalate, must NOT send anything, and halt must stay active.
TEST(second_fill_while_ghost_halted_is_manual_not_ghost) {
    Fixture f;

    // First ghost fill
    f.om.on_fill_notification("STALE-STOP", 19000.0, 1, /*is_entry=*/false);
    ASSERT(f.om.is_entry_halted());

    size_t cancels_before = f.cancelled_baskets.size();
    size_t sends_before   = f.sent_baskets.size();

    // Second unknown fill (operator closed via RTrader) — should send nothing
    f.om.on_fill_notification("RTRADER-CLOSE", 19010.0, 1, /*is_entry=*/false);

    ASSERT_EQ(f.cancelled_baskets.size(), cancels_before);
    ASSERT_EQ(f.sent_baskets.size(), sends_before);
    ASSERT(f.om.is_entry_halted());  // still halted — tid=451 needed to clear
    ASSERT(f.om.is_flat());
}

// 25. register_unwind_basket(): fill for a registered basket is UNWIND-FILL,
//     not GHOST-FILL, and does not set ghost_halted_.
TEST(register_unwind_basket_fill_not_ghost) {
    Fixture f;
    ASSERT(!f.om.is_entry_halted());

    f.om.register_unwind_basket("STARTUP-RECON-UNWIND-1");

    size_t sends_before = f.sent_baskets.size();
    f.om.on_fill_notification("STARTUP-RECON-UNWIND-1", 19000.0, 1, /*is_entry=*/false);

    ASSERT(!f.om.is_entry_halted());          // no halt — recognised as tracked unwind
    ASSERT_EQ(f.sent_baskets.size(), sends_before);  // no extra order sent
    ASSERT(f.om.is_flat());
}

// 26. register_unwind_basket(): when ghost_halted_ is set, a registered-unwind
//     fill clears ghost_halted_ automatically.
TEST(register_unwind_basket_clears_ghost_halt) {
    Fixture f;

    // Ghost fill from a stale stop
    f.om.on_fill_notification("STALE-STOP-PRIOR", 19000.0, 1, /*is_entry=*/false);
    ASSERT(f.om.is_entry_halted());

    // Startup-recon sends a market unwind and registers it
    f.om.register_unwind_basket("MNQ-startup-recon-1234567890");

    // Unwind fills — halt should clear
    f.om.on_fill_notification("MNQ-startup-recon-1234567890", 19005.0, 1, /*is_entry=*/false);

    ASSERT(!f.om.is_entry_halted());
    ASSERT(f.om.is_flat());
}

// 27. Full stale-stop recovery flow:
//     stale stop fires → halt → register unwind → unwind fills → halt cleared → entries re-enabled.
TEST(stale_stop_full_recovery_flow) {
    Fixture f;

    // Prior-session stop fires while we think we're flat
    f.om.on_fill_notification("OLD-SESSION-STOP", 19000.0, 1, /*is_entry=*/false);
    ASSERT(f.om.is_entry_halted());

    // Signal rejected while halted
    size_t sends = f.sent_baskets.size();
    f.om.on_signal(OrbSignal::BUY, 19100.0, "orb_breakout");
    ASSERT_EQ(f.sent_baskets.size(), sends);

    // Startup-recon registers and dispatches unwind
    f.om.register_unwind_basket("RECON-UNWIND-XYZ");

    // Operator also closes via RTrader — second unknown fill while halted
    f.om.on_fill_notification("RTRADER-MKT-CLOSE", 19002.0, 1, /*is_entry=*/false);
    ASSERT(f.om.is_entry_halted());  // still halted (unwind not yet filled)

    // Unwind fills — halt cleared
    f.om.on_fill_notification("RECON-UNWIND-XYZ", 19003.0, 1, /*is_entry=*/false);
    ASSERT(!f.om.is_entry_halted());

    // New entries are now allowed
    f.om.on_signal(OrbSignal::BUY, 19200.0, "orb_breakout");
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);
}

// 28. confirm_exchange_flat() must NOT clear entry_halted_ (exit-rejection halt).
//     The two halts are independent — ghost flat-confirm only clears ghost halt.
TEST(exit_rejection_halt_not_cleared_by_exchange_flat) {
    Fixture f;

    // Get into LONG and trigger entry_halted_ via 4 market-exit rejections
    // (mirrors exit_rejection_halts_after_three_retries pattern)
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    f.om.flatten_now("test_exit", 19005.0);
    for (int i = 0; i < 3; ++i) {
        auto snap = f.om.position_snapshot();
        f.om.on_order_rejected(snap.basket_id_exit, "test_reject");
    }
    {
        auto snap = f.om.position_snapshot();
        f.om.on_order_rejected(snap.basket_id_exit, "test_reject");
    }
    ASSERT(f.om.is_entry_halted());

    // tid=451 flat confirm must NOT clear the exit-rejection halt
    f.om.confirm_exchange_flat();
    ASSERT(f.om.is_entry_halted());  // still halted — only successful exit fill clears it

    // Signal still blocked
    size_t sends_before = f.sent_baskets.size();
    f.om.on_signal(OrbSignal::BUY, 19100.0, "orb_breakout");
    ASSERT_EQ(f.sent_baskets.size(), sends_before);
}

// 29. Tier-2 software SL fires on the second below-SL tick when sl_fire_timeout_ms=0.
//     First tick starts the breach timer; second tick (breach_ms >= 0) triggers the exit.
TEST(sl_tier2_fires_after_breach_timeout) {
    OrbConfig cfg = make_cfg(false);
    cfg.sl_fire_timeout_ms = 0;  // fires as soon as breach_ms >= 0 (next tick)
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    // Verify exchange stop is active (basket_id_stop non-empty)
    ASSERT(!f.om.position_snapshot().basket_id_stop.empty());

    // First tick below SL — starts breach timer, does NOT fire yet
    f.om.check_trail_and_stop(18989.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Second tick below SL — breach_ms >= 0 → software SL fires
    std::size_t sends_before = f.sent_baskets.size();
    f.om.check_trail_and_stop(18989.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    ASSERT(f.sent_baskets.size() > sends_before);
}

// 30. Tier-2 breach timer resets when price recovers above SL.
//     After recovery the "first tick below SL" logic restarts from scratch.
TEST(sl_tier2_resets_on_price_recovery) {
    OrbConfig cfg = make_cfg(false);
    cfg.sl_fire_timeout_ms = 0;
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    f.om.check_trail_and_stop(18989.0);  // start timer
    ASSERT_EQ(f.om.state(), PosState::LONG);

    f.om.check_trail_and_stop(18995.0);  // price recovered — timer cleared
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // One more tick below SL — timer set again (first call after reset), no fire
    f.om.check_trail_and_stop(18989.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);  // timer just restarted, not yet fired
}

// 31. BE trigger fires cancel+resubmit of the exchange stop.
//     Entry at 19000; trail_be_trigger=5, trail_be_offset=1, trail_step=3, trail_delay_secs=0.
//     At price=19005.5: MFE=5.5 >= trigger → BE fires, SL moves up, trail also moves SL.
TEST(trail_be_triggers_cancel_resubmit) {
    Fixture f;  // dry_run=false; trail_delay_secs=0

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    // After fill: entry + stop submitted → sent_baskets.size() == 2
    ASSERT_EQ(f.sent_baskets.size(), (std::size_t)2);
    ASSERT(f.cancelled_baskets.empty());

    f.om.check_trail_and_stop(19005.5);  // MFE=5.5 → BE triggers, trail activates
    // Old stop cancelled, new stop submitted
    ASSERT(!f.cancelled_baskets.empty());  // cancel was sent
    ASSERT(f.sent_baskets.size() > 2);    // new stop submitted
}

// 32. Trail suppression: small SL move (< trail_step) does NOT trigger cancel+resubmit.
TEST(trail_suppression_prevents_rapid_resubmit) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    f.om.check_trail_and_stop(19005.5);  // BE triggers; trail: SL → 19002.5
    std::size_t cancels_after_first = f.cancelled_baskets.size();
    std::size_t sends_after_first   = f.sent_baskets.size();

    // Small price move: trail_sl = 19006.0 - 3.0 = 19003.0
    // |19003.0 - last_exchange_sl| < trail_step=3 → suppressed
    f.om.check_trail_and_stop(19006.0);
    ASSERT_EQ(f.cancelled_baskets.size(), cancels_after_first);  // no new cancel
    ASSERT_EQ(f.sent_baskets.size(),      sends_after_first);    // no new send
}

// 33. BE fires with retraced price (trail_be_offset > trail_be_trigger):
//     be_sl=entry+2 is above current_price=entry+0.6 when BE triggers.
//     Correct behaviour: on tick 1, stop is cancel+resubmitted at be_sl (no immediate
//     market exit at current_price). On tick 2, stop_resubmit_pending_ fires the
//     immediate software SL because the new stop is in-flight and price is below it.
TEST(be_retraced_price_uses_breach_not_market_exit) {
    OrbConfig cfg = make_cfg(false);
    cfg.trail_be_trigger   = 0.5;
    cfg.trail_be_offset    = 2.0;  // be_sl = entry+2 > trigger price entry+0.5
    cfg.trail_delay_secs   = 300;
    cfg.sl_fire_timeout_ms = 3000;  // timeout irrelevant — resubmit path fires first
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    // Tick 1: BE fires (mfe=0.6 >= 0.5); be_sl=19002 > current 19000.6 → stop
    // cancel+resubmitted. No immediate market exit on THIS tick — sl_breached was
    // computed against the OLD sl (18990) before BE updated it.
    std::size_t sends_after_entry = f.sent_baskets.size();
    f.om.check_trail_and_stop(19000.6);
    ASSERT_EQ(f.om.state(), PosState::LONG);
    ASSERT(f.sent_baskets.size() > sends_after_entry);  // stop cancel+resubmit to be_sl

    // Tick 2: price still below be_sl=19002; stop_resubmit_pending_=true (stop in-flight)
    // → immediate software SL fires rather than risk a delayed exchange fill.
    std::size_t sends_before = f.sent_baskets.size();
    f.om.check_trail_and_stop(19000.6);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    ASSERT(f.sent_baskets.size() > sends_before);
}

// 34. flatten_now() when PENDING_EXIT logs and returns — no duplicate exit order sent.
TEST(eod_flatten_during_pending_exit_is_noop) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    f.om.flatten_now("eod", 19010.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);

    std::size_t sends_before = f.sent_baskets.size();
    f.om.flatten_now("eod_second_call", 19010.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);  // state unchanged
    ASSERT_EQ(f.sent_baskets.size(), sends_before);    // no second exit order
}

// 35. BE fires at entry+trigger, but trail_be_offset > trail_be_trigger so be_sl is
//     ABOVE current price. On tick 1 the stop is cancel+resubmitted at be_sl; state
//     stays LONG (sl_breached was computed against the OLD sl before BE updated it).
//     On tick 2, stop_resubmit_pending_=true fires the immediate software SL because
//     the new stop is in-flight and price is already below it.
TEST(be_trigger_below_be_sl_no_immediate_exit) {
    OrbConfig cfg = make_cfg(false);
    cfg.trail_be_trigger   = 3.0;
    cfg.trail_be_offset    = 5.0;  // be_sl = entry+5 — above trigger price of entry+3
    cfg.sl_fire_timeout_ms = 3000; // timeout irrelevant — resubmit path fires first
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    // Tick 1: BE fires (mfe=3.0), be_sl=19005 > current_price=19003.
    // sl_breached was evaluated against OLD sl=18990 → false → state stays LONG.
    // Stop cancel+resubmit happens; stop_resubmit_pending_=true.
    f.om.check_trail_and_stop(19003.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Tick 2: price still below be_sl=19005; stop_resubmit_pending_=true (stop in-flight)
    // → immediate software SL fires — no 3000ms wait needed.
    std::size_t sends_before = f.sent_baskets.size();
    f.om.check_trail_and_stop(19003.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    ASSERT(f.sent_baskets.size() > sends_before);
}

// 36. Stop-resubmit race: BE fires (cancel+resubmit in progress) and price immediately
//     breaches the new stop. Software SL fires at once — no 3000ms wait — preventing
//     a delayed exchange fill at a far worse price.
TEST(stop_resubmit_race_fires_immediate_software_sl) {
    OrbConfig cfg = make_cfg(false);
    cfg.trail_be_trigger   = 3.0;
    cfg.trail_be_offset    = 1.0;
    cfg.sl_fire_timeout_ms = 3000;  // normal timeout — should NOT be needed
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    // BE fires at entry+3: stop cancel+resubmit sent, stop_resubmit_pending_=true
    f.om.check_trail_and_stop(19003.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Price immediately drops below new be_sl=19001 (resubmit window still open).
    // Must fire software SL at once, NOT wait 3000ms.
    std::size_t sends_before = f.sent_baskets.size();
    f.om.check_trail_and_stop(19000.5);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);   // immediate exit
    ASSERT(f.sent_baskets.size() > sends_before);       // market order sent
}

// ═══════════════════════════════════════════════════════════════════════════════
// New tests (Task audit: stop/cancel lifecycle)
// ═══════════════════════════════════════════════════════════════════════════════

// 41. cancel_uses_server_basket_id_when_mapped:
//     When set_stop_server_basket() is called before a BE/trail cancel, the cancel
//     request must be sent with the server basket ID (not the client basket ID).
//     server_to_client_cancelled_ must have the server→client mapping afterwards.
TEST(cancel_uses_server_basket_id_when_mapped) {
    Fixture f;

    // Enter LONG and sim entry fill (non-dry-run, so exchange stop is submitted)
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Capture the client stop basket ID assigned by OrderManager
    auto snap = f.om.position_snapshot();
    const std::string client_stop = snap.basket_id_stop;
    ASSERT(!client_stop.empty());

    // Exchange sends tid=351 notification: here is the server-assigned basket ID
    f.om.set_stop_server_basket("SERVER-999");

    // Trigger a BE stop update: price moves 5+ pts above entry (trail_be_trigger=5.0)
    // This will call update_stop_order_locked → cancel_stop_locked → cancel_cb_
    f.cancelled_baskets.clear();  // reset (may contain earlier items)
    f.om.check_trail_and_stop(19005.5);

    // The cancel callback must have been called with "SERVER-999", NOT client_stop
    bool server_cancel_sent = false;
    bool client_cancel_sent = false;
    for (const auto& b : f.cancelled_baskets) {
        if (b == "SERVER-999")  server_cancel_sent = true;
        if (b == client_stop)   client_cancel_sent = true;
    }
    ASSERT(server_cancel_sent);
    ASSERT(!client_cancel_sent);  // client ID must NOT have been sent

    // server_to_client_cancelled_ must have the mapping: re-sending cancels should
    // use "SERVER-999" (not the client basket ID).
    // Verify by calling recancel_pending_stops() and checking that "SERVER-999" is re-sent.
    f.cancelled_baskets.clear();
    f.om.recancel_pending_stops();
    bool server_recancel = false;
    for (const auto& b : f.cancelled_baskets) {
        if (b == "SERVER-999") server_recancel = true;
        // client_stop must NOT appear (covered by server ID in reverse map)
        ASSERT(b != client_stop);
    }
    ASSERT(server_recancel);
}

// 42. recancel_window_uses_server_ids_after_trade_close:
//     After a trade closes (exit fill), cancelled_stops_ is purged but
//     server_to_client_cancelled_ persists (cleared only on cancel ACK, not at window expiry).
//     recancel_pending_stops() must re-send via server IDs both during and after the window.
//     clear_post_close_recancels() only clears last_stop_for_unwind_ (ghost-fill guard).
TEST(recancel_window_uses_server_ids_after_trade_close) {
    Fixture f;

    // Build up: LONG → entry fill → set server stop ID → trigger BE (cancel+resubmit)
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Map server basket for the initial stop
    f.om.set_stop_server_basket("SERVER-BE-1");

    // Trigger BE (fires cancel+resubmit of the stop → adds SERVER-BE-1 to reverse map)
    f.om.check_trail_and_stop(19005.5);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Trail-cancel ACK arrives for the old stop (SERVER-BE-1 confirmed dead)
    f.om.on_cancel_confirmed_by_server_basket("SERVER-BE-1");

    // A new stop was submitted after BE; map its server basket
    auto snap_after_be = f.om.position_snapshot();
    const std::string new_stop = snap_after_be.basket_id_stop;
    ASSERT(!new_stop.empty());
    f.om.set_stop_server_basket("SERVER-BE-2");

    // Now initiate exit (sets last_stop_for_unwind_ = new_stop, adds to cancelled_stops_,
    // maps SERVER-BE-2 → new_stop in server_to_client_cancelled_)
    f.om.flatten_now("eod", 19006.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);

    // Simulate exit fill — trade closes; cancelled_stops_ is purged but
    // server_to_client_cancelled_ survives
    sim_exit_fill(f, 19006.0);
    ASSERT(f.om.is_flat());

    // recancel_pending_stops() should re-send via server IDs, not client IDs
    f.cancelled_baskets.clear();
    f.om.recancel_pending_stops();
    // At minimum SERVER-BE-2 (new stop before exit) should be re-sent
    bool server_recancel = false;
    for (const auto& b : f.cancelled_baskets) {
        if (b == "SERVER-BE-2") { server_recancel = true; break; }
    }
    ASSERT(server_recancel);

    // clear_post_close_recancels() clears last_stop_for_unwind_ but preserves server IDs
    f.om.clear_post_close_recancels();

    // Background retry still fires via server IDs after window expiry
    f.cancelled_baskets.clear();
    f.om.recancel_pending_stops();
    bool still_recancels_server = false;
    for (const auto& b : f.cancelled_baskets)
        if (b == "SERVER-BE-2") { still_recancels_server = true; break; }
    ASSERT(still_recancels_server);

    // Once the cancel ACK arrives the entry is removed and recancel sends nothing
    f.om.on_cancel_confirmed_by_server_basket("SERVER-BE-2");
    f.cancelled_baskets.clear();
    f.om.recancel_pending_stops();
    ASSERT(f.cancelled_baskets.empty());
}

// 43. stale_stop_detected_after_trade_close_via_last_stop_for_unwind:
//     last_stop_for_unwind_ is set when the exit-initiating cancel fires and is NOT
//     cleared at trade close. If that stop fires late (while state=FLAT), the
//     STALE-STOP-FILL path must fire, sending an unwind order.
//     clear_post_close_recancels() must then clear last_stop_for_unwind_.
TEST(stale_stop_detected_after_trade_close_via_last_stop_for_unwind) {
    Fixture f;

    // Enter LONG, fill entry, map server stop basket
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Capture the client stop basket (this will become last_stop_for_unwind_)
    auto snap = f.om.position_snapshot();
    const std::string original_stop_basket = snap.basket_id_stop;
    ASSERT(!original_stop_basket.empty());

    // Optionally map a server basket (doesn't affect last_stop_for_unwind_ value)
    f.om.set_stop_server_basket("SERVER-STALE-1");

    // Initiate exit via flatten_now — this calls cancel_stop_locked which sets
    // last_stop_for_unwind_ = original_stop_basket
    f.om.flatten_now("eod", 19005.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);

    // Simulate exit fill — trade closes, state = FLAT
    // last_stop_for_unwind_ = original_stop_basket (NOT cleared here by design)
    sim_exit_fill(f, 19005.0);
    ASSERT(f.om.is_flat());

    // Stale stop fires: exchange delivers fill for the old stop basket
    // while state is FLAT. This must hit the STALE-STOP-FILL path and send an unwind.
    std::size_t sends_before = f.sent_baskets.size();
    f.om.on_fill_notification(original_stop_basket, 18995.0, 1, /*is_entry_fill=*/false);

    // An unwind order must have been sent (order_cb_ called)
    ASSERT(f.sent_baskets.size() > sends_before);

    // State stays FLAT (the unwind corrects the ghost position)
    ASSERT(f.om.is_flat());

    // clear_post_close_recancels() must clear last_stop_for_unwind_.
    // After clearing, a second stale fill for the same basket goes to GHOST-FILL,
    // not STALE-STOP-FILL (last_stop_for_unwind_ is now empty).
    f.om.clear_post_close_recancels();

    // After clear: a fill for the same basket should now trigger GHOST-FILL halt
    // (last_stop_for_unwind_ is empty, basket not in cancelled_stops_ either)
    ASSERT(!f.om.is_entry_halted());  // not yet halted
    f.om.on_fill_notification(original_stop_basket, 18995.0, 1, /*is_entry_fill=*/false);
    // Should now trigger ghost_halted_ (unknown fill while FLAT, no guards left)
    ASSERT(f.om.is_entry_halted());
}

// ═══════════════════════════════════════════════════════════════════════════════
// Lifecycle tests — verify that the trail path actually closes the position.
// These are the end-to-end "did the stop fill land us FLAT?" checks that the
// cancel+resubmit and trail-step unit tests do not cover.
// ═══════════════════════════════════════════════════════════════════════════════

// 44. Full LONG lifecycle: entry → BE fires → exchange stop fills at BE level → FLAT.
//     trail_delay_secs=0: trailing activates on the same tick as BE.
//     At price=19005.5 (MFE=5.5 >= trigger=5): BE fires, SL moves to 19001 (entry+1),
//     a new exchange stop basket is submitted.  When that stop fills at 19001 the
//     position must close and pop_trade_completed() must return true with exchange_stop.
TEST(lifecycle_long_be_stop_fills_closes_to_flat) {
    Fixture f;  // trail_delay=0, trail_be_trigger=5, trail_be_offset=1, trail_step=3

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // BE fires: SL moves to entry+trail_be_offset = 19001 on the exchange, then trail
    // immediately activates (delay=0) and moves in-memory SL to 19002.5 (19005.5-3.0).
    // The trail exchange-stop update is suppressed (|1.5| < trail_step=3.0), so the
    // exchange stop stays at 19001 while pos_.sl_price reflects the trail value 19002.5.
    bool sl_moved = f.om.check_trail_and_stop(19005.5);
    ASSERT(sl_moved);
    auto snap = f.om.position_snapshot();
    ASSERT(snap.be_triggered);
    ASSERT(snap.trailing_active);
    ASSERT_NEAR(snap.sl_price, 19002.5, 0.001);  // trail ran immediately: 19005.5-3=19002.5
    ASSERT(!snap.basket_id_stop.empty());   // exchange stop at 19001 still active

    // Exchange stop at 19001 fills — position must close
    sim_exit_fill(f, 19001.0);
    ASSERT(f.om.is_flat());

    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    ASSERT_EQ(out.exit_reason, std::string("exchange_stop"));
    ASSERT_NEAR(out.pnl_points,  1.0, 0.001);           // 19001 - 19000
    ASSERT_NEAR(out.pnl_usd,     1.0 * 2.0 - 1.0, 0.001);  // 1pt * $2 - $1 rt-comm = $1
    ASSERT(!f.om.pop_trade_completed(out));  // flag cleared after first pop
}

// 45. Full LONG lifecycle: entry → BE fires → trail step fires → exchange stop fills
//     at trailed SL → FLAT.
//     After BE (SL=19001), price rises to 19010: trail_sl=19007 > 19001 — step fires,
//     new stop at 19007.  That stop fills → FLAT, pnl=7pts.
TEST(lifecycle_long_trail_step_stop_fills_closes_to_flat) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Tick 1: BE fires at 19005.5 — exchange stop at 19001; trail also runs immediately
    // (delay=0) and moves in-memory SL to 19002.5 (trail exchange update suppressed).
    f.om.check_trail_and_stop(19005.5);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 19002.5, 0.001);

    // Tick 2: price 19010 — trail_sl = 19010-3 = 19007; |19007-19001|=6 >= step=3 → fires
    // Price is above SL → stop_resubmit_pending_ cleared first, then new trail submitted
    bool sl_moved2 = f.om.check_trail_and_stop(19010.0);
    ASSERT(sl_moved2);
    auto snap = f.om.position_snapshot();
    ASSERT_NEAR(snap.sl_price, 19007.0, 0.001);
    ASSERT(snap.trailing_active);
    ASSERT(!snap.basket_id_stop.empty());  // new stop basket at 19007

    // Exchange stop at 19007 fills — position closes
    sim_exit_fill(f, 19007.0);
    ASSERT(f.om.is_flat());

    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    ASSERT_EQ(out.exit_reason, std::string("exchange_stop"));
    ASSERT_NEAR(out.pnl_points, 7.0, 0.001);             // 19007 - 19000
    ASSERT_NEAR(out.pnl_usd,    7.0 * 2.0 - 1.0, 0.001);  // 7pts * $2 - $1 = $13
}

// 46. Full SHORT lifecycle: entry → BE fires → trail step fires → exchange stop fills.
//     Entry SHORT at 19000, BE trigger=5, be_offset=1: at price 18994.5 (MFE=5.5)
//     BE fires → SL=18999 (entry-1).  At price 18990: trail_sl=18990+3=18993 < 18999 →
//     step fires, new stop at 18993.  That stop fills → FLAT, pnl=7pts.
TEST(lifecycle_short_trail_step_stop_fills_closes_to_flat) {
    Fixture f;

    f.om.on_signal(OrbSignal::SELL, 19000.0, "orb_breakdown");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::SHORT);

    // Tick 1: BE fires (MFE=5.5 >= 5.0) — exchange stop at 18999 (entry-1); trail also
    // runs immediately (delay=0): trail_sl=18994.5+3=18997.5 < 18999 → moves in-memory SL.
    // Trail exchange update suppressed (|1.5| < step=3), so exchange stop stays at 18999.
    bool sl_moved1 = f.om.check_trail_and_stop(18994.5);
    ASSERT(sl_moved1);
    auto snap1 = f.om.position_snapshot();
    ASSERT(snap1.be_triggered);
    ASSERT(snap1.trailing_active);
    ASSERT_NEAR(snap1.sl_price, 18997.5, 0.001);  // trail moved in-memory: 18994.5+3=18997.5

    // Tick 2: price 18990 — trail_sl=18990+3=18993; |18993-18999|=6 >= step=3 → fires
    bool sl_moved2 = f.om.check_trail_and_stop(18990.0);
    ASSERT(sl_moved2);
    auto snap2 = f.om.position_snapshot();
    ASSERT_NEAR(snap2.sl_price, 18993.0, 0.001);
    ASSERT(!snap2.basket_id_stop.empty());

    // Exchange stop at 18993 fills
    sim_exit_fill(f, 18993.0);
    ASSERT(f.om.is_flat());

    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    ASSERT_EQ(out.exit_reason, std::string("exchange_stop"));
    ASSERT_NEAR(out.pnl_points, 7.0, 0.001);             // 19000 - 18993
    ASSERT_NEAR(out.pnl_usd,    7.0 * 2.0 - 1.0, 0.001);
}

// 47. Full LONG lifecycle: multiple trail ratchets → final stop fills → FLAT.
//     Verifies the stop basket updates correctly across multiple trail steps and that
//     only the LAST submitted basket closing the position marks it FLAT.
TEST(lifecycle_long_multiple_trail_steps_closes_to_flat) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Step 1: BE fires at 19005.5 — exchange stop at 19001; trail immediately moves
    // in-memory SL to 19002.5 (trail exchange update suppressed, |1.5| < step=3).
    f.om.check_trail_and_stop(19005.5);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 19002.5, 0.001);

    // Step 2: trail fires at 19010 — SL=19007 (|19007-19001|=6 >= 3)
    f.om.check_trail_and_stop(19010.0);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 19007.0, 0.001);

    // Step 3: trail fires at 19015 — SL=19012 (|19012-19007|=5 >= 3)
    bool sl_moved3 = f.om.check_trail_and_stop(19015.0);
    ASSERT(sl_moved3);
    auto snap = f.om.position_snapshot();
    ASSERT_NEAR(snap.sl_price, 19012.0, 0.001);
    ASSERT(!snap.basket_id_stop.empty());  // latest stop basket active

    // Exchange stop at 19012 fills — final basket closes the position
    sim_exit_fill(f, 19012.0);
    ASSERT(f.om.is_flat());

    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    ASSERT_EQ(out.exit_reason, std::string("exchange_stop"));
    ASSERT_NEAR(out.pnl_points, 12.0, 0.001);              // 19012 - 19000
    ASSERT_NEAR(out.pnl_usd,    12.0 * 2.0 - 1.0, 0.001); // $23
    ASSERT(!f.om.pop_trade_completed(out));  // flag cleared
}

// 48. check_trail_and_stop returns false when no SL move occurs (trail suppressed).
//     Ensures executor_main does NOT flush DB on every tick — only when SL actually moves.
TEST(check_trail_returns_false_when_sl_unchanged) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    // Price below trigger: no BE, no trail — returns false
    bool r1 = f.om.check_trail_and_stop(19003.0);  // MFE=3 < trigger=5
    ASSERT(!r1);

    // BE fires at 19005.5 — sl_moved=true; in-memory SL ends at 19002.5 (trail ran too)
    bool r2 = f.om.check_trail_and_stop(19005.5);
    ASSERT(r2);

    // Price retreats to 19004: trail_sl = 19001.0 < sl_price(19002.5) → no advance
    // In-memory SL unchanged → sl_moved=false → no DB flush needed
    bool r3 = f.om.check_trail_and_stop(19004.0);
    ASSERT(!r3);
}

// ═══════════════════════════════════════════════════════════════════════════════
// Regression tests — trail suppression / premature software SL bug.
// When trail suppression is active (in-memory SL has advanced but exchange stop
// has not been updated because |delta| < trail_step), the software SL must NOT
// fire just because price crosses the in-memory SL level.  Only fire when price
// crosses the actual exchange stop level (last_exchange_sl_).
// ═══════════════════════════════════════════════════════════════════════════════

// 51. Price retreats through in-memory SL but NOT through exchange stop — no fire.
//     LONG entry 19000; BE fires → exchange stop cancel+resubmit to 19001.
//     Trail: trail_sl=19002.5 (19005.5-3), suppressed (|1.5|<3).
//     last_exchange_sl_=19001, pos_.sl_price=19002.5.
//     Price drops to 19001.5: breaches in-memory SL (19002.5) but NOT exchange
//     stop (19001).  Software SL must NOT fire.
TEST(software_sl_does_not_fire_when_only_in_memory_sl_breached) {
    OrbConfig cfg = make_cfg(false);
    cfg.sl_fire_timeout_ms = 0;  // immediate fire on any breach (worst case for this test)
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // BE fires at 19005.5: exchange stop cancel+resubmit to 19001 (entry+1).
    // Trail immediately runs too (delay=0): trail_sl=19002.5; |19002.5-19001|=1.5 < 3 → suppressed.
    // last_exchange_sl_=19001, pos_.sl_price=19002.5.
    f.om.check_trail_and_stop(19005.5);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 19002.5, 0.001);

    // Two ticks at 19001.5: above exchange stop (19001) but below in-memory SL (19002.5).
    // Old code: sl_breached vs pos_.sl_price=19002.5 → true → software SL fires after 2 ticks.
    // New code: sl_breached vs last_exchange_sl_=19001 → false → state stays LONG.
    f.om.check_trail_and_stop(19001.5);
    ASSERT_EQ(f.om.state(), PosState::LONG);
    f.om.check_trail_and_stop(19001.5);
    ASSERT_EQ(f.om.state(), PosState::LONG);  // must NOT have fired software SL
}

// ═══════════════════════════════════════════════════════════════════════════════
// Regression tests — tid=351 exit-fill routing bug.
// Legends routing delivers all LIMIT fills (including market exits) as COMPLETE
// on tid=351. The executor's is_entry || is_stop guard previously dropped exit
// basket fills silently, leaving the position stuck in PENDING_EXIT forever.
// ═══════════════════════════════════════════════════════════════════════════════

// 49. is_exit_basket() correctly identifies the EOD-flatten exit basket,
//     and on_fill_notification with that basket closes the position to FLAT.
TEST(is_exit_basket_recognized_after_flatten_now) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    f.om.flatten_now("eod_flatten", 19005.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);

    auto snap = f.om.position_snapshot();
    ASSERT(!snap.basket_id_exit.empty());
    const std::string exit_basket = snap.basket_id_exit;

    ASSERT( f.om.is_exit_basket(exit_basket));
    ASSERT(!f.om.is_entry_basket(exit_basket));
    ASSERT(!f.om.is_stop_basket(exit_basket));

    f.om.on_fill_notification(exit_basket, 19005.0, 1, /*is_entry_fill=*/false);
    ASSERT(f.om.is_flat());

    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    ASSERT_EQ(out.exit_reason, std::string("eod_flatten"));
    ASSERT_NEAR(out.pnl_points, 5.0, 0.001);
    ASSERT_NEAR(out.pnl_usd,    5.0 * 2.0 - 1.0, 0.001);  // 5pt * $2 - $1 rt-comm = $9
}

// 50. is_exit_basket() recognized after stop rejection (software SL path).
//     Stop rejected → basket_id_stop cleared → immediate software SL fires →
//     basket_id_exit set → fill via that basket closes the position to FLAT.
TEST(is_exit_basket_recognized_after_stop_rejection_software_sl) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Reject the exchange stop → software SL fallback active
    auto snap = f.om.position_snapshot();
    ASSERT(!snap.basket_id_stop.empty());
    f.om.on_order_rejected(snap.basket_id_stop, "rejected_by_exchange");
    ASSERT(f.om.position_snapshot().basket_id_stop.empty());

    // Price below SL (sl=19000-10=18990) → immediate software SL (no exchange stop)
    f.om.check_trail_and_stop(18989.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);

    auto snap2 = f.om.position_snapshot();
    ASSERT(!snap2.basket_id_exit.empty());
    const std::string exit_basket = snap2.basket_id_exit;

    ASSERT( f.om.is_exit_basket(exit_basket));
    ASSERT(!f.om.is_entry_basket(exit_basket));
    ASSERT(!f.om.is_stop_basket(exit_basket));

    // Simulate the tid=351 fill for the software-SL exit order
    f.om.on_fill_notification(exit_basket, 18989.0, 1, /*is_entry_fill=*/false);
    ASSERT(f.om.is_flat());

    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    ASSERT_EQ(out.exit_reason, std::string("stop_loss"));
    ASSERT_NEAR(out.pnl_points, -11.0, 0.001);             // 18989 - 19000
    ASSERT_NEAR(out.pnl_usd,    -11.0 * 2.0 - 1.0, 0.001); // -$23
}

// 52. cancel_persist_cb_ is called on stop SUBMIT (not just on cancel)
//     — stop is tracked in DB from the moment it's live on the exchange,
//       so a crash before any cancel ACK doesn't leave an orphan stop.
TEST(stop_tracked_in_db_on_submit) {
    Fixture f;
    std::vector<std::string> persisted, removed;

    f.om.set_cancel_persist_callbacks(
        [&](const std::string& bid, bool) { persisted.push_back(bid); },
        [&](const std::string& bid)       { removed.push_back(bid); }
    );

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Stop must be persisted immediately on submit (before any cancel)
    ASSERT_EQ((int)persisted.size(), 1);
    ASSERT_EQ((int)removed.size(),   0);

    // Flatten closes the position and cancels the stop
    f.om.flatten_now("eod");
    auto snap = f.om.position_snapshot();
    // cancel_stop_locked is called — persist callback may fire again (duplicate)
    // but remove callback fires when cancel ACK arrives
    std::string stop_basket = persisted[0];
    f.om.on_cancel_confirmed(stop_basket);
    ASSERT_EQ((int)removed.size(), 1);
    ASSERT_EQ(removed[0], stop_basket);
}

// 53. cancel_remove_cb_ is called when a stop fires NATURALLY (exchange stop fill)
//     — without this, the DB row was never cleaned up and the next startup
//       would try to cancel an already-filled order, firing a ghost unwind.
TEST(stop_removed_from_db_on_natural_fire) {
    Fixture f;
    std::vector<std::string> persisted, removed;

    f.om.set_cancel_persist_callbacks(
        [&](const std::string& bid, bool) { persisted.push_back(bid); },
        [&](const std::string& bid)       { removed.push_back(bid); }
    );

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);

    auto snap = f.om.position_snapshot();
    ASSERT(!snap.basket_id_stop.empty());
    const std::string stop_basket = snap.basket_id_stop;

    // Exchange stop fires (price hits SL) — fill arrives for the stop basket directly
    f.om.on_fill_notification(stop_basket, 18990.0, 1, /*is_entry_fill=*/false);
    ASSERT(f.om.is_flat());

    // remove callback must be called so the DB row is deleted
    ASSERT_EQ((int)removed.size(), 1);
    ASSERT_EQ(removed[0], stop_basket);
}

// 54. flat_purge_keeps_db_entry_for_in_flight_cancel:
//     When a trail-cancelled stop still has its server ID in server_to_client_cancelled_
//     (cancel ACK not yet received), the flat purge must NOT call cancel_remove_cb_ for
//     it — that row must survive in DB so clear_post_close_recancels WARN + startup retry.
//     The ACK path (on_cancel_confirmed / on_cancel_confirmed_by_server_basket) must
//     clean the DB row unconditionally once the cancel is confirmed.
TEST(flat_purge_keeps_db_entry_for_in_flight_cancel) {
    Fixture f;
    std::vector<std::string> removed;

    f.om.set_cancel_persist_callbacks(
        [](const std::string&, bool) {},
        [&](const std::string& bid) { removed.push_back(bid); }
    );

    // Enter LONG, fill, capture initial stop basket and assign server ID
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);
    const std::string stop1 = f.om.position_snapshot().basket_id_stop;
    ASSERT(!stop1.empty());
    f.om.set_stop_server_basket("SERVER-TRAIL-1");

    // Trigger BE: cancel stop1 (→ cancelled_stops_ + server_to_client_cancelled_), submit stop2
    f.om.check_trail_and_stop(19005.5);
    ASSERT_EQ(f.om.state(), PosState::LONG);
    const std::string stop2 = f.om.position_snapshot().basket_id_stop;
    ASSERT(!stop2.empty());
    ASSERT(stop2 != stop1);

    // stop2 fires naturally (exchange stop fill) — position goes FLAT
    f.om.on_fill_notification(stop2, 18985.0, 1, /*is_entry_fill=*/false);
    ASSERT(f.om.is_flat());

    // stop2 remove fired (natural fire path)
    bool stop2_removed = std::find(removed.begin(), removed.end(), stop2) != removed.end();
    ASSERT(stop2_removed);

    // stop1 must NOT have been removed — it has a pending server cancel in-flight
    bool stop1_removed_in_flat_purge = std::find(removed.begin(), removed.end(), stop1) != removed.end();
    ASSERT(!stop1_removed_in_flat_purge);

    // Simulate cancel ACK arriving via server basket ID — must delete the DB row now
    f.om.on_cancel_confirmed_by_server_basket("SERVER-TRAIL-1");
    bool stop1_removed_on_ack = std::find(removed.begin(), removed.end(), stop1) != removed.end();
    ASSERT(stop1_removed_on_ack);
}

// 55. server_id_persisted_on_trail_cancel:
//     When cancel_stop_locked fires for a stop whose server basket ID is already known,
//     cancel_persist_server_id_cb_ is called so the DB row gets the server ID.
//     This lets the next startup issue RequestCancelOrder with the server basket ID
//     (required by Rithmic — client IDs are not accepted by RequestCancelOrder).
TEST(server_id_persisted_on_trail_cancel) {
    Fixture f;
    std::vector<std::pair<std::string, std::string>> server_id_updates;

    f.om.set_cancel_persist_callbacks(
        [](const std::string&, bool) {},
        [](const std::string&) {},
        [&](const std::string& cid, const std::string& sid) {
            server_id_updates.emplace_back(cid, sid);
        }
    );

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);
    const std::string stop1 = f.om.position_snapshot().basket_id_stop;
    ASSERT(!stop1.empty());

    // Assign server basket ID for the stop
    f.om.set_stop_server_basket("SERVER-55");

    // Trigger BE: cancel+resubmit — cancel_persist_server_id_cb_ must fire for stop1
    f.om.check_trail_and_stop(19005.5);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    bool found = false;
    for (const auto& [cid, sid] : server_id_updates)
        if (cid == stop1 && sid == "SERVER-55") { found = true; break; }
    ASSERT(found);
}

TEST(exit_send_failure_reverts_to_position_and_restores_stop) {
    Fixture f;
    f.om.on_signal(OrbSignal::BUY, 20000.0, "orb_breakout");
    sim_entry_fill(f, 20000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // Exit send fails (WS down): must NOT stay PENDING_EXIT with no stop —
    // revert to LONG and resubmit the protective stop (which also fails here,
    // so the software SL takes over via the empty stop basket).
    f.send_ok = false;
    f.om.flatten_now("eod_flatten", 20005.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);
    ASSERT(f.om.position_snapshot().basket_id_exit.empty());

    // Link recovers: software SL (tier 1 — no exchange stop) drives the exit.
    f.send_ok = true;
    f.om.check_trail_and_stop(19989.0);  // below sl = 20000 - 10
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    auto snap = f.om.position_snapshot();
    ASSERT(!snap.basket_id_exit.empty());
    f.om.on_fill_notification(snap.basket_id_exit, 19989.0, 1, /*is_entry_fill=*/false);
    ASSERT_EQ(f.om.state(), PosState::FLAT);
    Position done;
    ASSERT(f.om.pop_trade_completed(done));
}

TEST(stuck_exit_retry_resends_exit_and_unwinds_late_fill) {
    Fixture f;
    f.om.on_signal(OrbSignal::BUY, 20000.0, "orb_breakout");
    sim_entry_fill(f, 20000.0);
    f.om.flatten_now("eod_flatten", 20005.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    std::string old_exit = f.om.position_snapshot().basket_id_exit;
    ASSERT(!old_exit.empty());

    // Exit limit never fills — the executor watchdog re-drives it.
    f.om.retry_stuck_exit(20003.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    std::string new_exit = f.om.position_snapshot().basket_id_exit;
    ASSERT(!new_exit.empty());
    ASSERT(new_exit != old_exit);
    bool old_cancelled = false;
    for (const auto& b : f.cancelled_baskets)
        if (b == old_exit) { old_cancelled = true; break; }
    ASSERT(old_cancelled);

    // New exit fills → trade completes.
    f.om.on_fill_notification(new_exit, 20003.0, 1, /*is_entry_fill=*/false);
    ASSERT_EQ(f.om.state(), PosState::FLAT);
    Position done;
    ASSERT(f.om.pop_trade_completed(done));

    // The old exit (SELL, closing a LONG) fills late while FLAT: must be
    // unwound with a BUY, not treated as a ghost fill that halts entries.
    size_t sends_before = f.sent_baskets.size();
    f.om.on_fill_notification(old_exit, 20002.0, 1, /*is_entry_fill=*/false);
    ASSERT_EQ(f.om.state(), PosState::FLAT);
    ASSERT_EQ(f.sent_baskets.size(), sends_before + 1);  // unwind order sent
    ASSERT(!f.om.is_entry_halted());
}

TEST(late_stop_fire_cleans_server_reverse_map) {
    Fixture f;
    // Seeded from DB at startup: a stop whose cancel was sent but never ACKed,
    // with the server basket ID mapped.
    f.om.seed_cancelled_stops("OLD-STOP", /*was_buy_stop=*/false);
    f.om.seed_server_stop_cancel("SRV-9", "OLD-STOP");
    ASSERT_EQ(f.om.unconfirmed_server_cancels(), 1);

    // The stop fires late while FLAT: an unwind must be sent AND the server
    // reverse-map entry must drain — otherwise the 30s background recancel
    // re-sends cancels for an already-filled order forever.
    size_t sends_before = f.sent_baskets.size();
    f.om.on_fill_notification("OLD-STOP", 19950.0, 1, /*is_entry_fill=*/false);
    ASSERT_EQ(f.sent_baskets.size(), sends_before + 1);  // unwind sent
    ASSERT_EQ(f.om.unconfirmed_server_cancels(), 0);
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 0);
}

// ═══════════════════════════════════════════════════════════════════════════════
// Regression tests — gateway-reject correlation (ResponseNewOrder has no user_tag)
// ═══════════════════════════════════════════════════════════════════════════════

// 56. A gateway reject (tid=313/315) arrives with ONLY the server-assigned basket_id.
//     After map_server_basket() (fed by tid=351/352 notifications), on_order_rejected
//     must resolve it to the client basket and revert PENDING_ENTRY to FLAT.
TEST(gateway_reject_resolved_via_server_basket_map_entry) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);

    auto snap = f.om.position_snapshot();
    const std::string client_entry = snap.basket_id_entry;
    ASSERT(!client_entry.empty());

    // tid=351 NEW notification maps server basket → client user_tag
    f.om.map_server_basket(client_entry, "SRV-ENTRY-1");

    // Gateway reject carries only the server basket_id — before the fix this could
    // never match pos_.basket_id_entry and the entry stayed PENDING_ENTRY forever.
    f.om.on_order_rejected("SRV-ENTRY-1", "gateway_reject_1043");

    ASSERT(f.om.is_flat());
    ASSERT_EQ(f.om.state(), PosState::FLAT);
}

// 57. Same correlation for a STOP order reject: server basket matched via the map
//     (or via set_stop_server_basket) must clear basket_id_stop so the software SL
//     fallback activates.
TEST(gateway_reject_resolved_via_server_basket_map_stop) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    auto snap = f.om.position_snapshot();
    const std::string client_stop = snap.basket_id_stop;
    ASSERT(!client_stop.empty());

    f.om.map_server_basket(client_stop, "SRV-STOP-1");
    f.om.on_order_rejected("SRV-STOP-1", "gateway_reject_2010");

    ASSERT(f.om.position_snapshot().basket_id_stop.empty());  // software SL active
    ASSERT_EQ(f.om.state(), PosState::LONG);
}

// 57b. Stop reject by server basket works even without map_server_basket, via the
//      dedicated stop server-basket slot.
TEST(stop_reject_matched_by_stop_server_basket) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT(!f.om.position_snapshot().basket_id_stop.empty());

    f.om.set_stop_server_basket("SRV-STOP-9");
    f.om.on_order_rejected("SRV-STOP-9", "gateway_reject_2010");

    ASSERT(f.om.position_snapshot().basket_id_stop.empty());
    ASSERT_EQ(f.om.state(), PosState::LONG);
}

// 58. PENDING_ENTRY watchdog: entry stuck past the timeout is cancelled and reverts
//     to FLAT; before the timeout it is left alone.
TEST(pending_entry_timeout_cancels_and_reverts_to_flat) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);

    // Not yet timed out — no-op
    ASSERT(!f.om.pending_entry_timeout_check(10));
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);

    // Timed out (timeout=0 → any age qualifies) — cancel + revert to FLAT
    std::size_t cancels_before = f.cancelled_baskets.size();
    ASSERT(f.om.pending_entry_timeout_check(0));
    ASSERT(f.om.is_flat());
    ASSERT(f.cancelled_baskets.size() > cancels_before);
}

// ═══════════════════════════════════════════════════════════════════════════════
// Regression tests — tid=352 fill gating / tid=351 cumulative-fill dedupe
// ═══════════════════════════════════════════════════════════════════════════════

// 59. The same fill delivered on tid=351 (cumulative total_fill_size) and again on
//     tid=352 (per-event fill_size) must be processed once. Mirrors the executor's
//     handler sequence: gate on basket role, then dedupe before on_fill_notification.
TEST(tid352_duplicate_fill_after_tid351_is_deduped) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    auto snap = f.om.position_snapshot();
    const std::string entry = snap.basket_id_entry;

    // tid=351 COMPLETE fill (total_fill_size=1) — first delivery, not a duplicate
    ASSERT(!f.om.fill_already_processed(entry, 1));
    f.om.on_fill_notification(entry, 19000.0, 1, /*is_entry_fill=*/true);
    ASSERT_EQ(f.om.state(), PosState::LONG);

    // tid=352 FILL for the same fill (fill_size=1) — duplicate, must be skipped
    ASSERT(f.om.fill_already_processed(entry, 1));
    // tid=351 re-delivery of the same COMPLETE (cumulative total still 1) — skipped
    ASSERT(f.om.fill_already_processed(entry, 1));

    // tid=351 partial-then-complete: partial total_fill=1 processed, then the
    // COMPLETE notification arrives with cumulative total_fill=2 — NOT a duplicate
    // of qty=1, so the dedupe lets it through exactly once.
    ASSERT(!f.om.fill_already_processed(entry, 2));
    ASSERT(f.om.fill_already_processed(entry, 2));   // its own re-delivery is caught
}

// 60. Duplicate EXIT fill: after a tid=351 exit fill closes the trade, the tid=352
//     duplicate arrives while FLAT. The executor's gating (same as tid=351) sees the
//     basket no longer matches any live order and ignores the fill before it can
//     reach the FLAT unknown-fill branch — no false ghost halt.
TEST(tid352_duplicate_exit_fill_does_not_ghost_halt) {
    Fixture f;

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    f.om.flatten_now("eod_flatten", 19010.0);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);

    auto snap = f.om.position_snapshot();
    const std::string exit_basket = snap.basket_id_exit;
    ASSERT(!exit_basket.empty());

    // tid=351 exit fill — first delivery
    ASSERT(!f.om.fill_already_processed(exit_basket, 1));
    f.om.on_fill_notification(exit_basket, 19010.0, 1, /*is_entry_fill=*/false);
    ASSERT(f.om.is_flat());
    ASSERT(!f.om.is_entry_halted());

    // tid=352 duplicate after close: executor gates on basket role first — the
    // closed exit basket matches nothing, so on_fill_notification is never called.
    ASSERT(!f.om.is_entry_basket(exit_basket));
    ASSERT(!f.om.is_stop_basket(exit_basket));
    ASSERT(!f.om.is_exit_basket(exit_basket));
    ASSERT(!f.om.is_entry_halted());
}

// ═══════════════════════════════════════════════════════════════════════════════
// Regression tests — P&L scales with qty and uses cfg.commission_rt
// ═══════════════════════════════════════════════════════════════════════════════

// 61. qty=3 LONG: pnl_usd = pts * point_value * qty − commission_rt * qty.
//     entry=19000, exit=19010 → 10pts * $2 * 3 − $2.50 * 3 = $60.00 − $7.50 = $52.50
TEST(pnl_scales_with_qty_and_commission_rt) {
    OrbConfig cfg = make_cfg(false);
    cfg.qty           = 3;
    cfg.commission_rt = 2.50;
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);
    ASSERT_EQ(f.om.position_snapshot().qty, 3);

    f.om.flatten_now("test", 19010.0);
    sim_exit_fill(f, 19010.0);

    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    ASSERT_NEAR(out.pnl_points, 10.0,  0.001);
    ASSERT_NEAR(out.pnl_usd,    52.50, 0.001);
}

// 62. qty=2 SHORT loser with default commission_rt=1.0:
//     entry=19000, exit=19005 → -5pts * $2 * 2 − $1.00 * 2 = -$20.00 − $2.00 = -$22.00
TEST(pnl_short_loss_scales_with_qty_and_commission_rt) {
    OrbConfig cfg = make_cfg(false);
    cfg.qty = 2;   // commission_rt defaults to 1.0
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::SELL, 19000.0, "orb_breakdown");
    sim_entry_fill(f, 19000.0);
    f.om.flatten_now("test", 19005.0);
    sim_exit_fill(f, 19005.0);

    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    ASSERT_NEAR(out.pnl_points, -5.0,   0.001);
    ASSERT_NEAR(out.pnl_usd,    -22.00, 0.001);
}

// ═══════════════════════════════════════════════════════════════════════════════
// 2026-09-23 incident: a stop cancelled BY CLIENT ID (server id not mapped yet)
// came back "Cancellation Failed", was purged as "confirmed" at FLAT, fired 12s
// later and left the account long 2 MNQ that nobody knew about until the broker
// liquidated it. These tests replay that sequence against the order manager.
// ═══════════════════════════════════════════════════════════════════════════════

// Drive a SHORT to the point where BE has cancelled the original stop by client id
// (never mapped) and submitted a replacement. Returns the original stop's client id.
static std::string drive_short_to_client_id_cancel(Fixture& f) {
    f.om.on_signal(OrbSignal::SELL, 19000.0, "orb_breakout_short");
    sim_entry_fill(f, 19000.0);
    std::string old_stop = f.om.position_snapshot().basket_id_stop;
    ASSERT(!old_stop.empty());
    f.om.check_trail_and_stop(18994.5);   // MFE 5.5 → BE: cancel old stop, submit new
    ASSERT(!f.cancelled_baskets.empty());
    ASSERT_EQ(f.cancelled_baskets.back(), old_stop);   // cancelled by CLIENT id
    ASSERT(f.om.position_snapshot().basket_id_stop != old_stop);  // replacement live
    return old_stop;
}

// 63. The guard for a client-id-cancelled stop survives the FLAT purge, and when
//     that stop fires later it is unwound instead of ignored.
TEST(client_only_cancel_guard_survives_flat_purge_and_unwinds_late_fire) {
    OrbConfig cfg = make_cfg(false);
    cfg.qty = 2;
    Fixture f(cfg);
    std::string old_stop = drive_short_to_client_id_cancel(f);

    // Replacement stop rejected by the exchange → software SL fallback (as on 09-23)
    f.om.on_order_rejected(f.om.position_snapshot().basket_id_stop,
                           "buy order stop price must be above trade price");
    ASSERT(f.om.position_snapshot().basket_id_stop.empty());

    // Price crosses the in-memory SL → software exit → fill → FLAT
    f.om.check_trail_and_stop(18999.5);
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    sim_exit_fill(f, 18999.5);
    ASSERT_EQ(f.om.state(), PosState::FLAT);

    // The old stop was never acknowledged cancelled: guard must still be armed.
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 1);

    // 12s later the old stop fires (BUY 2 @ 19015) — must be unwound, not ignored.
    std::size_t sends_before = f.sent_baskets.size();
    f.om.on_fill_notification(old_stop, 19015.0, 2, /*is_entry_fill=*/false);
    ASSERT_EQ(f.sent_baskets.size(), sends_before + 1);   // unwind order sent
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 0);
    ASSERT(!f.om.is_entry_halted());                       // handled, not ghost-halted
    ASSERT_EQ(f.om.state(), PosState::FLAT);
}

// 64. A late server-id mapping of a client-id-cancelled stop re-sends the cancel
//     by server id, and the server ACK then clears the guard.
TEST(late_server_map_resends_cancel_for_cancelled_stop) {
    Fixture f;
    std::string old_stop = drive_short_to_client_id_cancel(f);
    std::size_t cancels_before = f.cancelled_baskets.size();

    f.om.on_stop_server_mapped(old_stop, "SRV-37816417");
    ASSERT_EQ(f.cancelled_baskets.size(), cancels_before + 1);
    ASSERT_EQ(f.cancelled_baskets.back(), std::string("SRV-37816417"));
    ASSERT_EQ(f.om.unconfirmed_server_cancels(), 1);

    // Mapping the same pair again must not spam another cancel.
    f.om.on_stop_server_mapped(old_stop, "SRV-37816417");
    ASSERT_EQ(f.cancelled_baskets.size(), cancels_before + 1);

    f.om.on_cancel_confirmed_by_server_basket("SRV-37816417");
    ASSERT_EQ(f.om.unconfirmed_server_cancels(), 0);
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 0);
}

// 65. "Cancellation Failed" while still in the trade: the old stop is re-adopted
//     as the live exchange stop (at its real level), the replacement is cancelled,
//     and the software SL does not fire off the in-memory level.
TEST(cancel_failed_readopts_old_stop_while_in_trade) {
    OrbConfig cfg = make_cfg(false);
    cfg.sl_fire_timeout_ms = 3000;
    Fixture f(cfg);
    std::string old_stop = drive_short_to_client_id_cancel(f);
    std::string new_stop = f.om.position_snapshot().basket_id_stop;

    f.om.on_cancel_failed(old_stop);
    auto snap = f.om.position_snapshot();
    ASSERT_EQ(snap.basket_id_stop, old_stop);                 // re-adopted
    ASSERT_EQ(f.cancelled_baskets.back(), new_stop);          // replacement cancelled
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 1);        // replacement now guarded
    ASSERT_NEAR(f.om.exchange_stop(), 19010.0, 0.001);        // original level restored

    // In-memory SL (BE/trail) is breached but the exchange stop at 19010 is not:
    // no software exit may fire.
    std::size_t sends_before = f.sent_baskets.size();
    f.om.check_trail_and_stop(18999.5);
    ASSERT_EQ(f.om.state(), PosState::SHORT);
    ASSERT_EQ(f.sent_baskets.size(), sends_before);

    // Exchange level breached: tier-2 timer starts, still no immediate exit.
    f.om.check_trail_and_stop(19010.5);
    ASSERT_EQ(f.om.state(), PosState::SHORT);
}

// 66. "Cancellation Failed" after the position is already flat keeps the guard
//     armed and sends nothing.
TEST(cancel_failed_while_flat_keeps_guard) {
    OrbConfig cfg = make_cfg(false);
    cfg.qty = 2;
    Fixture f(cfg);
    std::string old_stop = drive_short_to_client_id_cancel(f);
    f.om.on_order_rejected(f.om.position_snapshot().basket_id_stop, "rejected");
    f.om.check_trail_and_stop(18999.5);
    sim_exit_fill(f, 18999.5);
    ASSERT_EQ(f.om.state(), PosState::FLAT);

    std::size_t sends_before = f.sent_baskets.size();
    f.om.on_cancel_failed(old_stop);
    ASSERT_EQ(f.om.pending_cancelled_stop_count(), 1);
    ASSERT_EQ(f.sent_baskets.size(), sends_before);
    ASSERT(!f.om.is_entry_halted());
}

// 67. net_qty_consistent: what exchange net quantities agree with each state.
TEST(net_qty_consistent_by_state) {
    OrbConfig cfg = make_cfg(false);
    cfg.qty = 2;
    Fixture f(cfg);
    ASSERT(f.om.net_qty_consistent(0));
    ASSERT(!f.om.net_qty_consistent(2));
    ASSERT(!f.om.net_qty_consistent(-2));

    f.om.on_signal(OrbSignal::SELL, 19000.0, "orb_breakout_short");  // PENDING_ENTRY
    ASSERT(f.om.net_qty_consistent(0));
    ASSERT(f.om.net_qty_consistent(-2));
    ASSERT(!f.om.net_qty_consistent(2));

    sim_entry_fill(f, 19000.0);                                       // SHORT
    ASSERT(f.om.net_qty_consistent(-2));
    ASSERT(!f.om.net_qty_consistent(0));
    ASSERT(!f.om.net_qty_consistent(-1));

    f.om.flatten_now("test", 19001.0);                                // PENDING_EXIT
    ASSERT(f.om.net_qty_consistent(0));
    ASSERT(f.om.net_qty_consistent(-2));
    ASSERT(!f.om.net_qty_consistent(2));
}

// 68. NetReconciler: acts once after the grace window, re-arms only after agreement.
TEST(net_reconciler_acts_once_after_grace) {
    using V = NetReconciler::Verdict;
    NetReconciler r;
    ASSERT(r.observe(true,  0,     5000) == V::OK);
    ASSERT(r.observe(false, 1000,  5000) == V::MISMATCH_WAIT);
    ASSERT(r.observe(false, 3000,  5000) == V::MISMATCH_WAIT);
    ASSERT(r.observe(false, 6001,  5000) == V::MISMATCH_ACT);
    ASSERT(r.observe(false, 9000,  5000) == V::MISMATCH_WAIT);   // already acted
    ASSERT(r.observe(true,  9500,  5000) == V::OK);              // re-armed
    ASSERT(r.observe(false, 20000, 5000) == V::MISMATCH_WAIT);
    ASSERT(r.observe(false, 25001, 5000) == V::MISMATCH_ACT);
}

// ═══════════════════════════════════════════════════════════════════════════════
// mtf_scalper live wiring: on_signal's desired_sl_dist param + check_external_stop().
// The strategy (MtfScalperStrategy) owns its own ratcheting stop instead of the
// cfg_.sl_points/trail_step math check_trail_and_stop uses for ORB/Trend.
// ═══════════════════════════════════════════════════════════════════════════════

// 69. desired_sl_dist (mtf_scalper path): the entry stop uses the strategy's own
//     distance from FILL price, not cfg_.sl_points.
TEST(mtf_entry_uses_desired_sl_dist_not_cfg_sl_points) {
    Fixture f;   // make_cfg(): sl_points = 10.0
    f.om.on_signal(OrbSignal::BUY, 19000.0, "flag_break_long", 0.0, /*desired_sl_dist=*/5.0);
    sim_entry_fill(f, 19002.0);   // fill differs slightly from signal price

    auto snap = f.om.position_snapshot();
    ASSERT_NEAR(snap.sl_price, 19002.0 - 5.0, 0.001);   // fill ∓ dist, not cfg.sl_points
}

// 70. desired_sl_dist=0.0 (the default, ORB/Trend's call shape): behaves exactly as
//     before — falls back to cfg_.sl_points. Regression guard for the on_signal change.
TEST(mtf_entry_zero_dist_falls_back_to_cfg_sl_points) {
    Fixture f;   // sl_points = 10.0
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");   // old 3-arg call shape
    sim_entry_fill(f, 19000.0);

    ASSERT_NEAR(f.om.position_snapshot().sl_price, 19000.0 - 10.0, 0.001);
}

// 71. check_external_stop: a tighter strategy stop is adopted (long).
TEST(mtf_external_stop_tightens_long) {
    Fixture f;
    f.om.on_signal(OrbSignal::BUY, 19000.0, "flag_break_long", 0.0, 10.0);
    sim_entry_fill(f, 19000.0);   // sl = 18990.0

    bool moved = f.om.check_external_stop(19005.0, /*strat_stop=*/18995.0);
    ASSERT(moved);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 18995.0, 0.001);
}

// 72. check_external_stop never loosens the stop (long) — mirrors
//     mtf_scalper_strategy.hpp's own "never-retreat" contract for cur_stop().
TEST(mtf_external_stop_never_loosens_long) {
    Fixture f;
    f.om.on_signal(OrbSignal::BUY, 19000.0, "flag_break_long", 0.0, 10.0);
    sim_entry_fill(f, 19000.0);   // sl = 18990.0

    bool moved = f.om.check_external_stop(19005.0, /*strat_stop=*/18980.0);  // looser
    ASSERT(!moved);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 18990.0, 0.001);
}

// 73. Same ratchet direction check, short side (tighter = lower stop moving down).
TEST(mtf_external_stop_tightens_short) {
    Fixture f;
    f.om.on_signal(OrbSignal::SELL, 19000.0, "flag_break_short", 0.0, 10.0);
    sim_entry_fill(f, 19000.0);   // sl = 19010.0

    bool moved = f.om.check_external_stop(18995.0, /*strat_stop=*/19004.0);
    ASSERT(moved);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 19004.0, 0.001);

    bool loosened = f.om.check_external_stop(18995.0, /*strat_stop=*/19020.0);
    ASSERT(!loosened);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 19004.0, 0.001);
}

// 74. NaN / non-positive strat_stop is a no-op (the strategy's "no update this tick"
//     signal — e.g. before the bracket is initialised).
TEST(mtf_external_stop_ignores_nan_or_nonpositive) {
    Fixture f;
    f.om.on_signal(OrbSignal::BUY, 19000.0, "flag_break_long", 0.0, 10.0);
    sim_entry_fill(f, 19000.0);

    ASSERT(!f.om.check_external_stop(19005.0, std::nan("")));
    ASSERT(!f.om.check_external_stop(19005.0, 0.0));
    ASSERT(!f.om.check_external_stop(19005.0, -1.0));
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 18990.0, 0.001);
}

// 75. Flat: check_external_stop is a no-op (no position to update).
TEST(mtf_external_stop_noop_when_flat) {
    Fixture f;
    ASSERT(!f.om.check_external_stop(19000.0, 18995.0));
    ASSERT(f.om.is_flat());
}

// 76. Breach detection (tier-2, same shape as check_trail_and_stop's own tests):
//     price trades through the exchange-held stop — check_external_stop fires the
//     software SL exit exactly like check_trail_and_stop does, independent of
//     whatever strat_stop is passed that same tick.
TEST(mtf_external_stop_tier2_fires_after_breach_timeout) {
    OrbConfig cfg = make_cfg(false);
    cfg.sl_fire_timeout_ms = 0;
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 19000.0, "flag_break_long", 0.0, 10.0);
    sim_entry_fill(f, 19000.0);   // sl = 18990.0
    ASSERT(!f.om.position_snapshot().basket_id_stop.empty());

    f.om.check_external_stop(18985.0, 18990.0);   // first tick below sl — starts timer
    ASSERT_EQ(f.om.state(), PosState::LONG);

    std::size_t sends_before = f.sent_baskets.size();
    f.om.check_external_stop(18985.0, 18990.0);   // second tick — fires
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    ASSERT(f.sent_baskets.size() > sends_before);
}

// 77. Stops are snapped to the 0.25 tick grid in the ADVERSE direction (long: floor,
//     short: ceil) — CME rejects an off-increment STOP_MARKET trigger, and the strategy's
//     ATR-based distances are arbitrary decimals. Mirrors paper_bracket_broker.hpp snap().
TEST(mtf_stops_snapped_to_tick_adverse) {
    Fixture f;
    f.om.on_signal(OrbSignal::BUY, 19000.0, "flag_break_long", 0.0, 5.3);
    sim_entry_fill(f, 19002.0);                                    // 18996.7 → 18996.5
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 18996.5, 0.001);
    ASSERT(f.om.check_external_stop(19010.0, 18999.13));           // → 18999.0
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 18999.0, 0.001);

    Fixture g;
    g.om.on_signal(OrbSignal::SELL, 19000.0, "flag_break_short", 0.0, 5.3);
    sim_entry_fill(g, 19000.0);                                    // 19005.3 → 19005.5
    ASSERT_NEAR(g.om.position_snapshot().sl_price, 19005.5, 0.001);
    ASSERT(g.om.check_external_stop(18990.0, 19002.87));           // → 19003.0
    ASSERT_NEAR(g.om.position_snapshot().sl_price, 19003.0, 0.001);
}


// 63. The break-even move reaches the exchange even when it is smaller than trail_step
//     (2026-09-29 trade 66: sl 8 / be_offset 1 / trail_step 15 → the 9-pt BE move was
//     dropped by the storm filter and the exchange stop filled at the original level).
TEST(be_move_smaller_than_trail_step_reaches_exchange) {
    OrbConfig cfg = make_cfg(false);
    cfg.sl_points        = 8.0;
    cfg.trail_be_offset  = 1.0;
    cfg.trail_be_trigger = 8.0;
    cfg.trail_step       = 15.0;   // > the 9-pt BE move
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 30616.50 + 8.0, "fib_pullback");
    sim_entry_fill(f, 30624.50);
    ASSERT_EQ(f.sent_baskets.size(), (std::size_t)2);          // entry + initial stop
    ASSERT(f.cancelled_baskets.empty());
    std::string old_stop = f.om.position_snapshot().basket_id_stop;

    f.om.check_trail_and_stop(30632.50);                        // mfe 8.0 → BE triggers
    auto snap = f.om.position_snapshot();
    ASSERT(snap.be_triggered);
    ASSERT_NEAR(snap.sl_price, 30625.50, 0.001);                // entry + 1
    ASSERT(!f.cancelled_baskets.empty());                       // old stop cancelled…
    ASSERT_EQ(f.cancelled_baskets.back(), old_stop);
    ASSERT_EQ(f.sent_baskets.size(), (std::size_t)3);          // …and the BE stop SENT
    ASSERT(snap.basket_id_stop != old_stop);

    // The storm filter still applies to ordinary trail moves smaller than trail_step.
    std::size_t sends = f.sent_baskets.size();
    f.om.check_trail_and_stop(30634.00);                        // trail_sl = 30619 < BE → no move
    ASSERT_EQ(f.sent_baskets.size(), sends);
}

// 64. Multi-lot partial fills: the recorded entry/exit price is the qty-weighted average
//     of the partials, not the price of the completing one (2026-09-29 five 5-lot rows
//     were off by $8 in total).
TEST(multi_lot_partial_fills_record_vwap_entry_and_exit) {
    OrbConfig cfg = make_cfg(false);
    cfg.qty           = 5;
    cfg.commission_rt = 0.0;
    Fixture f(cfg);

    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    std::string entry = f.om.position_snapshot().basket_id_entry;
    f.om.on_fill_notification(entry, 19000.00, 2, /*is_entry=*/true);   // partial 2 @ 19000.00
    ASSERT_EQ(f.om.state(), PosState::PENDING_ENTRY);
    f.om.on_fill_notification(entry, 19001.00, 5, /*is_entry=*/true);   // complete 3 @ 19001.00
    ASSERT_EQ(f.om.state(), PosState::LONG);
    ASSERT_NEAR(f.om.position_snapshot().entry_price, 19000.60, 0.0001); // (2*19000+3*19001)/5

    f.om.flatten_now("test", 19010.0);
    std::string exit_b = f.om.position_snapshot().basket_id_exit;
    f.om.on_fill_notification(exit_b, 19010.00, 1, /*is_entry=*/false);  // partial 1 @ 19010.00
    ASSERT_EQ(f.om.state(), PosState::PENDING_EXIT);
    f.om.on_fill_notification(exit_b, 19010.25, 5, /*is_entry=*/false);  // complete 4 @ 19010.25
    ASSERT(f.om.is_flat());

    Position out;
    ASSERT(f.om.pop_trade_completed(out));
    // exit vwap = (1*19010.00 + 4*19010.25)/5 = 19010.20 ; pts = 9.60 ; $ = 9.60*2*5 = 96.00
    ASSERT_NEAR(out.exit_price,  19010.20, 0.0001);
    ASSERT_NEAR(out.pnl_points,  9.60,     0.0001);
    ASSERT_NEAR(out.pnl_usd,     96.00,    0.001);
}

// ═══════════════════════════════════════════════════════════════════════════════
// 2026-10-01: the entry limit sits entry_offset_ticks past the signal (was a hard-coded 4).
TEST(entry_limit_uses_entry_offset_ticks) {
    for (int ticks : {4, 8}) {
        OrbConfig c = make_cfg(false); c.entry_offset_ticks = ticks;
        RiskManager risk(c, 50000.0); LatencyLogger lat; OrderManager om(c, risk, lat);
        double sent_px = 0.0; int sent_type = 0; bool sent_buy = true;
        om.set_order_callback([&](const std::string&, const std::string&, const std::string&, int,
                                  int type, bool is_buy, double px, const std::string&) {
            sent_px = px; sent_type = type; sent_buy = is_buy; return true; });
        om.set_cancel_callback([](const std::string&) {});
        om.on_signal(OrbSignal::SELL, 30733.25, "orb_breakout_short");
        ASSERT(sent_type == 1 && !sent_buy);                                   // LIMIT sell
        ASSERT(std::abs(sent_px - (30733.25 - ticks * 0.25)) < 1e-9);         // 4 → 30732.25, 8 → 30731.25
    }
}

// ─── Conviction stack: the strategy asks for N units, qty_max caps them, consumed once (2026-10-11) ─────────────
TEST(entry_units_from_strategy_capped_by_qty_max) {
    OrbConfig c = make_cfg(true); c.qty = 1; c.qty_max = 3;
    Fixture f(c);
    f.om.set_entry_units(4);
    f.om.on_signal(OrbSignal::BUY, 19000.0, "hold_long");
    ASSERT(f.om.position_snapshot().qty == 3);            // 4 asked, capped at 3
    sim_entry_fill(f, 19000.0); sim_exit_fill(f, 19010.0);
    f.om.on_signal(OrbSignal::BUY, 19000.0, "hold_long");  // no units set this time → config qty
    ASSERT(f.om.position_snapshot().qty == 1);
    sim_entry_fill(f, 19000.0); sim_exit_fill(f, 19010.0);
    OrbConfig c2 = make_cfg(true); c2.qty = 1; c2.qty_max = 0;
    Fixture g(c2); g.om.set_entry_units(2); g.om.on_signal(OrbSignal::BUY, 19000.0, "hold_long");
    ASSERT(g.om.position_snapshot().qty == 2);            // no cap → 2
}

// E1 (trend drive_stop_atr, 2026-10-14): a per-trade stop distance also scales the tp_r target —
// target = entry ± tp_r × that distance, not tp_r × cfg sl_points.
TEST(per_trade_stop_dist_scales_tp_r_target) {
    OrbConfig c = make_cfg(true); c.sl_points = 10.0; c.tp_r = 3.0; c.trail_be_trigger = 1e6; c.trail_step = 1e6;
    Fixture f(c);
    f.om.on_signal(OrbSignal::BUY, 19000.0, "drive_market_long", 0.0, /*desired_sl_dist=*/20.0);
    sim_entry_fill(f, 19000.0);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 18980.0, 0.001);          // fill − 20, not − sl_points
    f.om.check_trail_and_stop(19045.0);                                     // past 3 × sl_points (30), short of 3 × 20
    ASSERT(f.om.position_snapshot().state == PosState::LONG);
    f.om.check_trail_and_stop(19060.25);                                    // 3 × 20 = 60 → take-profit exit
    ASSERT(f.om.position_snapshot().state != PosState::LONG);
}

// 2026-11-12: be_r moves the stop to entry at be_r × the per-trade stop distance (live, like PaperBroker) — the 10:00
// scale-out runner breaks even at +1R; trail_be_trigger (huge here) is not used when be_r and a stop distance exist.
TEST(be_r_moves_stop_at_r_multiple_of_trade_stop) {
    OrbConfig c = make_cfg(true); c.sl_points = 10.0; c.be_r = 1.0; c.trail_be_trigger = 1e6; c.trail_be_offset = 0.0; c.trail_step = 1e6;
    Fixture f(c);
    f.om.on_signal(OrbSignal::BUY, 19000.0, "path_dir_long", 0.0, /*desired_sl_dist=*/40.0);
    sim_entry_fill(f, 19000.0);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 18960.0, 0.001);
    f.om.check_trail_and_stop(19039.0);                                     // +39 < 1R (40): no move
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 18960.0, 0.001);
    f.om.check_trail_and_stop(19040.25);                                    // +1R: stop to entry
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 19000.0, 0.001);
    ASSERT(f.om.position_snapshot().state == PosState::LONG);
}
TEST(be_r_zero_keeps_trail_be_trigger) {
    OrbConfig c = make_cfg(true); c.sl_points = 10.0; c.be_r = 0.0; c.trail_be_trigger = 15.25; c.trail_be_offset = 0.0; c.trail_step = 1e6;
    Fixture f(c);
    f.om.on_signal(OrbSignal::BUY, 19000.0, "path_dir_long", 0.0, /*desired_sl_dist=*/40.0);
    sim_entry_fill(f, 19000.0);
    f.om.check_trail_and_stop(19016.0);                                     // +16 ≥ 15.25 pts → entry
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 19000.0, 0.001);
}

// 2026-11-02 trend multi: set_entry_tp_r gives THIS position its own R target (3R here, config 1R); 0 = no target at all.
TEST(per_trade_tp_r_overrides_config) {
    OrbConfig c = make_cfg(true); c.sl_points = 10.0; c.tp_r = 1.0; c.trail_be_trigger = 1e6; c.trail_step = 1e6;
    Fixture f(c);
    f.om.set_entry_tp_r(3.0);
    f.om.on_signal(OrbSignal::BUY, 19000.0, "opening_drive", 0.0, /*desired_sl_dist=*/20.0);
    sim_entry_fill(f, 19000.0);
    f.om.check_trail_and_stop(19030.0);                                     // past the config's 1R (20), short of 3R (60)
    ASSERT(f.om.position_snapshot().state == PosState::LONG);
    f.om.check_trail_and_stop(19060.25);                                    // 3R → take-profit exit
    ASSERT(f.om.position_snapshot().state != PosState::LONG);
}
TEST(per_trade_tp_r_zero_means_no_target) {
    OrbConfig c = make_cfg(true); c.sl_points = 10.0; c.tp_r = 1.0; c.trail_be_trigger = 1e6; c.trail_step = 1e6;
    Fixture f(c);
    f.om.set_entry_tp_r(0.0);
    f.om.on_signal(OrbSignal::BUY, 19000.0, "hold", 0.0, /*desired_sl_dist=*/1000.0);
    sim_entry_fill(f, 19000.0);
    f.om.check_trail_and_stop(19500.0);                                     // far past any R target → still long
    ASSERT(f.om.position_snapshot().state == PosState::LONG);
}

// 2026-11-05 wick_flag (validation V5): the strategy's stop and target as PRICES — a worse fill keeps the stop past the wick and the
// measured-move target where the research put them (not fill ∓ R / fill ± R·tp_r); a fill already beyond the stop falls back.
TEST(abs_bracket_kept_on_a_worse_fill) {
    OrbConfig c = make_cfg(false); c.sl_points = 10.0; c.tp_r = 0.0; c.trail_be_trigger = 1e6; c.trail_step = 1e6;
    Fixture f(c);
    f.om.set_entry_tp_r(26.0 / 5.5);                                         // what the strategy also hands over (ignored now)
    f.om.set_entry_abs_bracket(119.75, 151.25);                              // trigger 125.25, stop 119.75, target 125.25 + 26
    f.om.on_signal(OrbSignal::BUY, 125.25, "wick_flag_1m", 0.0, /*desired_sl_dist=*/5.5);
    sim_entry_fill(f, 126.25);                                               // 4 ticks of slippage
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 119.75, 0.001);           // not 126.25 − 5.5 = 120.75
    f.om.check_trail_and_stop(151.0);                                        // short of 151.25 (fill + 26 = 152.25 would be wrong too)
    ASSERT(f.om.position_snapshot().state == PosState::LONG);
    f.om.check_trail_and_stop(151.25);                                       // the absolute target → take-profit exit
    ASSERT(f.om.position_snapshot().state != PosState::LONG);
}
TEST(abs_bracket_falls_back_when_fill_is_past_the_stop) {
    OrbConfig c = make_cfg(false); c.sl_points = 10.0; c.tp_r = 0.0; c.trail_be_trigger = 1e6; c.trail_step = 1e6;
    Fixture f(c);
    f.om.set_entry_abs_bracket(130.0, 160.0);                                // nonsense for a long filled at 126.25 (stop above the fill)
    f.om.on_signal(OrbSignal::BUY, 125.25, "wick_flag_1m", 0.0, /*desired_sl_dist=*/5.5);
    sim_entry_fill(f, 126.25);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 120.75, 0.001);           // distance-based: fill 126.25 − 5.5
}
TEST(abs_bracket_is_consumed_once) {
    OrbConfig c = make_cfg(false); c.sl_points = 10.0; c.tp_r = 0.0; c.trail_be_trigger = 1e6; c.trail_step = 1e6;
    Fixture f(c);
    f.om.set_entry_abs_bracket(119.75, 151.25);
    f.om.on_signal(OrbSignal::BUY, 125.25, "wick_flag_1m", 0.0, 5.5); sim_entry_fill(f, 125.25); sim_exit_fill(f, 130.0);
    f.om.on_signal(OrbSignal::BUY, 200.0, "other", 0.0, 5.0); sim_entry_fill(f, 200.0);
    ASSERT_NEAR(f.om.position_snapshot().sl_price, 195.0, 0.001);            // the next entry uses its own distance
}


// 2026-11-10 (multi-leg review, problem 4): a PARTIALLY filled protective stop leaves the exchange net between
// held − filled and held while the position is still LONG — that must read as consistent, not as a mismatch.
TEST(net_consistent_with_partial_stop_fill) {
    OrbConfig c = make_cfg(false); c.qty = 3;
    Fixture f(c);
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    ASSERT_EQ(f.om.state(), PosState::LONG);
    ASSERT(f.om.net_qty_consistent(3));
    ASSERT(!f.om.net_qty_consistent(2));                 // no partial yet → 2 is a mismatch
    auto snap = f.om.position_snapshot();
    f.om.on_fill_notification(snap.basket_id_stop, 18990.0, 1, /*is_entry_fill=*/false);   // stop: 1 of 3 filled
    if (f.om.state() == PosState::LONG) {
        ASSERT(f.om.net_qty_consistent(2));               // 3 − 1 filled
        ASSERT(f.om.net_qty_consistent(3));               // report not caught up yet
        ASSERT(!f.om.net_qty_consistent(1));              // more than filled → mismatch
        ASSERT(!f.om.net_qty_consistent(4));
    }
}

// 2026-11-10 (multi-leg review, problem 5): a stale stop that fires after the trade closed is unwound by the quantity that
// FILLED (cumulative notifications → only the increment), not by cfg_.qty; a repeated notification sends nothing.
TEST(stale_stop_unwind_uses_filled_qty) {
    OrbConfig c = make_cfg(false); c.qty = 3;
    Fixture f(c);
    f.om.on_signal(OrbSignal::BUY, 19000.0, "orb_breakout");
    sim_entry_fill(f, 19000.0);
    const std::string stop = f.om.position_snapshot().basket_id_stop;
    f.om.set_stop_server_basket("SERVER-STALE-Q");
    f.om.flatten_now("eod", 19005.0);
    sim_exit_fill(f, 19005.0);
    ASSERT(f.om.is_flat());
    std::size_t n0 = f.sent_qty.size();
    f.om.on_fill_notification(stop, 18995.0, 2, false);   // stale stop: 2 filled
    ASSERT(f.sent_qty.size() == n0 + 1);
    ASSERT_EQ(f.sent_qty.back(), 2);
    // Later notifications for the same basket: the stale-stop guard was consumed by the first unwind, so they take the
    // existing ghost path (entries halted, the net reconciler squares the exchange) — never a second full-size unwind.
    f.om.on_fill_notification(stop, 18995.0, 2, false);   // same cumulative again
    f.om.on_fill_notification(stop, 18994.0, 3, false);   // the last contract
    for (std::size_t i = n0 + 1; i < f.sent_qty.size(); ++i) ASSERT(f.sent_qty[i] <= 1);
    ASSERT(f.om.is_entry_halted() || f.sent_qty.size() == n0 + 1);
}

int main() {
    RUN(initial_state_is_flat);
    RUN(abs_bracket_kept_on_a_worse_fill);
    RUN(abs_bracket_falls_back_when_fill_is_past_the_stop);
    RUN(abs_bracket_is_consumed_once);
    RUN(buy_signal_when_flat_triggers_send);
    RUN(entry_fill_transitions_to_long);
    RUN(entry_fill_records_price);
    RUN(sell_entry_fill_transitions_to_short);
    RUN(trail_activates_and_moves_stop);
    RUN(flatten_now_from_long_sends_exit);
    RUN(signal_rejected_when_risk_halted);
    RUN(signal_ignored_when_not_flat);
    RUN(entry_rejection_reverts_to_flat);
    RUN(exit_rejection_halts_after_three_retries);
    RUN(pop_trade_completed_returns_true_once);
    RUN(pnl_calculation_long_correct);
    RUN(pnl_calculation_short_loss_correct);
    RUN(dry_run_auto_fills_on_signal);
    RUN(flatten_now_when_already_flat_is_noop);
    RUN(flatten_now_cancels_pending_entry);
    RUN(software_sl_fires_when_no_exchange_stop);
    RUN(mfe_and_mae_tracked_correctly);
    RUN(unknown_exit_cancels_stop);
    RUN(all_exit_paths_cancel_stop);
    RUN(seed_cancelled_stops_populates_guard);
    RUN(on_cancel_confirmed_removes_from_guard);
    RUN(recancel_pending_stops_resends_cancels);
    RUN(on_cancel_confirmed_by_server_basket_resolves_external_cancel);
    RUN(ghost_fill_halts_entries);
    RUN(confirm_exchange_flat_clears_ghost_halt);
    RUN(second_fill_while_ghost_halted_is_manual_not_ghost);
    RUN(register_unwind_basket_fill_not_ghost);
    RUN(register_unwind_basket_clears_ghost_halt);
    RUN(stale_stop_full_recovery_flow);
    RUN(exit_rejection_halt_not_cleared_by_exchange_flat);
    RUN(sl_tier2_fires_after_breach_timeout);
    RUN(sl_tier2_resets_on_price_recovery);
    RUN(trail_be_triggers_cancel_resubmit);
    RUN(trail_suppression_prevents_rapid_resubmit);
    RUN(be_retraced_price_uses_breach_not_market_exit);
    RUN(eod_flatten_during_pending_exit_is_noop);
    RUN(be_trigger_below_be_sl_no_immediate_exit);
    RUN(stop_resubmit_race_fires_immediate_software_sl);
    RUN(cancel_uses_server_basket_id_when_mapped);
    RUN(recancel_window_uses_server_ids_after_trade_close);
    RUN(stale_stop_detected_after_trade_close_via_last_stop_for_unwind);
    RUN(lifecycle_long_be_stop_fills_closes_to_flat);
    RUN(lifecycle_long_trail_step_stop_fills_closes_to_flat);
    RUN(lifecycle_short_trail_step_stop_fills_closes_to_flat);
    RUN(lifecycle_long_multiple_trail_steps_closes_to_flat);
    RUN(check_trail_returns_false_when_sl_unchanged);
    RUN(software_sl_does_not_fire_when_only_in_memory_sl_breached);
    RUN(is_exit_basket_recognized_after_flatten_now);
    RUN(is_exit_basket_recognized_after_stop_rejection_software_sl);
    RUN(stop_tracked_in_db_on_submit);
    RUN(stop_removed_from_db_on_natural_fire);
    RUN(flat_purge_keeps_db_entry_for_in_flight_cancel);
    RUN(server_id_persisted_on_trail_cancel);
    RUN(exit_send_failure_reverts_to_position_and_restores_stop);
    RUN(stuck_exit_retry_resends_exit_and_unwinds_late_fill);
    RUN(late_stop_fire_cleans_server_reverse_map);
    RUN(gateway_reject_resolved_via_server_basket_map_entry);
    RUN(gateway_reject_resolved_via_server_basket_map_stop);
    RUN(stop_reject_matched_by_stop_server_basket);
    RUN(pending_entry_timeout_cancels_and_reverts_to_flat);
    RUN(tid352_duplicate_fill_after_tid351_is_deduped);
    RUN(tid352_duplicate_exit_fill_does_not_ghost_halt);
    RUN(pnl_scales_with_qty_and_commission_rt);
    RUN(pnl_short_loss_scales_with_qty_and_commission_rt);
    RUN(be_move_smaller_than_trail_step_reaches_exchange);
    RUN(multi_lot_partial_fills_record_vwap_entry_and_exit);
    RUN(client_only_cancel_guard_survives_flat_purge_and_unwinds_late_fire);
    RUN(late_server_map_resends_cancel_for_cancelled_stop);
    RUN(cancel_failed_readopts_old_stop_while_in_trade);
    RUN(cancel_failed_while_flat_keeps_guard);
    RUN(net_qty_consistent_by_state);
    RUN(net_reconciler_acts_once_after_grace);

    RUN(mtf_entry_uses_desired_sl_dist_not_cfg_sl_points);
    RUN(mtf_entry_zero_dist_falls_back_to_cfg_sl_points);
    RUN(mtf_external_stop_tightens_long);
    RUN(mtf_external_stop_never_loosens_long);
    RUN(mtf_external_stop_tightens_short);
    RUN(mtf_external_stop_ignores_nan_or_nonpositive);
    RUN(mtf_external_stop_noop_when_flat);
    RUN(mtf_external_stop_tier2_fires_after_breach_timeout);
    RUN(mtf_stops_snapped_to_tick_adverse);
    RUN(entry_limit_uses_entry_offset_ticks);
    RUN(entry_units_from_strategy_capped_by_qty_max);
    RUN(per_trade_stop_dist_scales_tp_r_target);
    RUN(per_trade_tp_r_overrides_config);
    RUN(be_r_moves_stop_at_r_multiple_of_trade_stop);
    RUN(be_r_zero_keeps_trail_be_trigger);
    RUN(per_trade_tp_r_zero_means_no_target);
    RUN(net_consistent_with_partial_stop_fill);
    RUN(stale_stop_unwind_uses_filled_qty);

    std::cout << "\n" << (tests_run - tests_failed) << "/" << tests_run << " passed\n";
    return tests_failed > 0 ? 1 : 0;
}
