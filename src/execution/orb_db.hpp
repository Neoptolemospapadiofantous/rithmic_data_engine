#pragma once
/*  ═══════════════════════════════════════════════════════════════════════════
    orb_db.hpp — PostgreSQL persistence for NQ ORB execution engine

    Schema:
      live_trades    — one row per closed trade (entry, exit, PnL, latency)
      live_sessions  — one row per trading day (ORB levels, risk state)

    Uses libpq (already a dependency in the existing rithmic_engine).
    Not thread-safe — call from a single writer thread.
    ═══════════════════════════════════════════════════════════════════════════ */
#include "orb_config.hpp"
#include "order_manager.hpp"
#include "orb_strategy.hpp"
#include "log.hpp"
#include <libpq-fe.h>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <stdexcept>
#include <string>
#include <ctime>

class OrbDB {
public:
    explicit OrbDB(const std::string& connstr,
                   const std::string& instrument    = "MNQ",
                   const std::string& account_label = "legends",
                   const std::string& strategy      = "ORB")
        : connstr_(connstr), instrument_(instrument), account_label_(account_label),
          strategy_(strategy) {
        conn_ = PQconnectdb(connstr_.c_str());
        if (!conn_ || PQstatus(conn_) != CONNECTION_OK)
            throw std::runtime_error(std::string("OrbDB connect failed: ") +
                                     (conn_ ? PQerrorMessage(conn_) : "null conn"));
        ensure_schema();
    }

    ~OrbDB() {
        if (conn_) {
            if (instance_lock_held_) release_instance_lock();
            PQfinish(conn_);
        }
    }

    OrbDB(const OrbDB&)            = delete;
    OrbDB& operator=(const OrbDB&) = delete;

    bool    is_connected() const { return conn_ && PQstatus(conn_) == CONNECTION_OK; }
    PGconn* raw_conn()     const { return conn_; }

    void reconnect() {
        PQreset(conn_);
        if (PQstatus(conn_) != CONNECTION_OK) {
            LOG("[ORBDB] Reconnect failed: %s", PQerrorMessage(conn_));
            return;
        }
        LOG("[ORBDB] Reconnected to PostgreSQL");
        // Session-level advisory locks are dropped when the connection resets —
        // re-acquire the instance lock so the single-instance guard survives.
        if (instance_lock_held_) {
            instance_lock_held_ = false;
            if (!acquire_instance_lock(account_label_, strategy_))
                LOG("[ORBDB] WARNING: instance lock lost on reconnect and could not be re-acquired");
        }
    }

    // ── Single-instance guard (multi-executor safety) ─────────────────────────
    // Acquires a PostgreSQL session-level advisory lock keyed on a stable hash of
    // the ACCOUNT alone: one executor per account, whatever its engine or strategy
    // tag. Two engines (e.g. ORB + trend) on one account would size, risk-check and
    // reconcile against the same exchange position without knowing about each other.
    // A second executor gets false and must refuse to trade. The lock is released on
    // close()/destruction or automatically by the server if the connection dies.
    bool acquire_instance_lock(const std::string& account_label,
                               const std::string& strategy) {
        if (!is_connected()) reconnect();
        if (!is_connected()) return false;

        int64_t key = instance_lock_key(lock_scope(account_label), strategy);
        std::string ks = std::to_string(key);
        const char* params[1] = { ks.c_str() };
        PGresult* res = exec_params_query(
            "SELECT pg_try_advisory_lock($1::bigint)", 1, params);
        if (!res) return false;
        bool acquired = (PQntuples(res) > 0 && PQgetvalue(res, 0, 0)[0] == 't');
        PQclear(res);
        if (acquired) {
            instance_lock_held_ = true;
            LOG("[ORBDB] Instance lock acquired: broker account=%s label=%s strategy=%s key=%lld",
                lock_scope(account_label).c_str(), account_label.c_str(), strategy.c_str(), (long long)key);
        } else {
            LOG("[ORBDB] Instance lock REFUSED: another executor holds broker account=%s (label=%s strategy=%s)",
                lock_scope(account_label).c_str(), account_label.c_str(), strategy.c_str());
        }
        return acquired;
    }

    void release_instance_lock() {
        if (!instance_lock_held_ || !is_connected()) {
            instance_lock_held_ = false;
            return;
        }
        int64_t key = instance_lock_key(lock_scope(account_label_), strategy_);
        std::string ks = std::to_string(key);
        const char* params[1] = { ks.c_str() };
        PGresult* res = exec_params_query(
            "SELECT pg_advisory_unlock($1::bigint)", 1, params);
        if (res) PQclear(res);
        instance_lock_held_ = false;
        LOG("[ORBDB] Instance lock released: account=%s strategy=%s",
            account_label_.c_str(), strategy_.c_str());
    }

    bool instance_lock_held() const { return instance_lock_held_; }

    // 2026-11-10 (multi-leg design review, problem 1): the lock used to be keyed on the account LABEL, so two labels on the same
    // Rithmic account (tradeify + tradeify_handoff, every lucidflex/etfeod/abk config) were not mutually excluded and their
    // reconcilers could unwind each other's positions. Set the BROKER account id before acquire_instance_lock and the lock is
    // keyed on it (one live executor per broker account); empty → the label, as before.
    void set_lock_account(const std::string& broker_account_id) { lock_account_ = broker_account_id; }
    std::string lock_scope(const std::string& account_label) const {
        return lock_account_.empty() ? account_label : "acct:" + lock_account_;
    }

    // ── Checked exec for fire-and-forget writes (e.g. pending_stop_cancels) ────
    // Unlike raw PQexec: verifies the connection (reconnecting once if dropped),
    // checks the result status, and logs the server error. Returns false on
    // failure instead of silently dropping the write. Never throws.
    bool exec_logged(const std::string& sql) {
        if (!is_connected()) {
            reconnect();
            if (!is_connected()) {
                LOG("[ORBDB] exec_logged skipped — not connected. SQL: %.120s", sql.c_str());
                return false;
            }
        }
        PGresult* res = PQexec(conn_, sql.c_str());
        if (!res) {
            LOG("[ORBDB] exec_logged PQexec null: %s | SQL: %.120s",
                PQerrorMessage(conn_), sql.c_str());
            return false;
        }
        ExecStatusType st = PQresultStatus(res);
        if (st != PGRES_COMMAND_OK && st != PGRES_TUPLES_OK) {
            LOG("[ORBDB] exec_logged failed: %s | SQL: %.120s",
                PQerrorMessage(conn_), sql.c_str());
            PQclear(res);
            return false;
        }
        PQclear(res);
        return true;
    }

