/*  ═══════════════════════════════════════════════════════════════════════════
    paper_main.cpp — paper-trading fleet engine

    Runs ~20 strategy instances in paper mode on one prop account, consuming
    the live tick stream from PostgreSQL (collector-owned `ticks` table).
    This process NEVER connects to Rithmic and never sends orders.

    Usage: paper_engine [--config config/paper_fleet.json]
    ═══════════════════════════════════════════════════════════════════════════ */
#include "config.hpp"
#include "log.hpp"
#include "orb_strategy.hpp"
#include "mtf_scalper_strategy.hpp"
#include "trend_strategy.hpp"
#include "paper_quote.hpp"
#include "vix_regime.hpp"
#include "paper_broker.hpp"
#include "paper_bracket_broker.hpp"
#include "paper_config.hpp"
#include "paper_db.hpp"
#include "paper_engine.hpp"
#include "signal_publish.hpp"
#include "history/mbo_feed.hpp"
#include "history/binance_feed.hpp"
#include "history/bar_feed.hpp"

#include <atomic>
#include <deque>
#include <chrono>
#include <csignal>
#include <cstdio>
#include <cmath>
#include <cstring>
#include <memory>
#include <string>
#include <thread>
#include <vector>

namespace {

volatile std::sig_atomic_t g_stop = 0;
void on_signal(int) { g_stop = 1; }

int64_t now_us() {
    return std::chrono::duration_cast<std::chrono::microseconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();
}

// ── Replay (audit) mode ──────────────────────────────────────────────────────
// `--replay-from "YYYY-MM-DD HH:MM" --replay-to "YYYY-MM-DD HH:MM"` (ET) runs the
// whole fleet over RECORDED ticks as fast as they load, with the engine clock
// driven by tick timestamps (EOD checks, day rollover) instead of wall time,
// then exits. Combined with `--account-label audit` it exercises every
// strategy against a real session without touching the live paper account:
// the dashboard's learning queries exclude the 'audit' label.
// Known distortion: OrbStrategy's post-stop cooldown is wall-clock (5 s of
// replay ≈ many replayed minutes), so re-entries right after a stop are
// under-counted in replay.
static bool    g_replay       = false;
static int64_t g_replay_clock = 0;   // last replayed tick (us since epoch)
static int64_t g_replay_to    = 0;

static int64_t clock_us() { return g_replay ? g_replay_clock : now_us(); }
// "YYYY-MM-DD" + 1 day (calendar), for the hold_pre_event filter
static std::string next_ymd(const std::string& ymd) {
    struct tm t{}; if (sscanf(ymd.c_str(), "%d-%d-%d", &t.tm_year, &t.tm_mon, &t.tm_mday) != 3) return ymd;
    t.tm_year -= 1900; t.tm_mon -= 1; time_t tt = timegm(&t) + 86400; struct tm n; gmtime_r(&tt, &n);
    char buf[16]; std::snprintf(buf, sizeof buf, "%04d-%02d-%02d", n.tm_year + 1900, n.tm_mon + 1, n.tm_mday); return buf;
}

static int64_t parse_et_us(const std::string& ymd_hm) {
    // "YYYY-MM-DD HH:MM" in America/New_York → us since epoch (uses the TZ env)
    std::tm tm{}; int Y, M, D, h, m;
    if (std::sscanf(ymd_hm.c_str(), "%d-%d-%d %d:%d", &Y, &M, &D, &h, &m) != 5)
        throw std::runtime_error("bad --replay time (want \"YYYY-MM-DD HH:MM\"): " + ymd_hm);
    tm.tm_year = Y - 1900; tm.tm_mon = M - 1; tm.tm_mday = D; tm.tm_hour = h; tm.tm_min = m; tm.tm_isdst = -1;
    setenv("TZ", "America/New_York", 1); tzset();
    time_t t = mktime(&tm);
    return static_cast<int64_t>(t) * 1'000'000LL;
}

static void utc_us_to_et(int64_t us, int& h, int& m) {
    time_t tt = static_cast<time_t>(us / 1'000'000LL);
    struct tm tm_utc;
    gmtime_r(&tt, &tm_utc);
    int64_t et = (int64_t)tt - us_et_offset(tm_utc) * 3600LL;
    h = (int)((et / 3600) % 24);
    if (h < 0) h += 24;
    m = (int)((et % 3600) / 60);
}

void utc_now_et(int& h, int& m) {
    time_t tt = time(nullptr);
    struct tm tm_utc;
    gmtime_r(&tt, &tm_utc);
    int64_t et = (int64_t)tt - us_et_offset(tm_utc) * 3600LL;
    h = (int)((et / 3600) % 24);
    if (h < 0) h += 24;
    m = (int)((et % 3600) / 60);
}

// One enabled strategy instance: signal generator + paper broker + daily stats.
// engine "orb" uses strategy/broker; "mtf_scalper" uses mtf/bbroker.
struct Runner {
    paper::FleetStrategy           fcfg;
    OrbConfig                      cfg;
    std::unique_ptr<OrbStrategy>   strategy;
    std::unique_ptr<paper::PaperBroker> broker;
    std::unique_ptr<MtfScalperStrategy> mtf;
    std::unique_ptr<paper::PaperBracketBroker> bbroker;
    // today's paper_daily accumulators
    int    trades = 0;
    int    wins   = 0;
    double pnl    = 0.0;
    bool   mtf_restart_flatten = false;  // resumed MTF leg → close after wiring

    std::unique_ptr<TrendStrategy>  trend;   // engine "trend" — shares the plain PaperBroker with orb
    std::unique_ptr<paper::SignalPublisher> pub;   // trend_confirm + publish_signals → live dashboard (signal_publish.hpp)
    // Start-up seeds + the halt applied at start (warm-up rollovers reset strategy sessions,
    // which lifts halts — end_warmup re-applies this one).
    double      seed_total = 0.0, seed_day = 0.0;
    std::string startup_halt;

