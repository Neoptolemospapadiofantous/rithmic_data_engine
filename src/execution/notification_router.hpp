// notification_router.hpp — the executor's policy for exchange notifications
// that do not belong to the order we expected. Kept out of executor_main.cpp so
// it is unit-testable; tests/execution/test_incident_replay.cpp replays the
// 2026-09-23 sequence through these functions with the log's own values.
#pragma once

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <functional>
#include <string>

#include "order_manager.hpp"

namespace notif {

// A fill on our account whose user_tag is not the current entry/stop/exit.
enum class UnownedFill { OTHER_ACCOUNT, DUPLICATE, GUARDS_RUN, HALTED };

// FLAT → run the order manager's stale-stop guards (cancelled stop → unwind,
// unknown → ghost-halt). In a trade → halt entries; the tid=451 reconciliation
// unwinds any net mismatch. Until 2026-09-23 this fill was ignored outright.
// The same fill is delivered twice (tid=352 exchange notification and the tid=351
// COMPLETE), and by the second delivery the basket is already closed, so it looks
// unowned. Ask this BEFORE logging anything alarming: a duplicate of a fill we
// already booked is routine on every exit, not an incident.
inline bool unowned_fill_is_duplicate(OrderManager& om, const std::string& client_id,
                                      const std::string& server_basket, int qty) {
    const std::string key = client_id.empty() ? server_basket : client_id;
    return om.fill_already_processed(key, qty);
}

inline UnownedFill handle_unowned_fill(OrderManager& om,
                                       const std::string& client_id,
                                       const std::string& server_basket,
                                       const std::string& notif_account,
                                       const std::string& our_account,
                                       double px, int qty,
                                       const std::function<void(const std::string&)>& halt,
                                       bool dup_checked = false) {
    if (!notif_account.empty() && notif_account != our_account) return UnownedFill::OTHER_ACCOUNT;
    // unowned_fill_is_duplicate() MARKS the fill as seen. A caller that already asked it (the executor does, to keep the log
    // quiet on routine duplicates) passes dup_checked=true — asking twice made every first delivery read as a duplicate, so
    // neither the stale-stop guards (flat) nor the halt (in a trade) ever ran from the executor (found 2026-12-08).
    if (!dup_checked && unowned_fill_is_duplicate(om, client_id, server_basket, qty)) return UnownedFill::DUPLICATE;
    const std::string key = client_id.empty() ? server_basket : client_id;
    if (om.is_flat()) {
        om.on_fill_notification(key, px, qty, /*is_entry_fill=*/false);
        return UnownedFill::GUARDS_RUN;
    }
    halt("unowned_fill_in_trade");
    return UnownedFill::HALTED;
}

// tid=351 cancel outcomes. notify_type 3 = cancel acknowledged; 17 (or the
// status text) = "Cancellation Failed": the order is STILL WORKING.
enum class CancelNotice { ACKED, FAILED, IGNORED };

inline CancelNotice handle_cancel_notification(OrderManager& om, int notify_type,
                                               const std::string& status,
                                               const std::string& user_tag,
                                               const std::string& basket) {
    if (notify_type == 17 || status == "Cancellation Failed") {
        om.on_cancel_failed(!user_tag.empty() ? user_tag : basket);
        return CancelNotice::FAILED;
    }
    if (notify_type == 3) {
        if (!user_tag.empty()) om.on_cancel_confirmed(user_tag);
        else                   om.on_cancel_confirmed_by_server_basket(basket);
        return CancelNotice::ACKED;
    }
    return CancelNotice::IGNORED;
}

// What closes the gap between what the exchange holds and what we hold.
//   • we are FLAT, exchange holds N          → trade N away (the 2026-09-23 case)
//   • same direction, exchange holds MORE    → trade the extra away, keep our trade
//   • exchange holds LESS / flipped / zero   → our position was closed externally
//     (manual RTrader close, broker liquidation): close whatever is left and
//     ADOPT flat — never re-enter to "match our book".
struct UnwindPlan { int qty = 0; bool is_buy = false; int expected = 0; bool adopt_flat = false; };

inline UnwindPlan plan_unwind(int exchange_net, const Position& snap, int cfg_qty) {
    int held = snap.qty > 0 ? snap.qty : cfg_qty;
    UnwindPlan p;
    p.expected = (snap.state == PosState::LONG)  ? +held
               : (snap.state == PosState::SHORT) ? -held : 0;
    int target;
    if (p.expected == 0) {
        target = 0;
    } else if ((exchange_net > 0) == (p.expected > 0) &&
               std::abs(exchange_net) >= std::abs(p.expected)) {
        target = p.expected;                       // extra contracts in our direction
    } else {
        target = 0;                                // externally closed / flipped
        p.adopt_flat = true;
    }
    int diff = exchange_net - target;
    p.qty    = std::abs(diff);
    p.is_buy = diff < 0;
    return p;
}

// Entry-order watchdog (2026-10-01): when the order manager cancels a timed-out entry it goes FLAT,
// but the strategy set in_position when it emitted the signal and only clears it on a trade-end
// notice. Without this release the strategy ignored every later breakout for the rest of the
// session (2026-10-01: a 09:48 ET short limit missed by 1 tick, cancelled at 10 s, then no entry on
// the 09:51 re-cross). The attempt still counts toward max_daily_trades, like any other unfilled signal.
template <class Strategy>
inline void release_strategy_after_entry_timeout(Strategy& strategy) {
    strategy.notify_trade_filled(OrbSignal::FLATTEN_EOD, "entry_timeout");
}

// Stale-feed entry gate (2026-10-01): seconds the tick behind a signal trails the wall clock, and
// whether that is too old to trade on. max_lag_s <= 0 or no tick yet = gate off.
inline double feed_lag_s(int64_t now_us, int64_t tick_us) { return (double)(now_us - tick_us) / 1e6; }
inline bool feed_too_stale(int64_t now_us, int64_t tick_us, double max_lag_s) {
    return max_lag_s > 0.0 && tick_us > 0 && feed_lag_s(now_us, tick_us) > max_lag_s;
}

// Feed delay per minute (2026-11-26, after the 2026-11-25 09:49 skip — 17.7 s behind, cause not found in the logs): the worst and the
// latest delay of the ticks processed since the last take(), so the executor can print one line a minute and a delay can be matched
// to what the box was doing. Ticks without a timestamp are ignored.
struct FeedLagMinute {
    double max_s = 0.0, last_s = 0.0; int n = 0;
    void add(int64_t now_us, int64_t tick_us) {
        if (tick_us <= 0) return;
        last_s = feed_lag_s(now_us, tick_us); if (n == 0 || last_s > max_s) max_s = last_s; ++n;
    }
    struct Out { double max_s, last_s; int n; };
    Out take() { Out o{max_s, last_s, n}; max_s = last_s = 0.0; n = 0; return o; }
};

// Rithmic sends balances / P&L as decimal strings; empty means absent.
inline double parse_decimal(const std::string& s) {
    return s.empty() ? std::nan("") : std::strtod(s.c_str(), nullptr);
}

inline bool broker_loss_breached(double day_pnl, double daily_loss_limit) {
    return !std::isnan(day_pnl) && daily_loss_limit < 0.0 && day_pnl <= daily_loss_limit;
}

// Prop-firm trailing drawdown on the BROKER's numbers. The high-water mark is the
// highest of: the starting balance, the persisted mark, and every balance the PNL plant
// has reported; NaN inputs are skipped. The executor's own risk gauge is synthetic
// (starting balance + our trade log, per strategy/instrument until 2026-09-30) and on
// 2026-09-29 believed it had $1,000 of room while the account had $321.76.
inline double broker_hwm(double prev_hwm, double starting_balance, double balance) {
    double h = std::isnan(prev_hwm) ? starting_balance : std::max(prev_hwm, starting_balance);
    if (!std::isnan(balance) && balance > h) h = balance;
    return h;
}
// May this balance raise the high-water mark? Intraday-trailing account: always. End-of-day trailing (OrbConfig::trailing_eod):
// only a balance seen while flat outside the New York session (before 09:30 or from 16:00 ET) — the day's final balance.
inline bool hwm_mark_allowed(bool trailing_eod, bool flat, int et_minute_of_day) {
    if (!trailing_eod) return true;
    return flat && (et_minute_of_day < 9 * 60 + 30 || et_minute_of_day >= 16 * 60);
}
// The prop firm's floor: hwm − trailing_cap, stopped at `floor_lock` when one is set (> 0; funded accounts past their
// buffer — OrbConfig::drawdown_floor_lock). floor_lock 0 = the floor trails forever (unchanged behaviour).
inline double broker_floor(double hwm, double trailing_cap, double floor_lock = 0.0) {
    const double f = hwm - trailing_cap;
    return floor_lock > 0.0 ? std::min(f, floor_lock) : f;
}
inline bool broker_drawdown_breached(double balance, double hwm, double trailing_cap, double floor_lock = 0.0) {
    return !std::isnan(balance) && !std::isnan(hwm) && trailing_cap > 0.0 &&
           balance <= broker_floor(hwm, trailing_cap, floor_lock);
}
// Dollars left before the trailing cap trips (negative = already through it).
inline double broker_drawdown_room(double balance, double hwm, double trailing_cap, double floor_lock = 0.0) {
    return balance - broker_floor(hwm, trailing_cap, floor_lock);
}
// Peak account equity while a position is open, tick by tick (2026-10-05). Tradeify trails the
// INTRADAY peak including open profit; the tid=451 balance is only sampled, so on 2026-10-02 our
// mark (25,143.12) sat $46.74 under Tradeify's (25,189.86) and the guard believed it had room it
// did not. Estimate = last FLAT balance + (best open move + margin) x point value x qty; the margin
// covers a print the broker saw and we did not (Tradeify's mark implies ~1.3 pt beyond our highest
// recorded tick that day). NaN when there is nothing to add.
inline double open_equity_peak(double flat_balance, double mfe_pts, double margin_pts,
                               double point_value, int qty) {
    if (std::isnan(flat_balance) || qty <= 0 || point_value <= 0.0 || mfe_pts <= 0.0) return std::nan("");
    return flat_balance + (mfe_pts + std::max(0.0, margin_pts)) * point_value * qty;
}

} // namespace notif