    // ── Write a completed trade ───────────────────────────────────────────────
    void write_trade(const Position& pos,
                     const TradeLatency& entry_lat,
                     const TradeLatency& exit_lat,
                     const std::string& trade_date) {
        std::string direction = (pos.direction == OrbSignal::BUY) ? "LONG" : "SHORT";

        // Convert entry timestamp ns → us as decimal string for to_timestamp()
        char p4[32];
        snprintf(p4, sizeof(p4), "%lld", (long long)(entry_lat.fill_ts_ns / 1000));

        // Exit timestamp: NULL when not captured; SQL uses COALESCE(..., NOW())
        char p5_buf[32];
        const char* p5 = nullptr;
        if (exit_lat.fill_ts_ns > 0) {
            snprintf(p5_buf, sizeof(p5_buf), "%lld", (long long)(exit_lat.fill_ts_ns / 1000));
            p5 = p5_buf;
        }

        char ep[32], xp[32], sl[32], qty[16];
        char ppts[32], pusd[32];
        char ssus[32], sfms[32], eslip[16], xslip[16], echase[16], etslip[16];
        char mae[32], mfe[32], trig[32], fill[32], besl[32];

        snprintf(ep,     sizeof(ep),     "%.4f", pos.entry_price);
        snprintf(xp,     sizeof(xp),     "%.4f", pos.exit_price);
        snprintf(sl,     sizeof(sl),     "%.4f", pos.sl_price);
        snprintf(qty,    sizeof(qty),    "%d",   pos.qty);
        snprintf(ppts,   sizeof(ppts),   "%.4f", pos.pnl_points);
        snprintf(pusd,   sizeof(pusd),   "%.4f", pos.pnl_usd);
        snprintf(ssus,   sizeof(ssus),   "%lld", (long long)entry_lat.signal_to_submit_us);
        snprintf(sfms,   sizeof(sfms),   "%lld", (long long)exit_lat.submit_to_fill_ms);
        snprintf(eslip,  sizeof(eslip),  "%d",   entry_lat.slippage_ticks);
        snprintf(xslip,  sizeof(xslip),  "%d",   exit_lat.slippage_ticks);
        snprintf(echase, sizeof(echase), "%d",   entry_lat.price_chase_ticks);
        snprintf(etslip, sizeof(etslip), "%d",   entry_lat.true_slip_ticks);
        snprintf(mae,    sizeof(mae),    "%.4f", pos.mae);
        snprintf(mfe,    sizeof(mfe),    "%.4f", pos.mfe);
        snprintf(trig,   sizeof(trig),   "%.4f", pos.trigger_price);
        snprintf(fill,   sizeof(fill),   "%.4f", pos.fill_price_actual);
        snprintf(besl,   sizeof(besl),   "%.4f", pos.be_sl_price);

        const char* params[25] = {
            account_label_.c_str(),    // $1  account_label
            instrument_.c_str(),       // $2  instrument
            trade_date.c_str(),        // $3  trade_date
            direction.c_str(),         // $4  direction
            p4,                        // $5  entry_time_us
            p5,                        // $6  exit_time_us (NULL → COALESCE to NOW())
            ep,                        // $7  entry_price
            xp,                        // $8  exit_price
            sl,                        // $9  sl_price
            qty,                       // $10 qty
            ppts,                      // $11 pnl_points
            pusd,                      // $12 pnl_usd
            pos.exit_reason.c_str(),   // $13 exit_reason
            ssus,                      // $14 signal_to_submit_us
            sfms,                      // $15 submit_to_fill_ms
            eslip,                     // $16 entry_slippage_ticks
            xslip,                     // $17 exit_slippage_ticks
            mae,                       // $18 mae_pts
            mfe,                       // $19 mfe_pts
            trig,                      // $20 trigger_price
            fill,                      // $21 fill_price
            echase,                    // $22 entry_price_chase_ticks
            etslip,                    // $23 entry_true_slip_ticks
            besl,                      // $24 be_sl_price
            strategy_.c_str(),         // $25 strategy — without it every row defaulted to 'ORB',
                                       //     so a trend/test trade used up ORB's max_daily_trades
        };

        exec_params(
            "INSERT INTO live_trades"
            "(account_label, instrument, trade_date, direction, entry_time, exit_time,"
            " entry_price, exit_price, sl_price, qty, pnl_points, pnl_usd, exit_reason,"
            " signal_to_submit_us, submit_to_fill_ms, entry_slippage_ticks, exit_slippage_ticks,"
            " mae_pts, mfe_pts, trigger_price, fill_price,"
            " entry_price_chase_ticks, entry_true_slip_ticks, be_sl_price, strategy)"
            " VALUES"
            "($1, $2, $3::date, $4,"
            " to_timestamp($5::bigint / 1000000.0),"
            " COALESCE(to_timestamp($6::bigint / 1000000.0), NOW()),"
            " $7::double precision, $8::double precision, $9::double precision, $10::int,"
            " $11::double precision, $12::double precision, $13,"
            " $14::bigint, $15::bigint, $16::int, $17::int,"
            " $18::double precision, $19::double precision,"
            " $20::double precision, $21::double precision,"
            " $22::int, $23::int, $24::double precision, $25)",
            25, params);

        LOG("[ORBDB] Trade written: %s %.4f→%.4f pnl=%.2f mae=%.2f mfe=%.2f slip=%.2fpts",
            direction.c_str(), pos.entry_price, pos.exit_price, pos.pnl_usd,
            pos.mae, pos.mfe,
            pos.trigger_price > 0.0 ? std::abs(pos.fill_price_actual - pos.trigger_price) : 0.0);
    }