    bool halted() const { return broker ? broker->halted() : bbroker->halted(); }
    RiskManager& risk() { return broker ? broker->risk() : bbroker->risk(); }
    double last_price() const {
        return strategy ? strategy->last_price() : trend ? trend->last_price() : bbroker->last_price();
    }
    paper::PaperPositionRow position_row(double lp) const {
        return broker ? broker->position_row(lp) : bbroker->position_row(lp);
    }
    // Change-only flush: a flat strategy whose row did not change is not rewritten. The
    // signature ignores unrealized_pnl for FLAT rows (it is 0) and rounds it to a tick for
    // open ones, so an open position still refreshes but a resting one costs nothing.
    std::string saved_sig;
    static std::string row_sig(const paper::PaperPositionRow& r) {
        char b[160];
        snprintf(b, sizeof b, "%d|%d|%.2f|%lld|%.2f|%.2f|%.2f", r.direction, r.qty, r.entry_price,
                 (long long)r.entry_time_us, r.stop_price, r.target_price,
                 r.direction ? std::round(r.unrealized_pnl * 4.0) / 4.0 : 0.0);
        return b;
    }
    // engine-agnostic strategy calls
    void s_halt(const std::string& why)   { if (strategy) strategy->halt_trading(why);   else if (trend) trend->halt_trading(why);   else mtf->halt_trading(why); }
    void s_unhalt(const std::string& why) { if (strategy) strategy->unhalt_trading(why); else if (trend) trend->unhalt_trading(why); else mtf->unhalt_trading(why); }
    void s_reset()                        { if (strategy) strategy->reset_session();     else if (trend) trend->reset_session();     else mtf->reset_session(); }
    void s_eod(int h, int m)              { if (strategy) strategy->check_eod(h, m);     else if (trend) trend->check_eod(h, m);     else mtf->check_time_flatten(h, m); }
    // Feed-gap guard (orb + trend only): a strategy that is flat and not halted
    // can safely restart its session state after a hole in the tick stream.
    void on_quote(const paper::Quote& q, double tick) {
        if (broker) broker->on_quote(q); else bbroker->on_quote(q);
        if (trend) trend->on_quote(q.ts_us, q.bid, q.bid_sz, q.ask, q.ask_sz, tick);
    }
    bool gap_resettable() const {
        if (mtf) return false;
        if (broker->direction() != 0 || halted()) return false;
        return strategy ? !strategy->session().risk_halted : !trend->session().risk_halted;
    }
    // Warm-up plumbing (start-up replay / ORB gap re-feed): the broker drops entry signals,
    // the strategy runs its normal pipeline on the replayed ticks.
    void set_warmup(bool on)      { if (broker) broker->set_warmup(on); else bbroker->set_warmup(on); }
    int  warmup_dropped() const   { return broker ? broker->warmup_dropped() : bbroker->warmup_dropped(); }
    int  broker_dir() const       { return broker ? broker->direction() : bbroker->direction(); }
    int64_t broker_entry_us() const { return broker ? broker->entry_time_us() : bbroker->entry_time_us(); }
    bool strategy_in_position() const {
        return strategy ? strategy->session().in_position : trend ? trend->session().in_position : mtf->in_position();
    }
    // A suppressed entry left the strategy believing it is in a trade the broker never took —
    // the executor's "release whatever you think you hold" (no accounting).
    void release_position(const char* why) {
        if (strategy) strategy->notify_trade_filled(OrbSignal::FLATTEN_EOD, why);
        else if (trend) trend->notify_trade_filled(OrbSignal::FLATTEN_EOD, why);
        else mtf->notify_trade_filled(OrbSignal::FLATTEN_EOD, why);
    }
    void reseed_after_warmup() {
        if (strategy)   strategy->seed_trades_today(trades);
        else if (trend) trend->seed_trades_today(trades);
        else            mtf->seed_state(trades, pnl, seed_total + (pnl - seed_day));
    }
    std::function<void(const paper::PaperTradeRow&)> on_trade_closed;
};

} // namespace

