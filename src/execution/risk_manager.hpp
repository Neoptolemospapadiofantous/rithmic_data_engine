#pragma once
/*  ═══════════════════════════════════════════════════════════════════════════
    risk_manager.hpp — Legends 50K risk enforcement in C++

    Rules enforced:
      1. Trailing drawdown cap: equity must not fall more than $2500 below
         the peak equity reached since account inception (rolling).
         Note: this is from the PEAK, not from starting capital.
      2. Consistency cap: no single day can account for more than 30% of
         total cumulative profit.
      3. Max daily trades (handled by OrbStrategy — risk_manager just enforces
         the hard stop on dollar loss).
      4. Max daily loss (implicit via trailing drawdown — once equity drops
         $2500 from peak, halt for the day).

    All state is updated via on_fill_pnl() after each trade closes.
    check_limits() is called before each new signal is accepted.
    ═══════════════════════════════════════════════════════════════════════════ */
#include "orb_config.hpp"
#include <algorithm>
#include "log.hpp"
#include <atomic>
#include <cmath>
#include <cstdio>
#include <limits>
#include <mutex>
#include <string>

class RiskManager {
public:
    explicit RiskManager(const OrbConfig& cfg, double starting_equity = 50000.0)
        : cfg_(cfg)
        , equity_(starting_equity)
        , peak_equity_(starting_equity)
        , total_profit_(0.0)
        , daily_pnl_(0.0)
        , halted_(false)
    {}

    // ── Seed historical P&L from DB on startup (call once after DB connect) ──
    void seed_total_profit(double historical_pnl) {
        std::lock_guard<std::mutex> lk(mu_);
        total_profit_ = historical_pnl;
        LOG("[RISK] Seeded total_profit=%.2f from DB", total_profit_);
    }

    // ── Seed today's realized P&L from DB on startup (call once after DB connect) ──
    // Required for intra-day restarts (cycle mode restarts deliberately): without
    // this, a process that already lost money today restarts with daily_pnl_=0 and
    // can lose the full daily limit again. It also keeps the consistency-cap
    // "prior profit" (total_profit_ - daily_pnl_) correct: get_total_pnl() already
    // includes today's trades, so seeding daily_pnl_ excludes them from "prior".
    void seed_daily_pnl(double today_pnl) {
        std::lock_guard<std::mutex> lk(mu_);
        daily_pnl_ = today_pnl;
        LOG("[RISK] Seeded daily_pnl=%.2f from DB", daily_pnl_);
    }

    // ── Called at start of each trading day ───────────────────────────────────
    // Clears the daily P&L accumulator. Halts are cleared ONLY when their reason
    // is daily_loss_limit — a trailing-drawdown or consistency-cap breach is an
    // account-level (prop-firm account-killing) event and must survive midnight
    // until clear_halt() is invoked manually.
    void reset_daily() {
        std::lock_guard<std::mutex> lk(mu_);
        daily_pnl_ = 0.0;
        if (halted_) {
            if (halt_reason_.rfind("daily_loss_limit", 0) == 0 || halt_reason_.rfind("daily_profit_cap", 0) == 0 ||
                halt_reason_.rfind("daily_loss_flatten", 0) == 0) {
                LOG("[RISK] Daily reset — %s halt cleared", halt_reason_.substr(0, halt_reason_.find(':')).c_str());
                halted_ = false;
                halt_reason_.clear();
            } else {
                LOG("[RISK] Daily reset — halt persists (%s); manual clear_halt() required",
                    halt_reason_.c_str());
            }
        }
        LOG("[RISK] Daily reset — equity=%.2f peak=%.2f total_profit=%.2f",
            equity_, peak_equity_, total_profit_);
    }

    // ── Manual halt reset (operator action after reviewing a drawdown/consistency halt) ──
    void clear_halt() {
        std::lock_guard<std::mutex> lk(mu_);
        if (!halted_) return;
        LOG("[RISK] Manual halt clear — previous reason: %s", halt_reason_.c_str());
        halted_ = false;
        halt_reason_.clear();
    }