    // ── Upsert session row for today ──────────────────────────────────────────
    void upsert_session(const std::string& trade_date,
                        double orb_high,
                        double orb_low,
                        int trades_taken,
                        double daily_pnl,
                        double peak_equity,
                        bool risk_halted,
                        const std::string& halt_reason,
                        double account_equity = -1.0) {
        char p4[32], p5[32], p6[32], p7[16], p8[32], p9[32], p12[32];
        snprintf(p4, sizeof(p4), "%.4f", orb_high);
        snprintf(p5, sizeof(p5), "%.4f", orb_low);
        snprintf(p6, sizeof(p6), "%.4f", orb_high - orb_low);
        snprintf(p7, sizeof(p7), "%d",   trades_taken);
        snprintf(p8, sizeof(p8), "%.4f", daily_pnl);
        snprintf(p9, sizeof(p9), "%.4f", peak_equity);
        const char* p10 = risk_halted ? "t" : "f";
        // Use provided account_equity, or fall back to peak_equity if not supplied
        double aeq = (account_equity >= 0.0) ? account_equity : peak_equity;
        snprintf(p12, sizeof(p12), "%.4f", aeq);

        const char* params[13] = {
            account_label_.c_str(),// $1  account_label
            trade_date.c_str(),    // $2  session_date
            instrument_.c_str(),   // $3  instrument
            strategy_.c_str(),     // $4  strategy
            p4,                    // $5  orb_high
            p5,                    // $6  orb_low
            p6,                    // $7  orb_range
            p7,                    // $8  trades_taken
            p8,                    // $9  daily_pnl_usd
            p9,                    // $10 peak_equity
            p10,                   // $11 risk_halted
            halt_reason.c_str(),   // $12 halt_reason
            p12                    // $13 account_equity
        };

        exec_params(
            "INSERT INTO live_sessions"
            "(account_label, session_date, instrument, strategy, orb_high, orb_low, orb_range,"
            " trades_taken, daily_pnl_usd, peak_equity, risk_halted, halt_reason, account_equity)"
            " VALUES ($1, $2::date, $3, $4,"
            " $5::double precision, $6::double precision, $7::double precision, $8::int,"
            " $9::double precision, $10::double precision, $11::boolean, $12, $13::double precision)"
            " ON CONFLICT (session_date, account_label, instrument, strategy) DO UPDATE SET"
            " orb_high=EXCLUDED.orb_high, orb_low=EXCLUDED.orb_low,"
            " orb_range=EXCLUDED.orb_range, trades_taken=EXCLUDED.trades_taken,"
            " daily_pnl_usd=EXCLUDED.daily_pnl_usd, peak_equity=EXCLUDED.peak_equity,"
            " risk_halted=EXCLUDED.risk_halted, halt_reason=EXCLUDED.halt_reason,"
            " account_equity=EXCLUDED.account_equity",
            13, params);
    }

    // ── Update account equity for today's session ────────────────────────────
    void write_account_equity(const std::string& trade_date, double equity) {
        if (!is_connected()) {
            reconnect();
            if (!is_connected()) return;
        }
        // Only log on first write or when value changes by more than $0.01
        bool should_log = (last_written_equity_ < 0.0 ||
                           std::abs(equity - last_written_equity_) >= 0.01);

        char p4[32];
        snprintf(p4, sizeof(p4), "%.4f", equity);

        const char* params[5] = {
            account_label_.c_str(),// $1  account_label
            trade_date.c_str(),    // $2  session_date
            instrument_.c_str(),   // $3  instrument
            strategy_.c_str(),     // $4  strategy
            p4                     // $5  account_equity
        };

        try {
            exec_params(
                "INSERT INTO live_sessions(account_label, session_date, instrument, strategy, account_equity)"
                " VALUES ($1, $2::date, $3, $4, $5::double precision)"
                " ON CONFLICT (session_date, account_label, instrument, strategy)"
                " DO UPDATE SET account_equity=EXCLUDED.account_equity",
                5, params);
            if (should_log) {
                LOG("[ORBDB] Account equity updated: $%.2f", equity);
                last_written_equity_ = equity;
            }
        } catch (std::exception& e) {
            LOG("[ORBDB] write_account_equity failed: %s", e.what());
        }
    }

    // ── Upsert live position row ──────────────────────────────────────────────
    // Lightweight single-row UPSERT keyed on session_date.
    // If the libpq call fails, logs a warning and returns without throwing so
    // the trading loop is never disrupted.
    void write_position(const std::string& session_date,
                        const std::string& state,       // FLAT / PENDING_ENTRY / LONG / SHORT / PENDING_EXIT
                        const std::string& direction,   // "LONG" / "SHORT" / ""
                        double entry_price,
                        const std::string& entry_time,  // ISO-8601 UTC or ""
                        double current_price,
                        double unrealized_pts,
                        double unrealized_usd,
                        double sl_price,
                        double orb_high,
                        double orb_low,
                        bool   orb_set,
                        int    trades_today,
                        bool   md_connected,
                        bool   op_connected,
                        bool   be_triggered    = false,
                        bool   trailing_active = false) {
        if (!is_connected()) {
            reconnect();
            if (!is_connected()) {
                LOG("[ORBDB] write_position skipped — not connected");
                return;
            }
        }

        // Nullable text params: pass nullptr so PostgreSQL receives SQL NULL
        const char* dir_param   = direction.empty()  ? nullptr : direction.c_str();
        const char* etime_param = entry_time.empty() ? nullptr : entry_time.c_str();

        // entry_price / sl_price are 0 when FLAT — store NULL for clarity
        char ep_buf[32], sl_buf[32];
        const char* ep_param = nullptr;
        const char* sl_param = nullptr;
        if (entry_price != 0.0) {
            snprintf(ep_buf, sizeof(ep_buf), "%.4f", entry_price);
            ep_param = ep_buf;
        }
        if (sl_price != 0.0) {
            snprintf(sl_buf, sizeof(sl_buf), "%.4f", sl_price);
            sl_param = sl_buf;
        }

        char cp[32], upts[32], uusd[32], oh[32], ol[32], tt[16];
        snprintf(cp,   sizeof(cp),   "%.4f", current_price);
        snprintf(upts, sizeof(upts), "%.4f", unrealized_pts);
        snprintf(uusd, sizeof(uusd), "%.4f", unrealized_usd);
        snprintf(oh,   sizeof(oh),   "%.4f", orb_high);
        snprintf(ol,   sizeof(ol),   "%.4f", orb_low);
        snprintf(tt,   sizeof(tt),   "%d",   trades_today);
        const char* orb_set_s    = orb_set        ? "t" : "f";
        const char* md_conn_s    = md_connected    ? "t" : "f";
        const char* op_conn_s    = op_connected    ? "t" : "f";
        const char* be_trig_s    = be_triggered    ? "t" : "f";
        const char* trail_act_s  = trailing_active ? "t" : "f";

        const char* params[20] = {
            account_label_.c_str(),// $1  account_label
            session_date.c_str(),  // $2  session_date
            instrument_.c_str(),   // $3  instrument
            strategy_.c_str(),     // $4  strategy
            state.c_str(),         // $5  state
            dir_param,             // $6  direction (NULL if empty)
            ep_param,              // $7  entry_price (NULL if FLAT)
            etime_param,           // $8  entry_time (NULL if empty)
            cp,                    // $9  current_price
            upts,                  // $10 unrealized_pnl_pts
            uusd,                  // $11 unrealized_pnl_usd
            sl_param,              // $12 sl_price (NULL if FLAT)
            oh,                    // $13 orb_high
            ol,                    // $14 orb_low
            orb_set_s,             // $15 orb_set
            tt,                    // $16 trades_today
            md_conn_s,             // $17 md_connected
            op_conn_s,             // $18 op_connected
            be_trig_s,             // $19 be_triggered
            trail_act_s            // $20 trailing_active
        };

        try {
            exec_params(
                "INSERT INTO live_position"
                " (account_label, session_date, instrument, strategy, state, direction,"
                "  entry_price, entry_time, current_price, unrealized_pnl_pts, unrealized_pnl_usd,"
                "  sl_price, orb_high, orb_low, orb_set, trades_today,"
                "  md_connected, op_connected, be_triggered, trailing_active, last_updated)"
                " VALUES"
                " ($1, $2::date, $3, $4, $5, $6,"
                "  $7::double precision,"
                "  to_timestamp($8, 'YYYY-MM-DD HH24:MI:SS') AT TIME ZONE 'UTC',"
                "  $9::double precision, $10::double precision, $11::double precision,"
                "  $12::double precision, $13::double precision, $14::double precision,"
                "  $15::boolean, $16::int, $17::boolean, $18::boolean,"
                "  $19::boolean, $20::boolean, NOW())"
                " ON CONFLICT (session_date, account_label, instrument, strategy) DO UPDATE SET"
                "  state=EXCLUDED.state, direction=EXCLUDED.direction,"
                "  entry_price=EXCLUDED.entry_price, entry_time=EXCLUDED.entry_time,"
                "  current_price=EXCLUDED.current_price,"
                "  unrealized_pnl_pts=EXCLUDED.unrealized_pnl_pts,"
                "  unrealized_pnl_usd=EXCLUDED.unrealized_pnl_usd,"
                "  sl_price=EXCLUDED.sl_price,"
                "  orb_high=EXCLUDED.orb_high, orb_low=EXCLUDED.orb_low,"
                "  orb_set=EXCLUDED.orb_set,"
                "  trades_today=EXCLUDED.trades_today,"
                "  md_connected=EXCLUDED.md_connected,"
                "  op_connected=EXCLUDED.op_connected,"
                "  be_triggered=EXCLUDED.be_triggered,"
                "  trailing_active=EXCLUDED.trailing_active,"
                "  last_updated=NOW()",
                20, params);
        } catch (std::exception& e) {
            LOG("[ORBDB] write_position failed: %s", e.what());
        }
    }