int main(int argc, char** argv) {
    std::string config_path = "config/paper_fleet.json";
    std::string label_override, replay_from, replay_to;
    std::vector<std::string> dbn_mbo_files;   // --dbn-mbo f1 f2 … : replay Databento MBO files instead of Postgres ticks
    std::vector<std::string> agg_files;       // --binance-agg f1 f2 … : replay Binance aggTrades files (zip/csv.zst/csv)
    std::vector<std::string> bar_files;       // --dbn-bars f1 f2 … : replay Databento OHLCV-1m files as 4 synthetic prints/bar
    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "--config") == 0 && i + 1 < argc)
            config_path = argv[++i];
        else if (std::strcmp(argv[i], "--account-label") == 0 && i + 1 < argc)
            label_override = argv[++i];
        else if (std::strcmp(argv[i], "--replay-from") == 0 && i + 1 < argc)
            replay_from = argv[++i];
        else if (std::strcmp(argv[i], "--replay-to") == 0 && i + 1 < argc)
            replay_to = argv[++i];
        else if (std::strcmp(argv[i], "--dbn-mbo") == 0) {
            while (i + 1 < argc && std::strncmp(argv[i + 1], "--", 2) != 0) dbn_mbo_files.push_back(argv[++i]);
        }
        else if (std::strcmp(argv[i], "--dbn-bars") == 0) {
            while (i + 1 < argc && std::strncmp(argv[i + 1], "--", 2) != 0) bar_files.push_back(argv[++i]);
        }
        else if (std::strcmp(argv[i], "--binance-agg") == 0) {
            while (i + 1 < argc && std::strncmp(argv[i + 1], "--", 2) != 0) agg_files.push_back(argv[++i]);
        }
        else if (std::strcmp(argv[i], "--help") == 0) {
            std::printf("usage: paper_engine [--config config/paper_fleet.json]\n"
                        "       paper_engine --replay-from \"YYYY-MM-DD HH:MM\" --replay-to \"YYYY-MM-DD HH:MM\" "
                        "[--account-label audit]   (ET; replays recorded ticks, then exits)\n"
                        "       … --dbn-mbo FILE.dbn.zst [FILE …]   replay Databento MBO files (trades + rebuilt top of\n"
                        "         book) instead of Postgres ticks/bbo; the reference symbol comes from bars_1m\n"
                        "       … --binance-agg FILE.zip [FILE …]   replay Binance USD-M aggTrades files (no quotes)\n"
                        "       … --dbn-bars FILE.dbn.zst [FILE …]   replay Databento OHLCV-1m bars as 4 synthetic prints\n"
                        "         per bar (O, L/H, H/L, C — years with no tick data; approximate, no quotes)\n");
            return 0;
        }
    }
    if (!replay_from.empty() || !replay_to.empty()) {
        if (replay_from.empty() || replay_to.empty()) {
            std::fprintf(stderr, "replay needs both --replay-from and --replay-to\n"); return 2;
        }
        g_replay = true;
        g_replay_clock = parse_et_us(replay_from);
        g_replay_to    = parse_et_us(replay_to);
        if (label_override.empty()) label_override = "audit";
    }
    const int n_feeds = !dbn_mbo_files.empty() + !agg_files.empty() + !bar_files.empty();
    if (n_feeds > 0 && !g_replay) {
        std::fprintf(stderr, "--dbn-mbo / --binance-agg / --dbn-bars need --replay-from and --replay-to\n"); return 2;
    }
    if (n_feeds > 1) {
        std::fprintf(stderr, "--dbn-mbo, --binance-agg and --dbn-bars are exclusive\n"); return 2;
    }

    std::signal(SIGTERM, on_signal);
    std::signal(SIGINT,  on_signal);

    LOG("[PAPER] paper_engine starting — config=%s", config_path.c_str());

    paper::FleetConfig fleet;
    try {
        fleet = paper::FleetConfig::from_file(config_path);
        if (!label_override.empty()) {
            LOG("[PAPER] account_label overridden: %s -> %s%s", fleet.account_label.c_str(),
                label_override.c_str(), g_replay ? " (replay/audit mode)" : "");
            fleet.account_label = label_override;
        }
    } catch (const std::exception& e) {
        LOG("[PAPER] FATAL: %s", e.what());
        return 1;
    }

    // The collector writes ticks under the feed (front-month) symbol — NQ —
    // while the fleet trades the micro label (MNQ). Same price series.
    const std::string feed_symbol = fleet.feed_symbol.empty()
                                        ? fleet.symbol : fleet.feed_symbol;
    if (fleet.commission_pct > 0.0 || fleet.slippage_bps > 0.0)
        LOG("[PAPER] relative costs: commission %.4f%% of notional round trip, slippage %.2f bps (replace commission_rt / slippage_ticks)",
            fleet.commission_pct * 100.0, fleet.slippage_bps);
    LOG("[PAPER] Feed symbol=%s (trading %s)%s", feed_symbol.c_str(),
        fleet.symbol.c_str(),
        fleet.reference_symbol.empty()
            ? "" : (" — reference feed=" + fleet.reference_symbol).c_str());

    Config env = Config::from_env(".env");
    if (env.pg_password.empty()) {
        LOG("[PAPER] FATAL: PG_PASSWORD not set (checked .env)");
        return 1;
    }

    std::unique_ptr<paper::PaperDb> db;
    try {
        db = std::make_unique<paper::PaperDb>(env.pg_connstr());
    } catch (const std::exception& e) {
        LOG("[PAPER] FATAL: %s", e.what());
        return 1;
    }
    LOG("[PAPER] Connected to PostgreSQL — schema ensured");
    db->set_account_label(fleet.account_label);   // seeding queries never see another label's rows
    if (g_replay) {
        db->set_trades_only(true);
        LOG("[PAPER] REPLAY isolation: the store will record paper_trades (label '%s') only — "
            "no strategy/position/daily/account rows, no inherited live state", fleet.account_label.c_str());
    }

    // ── Account envelope ─────────────────────────────────────────────────────
    paper::AccountEnvelope account(fleet.starting_balance, fleet.daily_loss_limit,
                                   fleet.trailing_drawdown_cap);

    const std::string session_date = paper::et_trade_date(clock_us());
    const int64_t day_start_us     = paper::et_day_start_us(clock_us());
    std::string cur_date = session_date;  // mutated on day rollover; shared with callbacks
    std::string warm_date = session_date; // trading day the warm-up replay is currently in
    // Session-shape regime gate (paper_quote.hpp): one state for the whole fleet — every
    // strategy sees the same tape — with the prior day's ATR14 from session_stats.
    paper::RegimeState regime;
    // VIX regime for the hold-mode VIX gates (src/paper/vix_regime.hpp, data/regime/ from scripts/vix_fetch.sh).
    // Fail-open: no file → gated variants never enter (they log why); the row is the last close BEFORE the trade date.
    paper::VixRegime vix;
    const bool vix_ok = vix.load("data/regime");
    LOG("[PAPER] VIX regime: %s", vix_ok ? (std::to_string(vix.size()) + " closes loaded (data/regime)").c_str() : "none — hold_vix_* variants stay flat");
    bool event_day = db->calendar_event_day(cur_date);
    bool event_next = db->calendar_event_day(next_ymd(cur_date));
    bool fomc_next = db->calendar_fomc_day(next_ymd(cur_date));
    bool fomc_today = db->calendar_fomc_day(cur_date);
    regime.set_atr(cur_date, db->session_atr14_before(feed_symbol, cur_date));
    LOG("[PAPER] Regime gate: date=%s prior ATR14=%.1f pts%s", cur_date.c_str(), regime.atr_pts,
        regime.atr_pts > 0.0 ? "" : " (none — regime-gated variants stay flat until session_stats has a row)");
    // Price levels (paper_levels.hpp, 2026-10-11): one LevelState for the fleet, seeded from the 45 days of
    // bars_1m before the start, then fed every tick. Only lv_* variants read it.
    paper::LevelState levels;
    {
        const int64_t start = g_replay ? g_replay_clock : now_us();
        const auto seed = db->load_ohlcv_1m(feed_symbol, start - 45LL * 86400 * 1'000'000LL, start - (start % 60'000'000LL));
        for (const auto& b : seed) levels.on_bar(b.minute_us, b.open, b.high, b.low, b.close, b.volume);
        LOG("[PAPER] Levels: seeded from %zu %s bars_1m rows (prior day %s)", seed.size(), feed_symbol.c_str(),
            levels.have_prior_day() ? "known" : "unknown — level variants trade like their base until one completes");
    }
    LOG("[PAPER] Session trade_date=%s (day start %s)", session_date.c_str(),
        paper::PaperDb::format_ts(day_start_us).c_str());

    // ── Build strategy runners ───────────────────────────────────────────────
    std::vector<std::unique_ptr<Runner>> runners;
    auto apply_vix = [&](const std::string& d) {
        if (vix.reload_if_changed("data/regime")) LOG("[PAPER] VIX regime reloaded (%zu closes)", vix.size());
        const paper::VixDay x = vix.before(d);
        for (auto& r : runners) if (r->trend) r->trend->set_vix(x.level, x.chg5, x.pct, x.known, x.chg1);
        // apply_vix runs once per poll of the main loop (~10/s); log only when the day or the values change
        // (2026-10-23: the unconditional line wrote ~1 GB/day across the fleet logs and filled the root disk).
        char msg[256];
        // The close DATE is logged and a close older than the last weekday session is flagged, same rule as the executor
        // (2026-11-04; weekdays only here — a CME holiday can flag falsely, the executor checks the calendar).
        const std::string want = paper::VixRegime::prev_session(d);
        if (x.known) std::snprintf(msg, sizeof msg, "[PAPER] VIX regime for %s: level %.2f (close of %s) chg1 %+.3f chg5 %+.2f pct %.2f%s",
                                   d.c_str(), x.level, x.date.c_str(), x.chg1, x.chg5, x.pct,
                                   paper::VixRegime::stale(x, want) ? (" — STALE (last weekday session " + want + ")").c_str() : "");
        else std::snprintf(msg, sizeof msg, "[PAPER] VIX regime for %s: UNKNOWN (no close within 5 days before it — run scripts/vix_fetch.sh) — VIX-gated variants stay out", d.c_str());
        static std::string last_vix_msg;
        if (last_vix_msg != msg) { last_vix_msg = msg; LOG("%s", msg); }
    };
    double acct_total_pnl = 0.0, acct_day_pnl = 0.0;

    for (const auto& fs : fleet.strategies) {
        // Registry upsert happens for every configured strategy, known engine or not.
        db->upsert_strategy(fs.id, fleet.account_label, fs.engine, fs.params_json,
                            fs.enabled);
        if (!fs.enabled) {
            LOG("[PAPER] %s disabled in config — skipped", fs.id.c_str());
            continue;
        }
        if (fs.engine != "orb" && fs.engine != "mtf_scalper" && fs.engine != "trend") {
            LOG("[PAPER] WARN: unknown engine '%s' for strategy %s — skipped",
                fs.engine.c_str(), fs.id.c_str());
            continue;
        }

        auto r = std::make_unique<Runner>();
        r->fcfg = fs;
        r->cfg  = fleet.orb_config_for(fs);  // risk knobs shared by both engines

        if (fs.engine == "mtf_scalper") {
            MtfScalperConfig mc = MtfScalperConfig::from_json_string(fs.params_json);
            mc.point_value      = fleet.point_value;
            mc.tick_size        = fleet.tick_size;
            mc.starting_balance = fleet.starting_balance;
            r->mtf = std::make_unique<MtfScalperStrategy>(mc);
            r->bbroker = std::make_unique<paper::PaperBracketBroker>(
                fs.id, fleet.account_label, fleet.symbol, r->cfg,
                fleet.tick_size, fleet.slippage_ticks, db.get());
            paper::PaperBracketBroker* brk = r->bbroker.get();
            r->mtf->set_signal_callback(
                [brk](OrbSignal sig, double px, const std::string& reason) {
                    brk->on_signal(sig, px, reason);
                });
        } else if (fs.engine == "trend") {
            TrendConfig tc = TrendConfig::from_json_string(fs.params_json);
            if (const std::string me = tc.multi_error(); !me.empty()) { LOG("[PAPER] %s skipped: %s", fs.id.c_str(), me.c_str()); continue; }
            r->trend  = std::make_unique<TrendStrategy>(tc, r->cfg);
            r->broker = std::make_unique<paper::PaperBroker>(
                fs.id, fleet.account_label, fleet.symbol, r->cfg,
                fleet.tick_size, fleet.slippage_ticks, db.get());
            paper::PaperBroker* brk = r->broker.get();
            TrendStrategy* ts = r->trend.get();
            r->trend->set_signal_callback(
                [brk, ts](OrbSignal sig, double px, const std::string& reason) {
                    if (sig == OrbSignal::BUY || sig == OrbSignal::SELL) { brk->set_stop_hint(ts->take_stop_hint()); brk->set_stop_dist(ts->take_stop_dist()); brk->set_target_px(ts->take_target_px()); brk->set_size_mult(ts->take_size_mult());
                        if (ts->is_multi()) { brk->set_entry_units(ts->last_units()); brk->set_tp_r(ts->take_tp_r()); } }
                    brk->on_signal(sig, px, reason);
                });
            // Manual-signal dashboard: live runs only (a replay writes trades, never live state/signals).
            // Any trend-engine mode may publish (2026-10-08: manual signals on every session); only
            // trend_confirm carries the setup checks / stages, the others publish "watching" + position.
            if (paper::wants_publish(fs.params_json) && !g_replay && !db->trades_only()) {
                static paper::PaperDbSignalSink sig_sink(nullptr);
                sig_sink.db = db.get();
                r->pub = std::make_unique<paper::SignalPublisher>(fs.id, &sig_sink, 5'000'000LL, tc.mode == "trend_confirm");
                LOG("[PAPER] %s publishes live state + manual signals (live_signal_state / live_signals)", fs.id.c_str());
            }
        } else {
            r->strategy = std::make_unique<OrbStrategy>(r->cfg);
            r->broker   = std::make_unique<paper::PaperBroker>(
                fs.id, fleet.account_label, fleet.symbol, r->cfg,
                fleet.tick_size, fleet.slippage_ticks, db.get());
            paper::PaperBroker* brk = r->broker.get();
            r->strategy->set_signal_callback(
                [brk](OrbSignal sig, double px, const std::string& reason) {
                    brk->on_signal(sig, px, reason);
                });
            if (paper::wants_publish(fs.params_json) && !g_replay && !db->trades_only()) {   // ORB manual signals
                static paper::PaperDbSignalSink orb_sig_sink(nullptr);
                orb_sig_sink.db = db.get();
                r->pub = std::make_unique<paper::SignalPublisher>(fs.id, &orb_sig_sink, 5'000'000LL, false);
                LOG("[PAPER] %s publishes live state + manual signals (live_signal_state / live_signals)", fs.id.c_str());
            }
        }

        // Manual disable (paper_strategies.enabled, set via the dashboard)
        // overrides config: the runner is still built but starts halted.
        if (auto en = db->load_enabled(fs.id); en && !*en) {
            r->s_halt("manual_disabled"); r->startup_halt = "manual_disabled";
            LOG("[PAPER] %s disabled in paper_strategies — built but halted",
                fs.id.c_str());
        }

        // Seed per-strategy risk + trade counters from history.
        double total = db->sum_pnl(fs.id);
        double today = db->sum_pnl_since(fs.id, day_start_us);
        int    ntoday = db->count_trades_since(fs.id, day_start_us);
        r->risk().seed_total_profit(total);
        r->risk().seed_daily_pnl(today);
        r->seed_total = total; r->seed_day = today;
        if (r->broker) {
            r->broker->seed_entries_today(ntoday);
            if (r->strategy) r->strategy->seed_trades_today(ntoday);
            else             r->trend->seed_trades_today(ntoday);
        } else {
            r->mtf->seed_state(ntoday, today, total);
        }
        acct_total_pnl += total;
        acct_day_pnl   += today;

        // Resume today's daily accumulators.
        if (auto d = db->load_daily(fs.id, session_date)) {
            r->trades = d->trades;
            r->wins   = d->wins;
            r->pnl    = d->pnl_usd;
            if (d->halted) {
                r->s_halt("resumed_daily_halt: " + d->halt_reason); r->startup_halt = "resumed_daily_halt: " + d->halt_reason;
                LOG("[PAPER] %s resumed with daily halt (%s)",
                    fs.id.c_str(), d->halt_reason.c_str());
            }
        }

        // Resume an open paper position (restart recovery). ORB: broker resumes
        // with the persisted stop. MTF: the strategy restarts flat-minded, so a
        // resumed leg would diverge (strategy bracket ≠ held leg) — resume for
        // the row, then flatten at entry once accounting is wired (below).
        if (auto p = db->load_position(fs.id)) {
            if (r->broker) {                      // orb + trend share the plain broker
                r->broker->resume_position(p->direction, p->qty, p->entry_price,
                                           p->stop_price, p->entry_time_us, p->target_price);
                if (r->trend)
                    r->trend->seed_open_position(
                        p->direction > 0 ? OrbSignal::BUY : OrbSignal::SELL,
                        p->entry_time_us);
            } else {
                r->bbroker->resume_position(p->direction, p->qty, p->entry_price,
                                            p->stop_price, p->entry_time_us);
                r->mtf_restart_flatten = true;
            }
        }

        if (r->risk().halted()) {
            r->s_halt("risk_halted_at_seed: " + r->risk().halt_reason());
            r->startup_halt = "risk_halted_at_seed: " + r->risk().halt_reason();
        }

        // Wire trade-close accounting (daily row + account envelope). For
        // mtf_scalper the strategy also needs the close (loss-streak cooldown,
        // daily-loss guardrails — Pine spec §4).
        Runner* rp = r.get();
        r->on_trade_closed = [rp, &db, &account, &cur_date](
                                 const paper::PaperTradeRow& t) {
            rp->trades++;
            if (t.pnl_usd > 0) rp->wins++;
            rp->pnl += t.pnl_usd;
            // Tell the strategy its trade closed — ORB clears in_position (the
            // entry gate) and arms its cooldown; MTF runs §4 guardrails
            // (loss streak, daily-loss accounting). A restart_flatten of a
            // resume-dropped MTF leg is bookkeeping, not a strategy decision.
            const OrbSignal closed_dir =
                t.direction == "LONG" ? OrbSignal::BUY : OrbSignal::SELL;
            if (rp->mtf) {
                if (t.exit_reason != "restart_flatten")
                    rp->mtf->notify_trade_filled(closed_dir, t.exit_reason,
                                                 t.pnl_usd);
            } else if (rp->strategy) {
                rp->strategy->notify_trade_filled(closed_dir, t.exit_reason);
            } else if (rp->trend) {
                rp->trend->notify_trade_filled(closed_dir, t.exit_reason, t.pnl_usd);
            }
            paper::PaperDailyRow d;
            d.strategy_id = rp->fcfg.id;
            d.trade_date  = cur_date;
            d.trades      = rp->trades;
            d.wins        = rp->wins;
            d.pnl_usd     = rp->pnl;
            d.halted      = rp->risk().halted();
            d.halt_reason = rp->risk().halt_reason();
            db->upsert_daily(d);
            std::string halt = account.on_trade_close(t.pnl_usd);
            if (!halt.empty()) account.set_halt(halt);
        };
        if (r->broker) r->broker->on_trade_closed  = r->on_trade_closed;   // orb + trend
        else           r->bbroker->on_trade_closed = r->on_trade_closed;   // mtf_scalper

        // Lockstep start: close a resumed MTF leg at its entry price so broker
        // and strategy agree on flat before the first tick arrives.
        if (r->mtf_restart_flatten)
            r->bbroker->flatten("restart_flatten", now_us(), 0.0);

        if (r->broker) r->broker->set_regime(&regime); else if (r->bbroker) r->bbroker->set_regime(&regime);
        if (r->broker) r->broker->set_levels(&levels);
        if (fleet.commission_pct > 0.0 || fleet.slippage_bps > 0.0) {   // relative costs (crypto fleets)
            if (r->broker) r->broker->set_relative_costs(fleet.commission_pct, fleet.slippage_bps);
            else           r->bbroker->set_relative_costs(fleet.commission_pct, fleet.slippage_bps);
        }
        if (r->trend) { r->trend->set_event_day(event_day, fomc_today); r->trend->set_event_next_day(event_next, fomc_next); r->trend->set_day_atr(regime.atr_pts); }
        runners.push_back(std::move(r));
    }

    // Seed account peak from the persisted row (survives restarts).
    double peak = fleet.starting_balance;
    if (auto a = db->load_account(fleet.account_label)) {
        peak = a->peak_equity;
        LOG("[PAPER] Loaded paper_account: equity=%.2f peak=%.2f",
            a->equity, a->peak_equity);
    }
    account.seed(acct_total_pnl, acct_day_pnl, peak);

    // ── Start-up warm-up window ──────────────────────────────────────────────
    // Live start: replay the last `warmup_bars` completed 1m bars of recorded ticks into every
    // strategy with entries suppressed (brokers in warm-up mode), so bar-history engines are
    // warm when the first live tick arrives. Before 2026-09-30 a restart re-read only 5 minutes
    // and mtf_scalper (1500-bar warm-up) traded nothing for a day; 3 of the first 6 forward
    // sessions were restart days. Replay mode never warms up (its window IS the history).
    const int64_t start_us = now_us();
    bool    warming_up      = false;
    int64_t warmup_until_us = 0, warmup_from_us = 0;
    if (!g_replay && fleet.warmup_bars > 0) {
        warmup_until_us = start_us - 1'000'000LL;
        warmup_from_us  = db->warmup_start_us(feed_symbol, fleet.warmup_bars, warmup_until_us);
        warming_up = true;
        for (auto& r : runners) r->set_warmup(true);
    }
    LOG("[PAPER] Fleet ready: %zu/%zu strategies active (account=%s symbol=%s)",
        runners.size(), fleet.strategies.size(),
        fleet.account_label.c_str(), fleet.symbol.c_str());
    if (!g_replay) db->record_engine_run(start_us, fleet.account_label, (int)runners.size(), warmup_from_us);

    auto persist_account = [&]() {
        paper::PaperAccountRow a;
        a.account_label    = fleet.account_label;
        a.starting_balance = account.starting_balance();
        a.equity           = account.equity();
        a.peak_equity      = account.peak_equity();
        a.day_pnl          = account.day_pnl();
        a.day_start_equity = account.day_start_equity() > 0.0
                                 ? account.day_start_equity()
                                 : account.equity() - account.day_pnl();
        a.trade_date       = cur_date;
        a.halted           = account.halted();
        a.halt_reason      = account.halt_reason();
        db->upsert_account(a);
    };
    persist_account();

    // Halt-all: flatten every runner's paper position, block new entries.
    auto halt_all = [&](const std::string& reason) {
        LOG("[PAPER] ACCOUNT HALT — %s — flattening all paper positions",
            reason.c_str());
        account.set_halt(reason);
        for (auto& r : runners) {
            r->s_halt(reason);
            if (r->broker) r->broker->flatten("account_halt", now_us(), r->last_price());
            else           r->bbroker->flatten("account_halt", now_us(), r->bbroker->last_price());
        }
        persist_account();
    };

    if (auto reason = account.check_limits(); !reason.empty())
        halt_all(reason);

    // ── Main loop ────────────────────────────────────────────────────────────
    int64_t watermark = g_replay    ? g_replay_clock
                      : warming_up  ? warmup_from_us
                                    : now_us() - 5LL * 60 * 1'000'000;  // seed 5 min of context
    LOG("[PAPER] Tick watermark seeded at %s (%s)",
        paper::PaperDb::format_ts(watermark).c_str(),
        g_replay ? "replay start" : warming_up ? "warm-up start" : "now − 5 min");
    if (warming_up)
        LOG("[PAPER] warm-up: replaying recorded ticks from %s to %s (%d bars) into %zu strategies — "
            "entries suppressed, resumed positions managed, no orders",
            paper::PaperDb::format_ts(warmup_from_us).c_str(), paper::PaperDb::format_ts(warmup_until_us).c_str(),
            fleet.warmup_bars, runners.size());
    if (g_replay)
        LOG("[PAPER] REPLAY %s → %s as account '%s' — engine clock follows tick timestamps",
            paper::PaperDb::format_ts(g_replay_clock).c_str(),
            paper::PaperDb::format_ts(g_replay_to).c_str(), fleet.account_label.c_str());

    // MBO file feed (--dbn-mbo): trades + reconstructed top of book from Databento files, in place
    // of the Postgres ticks/bbo polls. The reference symbol's 1m bars come from bars_1m (loaded from
    // the Databento OHLCV history by dbn_tool bars) since no reference ticks exist for those dates.
    std::unique_ptr<hist::TickFeed> mbo_feed;   // file feed: MBO (--dbn-mbo) or aggTrades (--binance-agg)
    std::vector<hist::Tick> mbo_ticks; std::deque<hist::Quote> mbo_quotes;
    std::vector<paper::PaperDb::BarRow> ref_bars; size_t ref_bar_i = 0;
    if (n_feeds > 0) {
        if (!dbn_mbo_files.empty())
            mbo_feed = std::make_unique<hist::MboFeed>(dbn_mbo_files, g_replay_clock, g_replay_to, fleet.tick_size);
        else if (!agg_files.empty())
            mbo_feed = std::make_unique<hist::AggTradesFeed>(agg_files, g_replay_clock, g_replay_to);
        else
            mbo_feed = std::make_unique<hist::OhlcvBarFeed>(bar_files, g_replay_clock, g_replay_to);
        mbo_feed->set_log([](const std::string& m) { LOG("%s", m.c_str()); });
        LOG("[PAPER] file feed: %zu file(s) — %s, not Postgres", dbn_mbo_files.size() + agg_files.size() + bar_files.size(),
            !dbn_mbo_files.empty() ? "ticks/quotes from Databento MBO"
            : !agg_files.empty() ? "Binance aggTrades ticks (no quotes)"
                                 : "Databento 1m bars as 4 synthetic prints each (approximate, no quotes)");
        if (!fleet.reference_symbol.empty()) {
            ref_bars = db->load_bars_1m(fleet.reference_symbol, g_replay_clock - 60'000'000LL, g_replay_to);
            LOG("[PAPER] MBO feed: %zu %s reference bars from bars_1m", ref_bars.size(), fleet.reference_symbol.c_str());
        }
    }
    auto fetch_ticks = [&]() -> std::vector<paper::PaperDb::TickRow> {
        if (!mbo_feed) return db->poll_ticks(feed_symbol, watermark, 5000);
        mbo_ticks.clear();
        mbo_feed->next_batch(mbo_ticks, mbo_quotes, 5000);
        std::vector<paper::PaperDb::TickRow> out; out.reserve(mbo_ticks.size());
        for (const auto& t : mbo_ticks) out.push_back(paper::PaperDb::TickRow{t.ts_us, t.price, t.size, t.is_buy});
        return out;
    };

    // Reference-feed 1m bar aggregator state (SMT/intermarket module)
    int64_t ref_watermark = watermark;
    long    ref_bar_min   = -1;
    double  ref_hi = 0.0, ref_lo = 0.0, ref_close = 0.0;

    int flush_every_ms = 5000;   // was 2000 — 2026-09-30: 2,271 rows every 2 s starved the collector's tick writer
    int64_t last_flush_ms = 0;
    int ctl_every_ms = 1000;
    int64_t last_ctl_ms = 0;
    double last_price = 0.0;
    int64_t prev_tick_ts = 0;                                   // feed-gap guard
    // Top-of-book stream: quotes are applied to every runner in tick-time order
    // (a quote is visible once its timestamp is ≤ the tick being processed).
    std::deque<paper::Quote> qbuf; int64_t bbo_watermark = watermark; int64_t quotes_seen = 0;
    auto refill_quotes = [&]() {
        if (!qbuf.empty()) return;
        if (mbo_feed) {
            for (const auto& q : mbo_quotes) qbuf.push_back(paper::Quote{q.ts_us, q.bid, q.ask, q.bid_sz, q.ask_sz});
            mbo_quotes.clear();
            return;
        }
        for (const auto& b : db->poll_bbo(feed_symbol, bbo_watermark, 5000)) {
            qbuf.push_back(paper::Quote{b.ts_us, b.bid, b.ask, b.bid_sz, b.ask_sz});
            bbo_watermark = b.ts_us;
        }
    };
    int last_eod_minute = -1;                                   // tick-time minute of the last EOD check
    const int64_t feed_gap_reset_us = (int64_t)fleet.feed_gap_reset_secs * 1'000'000LL;

    while (!g_stop) {
        auto ticks = fetch_ticks();
        if (g_replay) {
            bool past_end = ticks.empty() || ticks.front().ts_us > g_replay_to;
            if (past_end) {
                LOG("[PAPER] REPLAY complete at %s", paper::PaperDb::format_ts(watermark).c_str());
                break;
            }
            while (!ticks.empty() && ticks.back().ts_us > g_replay_to) ticks.pop_back();
        }
        // Day rollover at 18:00 ET. Called per tick with the TICK's time (before the feed-gap
        // guard, which re-seeds trades_today from the runner's day count — on 2026-09-22 the
        // 18:00 reopen gap reset ran first and carried the previous evening's hold into the
        // new day, blocking the 18:00 entry) and again after each batch with the wall clock.
        apply_vix(cur_date);   // the start-up day's regime (runners exist now)
    auto roll_day_if_needed = [&](int64_t at_us) {
        std::string d = paper::et_trade_date(at_us);
        if (d != cur_date) {
            LOG("[PAPER] Day rollover %s → %s — resetting sessions",
                cur_date.c_str(), d.c_str());
            cur_date = d;
            regime.set_atr(cur_date, db->session_atr14_before(feed_symbol, cur_date));
            LOG("[PAPER] Regime gate: date=%s prior ATR14=%.1f pts", cur_date.c_str(), regime.atr_pts);
            event_day = db->calendar_event_day(cur_date);
            event_next = db->calendar_event_day(next_ymd(cur_date));
            fomc_next = db->calendar_fomc_day(next_ymd(cur_date));
            fomc_today = db->calendar_fomc_day(cur_date);
            for (auto& r : runners) if (r->trend) { r->trend->set_event_day(event_day, fomc_today); r->trend->set_event_next_day(event_next, fomc_next); r->trend->set_day_atr(regime.atr_pts); }
            apply_vix(cur_date);
            if (event_day) LOG("[PAPER] %s is a scheduled-release day (calendar) — news_break event-only variants armed", cur_date.c_str());
            for (auto& r : runners) {
                if (r->broker) {
                    r->s_reset();
                    r->broker->reset_day();
                } else {
                    r->mtf->reset_session();
                    r->bbroker->reset_day();
                    // MTF halts latch until explicitly cleared; lift at
                    // rollover when the strategy's own risk manager is clear.
                    if (!r->bbroker->risk().halted())
                        r->mtf->unhalt_trading("day_rollover");
                }
                r->trades = 0;
                r->wins   = 0;
                r->pnl    = 0.0;
            }
            account.reset_day();
            // A persistent account halt (e.g. trailing drawdown) survives
            // rollover — re-apply it to every strategy.
            if (account.halted())
                halt_all(account.halt_reason());
            persist_account();
        }
        };
        // Warm-up day boundaries: strategies follow the replayed tape's trading day (session
        // resets, regime ATR, calendar flags) while the runners' TODAY accumulators, the account
        // envelope and paper_daily stay untouched — those belong to cur_date and are re-seeded
        // when the warm-up ends.
        auto warm_roll_to = [&](const std::string& d) {
            if (d == warm_date) return;
            warm_date = d;
            regime.set_atr(d, db->session_atr14_before(feed_symbol, d));
            const bool ed = db->calendar_event_day(d), fd = db->calendar_fomc_day(d), en = db->calendar_event_day(next_ymd(d)), fn = db->calendar_fomc_day(next_ymd(d));
            for (auto& r : runners) {
                r->s_reset();
                if (r->trend) { r->trend->set_event_day(ed, fd); r->trend->set_event_next_day(en, fn); r->trend->set_day_atr(regime.atr_pts); }
            }
        };
        auto end_warmup = [&](int64_t at_us) {
            warming_up = false;
            if (warm_date != cur_date) warm_roll_to(cur_date);   // no ticks yet today: sessions start fresh
            regime.set_atr(cur_date, db->session_atr14_before(feed_symbol, cur_date));
            for (auto& r : runners) if (r->trend) { r->trend->set_event_day(event_day, fomc_today); r->trend->set_event_next_day(event_next, fomc_next); r->trend->set_day_atr(regime.atr_pts); }
            apply_vix(cur_date);
            int dropped = 0, released = 0, rehalted = 0;
            for (auto& r : runners) {
                dropped += r->warmup_dropped();
                r->set_warmup(false);
                if (r->strategy_in_position() && r->broker_dir() == 0) { r->release_position("warmup_replay"); ++released; }
                r->reseed_after_warmup();
                if (!r->startup_halt.empty()) { r->s_halt(r->startup_halt); ++rehalted; }
            }
            LOG("[PAPER] warm-up complete at %s — %d entry signal(s) suppressed, %d strategy position(s) released, "
                "%d start-up halt(s) re-applied; live from now",
                paper::PaperDb::format_ts(at_us).c_str(), dropped, released, rehalted);
        };
        // ORB gap re-feed: after a feed gap the flat ORB strategies restarted their session state
        // and, past the opening-range window, would stay flat for the day. Re-feed the session's
        // recorded ticks from the trading-day start to the gap into those strategies only, with
        // entries suppressed. Trend/mtf keep bar history across the reset, so re-feeding would
        // double-count their EMA/ATR bars — they are deliberately left out.
        auto refeed_orb = [&](int64_t from_us, int64_t to_us) {
            std::vector<Runner*> tg;
            for (auto& r : runners) if (r->strategy && r->gap_resettable()) tg.push_back(r.get());
            if (tg.empty() || from_us >= to_us) return;
            for (auto* r : tg) r->set_warmup(true);
            int64_t wm = from_us; size_t fed = 0;
            for (;;) {
                auto tk = db->poll_ticks_until(feed_symbol, wm, to_us, 5000);
                if (tk.empty()) break;
                for (const auto& k : tk) {
                    OrbTick ot{k.ts_us, k.price, k.size, k.is_buy};
                    for (auto* r : tg) r->strategy->on_tick(ot);
                    ++fed;
                }
                wm = tk.back().ts_us;   // the reader hands a cut same-microsecond group to the next page
            }
            int released = 0;
            for (auto* r : tg) {
                r->set_warmup(false);
                if (r->strategy->session().in_position && r->broker->direction() == 0) { r->release_position("gap_refeed"); ++released; }
                r->strategy->seed_trades_today(r->trades);
            }
            LOG("[PAPER] gap re-feed: %zu ticks (%s -> %s) into %zu ORB strategies, entries suppressed, %d released",
                fed, paper::PaperDb::format_ts(from_us).c_str(), paper::PaperDb::format_ts(to_us).c_str(), tg.size(), released);
        };
        for (const auto& t : ticks) {
            if (warming_up && t.ts_us >= warmup_until_us) end_warmup(t.ts_us);
            if (warming_up) warm_roll_to(paper::et_trade_date(t.ts_us));
            else            roll_day_if_needed(t.ts_us);   // the tick's own trading day, before anything else sees it
            // Feed-gap guard: after a hole in the tick stream (collector down,
            // forced logout, box asleep) the first tick back is NOT a signal —
            // an ORB range built on one minute of ticks and a Donchian channel
            // with a 90-minute hole both fire on the jump. Flat, un-halted
            // orb/trend strategies restart their session state; open
            // positions keep their stops; MTF keeps its bar history.
            if (prev_tick_ts && t.ts_us - prev_tick_ts > feed_gap_reset_us) {
                int n = 0;
                for (auto& r : runners)
                    if (r->gap_resettable()) {
                        r->s_reset();
                        if (r->strategy) r->strategy->seed_trades_today(r->trades);
                        else             r->trend->seed_trades_today(r->trades);
                        ++n;
                    }
                LOG("[PAPER] WARN feed gap %.0fs (%s -> %s) — session reset on %d flat strategies; "
                    "%zu keep their positions/halts%s",
                    (t.ts_us - prev_tick_ts) / 1e6, paper::PaperDb::format_ts(prev_tick_ts).c_str(),
                    paper::PaperDb::format_ts(t.ts_us).c_str(), n, runners.size() - (size_t)n,
                    warming_up ? " (inside warm-up)" : "");
                // Same trading day on both sides of the hole → give ORB its session back.
                if (!warming_up && n > 0 && paper::et_trade_date(prev_tick_ts) == paper::et_trade_date(t.ts_us))
                    refeed_orb(paper::et_day_start_us(t.ts_us), prev_tick_ts);
            }
            prev_tick_ts = t.ts_us;
            watermark = t.ts_us;
            if (g_replay) g_replay_clock = t.ts_us;
            // quotes up to this tick
            refill_quotes();
            while (!qbuf.empty() && qbuf.front().ts_us <= t.ts_us) {
                for (auto& r : runners) r->on_quote(qbuf.front(), fleet.tick_size);
                qbuf.pop_front(); ++quotes_seen;
                if (qbuf.empty()) refill_quotes();
            }
            // End-of-window check on every minute boundary of TICK time (not wall
            // clock): a strategy whose window ends at 14:00 must flatten on the
            // first 14:00 tick, in replay exactly as live. The wall-clock check
            // below only covers sparse-tick stretches.
            {
                int th, tm; utc_us_to_et(t.ts_us, th, tm);
                if (th * 60 + tm != last_eod_minute) {
                    last_eod_minute = th * 60 + tm;
                    for (auto& r : runners) {
                        // Warm-up + resumed position: the window-end check must not see minutes
                        // from before the entry — on 2026-09-29 the replayed 09:30 ET boundary
                        // queued a FLATTEN_EOD on five overnight holds entered at 15:55.
                        if (warming_up && r->broker_dir() != 0 && t.ts_us < r->broker_entry_us()) continue;
                        r->s_eod(th, tm);
                    }
                }
            }
            last_price = t.price;
            OrbTick ot{t.ts_us, t.price, t.size, t.is_buy};
            {
                int rh, rm; utc_us_to_et(t.ts_us, rh, rm);
                regime.on_tick(warming_up ? warm_date : cur_date, rh, rm, t.ts_us, t.price, (double)t.size);
                levels.on_tick(t.ts_us, t.price, (double)t.size);
            }
            for (auto& r : runners) {
                // Warm-up + resumed position: a replayed tick older than the position's entry
                // predates the trade. The broker already ignores it; the strategy must too — it
                // was seeded "in position" and would otherwise judge its window/flip/time-stop
                // exits against a tape from before it entered (five overnight holds were
                // flattened at their own entry tick on the first warm-up, 2026-09-30).
                if (warming_up && r->broker_dir() != 0 && t.ts_us < r->broker_entry_us()) continue;
                if (r->broker) {
                    r->broker->on_tick(ot);     // broker first: signals fill on NEXT tick
                    if (r->strategy) r->strategy->on_tick(ot);
                    else             r->trend->on_tick(ot);
                    // Refused entry → release the strategy (paper::release_refused_entry); ORB's count is
                    // re-seeded one lower there, trend gives the trade back itself (2026-10-10).
                    if (!warming_up) {
                        if (r->strategy) paper::release_refused_entry(*r->strategy, *r->broker, true);
                        else             paper::release_refused_entry(*r->trend, *r->broker, false);
                    }
                    if (r->pub && !warming_up) {
                        if (r->trend) r->pub->on_tick(*r->broker, *r->trend, r->cfg, &regime, t.ts_us);
                        else          r->pub->on_tick_orb(*r->broker, r->cfg, &regime, t.ts_us, t.price);
                    }
                } else {
                    // bracket broker first; bracket/qty come from the strategy's
                    // state as of the previous tick — signals fill on the next.
                    r->bbroker->on_tick(ot, r->mtf->cur_stop(), r->mtf->cur_tp(),
                                        r->mtf->qty_calc(r->mtf->equity()));
                    r->mtf->on_tick(ot);
                }
            }
        }

        // Caught up with the present: no more recorded ticks, or the batch reached the last
        // seconds before the start. (A batch can be shorter than the page size without the
        // history being exhausted — poll_ticks hands a LIMIT-cut same-microsecond group back
        // to the next page — so the page size is not the test.)
        if (warming_up && (ticks.empty() || ticks.back().ts_us + 5'000'000LL >= warmup_until_us))
            end_warmup(watermark);
        // Intermarket reference feed: aggregate reference ticks into 1m bars
        // and fan each completed bar out to MTF strategies that wired a
        // reference_symbol (SMT/correlation module, Pine spec §1.8).
        if (mbo_feed) {
            // bars_1m reference: a bar is complete once the replayed tape passes its minute.
            while (ref_bar_i < ref_bars.size() && ref_bars[ref_bar_i].minute_us + 60'000'000LL <= watermark) {
                const auto& b = ref_bars[ref_bar_i++];
                for (auto& r : runners) {
                    if (r->mtf && r->mtf->wants_reference_feed()) r->mtf->on_reference_bar(b.high, b.low, b.close);
                    if (r->trend) r->trend->on_reference_bar(b.minute_us + 60'000'000LL, b.close);
                }
            }
        } else if (!fleet.reference_symbol.empty()) {
            auto ref_ticks = db->poll_ticks(fleet.reference_symbol,
                                            ref_watermark, 5000);
            for (const auto& t : ref_ticks) {
                ref_watermark = t.ts_us;
                const long bar_min = (long)(t.ts_us / 60'000'000LL);
                if (ref_bar_min < 0) {          // first tick ever
                    ref_bar_min = bar_min;
                    ref_hi = ref_lo = ref_close = t.price;
                    continue;
                }
                if (bar_min != ref_bar_min) {   // minute rolled → emit bar
                    for (auto& r : runners) {
                        if (r->mtf && r->mtf->wants_reference_feed())
                            r->mtf->on_reference_bar(ref_hi, ref_lo, ref_close);
                        if (r->trend) r->trend->on_reference_bar(t.ts_us, ref_close);
                    }
                    ref_bar_min = bar_min;
                    ref_hi = ref_lo = t.price;
                } else {
                    if (t.price > ref_hi) ref_hi = t.price;
                    if (t.price < ref_lo) ref_lo = t.price;
                }
                ref_close = t.price;
            }
        }

        // Account limit re-check (covers halts latched by trade closes).
        if (!account.halted()) {
            if (auto reason = account.check_limits(); !reason.empty())
                halt_all(reason);
        }

        // Periodic EOD signal check (wall clock — ticks may be sparse). Not while warming up:
        // the strategies' state is in the replayed past, the wall clock is not.
        if (!warming_up) {
            int eh, em;
            if (g_replay) utc_us_to_et(g_replay_clock, eh, em);
            else          utc_now_et(eh, em);
            for (auto& r : runners) r->s_eod(eh, em);
        }

        roll_day_if_needed(clock_us());

        // Manual control channel: dashboard-written paper_control rows.
        // Runs even with zero ticks (loop spins on the poll sleep).
        int64_t now_ms = now_us() / 1000;
        if (!g_replay && now_ms - last_ctl_ms >= ctl_every_ms) {
            last_ctl_ms = now_ms;
            for (const auto& ctl : db->poll_control()) {
                Runner* hit = nullptr;
                for (auto& r : runners) {
                    if (r->fcfg.id == ctl.strategy_id) { hit = r.get(); break; }
                }
                if (!hit) {
                    LOG("[PAPER] WARN control #%lld: unknown strategy '%s' — skipped",
                        (long long)ctl.id, ctl.strategy_id.c_str());
                    db->consume_control(ctl.id);
                    continue;
                }
                if (ctl.action == "disable") {
                    hit->s_halt("manual_disable");
                } else if (ctl.action == "enable") {
                    if (hit->risk().halted()) {
                        LOG("[PAPER] WARN control #%lld: enable %s refused — "
                            "risk-halted (%s)", (long long)ctl.id,
                            hit->fcfg.id.c_str(), hit->risk().halt_reason().c_str());
                        db->consume_control(ctl.id);
                        continue;
                    }
                    hit->s_unhalt("manual_enable");
                } else if (ctl.action == "flatten") {
                    if (hit->broker)
                        hit->broker->flatten("manual", now_us(), hit->last_price());
                    else
                        hit->bbroker->flatten("manual", now_us(),
                                              hit->bbroker->last_price());
                } else {
                    LOG("[PAPER] WARN control #%lld: unknown action '%s' for %s — skipped",
                        (long long)ctl.id, ctl.action.c_str(), hit->fcfg.id.c_str());
                    db->consume_control(ctl.id);
                    continue;
                }
                db->consume_control(ctl.id);
                LOG("[PAPER] control #%lld applied: %s %s",
                    (long long)ctl.id, ctl.action.c_str(), hit->fcfg.id.c_str());
            }
        }

        // Periodic flush of position + account rows (not while warming up: the replayed tape
        // must leave no trace in paper_positions/paper_account; the first live flush follows).
        if (!warming_up && now_ms - last_flush_ms >= flush_every_ms) {
            last_flush_ms = now_ms;
            int written = 0;
            db->begin_batch();                                   // one commit for the whole fleet
            for (auto& r : runners) {
                auto row = r->position_row(last_price);
                std::string sig = Runner::row_sig(row);
                if (sig == r->saved_sig) continue;               // unchanged → no write
                db->save_position(row); r->saved_sig = sig; ++written;
            }
            persist_account();
            db->commit_batch();
            static int64_t last_flush_log_ms = 0;
            if (now_ms - last_flush_log_ms >= 300000) {          // one line per 5 min
                last_flush_log_ms = now_ms;
                LOG("[PAPER] flush: %d/%zu position rows changed", written, runners.size());
            }
        }

        if (!g_replay && !warming_up) std::this_thread::sleep_for(std::chrono::milliseconds(fleet.poll_ms));
    }

    if (mbo_feed) {
        LOG("[PAPER] %s", mbo_feed->summary().c_str());
    }
    // ── Graceful shutdown ────────────────────────────────────────────────────
    LOG("[PAPER] Shutdown signal — flushing paper state");
    for (auto& r : runners)
        db->save_position(r->position_row(last_price));
    persist_account();
    LOG("[PAPER] paper_engine stopped cleanly");
    return 0;
}
