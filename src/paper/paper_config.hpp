#pragma once
/*  ═══════════════════════════════════════════════════════════════════════════
    paper_config.hpp — paper fleet JSON config loader

    Local copy of the find_top_key/json_* idiom from orb_config.hpp (which we
    must NOT edit). Adds a balanced-object extractor so the "strategies" array
    of objects can be parsed: each element is extracted as a substring and then
    parsed with the same top-level-key extractors.

    Fleet config schema (config/paper_fleet.json):
    {
      "account_label": "tradeify",
      "symbol": "MNQ", "exchange": "CME",
      "point_value": 2.0, "tick_size": 0.25,
      "starting_balance": 25000.0,
      "daily_loss_limit": -500.0,          // ACCOUNT envelope daily loss
      "trailing_drawdown_cap": 1000.0,     // ACCOUNT envelope trailing DD
      "consistency_cap_pct": 0.30,
      "commission_rt": 1.0,
      "slippage_ticks": 1,
      "poll_ms": 100,
      "feed_gap_reset_secs": 300,          // tick hole > this: flat orb/trend strategies reset (no entries on the jump)
      "strategy_daily_loss_limit": -250.0, // per-strategy halt threshold
      "strategies": [
        {"id": "orb_5_15_10", "engine": "orb", "enabled": true,
         "params": { ... OrbConfig field overrides ... }}
      ]
    }
    ═══════════════════════════════════════════════════════════════════════════ */
#include "orb_config.hpp"
#include "paper_levels.hpp"

#include <fstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace paper {

struct FleetStrategy {
    std::string id;
    std::string engine = "orb";
    bool        enabled = true;
    std::string params_json;  // raw "{...}" text of the params object
};

struct FleetConfig {
    std::string account_label = "tradeify";
    std::string symbol        = "MNQ";
    std::string exchange      = "CME";
    // Feed symbol: what the collector actually writes to `ticks` (Rithmic
    // front-month, e.g. "NQ") — may differ from the traded instrument
    // label (`symbol`, e.g. "MNQ"; same price series, micro point value).
    // Empty → poll `symbol`.
    std::string feed_symbol;
    // Intermarket reference symbol polled alongside the primary feed and
    // fanned out to MTF strategies as 1m bars (SMT/correlation module).
    // Empty → no reference feed (SMT stays inert).
    std::string reference_symbol;
    double      point_value   = 2.0;
    double      tick_size     = 0.25;
    double      starting_balance      = 25000.0;
    double      daily_loss_limit      = -500.0;   // account envelope
    double      trailing_drawdown_cap = 1000.0;   // account envelope
    double      consistency_cap_pct   = 0.30;
    double      commission_rt         = 1.0;
    int         slippage_ticks        = 1;
    // Relative costs (2026-10-10, crypto history: a fixed $ commission and a fixed tick slippage set at
    // today's price over-charge 2020's $5k BTC 3-16x). When > 0 they REPLACE commission_rt /
    // slippage_ticks: commission_pct = round-trip fraction of notional (half on each fill, at its price),
    // slippage_bps = adverse slip in basis points of the fill price. 0 = off (NQ and every existing fleet).
    double      commission_pct        = 0.0;
    double      slippage_bps          = 0.0;
    int         poll_ms               = 100;
    double      strategy_daily_loss_limit = -250.0;  // per-strategy halt
    int         feed_gap_reset_secs   = 300;         // tick hole longer than this → flat orb/trend strategies restart their session
    // Start-up warm-up (2026-09-30): replay this many completed 1m bars of recorded ticks into every
    // strategy with entries suppressed before going live, so bar-history engines (mtf_scalper needs
    // warmup_bars=1500 completed bars; trend EMAs/ATR) do not start cold after a restart. The bar
    // count is resolved against bars_1m (weekends/halts cost no bars); 0 = old behaviour (5 min).
    int         warmup_bars           = 1600;

    std::vector<FleetStrategy> strategies;