    // ── Publish exchange-reported account net (tid=451) for the hedge coordinator ──
    // Upserted on every AccountPnLPositionUpdate; hedge_coordinator reads the anchor
    // account's row as its exposure feed. NaN balance/day_pnl → SQL NULL. Never throws.
    void write_account_net(int net_qty, double balance, double day_pnl) {
        if (!is_connected()) {
            reconnect();
            if (!is_connected()) return;
        }
        char nq[16], bal[32], dpnl[32];
        snprintf(nq, sizeof(nq), "%d", net_qty);
        const char* bal_param  = nullptr;
        const char* dpnl_param = nullptr;
        if (!std::isnan(balance)) { snprintf(bal,  sizeof(bal),  "%.4f", balance);  bal_param  = bal; }
        if (!std::isnan(day_pnl)) { snprintf(dpnl, sizeof(dpnl), "%.4f", day_pnl);  dpnl_param = dpnl; }
        const char* params[4] = {
            account_label_.c_str(),  // $1
            nq,                      // $2
            bal_param,               // $3
            dpnl_param               // $4
        };
        try {
            exec_params(
                "INSERT INTO live_account_net (account_label, net_qty, balance, day_pnl, updated_at)"
                " VALUES ($1, $2::int, $3::double precision, $4::double precision, NOW())"
                " ON CONFLICT (account_label) DO UPDATE SET"
                "  net_qty=EXCLUDED.net_qty, balance=EXCLUDED.balance,"
                "  day_pnl=EXCLUDED.day_pnl, updated_at=NOW()",
                4, params);
        } catch (std::exception& e) {
            LOG("[ORBDB] write_account_net failed: %s", e.what());
        }
    }

    // ── Write Legends TICKER_PLANT price for comparison ──────────────────────
    void write_legends_price(const std::string& session_date, double price) {
        if (!is_connected()) { reconnect(); if (!is_connected()) return; }

        char p1[32];
        snprintf(p1, sizeof(p1), "%.4f", price);

        const char* params[5] = {
            p1,                        // $1  legends_price
            account_label_.c_str(),    // $2  account_label
            session_date.c_str(),      // $3  session_date
            instrument_.c_str(),       // $4  instrument
            strategy_.c_str()          // $5  strategy
        };

        try {
            exec_params(
                "UPDATE live_position"
                " SET legends_price=$1::double precision, last_updated=NOW()"
                " WHERE account_label=$2 AND session_date=$3::date AND instrument=$4 AND strategy=$5",
                5, params);
        } catch (std::exception& e) {
            LOG("[ORBDB] write_legends_price failed: %s", e.what());
        }
    }

    // ── Read latest position state from DB (for startup reconciliation) ────────
    // Uses the MOST RECENT row regardless of session_date: a crash while holding
    // a position followed by a restart on the next calendar day must still see
    // the stale LONG/SHORT row — scoping to today's date silently bypassed the
    // startup safety halt. Returns 'FLAT' if no row exists at all.
    std::string read_position_state(const std::string& /*session_date*/) {
        if (!is_connected()) { reconnect(); if (!is_connected()) return "FLAT"; }

        const char* params[3] = {
            account_label_.c_str(),  // $1
            instrument_.c_str(),     // $2
            strategy_.c_str()        // $3
        };

        PGresult* res = exec_params_query(
            "SELECT state FROM live_position"
            " WHERE account_label=$1 AND instrument=$2 AND strategy=$3"
            " ORDER BY session_date DESC LIMIT 1",
            3, params);
        if (!res) return "FLAT";
        std::string state = "FLAT";
        if (PQntuples(res) > 0) {
            const char* v = PQgetvalue(res, 0, 0);
            if (v && v[0] != '\0') state = v;
        }
        PQclear(res);
        return state;
    }

    // ── Get total historical P&L (for seeding RiskManager on startup) ─────────
    // Prior-day ATR14 (points) for the regime gate: newest session_stats row for
    // `symbol` dated BEFORE `ymd` (the collector's feed symbol, e.g. NQ). 0.0 = none.
    double session_atr14_before(const std::string& symbol, const std::string& ymd) {
        const char* params[2] = {symbol.c_str(), ymd.c_str()};
        PGresult* res = exec_params_query(
            "SELECT atr14_pts FROM session_stats WHERE symbol=$1 AND session_date < $2::date"
            " AND atr14_pts IS NOT NULL ORDER BY session_date DESC LIMIT 1", 2, params);
        if (!res) return 0.0;
        double atr = (PQntuples(res) > 0 && !PQgetisnull(res, 0, 0)) ? std::atof(PQgetvalue(res, 0, 0)) : 0.0;
        PQclear(res);
        return atr;
    }

