// day_guard.hpp — the executor's OWN day P&L incl. the open leg, for daily_loss_flatten / daily_profit_cap.
//
// Until 2026-11-04 the executor checked the day cap only on the broker's tid=451 day P&L. A dry-run executor opens no
// PNL plant, so the cap never fired there, and live it depended on tid=451 arriving. The scorecard found the cost: the
// 11-02 Monday long (no stop, by design) reached −$1,240.82 per MNQ intraday against a 25K account's $1,000 trailing
// drawdown while daily_loss_limit (realised only) watched. Now every tick also checks realised-today + the open leg
// (whichever of the two numbers trips first flattens). DB-free; tests in tests/execution/test_risk_manager.cpp.
#pragma once
#include <cmath>

namespace day_guard {

// Unrealised $ of the open leg at `last_px`: dir +1 long / −1 short / 0 flat. A missing price or entry → 0.
inline double open_leg_usd(int dir, double entry_px, int qty, double last_px, double point_value) {
    if (dir == 0 || qty <= 0 || !(entry_px > 0.0) || !(last_px > 0.0) || !std::isfinite(point_value)) return 0.0;
    return (last_px - entry_px) * dir * point_value * qty;
}

enum class Hit { None, ProfitCap, LossFlatten };

// Same edges as RiskManager::check_day_cap: cap > 0 enables the profit cap, flatten < 0 the loss flatten.
inline Hit check(double day_pnl_incl_open, double profit_cap, double loss_flatten) {
    if (!std::isfinite(day_pnl_incl_open)) return Hit::None;
    if (profit_cap > 0.0 && day_pnl_incl_open >= profit_cap) return Hit::ProfitCap;
    if (loss_flatten < 0.0 && day_pnl_incl_open <= loss_flatten) return Hit::LossFlatten;
    return Hit::None;
}

}  // namespace day_guard