    static FleetConfig from_file(const std::string& path) {
        std::ifstream f(path);
        if (!f) throw std::runtime_error("Cannot open fleet config: " + path);
        std::string text((std::istreambuf_iterator<char>(f)),
                          std::istreambuf_iterator<char>());

        FleetConfig c;
        c.account_label = json_str(text, "account_label", c.account_label);
        c.symbol        = json_str(text, "symbol",        c.symbol);
        c.exchange      = json_str(text, "exchange",      c.exchange);
        c.feed_symbol   = json_str(text, "feed_symbol",   c.feed_symbol);
        c.reference_symbol = json_str(text, "reference_symbol", c.reference_symbol);
        c.point_value   = json_dbl(text, "point_value",   c.point_value);
        c.tick_size     = json_dbl(text, "tick_size",     c.tick_size);
        c.starting_balance      = json_dbl(text, "starting_balance",      c.starting_balance);
        c.daily_loss_limit      = json_dbl(text, "daily_loss_limit",      c.daily_loss_limit);
        c.trailing_drawdown_cap = json_dbl(text, "trailing_drawdown_cap", c.trailing_drawdown_cap);
        c.consistency_cap_pct   = json_dbl(text, "consistency_cap_pct",   c.consistency_cap_pct);
        c.commission_rt         = json_dbl(text, "commission_rt",         c.commission_rt);
        c.slippage_ticks        = json_int(text, "slippage_ticks",        c.slippage_ticks);
        c.commission_pct        = json_dbl(text, "commission_pct",        c.commission_pct);
        c.slippage_bps          = json_dbl(text, "slippage_bps",          c.slippage_bps);
        c.poll_ms               = json_int(text, "poll_ms",               c.poll_ms);
        c.feed_gap_reset_secs   = json_int(text, "feed_gap_reset_secs",   c.feed_gap_reset_secs);
        c.warmup_bars           = json_int(text, "warmup_bars",           c.warmup_bars);
        c.strategy_daily_loss_limit = json_dbl(text, "strategy_daily_loss_limit",
                                               c.strategy_daily_loss_limit);

        // Extract the "strategies" array, then each balanced {...} object in it.
        std::string arr = extract_value(text, "strategies");
        if (arr.empty() || arr.front() != '[')
            throw std::runtime_error("Fleet config missing \"strategies\" array: " + path);

        for_each_object(arr, [&](const std::string& obj) {
            FleetStrategy s;
            s.id      = json_str(obj, "id", "");
            s.engine  = json_str(obj, "engine", "orb");
            s.enabled = json_bool(obj, "enabled", true);
            s.params_json = extract_value(obj, "params");
            if (s.params_json.empty()) s.params_json = "{}";
            if (s.id.empty())
                throw std::runtime_error("Fleet strategy entry missing \"id\"");
            c.strategies.push_back(std::move(s));
        });
        if (c.strategies.empty())
            throw std::runtime_error("Fleet config has zero strategies: " + path);
        return c;
    }