    // Scheduled-release day (calendar kind fomc / nfp) — news_break's nb_event_only.
    bool calendar_event_day(const std::string& ymd) {
        const char* params[1] = {ymd.c_str()};
        PGresult* res = exec_params_query(
            "SELECT count(*) FROM calendar WHERE day = $1::date AND kind IN ('fomc', 'nfp')", 1, params);
        if (!res) return false;
        const bool ev = PQntuples(res) > 0 && std::atoi(PQgetvalue(res, 0, 0)) > 0;
        PQclear(res);
        return ev;
    }

    // CME equity close for a trading date from the calendar table: 0 = closed all day (holiday), the ET
    // minute-of-day of an early close (close_ct is Central → +60), or -1 = a normal day / no row / no DB.
    int calendar_close_et_min(const std::string& ymd) {
        const char* params[1] = {ymd.c_str()};
        PGresult* res = exec_params_query(
            "SELECT kind, coalesce(to_char(close_ct, 'HH24:MI'), '') FROM calendar "
            "WHERE day = $1::date AND kind IN ('holiday', 'early_close') ORDER BY kind DESC LIMIT 1", 1, params);
        if (!res) return -1;
        int out = -1;
        if (PQntuples(res) > 0) {
            out = market_close_et_min(PQgetvalue(res, 0, 0), PQgetvalue(res, 0, 1));
        }
        PQclear(res);
        return out;
    }

    // FOMC decision day only (hold_pre_event_fomc_only).
    bool calendar_fomc_day(const std::string& ymd) {
        const char* params[1] = {ymd.c_str()};
        PGresult* res = exec_params_query("SELECT count(*) FROM calendar WHERE day = $1::date AND kind = 'fomc'", 1, params);
        if (!res) return false;
        const bool ev = PQntuples(res) > 0 && std::atoi(PQgetvalue(res, 0, 0)) > 0;
        PQclear(res);
        return ev;
    }

    // ── Account-wide realised P&L (all strategies, all instruments) ──────────
    // Prop-firm limits are per ACCOUNT. Until 2026-09-30 this summed only the
    // instance's own (label, instrument, strategy): the MNQ ORB instance seeded from its
    // own +$367 of gross wins while the account had lost $325 on FIB and $598 on the
    // 2026-09-23 liquidation, and a fresh NQ instance seeded from nothing at all.
    // A "_dry" label seeds from the live label it rehearses for.
    // wf_pass_usd (2026-11-29): closed profit of THIS label (a _dry label counts its own simulated rows) since cycle_start_epoch
    // (0 = every row). One evaluation = one cycle; scripts/stage_switch.sh start-eval writes the epoch. NaN when the DB cannot answer.
    double get_label_pnl_since(int64_t cycle_start_epoch) {
        if (!is_connected()) reconnect();
        const std::string ep = std::to_string(cycle_start_epoch);
        const char* params[2] = { account_label_.c_str(), ep.c_str() };
        PGresult* res = exec_params_query(
            "SELECT COALESCE(SUM(pnl_usd), 0.0) FROM live_trades"
            " WHERE account_label=$1 AND exit_time IS NOT NULL AND entry_time >= to_timestamp($2::bigint)",
            2, params);
        if (!res) return std::nan("");
        double total = (PQntuples(res) > 0) ? std::atof(PQgetvalue(res, 0, 0)) : std::nan("");
        PQclear(res);
        return total;
    }
    double get_total_pnl() {
        if (!is_connected()) reconnect();
        const std::string base = base_label(account_label_);
        const char* params[1] = { base.c_str() };
        PGresult* res = exec_params_query(
            "SELECT COALESCE(SUM(pnl_usd), 0.0) FROM live_trades"
            " WHERE account_label=$1",
            1, params);

        if (!res) return 0.0;
        double total = (PQntuples(res) > 0) ? std::atof(PQgetvalue(res, 0, 0)) : 0.0;
        PQclear(res);
        LOG("[ORBDB] Historical total_pnl=%.2f (account-wide, label=%s)", total, base.c_str());
        return total;
    }

    static std::string base_label(const std::string& label) {
        const std::string sfx = "_dry";
        if (label.size() > sfx.size() &&
            label.compare(label.size() - sfx.size(), sfx.size(), sfx) == 0)
            return label.substr(0, label.size() - sfx.size());
        return label;
    }

    // ── Broker high-water mark (prop-firm trailing drawdown anchor) ──────────
    // Persisted per live label so a restart cannot forget a balance the account once
    // reached. NaN when nothing is stored yet.
    double get_account_hwm() {
        if (!is_connected()) reconnect();
        const std::string base = base_label(account_label_);
        const char* params[1] = { base.c_str() };
        PGresult* res = exec_params_query(
            "SELECT high_water_mark FROM live_account_hwm WHERE account_label=$1", 1, params);
        if (!res) return std::nan("");
        double v = (PQntuples(res) > 0 && !PQgetisnull(res, 0, 0))
                   ? std::atof(PQgetvalue(res, 0, 0)) : std::nan("");
        PQclear(res);
        return v;
    }
    void set_account_hwm(double hwm) {
        const std::string base = base_label(account_label_);
        char buf[32]; snprintf(buf, sizeof(buf), "%.2f", hwm);
        const char* params[2] = { base.c_str(), buf };
        exec_params(
            "INSERT INTO live_account_hwm (account_label, high_water_mark, updated_at)"
            " VALUES ($1, $2::double precision, NOW())"
            " ON CONFLICT (account_label) DO UPDATE SET"
            "   high_water_mark = GREATEST(live_account_hwm.high_water_mark, EXCLUDED.high_water_mark),"
            "   updated_at = NOW()",
            2, params);
    }

    // ── Get today's realized P&L for an account (for seeding RiskManager on restart) ──
    // Sums ALL strategies/instruments on the account: prop-firm daily loss limits
    // are per-account, not per-strategy. Call once at startup and feed into
    // RiskManager::seed_daily_pnl() so a restarted process cannot re-spend the
    // daily loss limit it already consumed before the restart.
    double seed_daily_pnl(const std::string& account_label,
                          const std::string& trade_date) {
        if (!is_connected()) reconnect();

        const char* params[2] = {
            account_label.c_str(),  // $1
            trade_date.c_str()      // $2
        };

        PGresult* res = exec_params_query(
            "SELECT COALESCE(SUM(pnl_usd), 0.0) FROM live_trades"
            " WHERE account_label=$1 AND trade_date=$2::date",
            2, params);

        if (!res) return 0.0;
        double daily = (PQntuples(res) > 0) ? std::atof(PQgetvalue(res, 0, 0)) : 0.0;
        PQclear(res);
        LOG("[ORBDB] Today's daily_pnl=%.2f (account=%s date=%s)",
            daily, account_label.c_str(), trade_date.c_str());
        return daily;
    }