    // ── Called after each trade closes ────────────────────────────────────────
    // pnl_usd: positive = profit, negative = loss (after commissions)
    void on_trade_pnl(double pnl_usd) {
        std::lock_guard<std::mutex> lk(mu_);
        if (!std::isfinite(pnl_usd)) {
            halt("non_finite_pnl: " + std::to_string(pnl_usd));
            return;
        }

        equity_       += pnl_usd;
        daily_pnl_    += pnl_usd;
        total_profit_ += pnl_usd;

        // Update rolling equity peak
        if (equity_ > peak_equity_) peak_equity_ = equity_;

        // Check daily loss limit (Legends: -$1000/day)
        if (cfg_.daily_loss_limit < 0.0 && daily_pnl_ <= cfg_.daily_loss_limit) {
            halt("daily_loss_limit: daily_pnl $" +
                 std::to_string(daily_pnl_) + " <= limit $" +
                 std::to_string(cfg_.daily_loss_limit));
            return;
        }
        if (check_day_cap(daily_pnl_, "realised")) return;

        // Check trailing drawdown from peak
        double drawdown = peak_equity_ - equity_;
        if (drawdown_hit(equity_)) {
            halt("trailing_drawdown_cap: drawdown $" +
                 std::to_string(drawdown) + " >= cap $" +
                 std::to_string(cfg_.trailing_drawdown_cap));
            return;
        }

        // Consistency cap: today's profit must not exceed 30% of prior cumulative profit.
        // Skipped in cycle_mode (each cycle is a short independent session, not a full
        // trading day — the cap is meaningless when daily_pnl_ resets every 20 minutes).
        // Also skipped when prior history is thin (<$500) to avoid test-trade false fires.
        double prior_profit = total_profit_ - daily_pnl_;
        // consistency_cap_pct <= 0 = off (the paper fleet: per-strategy P&L is small and lumpy, the cap froze hold-mode
        // strategies for the rest of a replay after one big day — found by the 2026-10-11 validation replay).
        if (cfg_.consistency_cap_pct > 0.0 && !cfg_.cycle_mode && prior_profit >= 500.0 && daily_pnl_ > 0.0) {
            double daily_fraction = daily_pnl_ / prior_profit;
            if (daily_fraction > cfg_.consistency_cap_pct) {
                halt("consistency_cap: today=" + std::to_string(daily_pnl_)
                     + " / prior=" + std::to_string(prior_profit)
                     + " = " + std::to_string(daily_fraction * 100.0)
                     + "% (cap " + std::to_string(cfg_.consistency_cap_pct * 100.0) + "%)");
                return;
            }
        }

        LOG("[RISK] Trade P&L: %.2f | daily=%.2f | equity=%.2f | peak=%.2f | dd=%.2f",
            pnl_usd, daily_pnl_, equity_, peak_equity_, peak_equity_ - equity_);
    }

    // Trailing drawdown reached at this equity? peak − cap, stopped at drawdown_floor_lock when one is set (funded
    // accounts past their buffer). Lock 0 = the original test (peak − equity >= cap), kept bit-for-bit.
    bool drawdown_hit(double eq) const {
        if (cfg_.drawdown_floor_lock > 0.0)
            return eq <= std::min(peak_equity_ - cfg_.trailing_drawdown_cap, cfg_.drawdown_floor_lock);
        return peak_equity_ - eq >= cfg_.trailing_drawdown_cap;
    }

    // ── Check before accepting a new signal ───────────────────────────────────
    // Returns true if trading is permitted.
    bool can_trade(std::string& reason) const {
        std::lock_guard<std::mutex> lk(mu_);
        if (halted_) {
            reason = halt_reason_;
            return false;
        }
        // Re-check daily loss limit
        if (cfg_.daily_loss_limit < 0.0 && daily_pnl_ <= cfg_.daily_loss_limit) {
            reason = "daily_loss_limit active";
            return false;
        }
        // Re-check drawdown in real time — includes unrealized P&L on any open
        // position fed via update_unrealized(), so a deep open loss trips the
        // trailing-drawdown gate before a new signal is accepted.
        if (drawdown_hit(equity_ + unrealized_pnl_)) {
            reason = "trailing_drawdown_cap active";
            return false;
        }
        // Broker room guard: the prop firm's trailing floor is measured on the BROKER balance
        // (fees, liquidations and other instances included), and the executor's own halt only
        // fires once that floor is reached — i.e. after the account has already failed. Refuse
        // any entry whose full stop the remaining room cannot absorb. Not sticky: a win that
        // rebuilds the room re-opens entries. Unset (NaN) until the PnL plant reports a balance.
        // Off per config (broker_room_guard false): the account trades until it passes or fails.
        if (cfg_.broker_room_guard && std::isfinite(broker_room_) && broker_room_ < entry_risk_usd()) {
            char buf[160];
            std::snprintf(buf, sizeof buf, "broker_room %.2f < one stop %.2f (sl %.2f pts x $%.2f x %d + fees)",
                          broker_room_, entry_risk_usd(), cfg_.sl_points, cfg_.point_value, cfg_.qty);
            reason = buf;
            return false;
        }
        return true;
    }