    // Build an OrbConfig for one strategy: tradeify-base defaults with the
    // strategy's params object overlaid field-by-field.
    OrbConfig orb_config_for(const FleetStrategy& s) const {
        OrbConfig c;
        // Base = config/tradeify_config.json values (not the struct defaults).
        c.orb_minutes        = 5;
        c.sl_points          = 15.0;
        c.trail_step         = 10.0;
        c.trail_be_trigger   = 3.0;
        c.trail_delay_secs   = 300;
        c.trail_be_offset    = 1.0;
        c.max_daily_trades   = 3;
        c.last_entry_hour    = 23;
        c.eod_flatten_hour   = 15;
        c.eod_flatten_min    = 55;
        c.session_open_hour  = 9;
        c.session_open_min   = 30;
        c.qty                = 1;
        c.stop_cooldown_secs = 5;
        c.symbol        = symbol;
        c.exchange      = exchange;
        c.point_value   = point_value;
        c.account_label = account_label;
        c.strategy      = s.id;
        c.starting_balance      = starting_balance;
        c.commission_rt         = commission_rt;
        c.daily_loss_limit      = strategy_daily_loss_limit;
        // Per-strategy trailing-DD / consistency are delegated to the account
        // envelope in the engine; keep the per-strategy RiskManager focused on
        // the daily-loss gate only.
        c.trailing_drawdown_cap = 1e9;
        c.consistency_cap_pct   = 0.0;   // off (2026-10-11): a per-strategy cap halted hold strategies for the rest of a replay after one big day
        c.dry_run = true;

        const std::string& p = s.params_json;
        c.daily_profit_cap   = json_dbl(p, "daily_profit_cap",   c.daily_profit_cap);     // day cap incl. the open leg (vwap_level book)
        c.daily_loss_flatten = json_dbl(p, "daily_loss_flatten", c.daily_loss_flatten);
        c.orb_minutes        = json_int(p, "orb_minutes",        c.orb_minutes);
        c.sl_points          = json_dbl(p, "sl_points",          c.sl_points);
        c.trail_be_trigger   = json_dbl(p, "trail_be_trigger",   c.trail_be_trigger);
        c.trail_step         = json_dbl(p, "trail_step",         c.trail_step);
        c.trail_delay_secs   = json_int(p, "trail_delay_secs",   c.trail_delay_secs);
        c.trail_be_offset    = json_dbl(p, "trail_be_offset",    c.trail_be_offset);
        c.breakout_buffer    = json_dbl(p, "breakout_buffer",    c.breakout_buffer);
        c.max_entry_offset   = json_dbl(p, "max_entry_offset",   c.max_entry_offset);
        c.max_daily_trades   = json_int(p, "max_daily_trades",   c.max_daily_trades);
        c.last_entry_hour    = json_int(p, "last_entry_hour",    c.last_entry_hour);
        c.last_entry_min     = json_int(p, "last_entry_min",     c.last_entry_min);
        c.eod_flatten_hour   = json_int(p, "eod_flatten_hour",   c.eod_flatten_hour);
        c.eod_flatten_min    = json_int(p, "eod_flatten_min",    c.eod_flatten_min);
        c.news_blackout_min  = json_int(p, "news_blackout_min",  c.news_blackout_min);
        c.stop_cooldown_secs = json_int(p, "stop_cooldown_secs", c.stop_cooldown_secs);
        c.qty                = json_int(p, "qty",                c.qty);
        c.session_open_hour  = json_int(p, "session_open_hour",  c.session_open_hour);
        c.session_open_min   = json_int(p, "session_open_min",   c.session_open_min);
        c.daily_loss_limit   = json_dbl(p, "daily_loss_limit",   c.daily_loss_limit);
        // book overlays / fill model (paper_quote.hpp)
        c.fill_model         = json_str(p, "fill_model",         c.fill_model);
        c.spread_gate_ticks  = json_dbl(p, "spread_gate_ticks",  c.spread_gate_ticks);
        c.spread_gate_rel    = json_dbl(p, "spread_gate_rel",    c.spread_gate_rel);
        c.imbalance_min      = json_dbl(p, "imbalance_min",      c.imbalance_min);
        c.microprice_lead    = json_bool(p, "microprice_lead",   c.microprice_lead);
        c.imbalance_max      = json_dbl(p, "imbalance_max",      c.imbalance_max);
        c.book_exit_flip     = json_dbl(p, "book_exit_flip",     c.book_exit_flip);
        c.book_be_on_flip    = json_bool(p, "book_be_on_flip",   c.book_be_on_flip);
        c.book_tp_imbalance  = json_dbl(p, "book_tp_imbalance",  c.book_tp_imbalance);
        c.book_tp_min_pts    = json_dbl(p, "book_tp_min_pts",    c.book_tp_min_pts);
        c.book_size_agree    = json_int(p, "book_size_agree",    c.book_size_agree);
        c.fill_wait_secs     = json_int(p, "fill_wait_secs",     c.fill_wait_secs);
        c.entry_limit_ticks  = json_int(p, "entry_limit_ticks",  c.entry_limit_ticks);
        c.entry_limit_secs   = json_int(p, "entry_limit_secs",   c.entry_limit_secs);
        c.tp_points          = json_dbl(p, "tp_points",          c.tp_points);
        c.rvol_min           = json_dbl(p, "rvol_min",           c.rvol_min);
        c.rvol_max           = json_dbl(p, "rvol_max",           c.rvol_max);
        c.rvol_bars          = json_int(p, "rvol_bars",          c.rvol_bars);
        c.liq_vol_min        = json_dbl(p, "liq_vol_min",        c.liq_vol_min);
        c.liq_impact_max     = json_dbl(p, "liq_impact_max",     c.liq_impact_max);
        c.liq_bars           = json_int(p, "liq_bars",           c.liq_bars);
        c.vt_risk_usd        = json_dbl(p, "vt_risk_usd",        c.vt_risk_usd);
        c.vt_qty_max         = json_int(p, "vt_qty_max",         c.vt_qty_max);
        c.regime_exit_min_eff = json_dbl(p, "regime_exit_min_eff", c.regime_exit_min_eff);
        c.trail_step_trend   = json_dbl(p, "trail_step_trend",   c.trail_step_trend);
        c.trail_step_range   = json_dbl(p, "trail_step_range",   c.trail_step_range);
        c.tp_r_range         = json_dbl(p, "tp_r_range",         c.tp_r_range);
        // levels (paper_levels.hpp, paper only)
        c.lv_set             = json_str(p, "lv_set",             c.lv_set);
        c.lv_mask            = paper::parse_level_set(c.lv_set);
        c.lv_room_atr        = json_dbl(p, "lv_room_atr",        c.lv_room_atr);
        c.lv_near_atr        = json_dbl(p, "lv_near_atr",        c.lv_near_atr);
        c.lv_target          = json_bool(p, "lv_target",         c.lv_target);
        c.lv_tgt_min_atr     = json_dbl(p, "lv_tgt_min_atr",     c.lv_tgt_min_atr);
        c.lv_stop            = json_bool(p, "lv_stop",           c.lv_stop);
        c.lv_stop_min_atr    = json_dbl(p, "lv_stop_min_atr",    c.lv_stop_min_atr);
        c.lv_stop_buf_atr    = json_dbl(p, "lv_stop_buf_atr",    c.lv_stop_buf_atr);
        c.tp_r               = json_dbl(p, "tp_r",               c.tp_r);
        // regime gate (paper_quote.hpp RegimeState)
        c.regime_min_range_atr = json_dbl(p, "regime_min_range_atr", c.regime_min_range_atr);
        c.regime_max_range_atr = json_dbl(p, "regime_max_range_atr", c.regime_max_range_atr);
        c.regime_min_eff       = json_dbl(p, "regime_min_eff",       c.regime_min_eff);
        c.regime_max_eff       = json_dbl(p, "regime_max_eff",       c.regime_max_eff);
        c.regime_min_move_atr  = json_dbl(p, "regime_min_move_atr",  c.regime_min_move_atr);
        c.regime_max_move_atr  = json_dbl(p, "regime_max_move_atr",  c.regime_max_move_atr);
        c.regime_with_move     = json_int(p, "regime_with_move",     c.regime_with_move);
        c.regime_min_minutes   = json_int(p, "regime_min_minutes",   c.regime_min_minutes);
        c.base_id            = json_str(p, "base_id",            c.base_id);
        c.overlay            = json_str(p, "overlay",            c.overlay);
        // A trend variant whose own window (win_start..win_end) reaches outside 09:30-15:55 —
        // Asia, London, overnight holds — also needs the BROKER's entry window there. Without
        // this the broker kept its 09:30-15:55 default and blocked every overnight entry (found
        // 2026-10-04: 300 overnight trend variants, 0 overnight trades in 11 sessions). Applied
        // only outside RTH so the RTH variants' exits are untouched; explicit session_open_* /
        // eod_flatten_* / last_entry_hour keys still win.
        if (s.engine == "trend" && !extract_value(p, "win_start").empty()) {
            const int ws = json_int(p, "win_start", 930), we = json_int(p, "win_end", 1555);
            const bool outside_rth = ws < 930 || we > 1555 || we < ws;
            if (outside_rth && extract_value(p, "session_open_hour").empty() &&
                extract_value(p, "eod_flatten_hour").empty()) {
                c.session_open_hour = ws / 100; c.session_open_min = ws % 100;
                c.eod_flatten_hour  = we / 100; c.eod_flatten_min  = we % 100;
                if (extract_value(p, "last_entry_hour").empty()) c.last_entry_hour = 24;
            }
        }
        return c;
    }