    // ── Get historical peak equity (high-water mark across all trades) ─────────
    // Returns the maximum running equity ever reached: starting_balance +
    // max cumulative P&L at any point in trade history.  Used to seed
    // RiskManager.peak_equity_ so the trailing drawdown cap is correct after
    // a cycle restart (otherwise it resets to starting_balance each cycle).
    // Account-wide (all strategies, all instruments on the live label) — see get_total_pnl.
    double get_peak_equity(double starting_balance) {
        if (!is_connected()) reconnect();
        const std::string base = base_label(account_label_);
        const char* params[1] = { base.c_str() };

        PGresult* res = exec_params_query(
            "SELECT COALESCE(MAX(cum_pnl), 0.0) FROM ("
            "  SELECT SUM(pnl_usd) OVER ("
            "    ORDER BY exit_time"
            "    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW"
            "  ) AS cum_pnl"
            "  FROM live_trades"
            "  WHERE account_label=$1"
            ") sub",
            1, params);

        if (!res) return starting_balance;
        double max_cum_pnl = (PQntuples(res) > 0) ? std::atof(PQgetvalue(res, 0, 0)) : 0.0;
        PQclear(res);
        double peak = starting_balance + std::max(0.0, max_cum_pnl);
        LOG("[ORBDB] Historical peak_equity=%.2f (account-wide max_cum_pnl=%.2f, label=%s)",
            peak, max_cum_pnl, base.c_str());
        return peak;
    }

    // ── Read last N trade rows (for monitoring) ───────────────────────────────
    void print_recent_trades(int n = 10) {
        char p4[16];
        snprintf(p4, sizeof(p4), "%d", n);

        const char* params[4] = {
            account_label_.c_str(),// $1
            instrument_.c_str(),   // $2
            strategy_.c_str(),     // $3
            p4                     // $4  LIMIT
        };

        PGresult* res = exec_params_query(
            "SELECT trade_date, direction, entry_price, exit_price, pnl_usd, exit_reason"
            " FROM live_trades"
            " WHERE account_label=$1 AND instrument=$2 AND strategy=$3"
            " ORDER BY entry_time DESC LIMIT $4::int",
            4, params);

        if (!res) return;
        int rows = PQntuples(res);
        LOG("[ORBDB] Recent trades (%d):", rows);
        for (int i = 0; i < rows; ++i) {
            LOG("  %s %s entry=%.2f exit=%.2f pnl=$%.2f reason=%s",
                PQgetvalue(res, i, 0),
                PQgetvalue(res, i, 1),
                std::atof(PQgetvalue(res, i, 2)),
                std::atof(PQgetvalue(res, i, 3)),
                std::atof(PQgetvalue(res, i, 4)),
                PQgetvalue(res, i, 5));
        }
        PQclear(res);
    }

    // ── Count completed trades for today (for seeding trades_today on restart) ──
    // Count completed trades for today, optionally scoped to a cycle.
    // When cycle_start_epoch > 0, only trades whose entry_time >= that Unix timestamp
    // are counted — this lets the wrapper reset the count between cycles without
    // deleting historical trade records.
    int count_today_trades(const std::string& trade_date, int64_t cycle_start_epoch = 0) {
        if (!is_connected()) reconnect();
        if (cycle_start_epoch > 0) {
            std::string epoch_s = std::to_string(cycle_start_epoch);
            const char* params[5] = {
                account_label_.c_str(), // $1
                instrument_.c_str(),    // $2
                strategy_.c_str(),      // $3
                trade_date.c_str(),     // $4
                epoch_s.c_str()         // $5  cycle_start (Unix seconds)
            };
            PGresult* res = exec_params_query(
                "SELECT COUNT(*) FROM live_trades"
                " WHERE account_label=$1 AND instrument=$2 AND strategy=$3"
                "   AND trade_date=$4::date AND entry_time >= to_timestamp($5::bigint)",
                5, params);
            if (!res) return 0;
            int n = (PQntuples(res) > 0) ? std::atoi(PQgetvalue(res, 0, 0)) : 0;
            PQclear(res);
            return n;
        }
        const char* params[4] = {
            account_label_.c_str(),// $1
            instrument_.c_str(),   // $2
            strategy_.c_str(),     // $3
            trade_date.c_str()     // $4
        };
        PGresult* res = exec_params_query(
            "SELECT COUNT(*) FROM live_trades"
            " WHERE account_label=$1 AND instrument=$2 AND strategy=$3 AND trade_date=$4::date",
            4, params);
        if (!res) return 0;
        int n = (PQntuples(res) > 0) ? std::atoi(PQgetvalue(res, 0, 0)) : 0;
        PQclear(res);
        return n;
    }

    // Push current price to any LISTEN live_tick_{account_label} subscribers (non-throwing)
    void notify_tick(double price) {
        if (!is_connected()) return;
        // account_label is interpolated into the NOTIFY identifier (cannot be
        // parameterized). It is charset-validated at config load; guard again
        // here so a hand-constructed OrbDB cannot smuggle SQL into the channel name.
        if (account_label_.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_") !=
                std::string::npos) {
            LOG("[ORBDB] notify_tick skipped — unsafe account_label '%s'",
                account_label_.c_str());
            return;
        }
        char sql[128];
        snprintf(sql, sizeof(sql), "NOTIFY live_tick_%s, '%.2f'",
                 account_label_.c_str(), price);
        PGresult* res = PQexec(conn_, sql);
        if (!res) {
            LOG("[ORBDB] notify_tick PQexec null: %s", PQerrorMessage(conn_));
            return;
        }
        if (PQresultStatus(res) != PGRES_COMMAND_OK)
            LOG("[ORBDB] notify_tick failed: %s", PQerrorMessage(conn_));
        PQclear(res);
    }