    // Dollars one stopped-out entry costs at the configured size: stop distance x $/pt x qty
    // plus round-trip fees. Slippage is not included (the measured live exit slippage is ~1.5
    // ticks), so a stop that slips can still overshoot the room by that much.
    double entry_risk_usd() const {
        return cfg_.sl_points * cfg_.point_value * cfg_.qty + cfg_.commission_rt * cfg_.qty;
    }

    // Latest broker room to the prop firm's trailing floor (balance − (HWM − cap)), from the
    // PnL plant's account updates. Gates NEW entries via can_trade(); never halts by itself.
    void set_broker_room(double room) {
        std::lock_guard<std::mutex> lk(mu_);
        if (!std::isfinite(room)) {
            LOG("[RISK] Ignoring non-finite broker room");
            return;
        }
        broker_room_ = room;
    }
    double broker_room() const { std::lock_guard<std::mutex> lk(mu_); return broker_room_; }

    bool can_trade() const {
        std::string ignored;
        return can_trade(ignored);
    }

    // ── Feed unrealized P&L of the open position (called from the tick path) ──
    // Moves the effective equity used by can_trade()'s drawdown check without
    // touching realized equity_ or peak_equity_. Call with 0.0 when flat.
    // Does not trigger halts by itself; it gates NEW entries via can_trade().
    void update_unrealized(double unrealized_pnl) {
        std::lock_guard<std::mutex> lk(mu_);
        if (!std::isfinite(unrealized_pnl)) {
            LOG("[RISK] Ignoring non-finite unrealized P&L update");
            return;
        }
        unrealized_pnl_ = unrealized_pnl;
        // The day cap counts the open position: the paper broker feeds every tick in position here, so the halt it latches is
        // what flattens the leg (PaperBroker step 4). Realised-only limits are untouched.
        if (!halted_) check_day_cap(daily_pnl_ + unrealized_pnl_, "incl. open");
    }

    // ── Update equity directly (e.g. from unrealised P&L on open position) ───
    // Not used for halt checking — only on_trade_pnl() triggers halts.
    void set_equity(double eq) {
        std::lock_guard<std::mutex> lk(mu_);
        equity_ = eq;
        if (eq > peak_equity_) peak_equity_ = eq;
    }

    double equity()       const { std::lock_guard<std::mutex> lk(mu_); return equity_; }
    double peak_equity()  const { std::lock_guard<std::mutex> lk(mu_); return peak_equity_; }
    double daily_pnl()    const { std::lock_guard<std::mutex> lk(mu_); return daily_pnl_; }
    double total_profit() const { std::lock_guard<std::mutex> lk(mu_); return total_profit_; }
    bool   halted()       const { return halted_.load(std::memory_order_acquire); }
    std::string halt_reason() const { std::lock_guard<std::mutex> lk(mu_); return halt_reason_; }

    struct Snapshot { double equity; double peak_equity; double daily_pnl; };
    Snapshot snapshot() const {
        std::lock_guard<std::mutex> lk(mu_);
        return { equity_, peak_equity_, daily_pnl_ };
    }

    // Halt on evidence this manager cannot see itself — the broker's own day P&L
    // (tid=451), which includes positions our trade log never recorded. Persists
    // like any other risk halt (live_sessions.risk_halted).
    void halt_external(const std::string& reason) {
        std::lock_guard<std::mutex> lk(mu_);
        halt(reason);
    }

private:
    void halt(const std::string& reason) {
        halted_      = true;
        halt_reason_ = reason;
        LOG("[RISK] HALTED — %s", reason.c_str());
    }
    // daily_profit_cap / daily_loss_flatten (OrbConfig): the day is done at either edge. Both cleared by reset_daily(). mu_ held.
    bool check_day_cap(double day, const char* basis) {
        if (cfg_.daily_profit_cap > 0.0 && day >= cfg_.daily_profit_cap) {
            halt("daily_profit_cap: day P&L $" + std::to_string(day) + " (" + basis + ") >= cap $" + std::to_string(cfg_.daily_profit_cap));
            return true;
        }
        if (cfg_.daily_loss_flatten < 0.0 && day <= cfg_.daily_loss_flatten) {
            halt("daily_loss_flatten: day P&L $" + std::to_string(day) + " (" + basis + ") <= $" + std::to_string(cfg_.daily_loss_flatten));
            return true;
        }
        return false;
    }

    OrbConfig   cfg_;
    mutable std::mutex mu_;

    double       equity_;
    double       peak_equity_;
    double       total_profit_;
    double       daily_pnl_;
    double       unrealized_pnl_ = 0.0;
    double       broker_room_    = std::numeric_limits<double>::quiet_NaN();
    std::atomic<bool> halted_;
    std::string  halt_reason_;
};