    // ── JSON helpers (same idiom as orb_config.hpp, kept local) ─────────────
    static size_t find_top_key(const std::string& s, const std::string& key) {
        const std::string needle = "\"" + key + "\"";
        int  depth  = 0;
        bool in_str = false;
        for (size_t i = 0; i < s.size(); ++i) {
            char c = s[i];
            if (in_str) {
                if (c == '\\') { ++i; continue; }
                if (c == '"') in_str = false;
                continue;
            }
            if (c == '"') {
                if (depth == 1 && s.compare(i, needle.size(), needle) == 0) {
                    size_t j = i + needle.size();
                    while (j < s.size() &&
                           (s[j] == ' ' || s[j] == '\t' || s[j] == '\r' || s[j] == '\n')) ++j;
                    if (j < s.size() && s[j] == ':') return i;
                }
                in_str = true;
                continue;
            }
            if (c == '{' || c == '[') ++depth;
            else if (c == '}' || c == ']') --depth;
        }
        return std::string::npos;
    }

    // Return the raw text of the value for a top-level key (object, array,
    // string, or scalar), brace-matched. Empty string if absent.
    static std::string extract_value(const std::string& s, const std::string& key) {
        auto pos = find_top_key(s, key);
        if (pos == std::string::npos) return "";
        auto colon = s.find(':', pos);
        if (colon == std::string::npos) return "";
        auto vp = s.find_first_not_of(" \t\r\n", colon + 1);
        if (vp == std::string::npos) return "";
        char c = s[vp];
        if (c == '{' || c == '[') {
            char open = c, close = (c == '{') ? '}' : ']';
            int depth = 0;
            bool in_str = false;
            for (size_t i = vp; i < s.size(); ++i) {
                char ch = s[i];
                if (in_str) {
                    if (ch == '\\') { ++i; continue; }
                    if (ch == '"') in_str = false;
                    continue;
                }
                if (ch == '"') { in_str = true; continue; }
                if (ch == open) ++depth;
                else if (ch == close) {
                    if (--depth == 0) return s.substr(vp, i - vp + 1);
                }
            }
            return "";
        }
        if (c == '"') {
            for (size_t i = vp + 1; i < s.size(); ++i) {
                if (s[i] == '\\') { ++i; continue; }
                if (s[i] == '"') return s.substr(vp, i - vp + 1);
            }
            return "";
        }
        auto end = s.find_first_of(",}]\r\n\t ", vp);
        return s.substr(vp, end == std::string::npos ? end : end - vp);
    }