    // ── Order-event trail (2026-09-26) ───────────────────────────────────────────
    // One row per order message, outbound or inbound: RequestNewOrder / RequestCancelOrder we
    // sent, every ResponseNewOrder (gateway ack / reject), RithmicOrderNotification (tid=351)
    // and ExchangeOrderNotification (tid=352) — raw fields, no interpretation. The 09-21 and
    // 09-23 stop incidents were reconstructed from log files; this is the queryable record.
    // NEVER throws: the executor's message loop must not die on a DB hiccup.
    void write_order_event(const char* kind, const std::string& basket_id,
                           const std::string& orig_basket_id, const std::string& user_tag,
                           int notify_type, const std::string& status, const char* side,
                           int qty, double price, double fill_price, int fill_qty,
                           int total_fill, const std::string& rp_code, const std::string& detail) {
        static const char* sql =
            "INSERT INTO live_order_events (account_label, strategy, kind, basket_id, orig_basket_id,"
            " user_tag, notify_type, status, side, qty, price, fill_price, fill_qty, total_fill,"
            " rp_code, detail) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16)";
        char nt[16], q[16], px[32], fpx[32], fq[16], tf[16];
        snprintf(nt,  sizeof(nt),  "%d", notify_type);
        snprintf(q,   sizeof(q),   "%d", qty);
        snprintf(px,  sizeof(px),  "%.4f", price);
        snprintf(fpx, sizeof(fpx), "%.4f", fill_price);
        snprintf(fq,  sizeof(fq),  "%d", fill_qty);
        snprintf(tf,  sizeof(tf),  "%d", total_fill);
        const char* params[16] = {
            account_label_.c_str(), strategy_.c_str(), kind,
            basket_id.empty() ? nullptr : basket_id.c_str(),
            orig_basket_id.empty() ? nullptr : orig_basket_id.c_str(),
            user_tag.empty() ? nullptr : user_tag.c_str(),
            nt, status.empty() ? nullptr : status.c_str(), side,
            q, px, fpx, fq, tf,
            rp_code.empty() ? nullptr : rp_code.c_str(),
            detail.empty() ? nullptr : detail.c_str() };
        try { exec_params(sql, 16, params); }
        catch (std::exception& e) {
            static int64_t last_warn = 0;
            const int64_t now = (int64_t)time(nullptr);
            if (now - last_warn >= 60) {   // one line a minute, not one per message
                LOG("[ORBDB] write_order_event failed (%s): %s", kind, e.what());
                last_warn = now;
            }
        }
    }

private:
    void ensure_schema() {
        exec(R"(
            CREATE TABLE IF NOT EXISTS live_order_events (
                id              BIGSERIAL PRIMARY KEY,
                ts              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                account_label   TEXT NOT NULL,
                strategy        TEXT NOT NULL,
                kind            TEXT NOT NULL,   -- new_order_sent | cancel_sent | gateway_ack | gateway_reject | rithmic_notify | exchange_notify
                basket_id       TEXT,
                orig_basket_id  TEXT,
                user_tag        TEXT,            -- our client-side id
                notify_type     INTEGER,
                status          TEXT,
                side            TEXT,
                qty             INTEGER,
                price           DOUBLE PRECISION,
                fill_price      DOUBLE PRECISION,
                fill_qty        INTEGER,
                total_fill      INTEGER,
                rp_code         TEXT,
                detail          TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_live_order_events_acct_ts ON live_order_events(account_label, ts DESC);
            CREATE INDEX IF NOT EXISTS idx_live_order_events_tag ON live_order_events(user_tag);
        )");
        exec(R"(
            CREATE TABLE IF NOT EXISTS live_trades (
                id                      BIGSERIAL PRIMARY KEY,
                account_label           TEXT NOT NULL DEFAULT 'legends',
                instrument              TEXT NOT NULL DEFAULT 'MNQ',
                strategy                TEXT NOT NULL DEFAULT 'ORB',
                trade_date              DATE NOT NULL,
                direction               TEXT NOT NULL,
                entry_time              TIMESTAMPTZ NOT NULL,
                exit_time               TIMESTAMPTZ,
                entry_price             DOUBLE PRECISION NOT NULL,
                exit_price              DOUBLE PRECISION,
                sl_price                DOUBLE PRECISION NOT NULL,
                qty                     INT NOT NULL,
                pnl_points              DOUBLE PRECISION,
                pnl_usd                 DOUBLE PRECISION,
                exit_reason             TEXT,
                signal_to_submit_us     BIGINT,
                submit_to_fill_ms       BIGINT,
                entry_slippage_ticks    INT,
                exit_slippage_ticks     INT,
                entry_price_chase_ticks INT,
                entry_true_slip_ticks   INT,
                mae_pts                 DOUBLE PRECISION,
                mfe_pts                 DOUBLE PRECISION,
                trigger_price           DOUBLE PRECISION,
                fill_price              DOUBLE PRECISION,
                be_sl_price             DOUBLE PRECISION
            )
        )");

        // Add columns idempotently for existing deployments
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS account_label   TEXT NOT NULL DEFAULT 'legends'");
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS instrument       TEXT NOT NULL DEFAULT 'MNQ'");
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS strategy         TEXT NOT NULL DEFAULT 'ORB'");
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS mae_pts                  DOUBLE PRECISION");
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS mfe_pts                  DOUBLE PRECISION");
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS trigger_price             DOUBLE PRECISION");
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS fill_price                DOUBLE PRECISION");
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS entry_price_chase_ticks  INT");
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS entry_true_slip_ticks    INT");
        exec("ALTER TABLE live_trades ADD COLUMN IF NOT EXISTS be_sl_price              DOUBLE PRECISION");

        exec(R"(
            CREATE TABLE IF NOT EXISTS live_sessions (
                account_label   TEXT NOT NULL DEFAULT 'legends',
                session_date    DATE NOT NULL,
                instrument      TEXT NOT NULL DEFAULT 'MNQ',
                strategy        TEXT NOT NULL DEFAULT 'ORB',
                orb_high        DOUBLE PRECISION,
                orb_low         DOUBLE PRECISION,
                orb_range       DOUBLE PRECISION,
                trades_taken    INT DEFAULT 0,
                daily_pnl_usd   DOUBLE PRECISION DEFAULT 0,
                peak_equity     DOUBLE PRECISION,
                risk_halted     BOOLEAN DEFAULT FALSE,
                halt_reason     TEXT,
                account_equity  DOUBLE PRECISION,
                PRIMARY KEY (session_date, account_label, instrument, strategy)
            )
        )");

        exec("ALTER TABLE live_sessions ADD COLUMN IF NOT EXISTS account_label  TEXT NOT NULL DEFAULT 'legends'");
        exec("ALTER TABLE live_sessions ADD COLUMN IF NOT EXISTS instrument      TEXT NOT NULL DEFAULT 'MNQ'");
        exec("ALTER TABLE live_sessions ADD COLUMN IF NOT EXISTS strategy        TEXT NOT NULL DEFAULT 'ORB'");
        exec("ALTER TABLE live_sessions ADD COLUMN IF NOT EXISTS account_equity  DOUBLE PRECISION");

        // Broker balance high-water mark per live label (prop-firm trailing drawdown anchor).
        exec(R"(
            CREATE TABLE IF NOT EXISTS live_account_hwm (
                account_label   TEXT PRIMARY KEY,
                high_water_mark DOUBLE PRECISION NOT NULL,
                updated_at      TIMESTAMPTZ DEFAULT NOW()
            )
        )");

        exec(R"(
            CREATE TABLE IF NOT EXISTS live_position (
                id                  SERIAL PRIMARY KEY,
                account_label       TEXT NOT NULL DEFAULT 'legends',
                session_date        DATE NOT NULL,
                instrument          TEXT NOT NULL DEFAULT 'MNQ',
                strategy            TEXT NOT NULL DEFAULT 'ORB',
                state               TEXT NOT NULL DEFAULT 'FLAT',
                direction           TEXT,
                entry_price         DOUBLE PRECISION,
                entry_time          TIMESTAMPTZ,
                current_price       DOUBLE PRECISION,
                unrealized_pnl_pts  DOUBLE PRECISION,
                unrealized_pnl_usd  DOUBLE PRECISION,
                sl_price            DOUBLE PRECISION,
                orb_high            DOUBLE PRECISION,
                orb_low             DOUBLE PRECISION,
                orb_set             BOOLEAN DEFAULT FALSE,
                trades_today        INTEGER DEFAULT 0,
                md_connected        BOOLEAN DEFAULT FALSE,
                op_connected        BOOLEAN DEFAULT FALSE,
                be_triggered        BOOLEAN DEFAULT FALSE,
                trailing_active     BOOLEAN DEFAULT FALSE,
                last_updated        TIMESTAMPTZ DEFAULT NOW()
            )
        )");

        exec("ALTER TABLE live_position ADD COLUMN IF NOT EXISTS account_label  TEXT NOT NULL DEFAULT 'legends'");
        exec("ALTER TABLE live_position ADD COLUMN IF NOT EXISTS instrument      TEXT NOT NULL DEFAULT 'MNQ'");
        exec("ALTER TABLE live_position ADD COLUMN IF NOT EXISTS strategy        TEXT NOT NULL DEFAULT 'ORB'");
        exec("ALTER TABLE live_position ADD COLUMN IF NOT EXISTS legends_price   DOUBLE PRECISION");
        exec("ALTER TABLE live_position ADD COLUMN IF NOT EXISTS be_triggered    BOOLEAN NOT NULL DEFAULT FALSE");
        exec("ALTER TABLE live_position ADD COLUMN IF NOT EXISTS trailing_active BOOLEAN NOT NULL DEFAULT FALSE");

        // Exchange-reported net per account — the hedge coordinator's anchor feed.
        exec(R"(
            CREATE TABLE IF NOT EXISTS live_account_net (
                account_label   TEXT PRIMARY KEY,
                net_qty         INT NOT NULL DEFAULT 0,
                balance         DOUBLE PRECISION,
                day_pnl         DOUBLE PRECISION,
                updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        )");

        // Drop old single-account unique index and recreate with account_label
        exec("DROP INDEX IF EXISTS live_position_inst_strat_idx");
        exec(R"(
            CREATE UNIQUE INDEX IF NOT EXISTS live_position_acct_inst_strat_idx
            ON live_position(session_date, account_label, instrument, strategy)
        )");

        LOG("[ORBDB] Schema verified: account=%s instrument=%s strategy=%s",
            account_label_.c_str(), instrument_.c_str(), strategy_.c_str());
    }

    // DDL-only helper — used exclusively for schema setup (no user input)
    void exec(const char* sql) {
        if (!is_connected()) reconnect();
        PGresult* res = PQexec(conn_, sql);
        if (!res) {
            LOG("[ORBDB] PQexec returned null: %s", PQerrorMessage(conn_));
            return;
        }
        ExecStatusType status = PQresultStatus(res);
        if (status != PGRES_COMMAND_OK && status != PGRES_TUPLES_OK) {
            std::string err = PQerrorMessage(conn_);
            PQclear(res);
            throw std::runtime_error("[ORBDB] SQL error: " + err + " | SQL: " +
                                     std::string(sql).substr(0, 200));
        }
        PQclear(res);
    }

    // Parameterized execute for INSERT/UPDATE/DELETE — throws on error
    void exec_params(const char* sql, int n_params, const char* const* params) {
        if (!is_connected()) reconnect();
        PGresult* res = PQexecParams(conn_, sql, n_params,
                                     nullptr,  // server infers param types
                                     params,
                                     nullptr,  // text params: lengths not needed
                                     nullptr,  // all text format
                                     0);       // text result format
        if (!res) {
            // PQexecParams returns null only on severe OOM or broken connection.
            // Must throw so callers (e.g. write_trade) don't silently lose data.
            std::string err = PQerrorMessage(conn_);
            throw std::runtime_error("[ORBDB] PQexecParams returned null: " + err);
        }
        ExecStatusType status = PQresultStatus(res);
        if (status != PGRES_COMMAND_OK && status != PGRES_TUPLES_OK) {
            std::string err = PQerrorMessage(conn_);
            PQclear(res);
            throw std::runtime_error("[ORBDB] SQL error: " + err);
        }
        PQclear(res);
    }

    // Parameterized execute for SELECT — caller must PQclear() the returned result
    PGresult* exec_params_query(const char* sql, int n_params, const char* const* params) {
        if (!is_connected()) reconnect();
        PGresult* res = PQexecParams(conn_, sql, n_params,
                                     nullptr, params, nullptr, nullptr, 0);
        if (!res) {
            LOG("[ORBDB] PQexecParams returned null: %s", PQerrorMessage(conn_));
            return nullptr;
        }
        if (PQresultStatus(res) != PGRES_TUPLES_OK) {
            LOG("[ORBDB] Query failed: %s", PQerrorMessage(conn_));
            PQclear(res);
            return nullptr;
        }
        return res;
    }

    // Stable 64-bit key for the (account_label, strategy) advisory lock.
    // FNV-1a over a namespaced string — deterministic across processes and
    // restarts, no dependence on PG-version-specific hashtext().
    static int64_t instance_lock_key(const std::string& account_label,
                                     const std::string& strategy) {
        (void)strategy;   // account-wide on purpose — see acquire_instance_lock
        const std::string s = "nq_executor:" + account_label;
        uint64_t h = 1469598103934665603ULL;
        for (unsigned char c : s) {
            h ^= c;
            h *= 1099511628211ULL;
        }
        return (int64_t)h;  // reinterpret as signed bigint
    }

    std::string connstr_;
    std::string instrument_;
    std::string account_label_;
    std::string lock_account_;   // broker account id the instance lock is keyed on (set_lock_account); empty = account_label_
    std::string strategy_;
    PGconn*     conn_ = nullptr;
    double      last_written_equity_ = -1.0; // suppress duplicate equity log lines
    bool        instance_lock_held_  = false;
};