    // Invoke fn(substring) for each top-level {...} object inside a "[...]" text.
    template <typename Fn>
    static void for_each_object(const std::string& arr, Fn fn) {
        int  depth  = 0;
        bool in_str = false;
        size_t obj_start = std::string::npos;
        for (size_t i = 0; i < arr.size(); ++i) {
            char c = arr[i];
            if (in_str) {
                if (c == '\\') { ++i; continue; }
                if (c == '"') in_str = false;
                continue;
            }
            if (c == '"') { in_str = true; continue; }
            if (c == '{') {
                if (depth == 1) obj_start = i;
                ++depth;
            } else if (c == '}') {
                --depth;
                if (depth == 1 && obj_start != std::string::npos) {
                    fn(arr.substr(obj_start, i - obj_start + 1));
                    obj_start = std::string::npos;
                }
            } else if (c == '[') {
                ++depth;
            } else if (c == ']') {
                --depth;
            }
        }
    }

    static int json_int(const std::string& s, const std::string& key, int def) {
        std::string v = extract_value(s, key);
        if (v.empty()) return def;
        try { return std::stoi(v); } catch (...) { return def; }
    }
    static double json_dbl(const std::string& s, const std::string& key, double def) {
        std::string v = extract_value(s, key);
        if (v.empty()) return def;
        try { return std::stod(v); } catch (...) { return def; }
    }
    static bool json_bool(const std::string& s, const std::string& key, bool def) {
        std::string v = extract_value(s, key);
        if (v == "true")  return true;
        if (v == "false") return false;
        return def;
    }
    static std::string json_str(const std::string& s, const std::string& key,
                                const std::string& def) {
        std::string v = extract_value(s, key);
        if (v.size() < 2 || v.front() != '"') return def;
        std::string out;
        for (size_t i = 1; i + 1 < v.size(); ++i) {
            char c = v[i];
            if (c == '\\' && i + 1 < v.size() - 1) { out += v[i + 1]; ++i; continue; }
            out += c;
        }
        return out;
    }
};

} // namespace paper
