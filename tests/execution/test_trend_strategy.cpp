/*  test_trend_strategy.cpp — TrendStrategy is a pure signal generator; these
    tests drive it with synthetic ticks (2025-04-30, EDT = UTC-4) and check that
    each mode fires exactly where its rule says, and stays silent where it must.

    Build: part of the CMake test set (test_trend_strategy); run by scripts/hermes.sh.
*/
#include "../../src/paper/vix_regime.hpp"
#include <cassert>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <cstdio>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <memory>
#include <string>
#include <vector>

#include "../../src/execution/trend_strategy.hpp"
#include "../../src/paper/paper_quote.hpp"

static int g_fail = 0;
#define CHECK(cond, msg) do { if (!(cond)) { std::printf("  FAIL: %s\n", msg); ++g_fail; } else std::printf("  ok:   %s\n", msg); } while (0)

// 2025-04-30 09:30 ET = 13:30 UTC → epoch 1746019800
static constexpr int64_t T0930 = 1746019800LL;
static int64_t at(int et_hour, int et_min, int sec = 0) {
    return (T0930 + ((et_hour - 9) * 60 + (et_min - 30)) * 60LL + sec) * 1'000'000LL;
}

struct Rec { OrbSignal sig; double px; std::string why; };

static OrbConfig risk_cfg() {
    OrbConfig c; c.max_daily_trades = 3; c.sl_points = 15; c.trail_step = 10; return c;
}

// feed one tick per second from a price path starting at `start_et_min` minutes after 09:30
// One trade at 15:59 ET: ends a short synthetic RTH day at its own close so it counts as a FULL session (the engine skips early
// closes as "yesterday" since 2026-11-03, E1 — a full session trades at or after 15:30 ET).
static void close_rth(TrendStrategy& s, double px, int64_t off = 0) { s.on_tick(OrbTick{at(15, 59) + off, px, 1, true}); }
static void feed_path(TrendStrategy& s, const std::vector<double>& px_per_min, int start_h, int start_m,
                      int ticks_per_min = 6) {
    for (size_t i = 0; i < px_per_min.size(); ++i) {
        int total = start_h * 60 + start_m + (int)i;
        for (int k = 0; k < ticks_per_min; ++k) {
            int64_t ts = at(total / 60, total % 60, k * (60 / ticks_per_min));
            double p = px_per_min[i] + (k % 2 ? 0.25 : -0.25);
            s.on_tick(OrbTick{ts, p, 1, k % 2 == 0});
        }
    }
}

// one 1-minute bar o -> h -> l -> c, `vol` contracts split into 8 ticks, the first buy_share of them aggressor-buys
static void az_bar(TrendStrategy& s, int h, int m, double o, double hi, double lo, double c, int vol, double buy_share) {
    const double path[4] = {o, hi, lo, c};
    const int n = 8, per = vol / n, buys = (int)(n * buy_share + 0.5);
    for (int k = 0; k < n; ++k) s.on_tick(OrbTick{at(h, m, k * 7), path[std::min(3, k * 4 / n)], per, k < buys});
}
static TrendConfig az_balance_cfg() {
    TrendConfig tc; tc.mode = "absorption_zone"; tc.tf_min = 1; tc.az_daytype = false; tc.az_setups = "balance";
    tc.az_ema200_bias = false; tc.az_require_slope = false; tc.az_from = 930; tc.az_to = 1600;
    tc.win_start = 930; tc.win_end = 1555; return tc;
}
// 40 quiet bars around 20000 (VWAP ~20000), then the absorption bar and the trigger bar
static int az_feed_balance(TrendStrategy& s, double abs_lo, double abs_c, int abs_vol, double trig_c) {
    int hh = 9, mm = 30; auto next = [&]() { if (++mm == 60) { mm = 0; ++hh; } };
    for (int i = 0; i < 40; ++i) { az_bar(s, hh, mm, 20000, 20010, 19990, i % 2 ? 20002 : 19998, 100, 0.5); next(); }
    az_bar(s, hh, mm, 19992, 19993, abs_lo, abs_c, abs_vol, 0.2); next();          // heavy volume, net selling, held
    az_bar(s, hh, mm, abs_c, trig_c + 1, abs_c - 1, trig_c, 150, 0.8); next();     // close back above the zone, buyers
    s.on_tick(OrbTick{at(hh, mm, 0), trig_c, 1, true});                             // first tick of the next minute closes it
    return hh * 60 + mm;
}
static TrendConfig tcf_cfg() {
    TrendConfig tc; tc.mode = "trend_confirm"; tc.tf_min = 1; tc.tcf_ema_fast = 3; tc.tcf_ema_mid = 5; tc.tcf_ema_slow = 8;
    tc.tcf_er_bars = 10; tc.tcf_er_min = 0.3; tc.tcf_flow_bars = 3; tc.tcf_pb_bars = 3; tc.tcf_stop_atr = 3; tc.tcf_trail_atr = 1.0;
    tc.tcf_exit_ema = false; tc.tcf_bo_bars = 10; tc.tcf_vol_mult = 1.2; tc.win_start = 930; tc.win_end = 1555; return tc;
}
// 30-bar climb (2 pts/bar, buy share bs), two pullback bars, a 130-lot trigger bar closing above the prior high;
// sign -1 mirrors every price around 20000 and every buy share. Returns the next free minute (since midnight).
static int tcf_feed(TrendStrategy& s, int sign, double bs, double pb_bs, bool chop) {
    int t = 9 * 60 + 30; double px = 20000;
    auto B = [&](double o, double h, double l, double c, int v, double share) {
        if (sign < 0) az_bar(s, t / 60, t % 60, 40000 - o, 40000 - l, 40000 - h, 40000 - c, v, 1.0 - share);
        else          az_bar(s, t / 60, t % 60, o, h, l, c, v, share);
        ++t;
    };
    for (int i = 0; i < 30; ++i) {
        if (chop) { const double o = 20000 + (i % 2 ? 4 : -4); B(o, o + 3, o - 3, o + (i % 2 ? -3 : 3), 100, 0.5); }
        else { B(px, px + 3, px - 1, px + 2, 100, bs); px += 2; }
    }
    const double top = px;
    B(top, top + 1, top - 4, top - 2, 100, chop ? 0.5 : pb_bs);
    B(top - 2, top - 1, top - 6, top - 4, 100, chop ? 0.5 : pb_bs);
    B(top - 4, top + 2, top - 4, top + 1.5, 130, 0.8);                        // trigger: close above the prior high, buyers
    s.on_tick(OrbTick{at(t / 60, t % 60, 0), sign > 0 ? top + 1.5 : 40000 - (top + 1.5), 1, sign > 0});   // closes it
    return t;
}
int main() {
    std::printf("test_trend_strategy\n");

    // ── atr_break (2026-09-29): close beyond open ± k × day ATR, one per side ──
    {
        TrendConfig tc; tc.mode = "atr_break"; tc.tf_min = 1; tc.ab_k = 0.5; tc.ab_anchor = "open"; tc.ab_day_atr = true;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session(); s.set_day_atr(100.0);                         // threshold = open ± 50
        std::vector<double> path = {20000, 20010, 20030, 20060, 20070, 20070};   // 09:33 closes above 20050
        feed_path(s, path, 9, 30);
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY && out[0].why == "atr_break_long", "atr_break: BUY through open + 0.5 ATR");
        s.notify_trade_filled(OrbSignal::BUY, "test");
        feed_path(s, {20080, 20090}, 9, 36);
        CHECK(out.size() == 1, "atr_break: long side used once per session");
        TrendConfig t2 = tc; t2.ab_day_atr = true; TrendStrategy s2(t2, risk_cfg()); int n2 = 0;
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n2; }); s2.reset_session();   // no day ATR set
        feed_path(s2, path, 9, 30);
        CHECK(n2 == 0, "atr_break: silent without a day ATR (fail-closed)");
    }
    // ── opening_drive + drive_day_atr + drive_market (2026-10-13): decide at 09:30 + D on k × day ATR, enter at market ──
    {
        TrendConfig tc; tc.mode = "opening_drive"; tc.tf_min = 1; tc.drive_minutes = 4; tc.drive_min_atr = 0.2;
        tc.drive_day_atr = true; tc.drive_market = true; tc.drive_entry_from = 930; tc.drive_entry_to = 1000;
        auto run = [&](const std::vector<double>& path, double day_atr, bool set_atr) {
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); if (set_atr) s.set_day_atr(day_atr);
            feed_path(s, path, 9, 30);
            return out;
        };
        // threshold 0.2 × 100 = 20 pts; bar 09:34 decides (closes ~20030 vs open ~20000)
        auto up = run({20000, 20010, 20020, 20025, 20030, 20000, 19990, 20040, 20050}, 100.0, true);
        CHECK(up.size() == 1 && up[0].sig == OrbSignal::BUY && up[0].why == "drive_market_long", "drive_market: BUY once at the decision bar");
        auto dn = run({20000, 19990, 19980, 19975, 19970, 20000, 20010}, 100.0, true);
        CHECK(dn.size() == 1 && dn[0].sig == OrbSignal::SELL, "drive_market: SELL on a strong down open");
        auto quiet = run({20000, 20005, 20010, 20008, 20010, 20040, 20060}, 100.0, true);
        CHECK(quiet.empty(), "drive_market: no trade when the drive is under k × day ATR (later moves ignored)");
        auto noatr = run({20000, 20010, 20020, 20025, 20030, 20040}, 0.0, false);
        CHECK(noatr.empty(), "drive_market: silent without a day ATR (fail-closed)");
    }
    // ── E1 strong open (2026-10-14): drive_score_min / drive_score_units / drive_stop_atr ──
    {
        TrendConfig tc; tc.mode = "opening_drive"; tc.tf_min = 1; tc.drive_minutes = 4; tc.drive_min_atr = 0.15;
        tc.drive_day_atr = true; tc.drive_market = true; tc.drive_entry_from = 930; tc.drive_entry_to = 1000;
        tc.drive_score_big = 0.35; tc.drive_score_units = true; tc.drive_stop_atr = 0.35;
        const int64_t DAY = 86'400'000'000LL;
        // prior RTH day closing at 20000, 18:00 overnight open `on`, then today's drive path (one price per minute)
        auto run = [&](int score_min, double on, const std::vector<double>& path, int& units, double& sd) {
            tc.drive_score_min = score_min;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(9, 30 + k) - DAY, 20000.0, 1, true});   // yesterday's RTH
            s.on_tick(OrbTick{at(15, 59) - DAY, 20000.0, 1, true});
            s.reset_session();                                                                      // 18:00 rollover
            s.on_tick(OrbTick{at(18, 0) - DAY, on, 1, true});
            s.on_tick(OrbTick{at(18, 1) - DAY, on, 1, true});
            s.set_day_atr(100.0);
            feed_path(s, path, 9, 30);
            units = s.last_units(); sd = s.take_stop_dist();
            return out;
        };
        int u = 0; double sd = 0.0;
        // down drive −39.5 (> .35 × 100): gap down, open < 18:00 open 19990, closes at the low → score 4
        auto a4 = run(2, 19990.0, {19980, 19960, 19950, 19940, 19930, 19920}, u, sd);
        CHECK(a4.size() == 1 && a4[0].sig == OrbSignal::SELL, "E1: score-4 down drive → SELL");
        CHECK(u == 3, "E1: score 4 → 3 units");
        CHECK(std::fabs(sd - 35.0) < 1e-9, "E1: stop distance = .35 × day ATR");
        // same drive but the 18:00 open was below today's open → overnight point missing → score 3
        auto a3 = run(2, 19970.0, {19980, 19960, 19950, 19940, 19930}, u, sd);
        CHECK(a3.size() == 1 && u == 2, "E1: score 3 → 2 units");
        auto none = run(4, 19970.0, {19980, 19960, 19950, 19940, 19930}, u, sd);
        CHECK(none.empty(), "E1: score 3 < min 4 → no trade");
        // up drive +20 (> .15 ATR, < .35): gap down, open < 18:00 open, closes mid-range → score 0 → no trade
        auto weak = run(2, 19990.0, {19980, 20010, 19990, 20000, 20010}, u, sd);
        CHECK(weak.empty(), "E1: weak up drive against gap/overnight → no trade");
        // default (drive_score_min 0) still trades the plain drive and asks for no units / stop distance
        tc.drive_score_units = false; tc.drive_stop_atr = 0.0;
        auto plain = run(0, 19990.0, {19980, 20010, 19990, 20000, 20010}, u, sd);
        CHECK(plain.size() == 1 && plain[0].sig == OrbSignal::BUY && u == 0 && sd == 0.0, "E1 off: plain drive_market unchanged");
    }
    // ── thesis exits on the drive (2026-10-16): drive_exit_vwap / drive_exit_stall_min ──
    {
        TrendConfig tc; tc.mode = "opening_drive"; tc.tf_min = 1; tc.drive_minutes = 4; tc.drive_min_atr = 0.2;
        tc.drive_day_atr = true; tc.drive_market = true; tc.drive_entry_from = 930; tc.drive_entry_to = 1000;
        tc.drive_stop_atr = 0.35;
        auto run = [&](TrendConfig t, const std::vector<double>& path) {
            TrendStrategy s(t, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0);
            feed_path(s, path, 9, 30);
            return out;
        };
        // BUY at the 09:34 close (~20030, entry minute 09:35); the first 5-minute close checked is 09:39's
        const std::vector<double> drop = {20000, 20010, 20020, 20025, 20030, 20040, 20040, 20040, 20040, 19980, 19970};
        TrendConfig v = tc; v.drive_exit_vwap = true;
        auto a = run(v, drop);
        CHECK(a.size() == 2 && a[0].sig == OrbSignal::BUY && a[1].sig == OrbSignal::FLATTEN_EOD && a[1].why == "drive_vwap_exit"
              && std::fabs(a[1].px - 19980.25) < 1e-9, "drive_exit_vwap: the 09:39 5-minute close below VWAP closes the long");
        // a dip below VWAP inside the bucket (09:36) is not a 5-minute close → no exit while 09:39 closes above
        auto b = run(v, {20000, 20010, 20020, 20025, 20030, 20040, 19990, 20045, 20050, 20055, 20060});
        CHECK(b.size() == 1 && b[0].sig == OrbSignal::BUY, "drive_exit_vwap: only completed 5-minute closes count");
        auto off = run(tc, drop);
        CHECK(off.size() == 1, "thesis exits off by default: no exit signal");
        // stall: 10 min after the entry the best excursion must reach 0.5 × the 35-pt stop (17.5 pts)
        TrendConfig st = tc; st.drive_exit_stall_min = 10; st.drive_exit_stall_r = 0.5;
        std::vector<double> flat = {20000, 20010, 20020, 20025, 20030};
        for (int k = 0; k < 14; ++k) flat.push_back(20035);
        auto c = run(st, flat);
        CHECK(c.size() == 2 && c[1].why == "drive_stall_exit" && std::fabs(c[1].px - 20035.25) < 1e-9, "drive_exit_stall_min: no progress after 10 min → exit");
        std::vector<double> go = {20000, 20010, 20020, 20025, 20030};
        for (int k = 0; k < 14; ++k) go.push_back(20035 + 3 * k);
        auto d = run(st, go);
        CHECK(d.size() == 1, "drive_exit_stall_min: a trade that went 0.5R in favour is kept");
    }
    // ── asia_sweep / round_break (2026-10-16): liquidity sweep / break with order flow on 5-minute bars ──
    {
        const int64_t DAY = 86'400'000'000LL;
        // one 1-minute bar at h:m (day_off = −1 → the evening before), 8 ticks o → hi → lo → c, buy_share aggressor buys
        auto bar1 = [&](TrendStrategy& s, int day_off, int h, int m, double o, double hi, double lo, double c, double buy_share) {
            const double path[4] = {o, hi, lo, c};
            const int buys = (int)(8 * buy_share + 0.5);
            for (int k = 0; k < 8; ++k) s.on_tick(OrbTick{at(h, m, k * 7) + day_off * DAY, path[std::min(3, k / 2)], 10, k < buys});
        };
        auto run_asia = [&](double sweep_buy_share, double flat_buy_share, double sweep_hi, double sweep_c, double& sd) {
            TrendConfig tc; tc.mode = "asia_sweep"; tc.tf_min = 5; tc.win_start = 300; tc.win_end = 1200;
            tc.lf_delta_min = 0.05; tc.lf_stop_atr = 0.25;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 18 * 60; mm < 24 * 60; ++mm) {                          // evening: Asia high 20010 at 21:00
                const double hi = mm == 21 * 60 ? 20010 : 20000.5;
                bar1(s, -1, mm / 60, mm % 60, 20000, hi, 19999.5, 20000, flat_buy_share);
            }
            for (int mm = 0; mm < 3 * 60; ++mm) {                                 // after midnight: Asia low 19990 at 01:00
                const double lo = mm == 60 ? 19990 : 19999.5;
                bar1(s, 0, mm / 60, mm % 60, 20000, 20000.5, lo, 20000, flat_buy_share);
            }
            for (int mm = 0; mm < 5; ++mm)                                        // 03:00–03:04: the sweep bar
                bar1(s, 0, 3, mm, 20000, mm == 2 ? sweep_hi : 20000.5, 19999.5, mm == 4 ? sweep_c : 20000, sweep_buy_share);
            bar1(s, 0, 3, 5, 20000, 20000.5, 19999.5, 20000, flat_buy_share);     // closes the 5-minute bar
            bar1(s, 0, 3, 6, 20000, 20000.5, 19999.5, 20000, flat_buy_share);
            sd = s.take_stop_dist();
            return out;
        };
        double sd = 0;
        auto trapped = run_asia(0.8, 0.5, 20015, 20005, sd);
        CHECK(trapped.size() == 1 && trapped[0].sig == OrbSignal::SELL && trapped[0].why == "asia_sweep_short" && std::fabs(sd - 25.0) < 1e-9,
              "asia_sweep: buyers push above the Asia high and the bar closes back inside → SHORT, stop 0.25 × day ATR");
        auto sellers = run_asia(0.2, 0.5, 20015, 20005, sd);
        CHECK(sellers.empty(), "asia_sweep: the same poke with SELLING aggression is not a trapped-buyer sweep → no trade");
        auto held = run_asia(0.8, 0.5, 20015, 20012, sd);
        CHECK(held.empty(), "asia_sweep: a bar that closes above the Asia high (break, not sweep) → no trade");
        auto noflow = run_asia(0.0, 0.0, 20015, 20005, sd);
        CHECK(noflow.empty(), "asia_sweep: no aggressor data that day → no trade (fail closed)");

        // round_break: open 20030 → band 20000–20100; 5-minute closes 20090, then 20110 with buying → LONG
        auto run_round = [&](double buy_share, double c2) {
            TrendConfig tc; tc.mode = "round_break"; tc.tf_min = 5; tc.win_start = 930; tc.win_end = 1205;
            tc.lf_delta_min = 0.05; tc.lf_stop_atr = 0.25;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 9 * 60 + 20; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, 20030, 20031, 20029, 20030, 0.5);
            for (int mm = 0; mm < 5; ++mm) bar1(s, 0, 9, 30 + mm, 20030, 20091, 20029, mm == 4 ? 20090 : 20060, 0.5);
            for (int mm = 0; mm < 5; ++mm) bar1(s, 0, 9, 35 + mm, 20090, c2 + 1, 20089, mm == 4 ? c2 : 20095, buy_share);
            bar1(s, 0, 9, 40, c2, c2 + 1, c2 - 1, c2, 0.5);
            bar1(s, 0, 9, 41, c2, c2 + 1, c2 - 1, c2, 0.5);
            return out;
        };
        auto up = run_round(0.8, 20110);
        CHECK(up.size() == 1 && up[0].sig == OrbSignal::BUY && up[0].why == "round_break_long", "round_break: first close above the 100-pt band with buying → LONG");
        CHECK(run_round(0.2, 20110).empty(), "round_break: the same close with SELLING aggression → no trade");
        CHECK(run_round(0.8, 20095).empty(), "round_break: a close still inside the band → no trade");

        // gap_or_retest (2026-10-17): yesterday closed 20000; today opens 20030 (gap +0.3 ATR at ATR 100 → long side);
        // opening range 09:30–09:44 = 20025–20040; the 09:45 bar dips to 20038 and closes 20045 → LONG, stop 0.35 × ATR
        auto run_gr = [&](double open, double bar_lo, double bar_c, double& sd, bool flow_agree = false, double rth_buy = 0.5, const std::string& ts_model = "") {
            TrendConfig tc; tc.mode = "gap_or_retest"; tc.tf_min = 5; tc.win_start = 930; tc.win_end = 1555;
            tc.lf_stop_atr = 0.35; tc.gr_flow_agree = flow_agree; tc.ts_model = ts_model;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);                              // 18:00: yesterday's close is 20000
            for (int mm = 0; mm < 15; ++mm)                                       // opening range 09:30–09:44
                bar1(s, 0, 9, 30 + mm, open, mm == 7 ? open + 10 : open + 1, mm == 3 ? open - 5 : open - 1, open, rth_buy);
            for (int mm = 0; mm < 5; ++mm)                                        // the 09:45 bar
                bar1(s, 0, 9, 45 + mm, open + 11, open + 16, mm == 2 ? bar_lo : open + 11, mm == 4 ? bar_c : open + 12, 0.5);
            bar1(s, 0, 9, 50, bar_c, bar_c + 1, bar_c - 1, bar_c, 0.5);
            bar1(s, 0, 9, 51, bar_c, bar_c + 1, bar_c - 1, bar_c, 0.5);
            sd = s.take_stop_dist();
            return out;
        };
        auto gl = run_gr(20030, 20038, 20045, sd);
        CHECK(gl.size() == 1 && gl[0].sig == OrbSignal::BUY && gl[0].why == "gap_or_retest_long" && std::fabs(sd - 35.0) < 1e-9,
              "gap_or_retest: gap up, the 09:45 bar touches the opening-range high and closes above → LONG, stop 0.35 × ATR");
        CHECK(run_gr(20005, 20013, 20020, sd).empty(), "gap_or_retest: a gap of 0.05 ATR (< 0.1) sets no side → no trade");
        CHECK(run_gr(20030, 20042, 20045, sd).empty(), "gap_or_retest: a bar that never touches the opening-range high → no trade");
        CHECK(run_gr(19970, 19978, 19985, sd).empty(), "gap_or_retest: a gap DOWN never takes the long retest");
        {   // gr_path_n / gr_trail_r (2026-11-24): the 45-minute path gate and the 0.5 R trail that arms at +0.5 R
            auto mk = [&](int path_n, double trail, double drift) {
                TrendConfig tc; tc.mode = "gap_or_retest"; tc.tf_min = 5; tc.win_start = 930; tc.win_end = 1555; tc.lf_stop_atr = 0.20;
                tc.gr_path_n = path_n; tc.gr_trail_r = trail;
                auto s = std::make_unique<TrendStrategy>(tc, risk_cfg());
                s->reset_session();
                for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(*s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
                s->reset_session(); s->set_day_atr(100.0);
                for (int mm = 0; mm < 30; ++mm) { const double c = 20030 - drift * (30 - mm); bar1(*s, 0, 9, mm, c, c + 0.5, c - 0.5, c, 0.5); }   // 09:00-09:29
                for (int mm = 0; mm < 15; ++mm) bar1(*s, 0, 9, 30 + mm, 20030, mm == 7 ? 20040 : 20031, mm == 3 ? 20025 : 20029, 20030, 0.5);
                for (int mm = 0; mm < 5; ++mm) bar1(*s, 0, 9, 45 + mm, 20041, 20046, mm == 2 ? 20038 : 20041, mm == 4 ? 20045 : 20042, 0.5);
                bar1(*s, 0, 9, 50, 20045, 20046, 20044, 20045, 0.5);   // its first print closes the 09:45 five-minute bar → the signal
                return s;
            };
            auto dn = mk(45, 0.0, -1.0);   // the 30 minutes before the open fell 1 pt a minute into 20030: path against a long
            CHECK(!dn->session().in_position, "gap_or_retest path gate: a falling 45-minute path (efficiency <= 0.14) skips the long retest");
            auto up = mk(45, 0.5, 1.0);    // rose 1 pt a minute into the open: path with the long; R = 0.20 × 100 = 20, trail arms at +10
            CHECK(up->session().in_position && up->gr_trail_on() && std::isnan(up->gr_trail_stop()), "gap_or_retest trail: trade taken on a rising path, trail not armed at the entry");
            bar1(*up, 0, 9, 51, 20045, 20053, 20044, 20050, 0.5);   // closes 09:50 (best 20046)
            bar1(*up, 0, 9, 52, 20050, 20058, 20049, 20056, 0.5);   // closes 09:51 (best 20053 = +8)
            CHECK(std::isnan(up->gr_trail_stop()), "gap_or_retest trail: +8 (< 0.5 R = 10) does not arm the trail");
            bar1(*up, 0, 9, 53, 20056, 20057, 20050, 20051, 0.5);   // closes 09:52 (best 20058 = +13)
            CHECK(std::fabs(up->gr_trail_stop() - 20048.0) < 1e-9, "gap_or_retest trail: best 20058 (+13) arms it → stop 20058 − 10 = 20048");
            bar1(*up, 0, 9, 54, 20051, 20070, 20051, 20068, 0.5);   // closes 09:53 (a lower bar)
            CHECK(std::fabs(up->gr_trail_stop() - 20048.0) < 1e-9, "gap_or_retest trail: a lower bar never loosens the stop");
            bar1(*up, 0, 9, 55, 20068, 20069, 20066, 20067, 0.5);   // closes 09:54 (high 20070)
            CHECK(std::fabs(up->gr_trail_stop() - 20060.0) < 1e-9, "gap_or_retest trail: a new high 20070 → stop 20060");
            up->notify_trade_filled(OrbSignal::SELL, "stop_loss");
            CHECK(std::isnan(up->gr_trail_stop()), "gap_or_retest trail: no stop once the position is closed");
            auto off = mk(0, 0.0, -1.0);
            CHECK(off->session().in_position && !off->gr_trail_on(), "gap_or_retest: with the gate off the same falling path still trades (unchanged default)");
        }
        {   // E1 (2026-11-03): an early-close session is not "yesterday" (edge_lab Day::ok needs >= 350 RTH bars).
            // Full day closes 20000; the early close (09:30-12:59, 210 bars) closes 20100; today opens 20030. Against the full day the
            // gap is +0.3 ATR (long side) → the 09:45 retest goes LONG; against the early close it would be −0.7 ATR (short side, no long).
            auto run_e1 = [&](int short_end_mod) {
                TrendConfig tc; tc.mode = "gap_or_retest"; tc.tf_min = 5; tc.win_start = 930; tc.win_end = 1555; tc.lf_stop_atr = 0.35;
                TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
                s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
                s.reset_session();
                for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -2, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
                s.reset_session();
                for (int mm = 9 * 60 + 30; mm < short_end_mod; ++mm) bar1(s, -1, mm / 60, mm % 60, 20100, 20101, 20099, 20100, 0.5);
                s.reset_session(); s.set_day_atr(100.0);
                for (int mm = 0; mm < 15; ++mm) bar1(s, 0, 9, 30 + mm, 20030, mm == 7 ? 20040 : 20031, mm == 3 ? 20025 : 20029, 20030, 0.5);
                for (int mm = 0; mm < 5; ++mm) bar1(s, 0, 9, 45 + mm, 20041, 20046, mm == 2 ? 20038 : 20041, mm == 4 ? 20045 : 20042, 0.5);
                bar1(s, 0, 9, 50, 20045, 20046, 20044, 20045, 0.5);
                return out;
            };
            auto e1 = run_e1(13 * 60);
            CHECK(e1.size() == 1 && e1[0].sig == OrbSignal::BUY,
                  "E1: after a 13:00 early close (210 bars) the gap is measured from the last FULL session → gap up, LONG retest");
            CHECK(run_e1(16 * 60).empty(), "E1 control: the same middle day as a FULL session is yesterday → gap down, no long retest");
        }
        {   // ── 2026-11-01 batch: gr_last_entry, sess_cont, ts_model (take / skip) ──
            // gr_last_entry: the same gap-up day as run_gr, but the retest comes at 12:00 (opening range 20025–20040, quiet above it until then)
            auto run_gr_at = [&](int hh, int mm0, int last_entry, double& sd) {
                TrendConfig tc; tc.mode = "gap_or_retest"; tc.tf_min = 5; tc.win_start = 930; tc.win_end = 1555; tc.lf_stop_atr = 0.35; tc.gr_last_entry = last_entry;
                TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
                s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
                s.reset_session();
                for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
                s.reset_session(); s.set_day_atr(100.0);
                const double open = 20030;
                for (int mm = 0; mm < 15; ++mm) bar1(s, 0, 9, 30 + mm, open, mm == 7 ? open + 10 : open + 1, mm == 3 ? open - 5 : open - 1, open, 0.5);
                const int t0 = hh * 60 + mm0;
                for (int mm = 9 * 60 + 45; mm < t0; ++mm) bar1(s, 0, mm / 60, mm % 60, 20050, 20052, 20049, 20050, 0.5);   // never touches the OR high
                for (int mm = 0; mm < 5; ++mm) bar1(s, 0, (t0 + mm) / 60, (t0 + mm) % 60, 20050, 20052, mm == 2 ? 20038 : 20049, mm == 4 ? 20045 : 20050, 0.5);
                bar1(s, 0, (t0 + 5) / 60, (t0 + 5) % 60, 20045, 20046, 20044, 20045, 0.5); bar1(s, 0, (t0 + 6) / 60, (t0 + 6) % 60, 20045, 20046, 20044, 20045, 0.5);
                sd = s.take_stop_dist(); return out;
            };
            double sd2 = 0;
            auto g1 = run_gr_at(12, 0, 1355, sd2);
            CHECK(g1.size() == 1 && g1[0].sig == OrbSignal::BUY && std::fabs(sd2 - 35.0) < 1e-9, "gr_last_entry 1355 (default): a 12:00 retest is taken, stop 0.35 × ATR");
            CHECK(run_gr_at(12, 0, 1125, sd2).empty(), "gr_last_entry 1125: the 12:00 retest is after the last entry bar → no trade");
            CHECK(run_gr_at(11, 25, 1125, sd2).size() == 1, "gr_last_entry 1125: a retest bar starting 11:25 (closing 11:30) still enters");
            CHECK(run_gr_at(11, 30, 1125, sd2).empty(), "gr_last_entry 1125: a retest bar starting 11:30 does not");

            // sess_cont (eu_close_cont): yesterday flat 20000, ATR 100; the 1-minute closes drift from the 09:30 open to open + mv by 11:29
            auto run_sc = [&](double mv, double& sd, double vix_chg1 = 0.0, bool vix_known = false) {
                TrendConfig tc; tc.mode = "sess_cont"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555; tc.sc_at = 1130; tc.sc_min_atr = 0.3; tc.sc_stop_atr = 0.3;
                tc.vix_size_rise = 0.03; tc.vix_size_fall = -0.03; tc.vix_size_mult = 2;
                TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
                s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
                s.reset_session();
                for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
                s.reset_session(); s.set_day_atr(100.0); if (vix_known) s.set_vix(20.0, 0.0, 0.5, true, vix_chg1);
                const int n = 120;   // 09:30 … 11:29
                for (int i = 0; i < n; ++i) { const int mm = 9 * 60 + 30 + i; const double c = 20000 + mv * (i + 1) / n, o = 20000 + mv * i / n;
                    bar1(s, 0, mm / 60, mm % 60, o, std::max(o, c) + 0.25, std::min(o, c) - 0.25, c, 0.5); }
                for (int mm = 11 * 60 + 30; mm < 11 * 60 + 35; ++mm) bar1(s, 0, mm / 60, mm % 60, 20000 + mv, 20000 + mv + 0.25, 20000 + mv - 0.25, 20000 + mv, 0.5);
                sd = s.take_stop_dist(); return out;
            };
            auto sc1 = run_sc(40.0, sd2);
            CHECK(sc1.size() == 1 && sc1[0].sig == OrbSignal::BUY && sc1[0].why == "sess_cont_long" && std::fabs(sc1[0].px - 20040.0) < 1e-6 && std::fabs(sd2 - 30.0) < 1e-9,
                  "sess_cont: +0.4 ATR since the open at the 11:30 close → LONG at that close, stop 0.3 × ATR");
            auto sc2 = run_sc(-45.0, sd2);
            CHECK(sc2.size() == 1 && sc2[0].sig == OrbSignal::SELL && sc2[0].why == "sess_cont_short", "sess_cont: −0.45 ATR → SHORT");
            CHECK(run_sc(20.0, sd2).empty(), "sess_cont: +0.2 ATR < sc_min_atr 0.3 → no trade, and no later decision that day");
            CHECK(run_sc(40.0, sd2, 0.05, true).empty(), "sess_cont + vix_size_rise: VIX rose 5 % yesterday → skipped");
            auto sc3 = run_sc(40.0, sd2, -0.05, true);
            CHECK(sc3.size() == 1, "sess_cont + vix_size_fall: VIX fell 5 % → taken (double size through take_size_mult)");

            // ts_model: a hand-written model file decides the gap retest (take_skip.hpp)
            const std::string tsdir = std::filesystem::temp_directory_path().string();
            auto write_model = [&](const std::string& name, const std::string& body) { const std::string pth = tsdir + "/" + name; std::ofstream f(pth); f << body; return pth; };
            TakeSkipModel tm;
            CHECK(tm.load(write_model("ts_one_tree.txt", "takeskip v1 t trades 9 verdict PASS\nfeatures move gap\nbase 0.1 shrink 0.5\ntree 0 0.5 -1 0 1 0.2 1 0 -1 -2\n")) && tm.trees.size() == 1
                  && std::fabs(tm.predict({0.2f, 0.0f}) - 0.6) < 1e-9 && std::fabs(tm.predict({0.9f, 0.1f}) - (-0.4)) < 1e-9
                  && std::fabs(tm.predict({0.9f, 0.5f}) - (-0.9)) < 1e-9 && std::fabs(tm.predict({std::nanf(""), 0.5f}) - 0.6) < 1e-9,
                  "take_skip: one depth-2 tree evaluates as the research Gbm (NaN sorts below every threshold)");
            CHECK(!tm.load(tsdir + "/ts_missing_file.txt") && !tm.ok(), "take_skip: a missing file does not load");
            const std::string skip_m = write_model("ts_skip.txt", "takeskip v1 g trades 1 verdict PASS\nfeatures move gap\nbase -1 shrink 0.05\n");
            const std::string take_m = write_model("ts_take.txt", "takeskip v1 g trades 1 verdict PASS\nfeatures move gap\nbase 1 shrink 0.05\n");
            CHECK(run_gr(20030, 20038, 20045, sd2, false, 0.5, skip_m).empty(), "gap_or_retest + ts_model predicting −1 R → the retest is SKIPPED");
            CHECK(run_gr(20030, 20038, 20045, sd2, false, 0.5, take_m).size() == 1, "gap_or_retest + ts_model predicting +1 R → taken as before");
            CHECK(run_gr(20030, 20038, 20045, sd2, false, 0.5, tsdir + "/ts_missing_file.txt").size() == 1, "gap_or_retest + an unloadable ts_model → fail-open, taken");
        }
        // gap-side ORB 15 (2026-10-31, orbx15_gap): same prior day (close 20000, ATR 100); range 09:30–09:44, 1-min close beyond it
        auto run_gorb = [&](double open, const std::vector<double>& after, double& sdist, double gapk = 0.1, double atr = 100.0) {
            TrendConfig tc; tc.mode = "range_break"; tc.tf_min = 1; tc.rb_from = 930; tc.rb_to = 944; tc.win_start = 930; tc.win_end = 1555;
            tc.rb_last_entry = 1130; tc.rb_gap_min_atr = gapk; tc.rb_stop_atr = 0.25;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); if (g == OrbSignal::BUY || g == OrbSignal::SELL) sdist = s.take_stop_dist(); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            s.reset_session(); s.set_day_atr(atr);
            for (int mm = 0; mm < 15; ++mm) bar1(s, 0, 9, 30 + mm, open, open + 5, open - 5, open, 0.5);   // range open-5 .. open+5
            for (size_t i = 0; i < after.size(); ++i) bar1(s, 0, 9, 45 + (int)i, after[i], after[i] + 1, after[i] - 1, after[i], 0.5);
            return out;
        };
        double gsd = 0;
        auto go1 = run_gorb(20030, {20031, 20040, 20041}, gsd);
        CHECK(go1.size() == 1 && go1[0].sig == OrbSignal::BUY && std::fabs(gsd - 25.0) < 1e-9, "gap ORB: gap up + close above the 15-min range → LONG, stop 0.25 × ATR");
        CHECK(run_gorb(20030, {20031, 20020, 20019}, gsd).empty(), "gap ORB: gap up never takes the downside break");
        auto go3 = run_gorb(20030, {20031, 20020, 20019, 20031, 20040, 20041}, gsd);
        CHECK(go3.size() == 1 && go3[0].sig == OrbSignal::BUY, "gap ORB: a skipped wrong-side break does not use up the gap side");
        CHECK(run_gorb(20005, {20006, 20015, 20016}, gsd).empty(), "gap ORB: gap 0.05 ATR (< 0.1) → no trade");
        CHECK(run_gorb(20030, {20031, 20040, 20041}, gsd, 0.1, 0.0).empty(), "gap ORB: unknown ATR → no trade");
        // ORB 15 as tested (2026-11-09, rb_touch + rb_stop_mid + rb_gap_first): prior close 20000, range 09:30-09:44 = open ± 5,
        // break = first tick 1 tick past the range, stop 1 tick past the midpoint (absolute), the first break decides the day
        struct Bk { int h, m; double o, hi, lo, c; };
        auto run_torb = [&](double open, const std::vector<Bk>& after, double& shint, double& sdist, bool gap_first = true, bool* absb = nullptr, double hi44 = 0.0) {
            TrendConfig tc; tc.mode = "range_break"; tc.tf_min = 1; tc.rb_from = 930; tc.rb_to = 945; tc.win_start = 930; tc.win_end = 1555;
            tc.rb_last_entry = 1130; tc.rb_gap_min_atr = 0.0001; tc.rb_touch = true; tc.rb_stop_mid = true; tc.rb_gap_first = gap_first;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out; if (absb) *absb = s.absolute_bracket();
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) {
                out.push_back({g, p, w}); if (g == OrbSignal::BUY || g == OrbSignal::SELL) { shint = s.take_stop_hint(); sdist = s.take_stop_dist(); } });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 0; mm < 15; ++mm) bar1(s, 0, 9, 30 + mm, open, mm == 14 && hi44 > 0 ? hi44 : open + 5, open - 5, open, 0.5);
            for (const Bk& k : after) bar1(s, 0, k.h, k.m, k.o, k.hi, k.lo, k.c, 0.5);
            return out;
        };
        double th = 0, tsd = 0; bool tab = false;
        auto t1 = run_torb(20030, {{9, 45, 20031, 20036, 20029, 20034}}, th, tsd, true, &tab);
        CHECK(tab, "ORB touch: rb_stop_mid → absolute bracket");
        CHECK(t1.size() == 1 && t1[0].sig == OrbSignal::BUY && std::fabs(t1[0].px - 20036.0) < 1e-9, "ORB touch: gap up + a 09:45 tick past the range top → LONG in the 09:45 minute at the tick");
        CHECK(std::fabs(th - 20029.75) < 1e-9 && std::fabs(tsd - 6.25) < 1e-9, "ORB touch: stop 1 tick under the range midpoint (20029.75), R 6.25 pts");
        CHECK(run_torb(20030, {{9, 45, 20030, 20031, 20024, 20026}, {9, 46, 20026, 20031, 20026, 20030}, {9, 47, 20030, 20040, 20030, 20039}}, th, tsd).empty(),
              "ORB touch + rb_gap_first: the first break is against the gap → no trade today");
        auto t3 = run_torb(20030, {{9, 45, 20030, 20031, 20024, 20026}, {9, 46, 20026, 20031, 20026, 20030}, {9, 47, 20030, 20040, 20030, 20039}}, th, tsd, false);
        CHECK(t3.size() == 1 && t3[0].sig == OrbSignal::BUY, "ORB touch without rb_gap_first: a later gap-side break is still taken");
        CHECK(run_torb(20000, {{9, 45, 20000, 20010, 20000, 20008}}, th, tsd).empty(), "ORB touch: zero gap → no side → no trade");
        // the 09:44 bar belongs to the range (rb_to 945 is exclusive): a 09:44 high of open+8 moves the long trigger to open+8.25
        auto t6 = run_torb(20030, {{9, 45, 20031, 20036, 20029, 20034}, {9, 46, 20034, 20040, 20033, 20039}}, th, tsd, true, nullptr, 20038.0);
        CHECK(t6.size() == 1 && std::fabs(t6[0].px - 20040.0) < 1e-9 && std::fabs(th - 20031.25) < 1e-9,
              "ORB touch: the 09:44 bar is in the range (rb_to exclusive) — high 20038 → no entry at 20036, entry at 20040, stop 1 tick under the midpoint 20031.5");
        auto t5 = run_torb(19970, {{9, 45, 19970, 19971, 19960, 19962}}, th, tsd);
        CHECK(t5.size() == 1 && t5[0].sig == OrbSignal::SELL && std::fabs(th - 19970.25) < 1e-9, "ORB touch: gap down + break of the range low → SHORT, stop 1 tick over the midpoint");
        std::vector<Bk> quiet; for (int mm = 9 * 60 + 45; mm <= 11 * 60 + 30; ++mm) quiet.push_back({mm / 60, mm % 60, 20030, 20034, 20026, 20030});
        quiet.push_back({11, 31, 20030, 20040, 20030, 20039});
        CHECK(run_torb(20030, quiet, th, tsd).empty(), "ORB touch: no break before 11:30 → no trade (the order is gone)");
        // conviction sizing (2026-11-01): gap ORB with conv_size. Prior close 20000, ATR 100, gap +30 (gap ✓). Overnight open set via an
        // 18:00 print before the session; the 09:30–09:49 range and 09:49 close decide the other two points.
        auto run_conv = [&](double on_open, double c949, int& mult) {
            TrendConfig tc; tc.mode = "range_break"; tc.tf_min = 1; tc.rb_from = 930; tc.rb_to = 944; tc.win_start = 930; tc.win_end = 1555;
            tc.rb_last_entry = 1130; tc.rb_gap_min_atr = 0.1; tc.rb_stop_atr = 0.25; tc.conv_size = true; tc.conv_mult = 2;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out; mult = -9;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); if (g == OrbSignal::BUY || g == OrbSignal::SELL) mult = s.take_size_mult(); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);
            if (on_open > 0) bar1(s, -1, 18, 0, on_open, on_open + 1, on_open - 1, on_open, 0.5);              // the 18:00 ET open the evening before
            const double open = 20030.0;
            for (int mm = 0; mm < 19; ++mm) bar1(s, 0, 9, 30 + mm, open, open + 5, open - 5, open, 0.5);      // range 20025..20035
            bar1(s, 0, 9, 49, open, std::max(open + 5, c949), std::min(open - 5, c949), c949, 0.5);           // the 09:49 close decides pos + size
            const double after[3] = {20036.0, 20045.0, 20046.0};
            for (int i = 0; i < 3; ++i) bar1(s, 0, 9, 50 + i, after[i], after[i] + 1, after[i] - 1, after[i], 0.5);
            return out;
        };
        int cm = 0;
        auto cv4 = run_conv(20010.0, 20036.0, cm);   // overnight up (open 20030 > 20010 ✓), close at the range top ✓, |move| 6 ≥ 0.35 × 11 ✓ → score 4
        CHECK(cv4.size() == 1 && cv4[0].sig == OrbSignal::BUY && cm == 2, "conv_size: score 4 → BUY at double size");
        auto cv1 = run_conv(0.0, 20026.0, cm);       // no overnight open (0), close at the range bottom (pos ✗), move −4 (big ✗) → score 1
        CHECK(cv1.empty(), "conv_size: score 1 → no trade");
        auto cv2 = run_conv(20050.0, 20036.0, cm);   // overnight DOWN ✗, close top ✓, big ✓ → score 3 → base size
        CHECK(cv2.size() == 1 && cm == 0, "conv_size: score 3 → base size (no multiplier)");
        // VIX-change sizing (2026-11-01): same gap ORB, conv_size off, vix_size_fall −0.03 ×2, vix_size_rise +0.03
        auto run_vix = [&](bool known, double chg1, int& mult) {
            TrendConfig tc; tc.mode = "range_break"; tc.tf_min = 1; tc.rb_from = 930; tc.rb_to = 944; tc.win_start = 930; tc.win_end = 1555;
            tc.rb_last_entry = 1130; tc.rb_gap_min_atr = 0.1; tc.rb_stop_atr = 0.25; tc.vix_size_fall = -0.03; tc.vix_size_rise = 0.03; tc.vix_size_mult = 2;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out; mult = -9;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); if (g == OrbSignal::BUY || g == OrbSignal::SELL) mult = s.take_size_mult(); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0); s.set_vix(18.0, 0.0, 0.5, known, chg1);
            for (int mm = 0; mm < 15; ++mm) bar1(s, 0, 9, 30 + mm, 20030, 20035, 20025, 20030, 0.5);
            const double after[3] = {20036.0, 20045.0, 20046.0};
            for (int i = 0; i < 3; ++i) bar1(s, 0, 9, 45 + i, after[i], after[i] + 1, after[i] - 1, after[i], 0.5);
            return out;
        };
        int vm = 0;
        CHECK(run_vix(true, -0.05, vm).size() == 1 && vm == 2, "vix sizing: VIX fell 5% → double size");
        CHECK(run_vix(true, +0.05, vm).empty(), "vix sizing: VIX rose 5% → no trade");
        CHECK(run_vix(true, +0.01, vm).size() == 1 && vm == 0, "vix sizing: VIX flat → base size (no multiplier)");
        CHECK(run_vix(false, -0.05, vm).size() == 1 && vm == 0, "vix sizing: VIX unknown → base size, still trades");
        // gr_flow_agree (2026-10-17): the same long needs buyers ahead in the RTH cumulative delta
        CHECK(run_gr(20030, 20038, 20045, sd, true, 0.2).empty(), "gap_or_retest + flow: sellers ahead (RTH delta < 0) → no long");
        auto gf = run_gr(20030, 20038, 20045, sd, true, 0.8);
        CHECK(gf.size() == 1 && gf[0].sig == OrbSignal::BUY, "gap_or_retest + flow: buyers ahead (RTH delta > 0) → LONG");

        // gr_min_eff (2026-10-28, gap_or_retest_eff): the 09:45 retest bar opens at open+11 with the RTH range so far
        // = (open+16) − (open−5) = 21 → efficiency 11/21 = 0.52: refused at 0.55, taken at 0.5
        auto run_gre = [&](double eff, double& sd) {
            TrendConfig tc; tc.mode = "gap_or_retest"; tc.tf_min = 5; tc.win_start = 930; tc.win_end = 1555;
            tc.lf_stop_atr = 0.35; tc.gr_min_eff = eff;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);
            const double open = 20030;
            for (int mm = 0; mm < 15; ++mm) bar1(s, 0, 9, 30 + mm, open, mm == 7 ? open + 10 : open + 1, mm == 3 ? open - 5 : open - 1, open, 0.5);
            for (int mm = 0; mm < 5; ++mm) bar1(s, 0, 9, 45 + mm, open + 11, open + 16, mm == 2 ? 20038 : open + 11, mm == 4 ? 20045 : open + 12, 0.5);
            bar1(s, 0, 9, 50, 20045, 20046, 20044, 20045, 0.5); bar1(s, 0, 9, 51, 20045, 20046, 20044, 20045, 0.5);
            sd = s.take_stop_dist(); return out;
        };
        CHECK(run_gre(0.55, sd).empty(), "gap_or_retest_eff: session efficiency 0.52 < 0.55 → the retest is refused");
        auto ge = run_gre(0.5, sd);
        CHECK(ge.size() == 1 && ge[0].sig == OrbSignal::BUY && std::fabs(sd - 35.0) < 1e-9, "gap_or_retest_eff: efficiency 0.52 ≥ 0.5 → LONG as before");

        // m1_10am_all (2026-10-28, tod_momentum + tod_min_er / tod_vwap_agree / tod_open_agree / tod_stop_atr):
        // 10:15 decision, 40-minute lookback. straight: +1/min from 09:35 → efficiency 1, above VWAP and the open → LONG, stop 0.25 ATR
        auto run_tod = [&](bool straight, bool below_open, bool open_agree, double& sd) {
            TrendConfig tc; tc.mode = "tod_momentum"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555;
            tc.tod_hhmm = 1015; tc.tod_window_min = 1; tc.tod_lookback_min = 40; tc.tod_min_atr = 0.0; tc.tod_min_er = 0.3;
            tc.tod_vwap_agree = true; tc.tod_open_agree = open_agree; tc.tod_stop_atr = 0.25;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);
            const double o930 = 20000, base = below_open ? 19900 : 20000;   // below_open: a fast drop to 19900 by 09:34, then the climb
            for (int mm = 0; mm < 5; ++mm) { const double px = below_open ? o930 - 25 * (mm + 1) : o930; bar1(s, 0, 9, 30 + mm, px + 1, px + 2, px - 1, px, 0.5); }
            double px = base;
            for (int mm = 9 * 60 + 35; mm <= 10 * 60 + 15; ++mm) {
                const int k = mm - (9 * 60 + 35);
                px = straight ? base + k : base + (k % 2 ? 6 : 0) + k * 0.1;   // straight: +1/min; chop: ±6 with a 0.1/min drift
                bar1(s, 0, mm / 60, mm % 60, px - 0.5, px + 0.5, px - 1, px, 0.5);
            }
            sd = s.take_stop_dist(); return out;
        };
        auto tl = run_tod(true, false, true, sd);
        CHECK(tl.size() == 1 && tl[0].sig == OrbSignal::BUY && tl[0].why == "tod_continuation_long" && std::fabs(sd - 25.0) < 1e-9,
              "m1_10am_all: straight 40-minute climb above VWAP and the open → LONG at 10:15, stop 0.25 × ATR");
        CHECK(run_tod(false, false, true, sd).empty(), "m1_10am_all: a choppy lookback (efficiency < 0.3) → no trade");
        CHECK(run_tod(true, true, true, sd).empty(), "m1_10am_all: the climb is still BELOW the 09:30 open → open-agreement refuses it");
        auto tb = run_tod(true, true, false, sd);
        CHECK(tb.size() == 1 && tb[0].sig == OrbSignal::BUY, "m1_10am_all: the same climb with tod_open_agree off → LONG");

        // box_go (2026-10-17): overnight high 20050, yesterday's close 20000, open 20040 (gap +0.4 ATR at ATR 100 → long side)
        //   09:30 bar breaks the overnight high (o 20040 c 20060, range 24); 09:35 box stays above it (20052–20065, range 13 ≤ 0.75 × 24);
        //   09:40 bar closes 20068 above the box → LONG, stop = 20068 − 20052 + 0.25 = 16.25
        auto run_bg = [&](double open, double box_lo, double go_c, double& sd) {
            TrendConfig tc; tc.mode = "box_go"; tc.tf_min = 5; tc.win_start = 930; tc.win_end = 1555;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 8 * 60; mm < 9 * 60 + 30; ++mm)                        // overnight: high 20050 at 08:30
                bar1(s, 0, mm / 60, mm % 60, open, mm == 8 * 60 + 30 ? 20050 : open + 1, open - 1, open, 0.5);
            for (int mm = 0; mm < 5; ++mm) bar1(s, 0, 9, 30 + mm, mm ? 20050 : open, 20062, 20038, mm == 4 ? 20060 : 20055, 0.5);   // break bar
            for (int mm = 0; mm < 5; ++mm) bar1(s, 0, 9, 35 + mm, 20060, 20065, mm == 2 ? box_lo : 20058, 20060, 0.5);               // box bar
            for (int mm = 0; mm < 5; ++mm) bar1(s, 0, 9, 40 + mm, 20060, go_c + 1, 20059, mm == 4 ? go_c : 20062, 0.5);              // go bar
            bar1(s, 0, 9, 45, go_c, go_c + 1, go_c - 1, go_c, 0.5);
            bar1(s, 0, 9, 46, go_c, go_c + 1, go_c - 1, go_c, 0.5);
            sd = s.take_stop_dist();
            return out;
        };
        auto bg = run_bg(20040, 20052, 20068, sd);
        CHECK(bg.size() == 1 && bg[0].sig == OrbSignal::BUY && bg[0].why == "box_go_long" && std::fabs(sd - 16.25) < 1e-9,
              "box_go: break of the overnight high, a small box that holds, a close above the box → LONG, stop below the box");
        CHECK(run_bg(20040, 20048, 20068, sd).empty(), "box_go: a box that dips back below the overnight high → no trade");
        CHECK(run_bg(20040, 20052, 20063, sd).empty(), "box_go: the go bar does not close above the box → no trade");
        CHECK(run_bg(19990, 20052, 20068, sd).empty(), "box_go: a gap DOWN never takes the long break");

        // mom_dir (2026-10-17): ATR 100, flat 20000 until 09:30, then a path from the 09:30 open; signals only at 5-minute closes
        //   from 09:45, when the last 30 one-minute moves went one way with efficiency ≥ 0.3 and price is on that side of VWAP and the open
        auto run_mom = [&](const std::vector<double>& rth, bool ema_entry, int notify_after, double notify_pnl, double& sd) {
            TrendConfig tc; tc.mode = "mom_dir"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555; tc.mom_entry_ema = ema_entry;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 9 * 60; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            double prev = 20000; sd = 0;
            for (size_t i = 0; i < rth.size(); ++i) { const int mm = 9 * 60 + 30 + (int)i; const double c = rth[i];
                bar1(s, 0, mm / 60, mm % 60, prev, std::max(prev, c) + 0.25, std::min(prev, c) - 0.25, c, 0.5); prev = c;
                if ((int)out.size() == notify_after && sd == 0) { sd = s.take_stop_dist(); s.notify_trade_filled(out.back().sig, "stop", notify_pnl); } }
            return out;
        };
        std::vector<double> rise; for (int i = 0; i < 40; ++i) rise.push_back(20000 + 1.5 * (i + 1));            // straight up 1.5 pts/min
        auto mr = run_mom(rise, false, 99, 0, sd); const double sd_first = [&] { double x; auto o = run_mom(rise, false, 1, 50, x); (void)o; return x; }();
        CHECK(!mr.empty() && mr[0].sig == OrbSignal::BUY && mr[0].why == "mom_dir_long" && std::fabs(sd_first - 25.0) < 1e-9,
              "mom_dir: a straight 30-minute rise above VWAP and the open → LONG at the first 5-minute close from 09:45, stop 0.25 ATR");
        std::vector<double> chop; for (int i = 0; i < 40; ++i) chop.push_back(20000 + ((i % 2) ? 6.0 : -6.0) + 0.1 * i);   // ±6 every minute
        CHECK(run_mom(chop, false, 99, 0, sd).empty(), "mom_dir: a choppy last 30 minutes (efficiency < 0.3) → no trade");
        std::vector<double> below; for (int i = 0; i < 40; ++i) below.push_back(i < 5 ? 20000 - 12.0 * (i + 1) : 19940 + 1.0 * (i - 4));
        CHECK(run_mom(below, false, 99, 0, sd).empty() || run_mom(below, false, 99, 0, sd)[0].sig != OrbSignal::BUY,
              "mom_dir: a straight rise that is still below the 09:30 open → no long");

        // flag5 (2026-11-02, research/ideas/flag5_trend.json): ATR 100, 5-minute bars, flat 20000 from 08:30; from 09:30 a straight
        //   run of `pole` pts over 30 minutes (the pole), a 25-minute flag of ±2 pts, then a bar closing `brk` pts beyond the flag
        auto run_f5 = [&](int dir, double pole, double brk, double& sd) {
            TrendConfig tc; tc.mode = "flag5"; tc.tf_min = 5; tc.win_start = 930; tc.win_end = 1555;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 8 * 60 + 30; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, 20000, 20000.25, 19999.75, 20000, 0.5);
            std::vector<double> path;
            for (int i = 0; i < 30; ++i) path.push_back(20000 + dir * pole * (i + 1) / 30.0);                       // 09:30-09:59 pole
            const double top = 20000 + dir * pole;
            for (int i = 0; i < 25; ++i) path.push_back(top + ((i % 2) ? 2.0 : -2.0));                              // 10:00-10:24 flag
            for (int i = 0; i < 5; ++i) path.push_back(top + dir * (2.0 + brk * (i + 1) / 5.0));                    // 10:25-10:29 break
            for (int i = 0; i < 5; ++i) path.push_back(path.back());                                                  // 10:30 → closes the break bar
            double prev = 20000; sd = 0;
            for (size_t i = 0; i < path.size(); ++i) { const int mm = 9 * 60 + 30 + (int)i; const double c = path[i];
                bar1(s, 0, mm / 60, mm % 60, prev, std::max(prev, c) + 0.25, std::min(prev, c) - 0.25, c, 0.5); prev = c;
                if (!out.empty() && sd == 0) sd = s.take_stop_dist(); }
            return out;
        };
        auto f5 = run_f5(+1, 60.0, 8.0, sd);
        CHECK(f5.size() == 1 && f5[0].sig == OrbSignal::BUY && f5[0].why == "flag5_long" && sd > 10.0 && sd < 16.0,
              "flag5: a 0.6-ATR pole, a tight flag, a close above the flag, above the open and VWAP → LONG once, stop below the flag");
        f5 = run_f5(-1, 60.0, 8.0, sd);
        CHECK(f5.size() == 1 && f5[0].sig == OrbSignal::SELL && f5[0].why == "flag5_short", "flag5: the mirror → SHORT");
        CHECK(run_f5(+1, 6.0, 8.0, sd).empty(), "flag5: a pole under f5_m × ATR (6 < 10 pts) → no trade");
        CHECK(run_f5(+1, 60.0, -1.0, sd).empty(), "flag5: no close beyond the flag → no trade");

        // 2026-11-11 legs (gap_breakout / bdh / mom_pullback): ATR 100; yesterday's RTH closed 20000; today opens at `open` and
        // follows `rth` minute closes from 09:30 (pre-RTH flat at `open` from 08:30). Returns the signals and the first stop distance.
        auto run_leg = [&](const std::string& mode, double open, const std::vector<double>& rth, double& sd, int max_trades = 1) {
            TrendConfig tc; tc.mode = mode; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = max_trades;
            TrendStrategy s(tc, rc); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20000.25, 19999.75, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 8 * 60 + 30; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, open, open + 0.25, open - 0.25, open, 0.5);
            double prev = open; sd = 0;
            for (size_t i = 0; i < rth.size(); ++i) { const int mm = 9 * 60 + 30 + (int)i; const double c = rth[i];
                bar1(s, 0, mm / 60, mm % 60, prev, std::max(prev, c) + 0.25, std::min(prev, c) - 0.25, c, 0.5); prev = c;
                if (!out.empty() && sd == 0) sd = s.take_stop_dist(); }
            return out;
        };
        {   // gap_breakout: +0.3 ATR gap; 09:30-09:39 inside ±1 of the open, 09:40-09:44 runs to +10 → the 09:40 bar closes above every
            //   earlier RTH high → LONG at the 09:45 decision, stop 0.25 ATR
            std::vector<double> p; for (int i = 0; i < 10; ++i) p.push_back(20030 + ((i % 2) ? 1.0 : -1.0));
            for (int i = 0; i < 5; ++i) p.push_back(20031 + 2.0 * (i + 1)); for (int i = 0; i < 20; ++i) p.push_back(p.back());
            auto g = run_leg("gap_breakout", 20030, p, sd);
            CHECK(g.size() == 1 && g[0].sig == OrbSignal::BUY && g[0].why == "gap_breakout_long" && std::fabs(sd - 25.0) < 1e-9,
                  "gap_breakout: a gap up and a 5-minute close above every earlier RTH high → LONG once, stop 0.25 ATR");
            CHECK(run_leg("gap_breakout", 20005, p, sd).empty(), "gap_breakout: a gap under 0.1 ATR → no trade");
            std::vector<double> q; for (double x : p) q.push_back(2 * 20030 - x);   // gap up but the break is DOWN
            CHECK(run_leg("gap_breakout", 20030, q, sd).empty(), "gap_breakout: a break against the gap side → no trade");
        }
        {   // bdh: +0.3 ATR gap; opening range 20025-20035 (09:30-09:44); at 09:50 a 1-minute close at 20040 → LONG, stop = the far side
            //   of the range (close − 20025 range low incl. the 0.25 bar wick)
            std::vector<double> p; for (int i = 0; i < 15; ++i) p.push_back(i == 3 ? 20025 : i == 7 ? 20035 : 20030);
            for (int i = 0; i < 5; ++i) p.push_back(20032); p.push_back(20040); for (int i = 0; i < 20; ++i) p.push_back(20040);
            auto g = run_leg("bdh", 20030, p, sd);
            CHECK(g.size() == 1 && g[0].sig == OrbSignal::BUY && g[0].why == "bdh_long" && sd > 15.0 && sd < 15.6,
                  "bdh: gap up, a 1-minute close above the 15-minute range → LONG once, stop at the range low");
            std::vector<double> early = p; early[5] = 20060;                    // a spike inside the range window only widens the range
            CHECK(run_leg("bdh", 20030, early, sd).empty(), "bdh: a move inside 09:30-09:44 is part of the range, not a break");
            CHECK(run_leg("bdh", 19970, p, sd).empty(), "bdh: a gap DOWN with an upside break → no trade");
        }
        {   // mom_pullback: flat open 20000; 2 pts/min 09:30-10:04 (VWAP ≈ +37), the 10:05 bar dips to 20040 and closes 20050 above VWAP
            //   (now 3 pts/min: 20090 → dip 20056 → close 20070) with a straight 30-minute move → LONG at the 10:10 decision, stop 0.35 ATR
            std::vector<double> p; for (int i = 0; i < 35; ++i) p.push_back(20000 + 3.0 * (i + 1));             // VWAP ≈ +53 by 10:04
            const double dip[5] = {20090, 20072, 20056, 20062, 20070}; for (double x : dip) p.push_back(x);
            for (int i = 0; i < 10; ++i) p.push_back(20070);
            auto g = run_leg("mom_pullback", 20000, p, sd, 3);
            CHECK(!g.empty() && g[0].sig == OrbSignal::BUY && g[0].why == "mom_pullback_long" && std::fabs(sd - 35.0) < 1e-9 && std::fabs(g[0].px - 20070) < 1e-9,
                  "mom_pullback: straight 30-minute rise, a 5-minute dip to VWAP that closes above it → LONG, stop 0.35 ATR");
            std::vector<double> nodip; for (int i = 0; i < 50; ++i) nodip.push_back(20000 + 3.0 * (i + 1));
            CHECK(run_leg("mom_pullback", 20000, nodip, sd, 3).empty(), "mom_pullback: no dip to VWAP → no trade");
            std::vector<double> chop; for (int i = 0; i < 50; ++i) chop.push_back(20000 + ((i % 2) ? 15.0 : -15.0));
            CHECK(run_leg("mom_pullback", 20000, chop, sd, 3).empty(), "mom_pullback: chop (efficiency < 0.2) → no trade");
        }

        // path_dir (2026-10-18, research/preregistered/2026-10-18_path_direction_map.md): ATR 100; yesterday closed 20000; today
        // opens at `open` and follows `rth` minute closes from 09:30; one look at the 1-minute close ending 10:00
        int pd_units = -1, pd_unit_qty = 0;
        auto run_pd = [&](const std::string& src, double open, const std::vector<double>& rth, double& sd) {
            TrendConfig tc; tc.mode = "path_dir"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555; tc.pd_source = src;
            tc.pd_unit_qty = pd_unit_qty; pd_units = -1;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); pd_units = s.last_units(); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20000.25, 19999.75, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 8 * 60 + 30; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, open, open + 0.25, open - 0.25, open, 0.5);
            double prev = open; sd = 0;
            for (size_t i = 0; i < rth.size(); ++i) { const int mm = 9 * 60 + 30 + (int)i; const double c = rth[i];
                bar1(s, 0, mm / 60, mm % 60, prev, std::max(prev, c) + 0.25, std::min(prev, c) - 0.25, c, 0.5); prev = c;
                if (!out.empty() && sd == 0) sd = s.take_stop_dist(); }
            return out;
        };
        std::vector<double> pd_up; for (int i = 0; i < 60; ++i) pd_up.push_back(20030 + 1.0 * (i + 1));                 // straight up 1 pt/min
        auto pd = run_pd("gap", 20030, pd_up, sd);
        CHECK(pd.size() == 1 && pd[0].sig == OrbSignal::BUY && pd[0].why == "path_dir_long" && std::fabs(pd[0].px - 20060) < 1e-9 && std::fabs(sd - 25.0) < 1e-9,
              "path_dir gap: +0.3 ATR gap, a straight path on the gap side → LONG once, at the 10:00 close, stop 0.25 ATR");
        std::vector<double> zz; for (int i = 0; i < 60; ++i) zz.push_back(20030 + ((i % 2) ? 20.0 : -20.0));   // wide chop: 10:00 close 20 above the open on a ~40-pt range (efficiency ~0.49)
        CHECK(run_pd("gap", 20030, zz, sd).empty(), "path_dir gap: a choppy path (efficiency < 0.55) → no trade");
        std::vector<double> dn; for (int i = 0; i < 60; ++i) dn.push_back(20030 - 1.0 * (i + 1));
        CHECK(run_pd("gap", 20030, dn, sd).empty(), "path_dir gap: price below the open against a gap up → no trade");
        std::vector<double> up_small; for (int i = 0; i < 60; ++i) up_small.push_back(20005 + 1.0 * (i + 1));
        CHECK(run_pd("gap", 20005, up_small, sd).empty(), "path_dir gap: a gap under 0.1 ATR sets no side → no trade");
        auto pm = run_pd("mom", 20005, up_small, sd);
        CHECK(pm.size() == 1 && pm[0].sig == OrbSignal::BUY && pm[0].why == "path_dir_long",
              "path_dir mom: no gap, but a straight 45-minute rise above VWAP and the open on a straight path → LONG once");
        // pd_source "both" (2026-11-01): one entry when either side qualifies; pd_unit_qty × the number of agreeing sides
        pd_unit_qty = 2;
        auto pb2 = run_pd("both", 20030, pd_up, sd);
        CHECK(pb2.size() == 1 && pb2[0].sig == OrbSignal::BUY && pd_units == 4 && std::fabs(sd - 25.0) < 1e-9,
              "path_dir both: gap up AND a straight 45-min rise → ONE long, 2 sides × 2 = 4 units, stop 0.25 ATR");
        auto pb1 = run_pd("both", 20005, up_small, sd);
        CHECK(pb1.size() == 1 && pb1[0].sig == OrbSignal::BUY && pd_units == 2,
              "path_dir both: no gap, momentum only → one long, 1 side × 2 = 2 units");
        CHECK(run_pd("both", 20030, zz, sd).empty(), "path_dir both: a choppy path → no trade");
        auto pbd = run_pd("both", 20030, dn, sd);
        CHECK(pbd.size() == 1 && pbd[0].sig == OrbSignal::SELL && pd_units == 2,
              "path_dir both: gap up but a straight fall below the open → the gap side drops out, momentum alone → SHORT, 2 units");
        pd_unit_qty = 0;
        auto pb0 = run_pd("both", 20030, pd_up, sd);
        CHECK(pb0.size() == 1 && pd_units == 0, "path_dir both: pd_unit_qty 0 → last_units 0 (config qty, unchanged behaviour)");
        // presence trade (2026-11-01, founder: "at least one trade a day"): no path_dir trade at 10:00 → pd_presence_qty contracts in
        // the direction of the move since the open, stop pd_presence_pts; a qualifying day trades the normal rule instead
        {
            auto run_pp = [&](double open, const std::vector<double>& rth, double& sd2, int& units) {
                TrendConfig tc; tc.mode = "path_dir"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555; tc.pd_source = "both";
                tc.pd_unit_qty = 2; tc.pd_presence_qty = 1; tc.pd_presence_pts = 10.0; units = -1;
                TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
                s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); units = s.last_units(); });
                s.reset_session();
                for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20000.25, 19999.75, 20000, 0.5);
                s.reset_session(); s.set_day_atr(100.0);
                for (int mm = 8 * 60 + 30; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, open, open + 0.25, open - 0.25, open, 0.5);
                double prev = open; sd2 = 0;
                for (size_t i = 0; i < rth.size(); ++i) { const int mm = 9 * 60 + 30 + (int)i; const double c = rth[i];
                    bar1(s, 0, mm / 60, mm % 60, prev, std::max(prev, c) + 0.25, std::min(prev, c) - 0.25, c, 0.5); prev = c;
                    if (!out.empty() && sd2 == 0) sd2 = s.take_stop_dist(); }
                return out;
            };
            int u = 0; double sd2 = 0;
            auto p1 = run_pp(20030, zz, sd2, u);   // choppy day: no path_dir trade; 10:00 close 20050 above the 20030 open
            CHECK(p1.size() == 1 && p1[0].sig == OrbSignal::BUY && p1[0].why == "presence_long" && u == 1 && std::fabs(sd2 - 10.0) < 1e-9,
                  "presence: a choppy day gives no path_dir trade → ONE presence long, 1 contract, stop 10 pts");
            auto p2 = run_pp(20030, pd_up, sd2, u);
            CHECK(p2.size() == 1 && p2[0].why == "path_dir_long" && u == 4 && std::fabs(sd2 - 25.0) < 1e-9,
                  "presence: a qualifying day trades the path_dir rule (4 units, 0.25 ATR), not the presence trade");
            std::vector<double> zzd; for (int i = 0; i < 60; ++i) zzd.push_back(20030 + ((i % 2) ? -60.0 : -20.0));
            auto p3 = run_pp(20030, zzd, sd2, u);
            CHECK(p3.size() == 1 && p3[0].sig == OrbSignal::SELL && p3[0].why == "presence_short" && u == 1,
                  "presence: below the open with no path_dir trade → presence SHORT");
        }
        // pd_vband_sd (2026-11-01): the entry needs the close beyond VWAP ± k SD on the trade's side
        {
            auto run_vb = [&](double k) {
                TrendConfig tc; tc.mode = "path_dir"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555; tc.pd_source = "mom";
                tc.pd_vband_sd = k;
                TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
                s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
                s.reset_session();
                for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20000.25, 19999.75, 20000, 0.5);
                s.reset_session(); s.set_day_atr(100.0);
                for (int mm = 8 * 60 + 30; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, 20005, 20005.25, 20004.75, 20005, 0.5);
                double prev = 20005;
                for (size_t i = 0; i < up_small.size(); ++i) { const int mm = 9 * 60 + 30 + (int)i; const double c = up_small[i];
                    bar1(s, 0, mm / 60, mm % 60, prev, std::max(prev, c) + 0.25, std::min(prev, c) - 0.25, c, 0.5); prev = c; }
                return out;
            };
            CHECK(run_vb(0.5).size() == 1, "path_dir vband: a steady 30-pt rise ends > 0.5 SD above VWAP → trades");
            CHECK(run_vb(5.0).empty(), "path_dir vband: the same rise is not 5 SD above VWAP → no trade");
        }
        // pd_skip_rollwin (2026-11-01): the research roll window — roll Thursday (8 days before the third Friday of the quarter
        // month) − 3 … + 6 days, by the ET date. Dec 2026: third Friday the 18th → roll Thu the 10th → window Dec 7 … Dec 16.
        {
            auto at = [](int y, int m, int d) { struct tm f{}; f.tm_year = y - 1900; f.tm_mon = m - 1; f.tm_mday = d; f.tm_hour = 15;   // 10:00-11:00 ET
                return (int64_t)timegm(&f) * 1'000'000LL; };
            CHECK(!TrendStrategy::roll_window_at(at(2026, 12, 6)) && TrendStrategy::roll_window_at(at(2026, 12, 7)) &&
                  TrendStrategy::roll_window_at(at(2026, 12, 10)) && TrendStrategy::roll_window_at(at(2026, 12, 16)) &&
                  !TrendStrategy::roll_window_at(at(2026, 12, 17)), "roll window: Dec 2026 = Dec 7 … Dec 16");
            CHECK(TrendStrategy::roll_window_at(at(2027, 3, 8)) && TrendStrategy::roll_window_at(at(2027, 3, 17)) &&
                  !TrendStrategy::roll_window_at(at(2027, 3, 18)) && !TrendStrategy::roll_window_at(at(2026, 11, 2)),
                  "roll window: Mar 2027 (third Friday the 19th) = Mar 8 … Mar 17; an ordinary November day is outside");
        }
        auto pg0 = run_pd("gap", 20030, pd_up, sd);
        CHECK(pg0.size() == 1 && pd_units == 0, "path_dir gap: single source never sets units");

        // flag_take (2026-10-20, research/programs/flag_take_opt.cpp, the /flags page's TAKE rule): yesterday RTH flat at 20000, ATR 100,
        // overnight at 20030, today opens 20030 (gap +0.3 ATR). 5-minute chart from 09:30: six drift bars, a three-bar pole to 20090
        // (pole low 20029 → M 61, ≈ 6.9× the average bar, through the overnight high), two flag bars (low 20076, pullback 23 %),
        // registered at the 10:24 close. Then either the first tick above the pole top or the 2m trigger enters.
        auto run_ft = [&](int variant, double& tgt, double& hint, double gap_open, bool second_flag, double slope_sd = 0.0) {
            TrendConfig tc; tc.mode = "flag_take"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555; tc.ft_tf = 5; tc.ft_vwap_slope_sd = slope_sd;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out; tgt = hint = 0;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); if (g == OrbSignal::BUY) { tgt = s.take_target_px(); hint = s.take_stop_hint(); (void)s.take_stop_dist(); } });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20000.25, 19999.75, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 8 * 60 + 30; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, gap_open, gap_open + 0.25, gap_open - 0.25, gap_open, 0.5);
            const double d = gap_open - 20030;
            auto feed5 = [&](int idx, double o, double hi, double lo, double c) {
                const int m0 = 9 * 60 + 30 + 5 * idx;
                bar1(s, 0, m0 / 60, m0 % 60, o + d, o + d, lo + d, lo + d, 0.5);
                bar1(s, 0, (m0 + 1) / 60, (m0 + 1) % 60, lo + d, hi + d, lo + d, hi + d, 0.5);
                bar1(s, 0, (m0 + 2) / 60, (m0 + 2) % 60, hi + d, hi + d, c + d, c + d, 0.5);
                for (int j = 3; j < 5; ++j) bar1(s, 0, (m0 + j) / 60, (m0 + j) % 60, c + d, c + d, c + d, c + d, 0.5);
            };
            for (int i = 0; i < 6; ++i) feed5(i, 20030 + 2 * i, 20033 + 2 * i, 20029 + 2 * i, 20032 + 2 * i);
            feed5(6, 20042, 20060, 20041, 20058); feed5(7, 20058, 20075, 20056, 20073); feed5(8, 20073, 20090, 20071, 20088);
            feed5(9, 20088, 20089, 20078, 20080); feed5(10, 20080, 20084, 20076, 20082);
            if (second_flag) return out;                                 // registration only
            auto m1 = [&](int m, double o, double hi, double lo, double c) { bar1(s, 0, 10, m, o + d, hi + d, lo + d, c + d, 0.5); };
            if (variant == 0) { m1(25, 20082, 20091, 20081, 20090.5); m1(26, 20090.5, 20092, 20090, 20091); }       // pole-top break
            else { m1(25, 20082, 20085, 20081, 20083); m1(26, 20083, 20083, 20080, 20081); m1(27, 20081, 20082.5, 20080.5, 20081);
                   m1(28, 20081, 20083.5, 20080.5, 20083); m1(29, 20083, 20084.5, 20082.75, 20084); m1(30, 20084, 20084, 20083, 20083.5); }
            return out;
        };
        double ft_tgt, ft_hint;
        auto ft0 = run_ft(0, ft_tgt, ft_hint, 20030, false);
        CHECK(ft0.size() == 1 && ft0[0].sig == OrbSignal::BUY && ft0[0].why == "flag_take_pole_top" && std::fabs(ft0[0].px - 20090.25) < 1e-9
              && std::fabs(ft_tgt - 20151.0) < 1e-9 && std::fabs(ft_hint - 20075.75) < 1e-9,
              "flag_take: TAKE flag, the first tick above the pole top → LONG @ top + 1 tick, stop flag low − 1 tick, target top + pole");
        auto ft1 = run_ft(1, ft_tgt, ft_hint, 20030, false);
        CHECK(ft1.size() == 1 && ft1[0].why == "flag_take_2m" && std::fabs(ft1[0].px - 20084.0) < 1e-9 && std::fabs(ft_tgt - 20151.0) < 1e-9
              && std::fabs(ft_hint - 20075.75) < 1e-9,
              "flag_take: a lower 2m high, then a 2m close above the previous 2m high under the top → LONG at that 2m close (10:29)");
        auto ft2 = run_ft(0, ft_tgt, ft_hint, 20003, false);
        CHECK(ft2.empty(), "flag_take: the same flag without a gap up (> 0.1 ATR) is not TAKE → no entry");
        // ft_vwap_slope_sd (2026-11-01, fr_vwd): the flag is armed only when the RTH VWAP rose over the last 30 minutes by ≥ k × its SD
        auto ft3 = run_ft(0, ft_tgt, ft_hint, 20030, false, 0.01);
        CHECK(ft3.size() == 1 && ft3[0].why == "flag_take_pole_top", "flag_take + ft_vwap_slope_sd 0.01: the drift up from the open has VWAP rising → armed, entered");
        auto ft4 = run_ft(0, ft_tgt, ft_hint, 20030, false, 50.0);
        CHECK(ft4.empty(), "flag_take + ft_vwap_slope_sd 50: a 50-SD rise is impossible → the flag is registered but never armed → no entry");
        // 2026-10-22 tilts (paper only): ft_take=false arms every registered flag; ft_min_pole_atr gates on pole / day ATR (the pole here is
        // 61 pts on a 100-pt ATR = 0.61); ft_flow_max gates on the aggressor-buy share of the two flag bars
        auto run_ft2 = [&](double min_pole, double flow_max, double flag_share) {
            TrendConfig tc; tc.mode = "flag_take"; tc.ft_take = false; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555; tc.ft_tf = 5;
            tc.ft_min_pole_atr = min_pole; tc.ft_flow_max = flow_max;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) bar1(s, -1, mm / 60, mm % 60, 20000, 20000.25, 19999.75, 20000, 0.5);
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 8 * 60 + 30; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, 20030, 20030.25, 20029.75, 20030, 0.5);
            auto feed5 = [&](int idx, double o, double hi, double lo, double c, double share) {
                const int m0 = 9 * 60 + 30 + 5 * idx;
                bar1(s, 0, m0 / 60, m0 % 60, o, o, lo, lo, share);
                bar1(s, 0, (m0 + 1) / 60, (m0 + 1) % 60, lo, hi, lo, hi, share);
                bar1(s, 0, (m0 + 2) / 60, (m0 + 2) % 60, hi, hi, c, c, share);
                for (int j = 3; j < 5; ++j) bar1(s, 0, (m0 + j) / 60, (m0 + j) % 60, c, c, c, c, share);
            };
            for (int i = 0; i < 6; ++i) feed5(i, 20030 + 2 * i, 20033 + 2 * i, 20029 + 2 * i, 20032 + 2 * i, 0.5);
            feed5(6, 20042, 20060, 20041, 20058, 0.5); feed5(7, 20058, 20075, 20056, 20073, 0.5); feed5(8, 20073, 20090, 20071, 20088, 0.5);
            feed5(9, 20088, 20089, 20078, 20080, flag_share); feed5(10, 20080, 20084, 20076, 20082, flag_share);
            bar1(s, 0, 10, 25, 20082, 20091, 20081, 20090.5, 0.5); bar1(s, 0, 10, 26, 20090.5, 20092, 20090, 20091, 0.5);   // pole-top break
            return out;
        };
        auto fa = run_ft2(0.0, 0.0, 0.5);
        CHECK(fa.size() == 1 && fa[0].why == "flag_take_pole_top" && std::fabs(fa[0].px - 20090.25) < 1e-9, "flag_take ft_take=false: every registered flag arms → the pole-top break enters");
        CHECK(run_ft2(0.7, 0.0, 0.5).empty(), "flag_take ft_min_pole_atr 0.7: a 0.61-ATR pole is not armed → no entry");
        CHECK(run_ft2(0.4, 0.0, 0.5).size() == 1, "flag_take ft_min_pole_atr 0.4: a 0.61-ATR pole arms");
        CHECK(run_ft2(0.4, 0.5, 0.9).empty(), "flag_take ft_flow_max 0.5: flag bars 88 % aggressor buys (buyers already in the pullback) → not armed");
        CHECK(run_ft2(0.4, 0.5, 0.3).size() == 1, "flag_take ft_flow_max 0.5: flag bars 25 % aggressor buys (counter-flow absorbed) → armed, enters");

        auto lost = run_mom(rise, false, 1, -50.0, sd);
        CHECK(lost.size() == 1, "mom_dir: after a losing trade (notify_trade_filled with P&L < 0) no more entries that day");
        auto won = run_mom(rise, false, 1, 50.0, sd);
        CHECK(won.size() >= 2 && won[1].sig == OrbSignal::BUY, "mom_dir: after a winning trade the next 5-minute close in the direction may enter again");
        // mom_entry vwap / dip (2026-10-17): 2 pts/min straight up from 09:30, then the 09:45 bar dips to 20020 (below VWAP, ≥ 0.1 ATR off the
        // 30-min high) and closes 20095 (above VWAP and above the 09:44 close) → both enter; on the plain rise neither does (any-bar does)
        auto run_entry = [&](const std::string& entry, bool dip_bar, bool need_plan = false, double atr = 100.0) {
            TrendConfig tc; tc.mode = "mom_dir"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555; tc.mom_entry = entry; tc.mom_need_plan = need_plan;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(atr);
            for (int mm = 9 * 60; mm < 9 * 60 + 30; ++mm) bar1(s, 0, mm / 60, mm % 60, 20000, 20001, 19999, 20000, 0.5);
            double prev = 20000;
            for (int i = 0; i < 15; ++i) { const double c = 20000 + 2.0 * (i + 1); bar1(s, 0, 9, 30 + i, prev, c + 0.25, prev - 0.25, c, 0.5); prev = c; }
            for (int i = 0; i < 5; ++i) { const int mm = 45 + i; const double c = dip_bar ? (i == 4 ? 20095.0 : 20031.0 + 12 * i) : 20030.0 + 2.0 * (i + 1);
                const double lo = dip_bar && i == 0 ? 20020.0 : std::min(prev, c) - 0.25; bar1(s, 0, 9, mm, prev, std::max(prev, c) + 0.25, lo, c, 0.5); prev = c; }
            bar1(s, 0, 9, 50, prev, prev + 0.25, prev - 0.25, prev, 0.5);
            return out;
        };
        CHECK(run_entry("vwap", true).size() == 1 && run_entry("vwap", true)[0].sig == OrbSignal::BUY, "mom_dir vwap: a 5-min bar that dips through VWAP and closes back above it → LONG");
        CHECK(run_entry("vwap", false).empty(), "mom_dir vwap: no pullback to VWAP → no trade");
        CHECK(run_entry("dip", true).size() == 1, "mom_dir dip: a ≥ 0.1 ATR pullback from the 30-min high that closes above the previous 5-min close → LONG");
        CHECK(run_entry("dip", false).empty(), "mom_dir dip: no pullback → no trade");
        CHECK(run_entry("any", false).size() == 1, "mom_dir any: the plain straight rise enters at the 09:45 close");
        // mom_need_plan (2026-10-17): the 09:50 cascade check (+95 ≥ 0.25 × ATR 100) sets the plan LONG in the same bar → the VWAP entry
        // is taken; with ATR 400 the move is < 0.25 ATR, no plan direction exists yet → no entry (without the flag it would enter)
        CHECK(run_entry("vwap", true, true, 100.0).size() == 1, "mom_dir + need_plan: plan direction LONG from the 09:50 check → the VWAP entry is taken");
        CHECK(run_entry("vwap", true, true, 400.0).empty(), "mom_dir + need_plan: no plan direction yet → no entry");
        CHECK(run_entry("vwap", true, false, 400.0).size() == 1, "mom_dir without need_plan: the same bar enters");
    }
    // ── late strong open (2026-10-15): re-check later only on days the main decision gave no direction ──
    {
        TrendConfig tc; tc.mode = "opening_drive"; tc.tf_min = 1; tc.drive_minutes = 4; tc.drive_min_atr = 0.2;
        tc.drive_day_atr = true; tc.drive_market = true; tc.drive_entry_from = 930; tc.drive_entry_to = 935;
        tc.drive_stop_atr = 0.25;
        tc.drive_late_count = 2; tc.drive_late_minutes = 8; tc.drive_late_step = 2; tc.drive_late_min_atr = 0.3;   // checks 09:38, 09:40 at ±30
        auto run = [&](bool late_only, const std::vector<double>& path, double& sd) {
            TrendConfig t = tc; t.drive_late_only = late_only;
            TrendStrategy s(t, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0);
            feed_path(s, path, 9, 30);
            sd = s.take_stop_dist();
            return out;
        };
        double sd = 0.0;
        // quiet at 09:34 (+5 < 20), +25 at 09:38 (< 30), +35 at 09:40 → late BUY
        const std::vector<double> late_up = {20000, 20002, 20003, 20004, 20005, 20010, 20015, 20020, 20025, 20030, 20035, 20036, 20037, 20038};
        auto a = run(false, late_up, sd);
        CHECK(a.size() == 1 && a[0].sig == OrbSignal::BUY && a[0].why == "drive_late_long", "late SO: BUY at the first late check past 0.3 ATR");
        CHECK(std::fabs(sd - 25.0) < 1e-9, "late SO: stop distance = drive_stop_atr × day ATR");
        auto dn = run(false, {20000, 19998, 19997, 19996, 19995, 19990, 19980, 19972, 19965, 19960, 19955, 19950}, sd);
        CHECK(dn.size() == 1 && dn[0].sig == OrbSignal::SELL && dn[0].why == "drive_late_short", "late SO: SELL on a late down move (09:38 −35)");
        // main decision fires (+30 at 09:34) → no late trade even though the move keeps going
        auto main_day = run(false, {20000, 20010, 20020, 20025, 20030, 20040, 20050, 20060, 20070, 20080, 20090, 20100}, sd);
        CHECK(main_day.size() == 1 && main_day[0].why == "drive_market_long", "late SO: main-decision days take only the main trade");
        // late moves never reach 0.3 ATR → nothing
        auto quiet = run(false, {20000, 20002, 20003, 20004, 20005, 20010, 20012, 20015, 20020, 20022, 20025, 20026, 20080}, sd);
        CHECK(quiet.empty(), "late SO: no trade when no late check passes (moves after the last check ignored)");
        // drive_flow_agree (2026-10-17): the late BUY needs buyers ahead in the RTH cumulative delta
        {
            TrendConfig t = tc; t.drive_flow_agree = true;
            auto run_flow = [&](bool buyers) {
                TrendStrategy s(t, risk_cfg()); std::vector<Rec> out;
                s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
                s.reset_session(); s.set_day_atr(100.0);
                for (size_t i = 0; i < late_up.size(); ++i) {
                    const int total = 9 * 60 + 30 + (int)i;
                    for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(total / 60, total % 60, k * 10), late_up[i] + (k % 2 ? 0.25 : -0.25), 1, buyers ? k < 5 : k < 1});
                }
                return out;
            };
            auto fb = run_flow(true);
            CHECK(fb.size() == 1 && fb[0].sig == OrbSignal::BUY, "cascade + flow: buyers ahead → the late BUY is taken");
            CHECK(run_flow(false).empty(), "cascade + flow: sellers ahead while price rises → no BUY");
        }
        // late_only: the main decision is a skip test — never traded
        auto lo_main = run(true, {20000, 20010, 20020, 20025, 20030, 20040, 20050, 20060, 20070, 20080, 20090, 20100}, sd);
        CHECK(lo_main.empty(), "late_only: main-decision day → no trade at all");
        auto lo_late = run(true, late_up, sd);
        CHECK(lo_late.size() == 1 && lo_late[0].why == "drive_late_long", "late_only: quiet main → late trade");
        // off by default: the plain drive_market behaviour is unchanged on a quiet main day
        TrendConfig off = tc; off.drive_late_count = 0; TrendStrategy s0(off, risk_cfg()); int n0 = 0;
        s0.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n0; }); s0.reset_session(); s0.set_day_atr(100.0);
        feed_path(s0, late_up, 9, 30);
        CHECK(n0 == 0, "late SO off: quiet main day → no trade (unchanged)");
        // every-day cascade: drive_late_last_min_atr 0 → the LAST late check follows any move; earlier checks keep 0.3
        auto cascade = [&](const std::vector<double>& path, std::vector<Rec>& out) {
            TrendConfig t = tc; t.drive_late_last_min_atr = 0.0;
            TrendStrategy s(t, risk_cfg());
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0);
            feed_path(s, path, 9, 30);
            return s.take_stop_dist();
        };
        const std::vector<double> quiet_up = {20000, 20002, 20003, 20004, 20005, 20010, 20012, 20015, 20020, 20022, 20025, 20026};
        std::vector<Rec> c1; const double csd = cascade(quiet_up, c1);
        CHECK(c1.size() == 1 && c1[0].sig == OrbSignal::BUY && c1[0].why == "drive_late_long" && std::fabs(c1[0].px - 20022.25) < 1e-9,
              "cascade: last check (09:40, +22.5 < 0.3 ATR) follows any move; the 09:38 check (+15.5) still needs 0.3 ATR");
        CHECK(std::fabs(csd - 25.0) < 1e-9, "cascade: last-check trade keeps drive_stop_atr × day ATR");
        std::vector<Rec> c2; cascade({20000, 19999, 19998, 19997, 19996, 19994, 19992, 19990, 19988, 19987, 19986, 19985}, c2);
        CHECK(c2.size() == 1 && c2[0].sig == OrbSignal::SELL, "cascade: small down move at the last check → SELL");
        std::vector<Rec> c3; cascade({20000, 20001, 19999, 20002, 20001, 20003, 20001, 20002, 20001, 19999.5, 20000, 20004}, c3);   // 09:40 check: close 19999.75 = open
        CHECK(c3.empty(), "cascade: price exactly at the open at the last check → no trade");
        std::vector<Rec> c4; cascade({20000, 20010, 20020, 20025, 20030, 20040, 20050, 20060, 20070, 20080, 20090, 20100}, c4);
        CHECK(c4.size() == 1 && c4[0].why == "drive_market_long", "cascade: main-decision days still take only the main trade");
        // cascade context filters (2026-10-16, paper only): drive_gap_agree / drive_prev_extreme. Day 1 sets the prior
        // RTH day, day 2 runs the cascade; checks at 09:34 (main), 09:38, 09:40 (last, any move).
        auto ctx_run = [&](double gap_agree, double prev_ext, const std::vector<double>& day1, const std::vector<double>& day2) {
            TrendConfig t = tc; t.drive_late_last_min_atr = 0.0; t.drive_gap_agree = gap_agree; t.drive_prev_extreme = prev_ext;
            TrendStrategy s(t, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0);
            if (!day1.empty()) { feed_path(s, day1, 9, 30); close_rth(s, day1.back()); s.reset_session(); }
            const int64_t day = 86400LL * 1'000'000LL;
            for (size_t i = 0; i < day2.size(); ++i) {
                const int tot = 9 * 60 + 30 + (int)i;
                for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(tot / 60, tot % 60, k * 10) + day, day2[i] + (k % 2 ? 0.25 : -0.25), 1, k % 2 == 0});
            }
            return out;
        };
        const std::vector<double> d2_up = {20000, 20010, 20020, 20025, 20030, 20040, 20050, 20060, 20070, 20080, 20090, 20100};
        const std::vector<double> d1_low_close = {19950, 20050, 19980};     // prior close 19980.25 → day 2 gaps up ≈ +19.5
        const std::vector<double> d1_high_close = {19950, 19980, 20050};    // prior close at its high (IBS 1.0) → gaps down
        auto g1 = ctx_run(0.1, 0.0, d1_low_close, d2_up);
        CHECK(g1.size() == 1 && g1[0].why == "drive_market_long", "gap_agree: gap up ≥ 0.1 ATR + up drive → main BUY");
        CHECK(ctx_run(0.1, 0.0, d1_high_close, d2_up).empty(), "gap_agree: gap down against an up drive → no main and no late trade");
        CHECK(ctx_run(0.1, 0.0, {}, d2_up).empty(), "gap_agree: no prior day → no trade (fails closed)");
        CHECK(ctx_run(0.0, 0.0, d1_high_close, d2_up).size() == 1, "gap_agree off: the same day trades (unchanged)");
        // late checks stay armed: 09:38 long (+40) is against the gap, the 09:40 last check (down) agrees → SELL
        auto g2 = ctx_run(0.1, 0.0, d1_high_close, {20000, 20002, 20003, 20004, 20005, 20010, 20015, 20040, 20030, 19980, 19975, 19970});
        CHECK(g2.size() == 1 && g2[0].sig == OrbSignal::SELL && g2[0].why == "drive_late_short",
              "gap_agree: a blocked late check keeps the later checks armed");
        CHECK(ctx_run(0.0, 0.7, d1_high_close, d2_up).empty(), "prev_extreme: yesterday closed at its high → no long");
        auto p1 = ctx_run(0.0, 0.7, d1_high_close, {20000, 19999, 19998, 19997, 19996, 19994, 19992, 19990, 19988, 19987, 19986, 19985});
        CHECK(p1.size() == 1 && p1[0].sig == OrbSignal::SELL, "prev_extreme: a short after a high close still trades");
        CHECK(ctx_run(0.0, 0.7, d1_low_close, d2_up).size() == 1, "prev_extreme: a long after a low close (IBS 0.3) trades");
        // skip_fomc_day (2026-10-16): no entry on an FOMC decision day; other event days and normal days trade
        auto fomc_run = [&](bool skip, bool event, bool fomc) {
            TrendConfig t = tc; t.drive_late_last_min_atr = 0.0; t.skip_fomc_day = skip;
            TrendStrategy s(t, risk_cfg()); int n = 0;
            s.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n; });
            s.reset_session(); s.set_day_atr(100.0); s.set_event_day(event, fomc);
            feed_path(s, quiet_up, 9, 30);
            return n;
        };
        CHECK(fomc_run(true, true, true) == 0, "skip_fomc_day: FOMC decision day → no entry");
        CHECK(fomc_run(true, true, false) == 1, "skip_fomc_day: a non-FOMC event day still trades");
        CHECK(fomc_run(true, false, false) == 1, "skip_fomc_day: a normal day trades");
        CHECK(fomc_run(false, true, true) == 1, "skip_fomc_day off: FOMC day trades (default unchanged)");
    }
    // ── vprofile (2026-09-29): yesterday's value area, fade the touch toward the POC ──
    {
        TrendConfig tc; tc.mode = "vprofile"; tc.tf_min = 1; tc.vp_style = "fade"; tc.vp_tol_atr = 0.5; tc.vp_va_frac = 0.7;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        // day 1: a bell of volume over 19995..20005 (peak at 20000), light tails at 20030 / 19970
        auto bar = [&](int h, int m, double px, int64_t vol, int64_t day = 0) {
            for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(h, m, k * 15) + day, px + (k % 2 ? 0.25 : -0.25), vol / 4, k % 2 == 0});
        };
        for (int m = 0; m < 20; ++m) { const int off = (m % 11) - 5; bar(9, 30 + m, 20000.0 + off, 400 + (5 - std::abs(off)) * 200); }
        for (int m = 0; m < 5; ++m)  bar(9, 50 + m, 20030.0, 20);
        for (int m = 0; m < 5; ++m)  bar(9, 55 + m, 19970.0, 20);
        s.on_tick(OrbTick{at(16, 1), 20000.0, 1, true});                 // session end → profile finalised
        CHECK(s.vp_ready() && std::fabs(s.vp_poc() - 20000.0) < 1.6, "vprofile: POC at the heavy price");   // 1-pt bins: 19999.5 or 20000.5
        CHECK(s.vp_vah() > 20001.0 && s.vp_vah() < 20030.0 && s.vp_val() < 19999.0 && s.vp_val() > 19970.0, "vprofile: value area spans the bell and excludes the light tails");
        const double vah = s.vp_vah(), poc = s.vp_poc();
        s.reset_session();                                              // 18:00 rollover keeps the profile
        const int64_t day2 = 86400LL * 1'000'000LL;
        bar(9, 30, 20000.0, 100, day2); bar(9, 31, 20000.0, 100, day2);   // warm the ATR
        for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(9, 32, k * 15) + day2, k < 2 ? vah + 1.0 : vah - 2.0, 25, true});   // touches VAH, closes below
        bar(9, 33, vah - 2.0, 100, day2);                                // closes the 09:32 bar → SELL
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::SELL && out[0].why == "vp_fade_vah", "vprofile: fade the VAH touch");
        for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(9, 34, k * 15) + day2, poc - 1.0, 25, true});   // reaches the POC
        bar(9, 35, poc - 1.0, 100, day2);
        CHECK(out.size() == 2 && out[1].sig == OrbSignal::FLATTEN_EOD && out[1].why == "vp_target", "vprofile: flattens at the POC");
    }
    // ── hold (beta, 2026-09-29): in at 15:55, survives the 18:00 reset, out at 09:30 next day ──
    {
        TrendConfig tc; tc.mode = "hold"; tc.tf_min = 1; tc.hold_entry_hhmm = 1555; tc.win_start = 1555; tc.win_end = 930;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        feed_path(s, std::vector<double>(3, 20000.0), 15, 53);            // 15:53–15:55 → the 15:55 bar closes at 15:56
        feed_path(s, std::vector<double>(2, 20001.0), 15, 56);
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY && out[0].why == "hold_long", "hold: one BUY at the entry time");
        s.check_eod(20, 0);                                                // overnight: not the window end
        CHECK(out.size() == 1, "hold: no flatten during the night");
        s.reset_session();                                                 // 18:00 rollover keeps the position
        CHECK(s.session().in_position, "hold: position survives the session reset");
        s.check_eod(9, 30);
        CHECK(out.size() == 2 && out[1].sig == OrbSignal::FLATTEN_EOD && out[1].why == "session_end", "hold: flattened at the window end next morning");
        // filters: turn-of-month blocks mid-month; pre-event needs the host flag; up-day needs the session up
        TrendConfig tm = tc; tm.hold_tom = true; TrendStrategy s2(tm, risk_cfg()); int n2 = 0;
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n2; }); s2.reset_session();
        feed_path(s2, std::vector<double>(5, 20000.0), 15, 53);          // 2025-04-30 in the test clock: day 30 → allowed
        CHECK(n2 == 1, "hold_tom: enters on the 30th");
        for (int dw : {3, 1}) {                                            // 2025-04-30 is a Wednesday (3)
            TrendConfig tw = tc; tw.hold_dow = dw; TrendStrategy sw(tw, risk_cfg()); int nw = 0;
            sw.set_signal_callback([&](OrbSignal, double, const std::string&) { ++nw; }); sw.reset_session();
            feed_path(sw, std::vector<double>(5, 20000.0), 15, 53);
            CHECK(nw == (dw == 3 ? 1 : 0), dw == 3 ? "hold_dow 3: enters on a Wednesday" : "hold_dow 1: silent on a Wednesday");
        }
        TrendConfig pe = tc; pe.hold_pre_event = true; TrendStrategy s3(pe, risk_cfg()); int n3 = 0;
        s3.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n3; }); s3.reset_session(); s3.set_event_next_day(false);
        feed_path(s3, std::vector<double>(5, 20000.0), 15, 53);
        CHECK(n3 == 0, "hold_pre_event: silent when tomorrow is not an event day");
        s3.reset_session(); s3.set_event_next_day(true);
        feed_path(s3, std::vector<double>(5, 20000.0), 15, 53);
        CHECK(n3 == 1, "hold_pre_event: enters the day before an event");
    }
    // ── hold_trend_fade + noise_momentum (2026-10-15, book research BK1) ──
    {
        constexpr int64_t DAY = 86400LL * 1'000'000LL;
        auto day_path = [](TrendStrategy& s, int64_t off, double open, double close) {   // 09:30–16:00, open → close
            for (int m = 0; m <= 390; ++m) {
                const int tm = 9 * 60 + 30 + m; const double p = open + (close - open) * m / 390.0;
                for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(tm / 60, tm % 60, k * 15) + off, p, 1, k % 2 == 0});
            }
        };
        auto path_at = [](TrendStrategy& s, int64_t off, const std::vector<double>& per_min) {    // from 09:30, one price per minute
            for (size_t m = 0; m < per_min.size(); ++m) {
                const int tm = 9 * 60 + 30 + (int)m;
                for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(tm / 60, tm % 60, k * 15) + off, per_min[m], 1, k % 2 == 0});
            }
        };
        TrendConfig tc; tc.mode = "hold"; tc.tf_min = 1; tc.hold_entry_hhmm = 930; tc.win_start = 930; tc.win_end = 1555;
        tc.hold_trend_fade = true;
        auto fade_run = [&](double open, double close) {
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0);
            day_path(s, 0, open, close); s.check_eod(15, 55); s.reset_session(); out.clear();
            path_at(s, DAY, std::vector<double>(6, close));
            return out;
        };
        auto up = fade_run(20000.0, 20200.0);                  // range 2 ATR, body 2 ATR, closes at the high
        CHECK(up.size() == 1 && up[0].sig == OrbSignal::SELL && up[0].why == "trend_fade_short", "hold_trend_fade: sells the open after an up trend day");
        auto dn = fade_run(20000.0, 19800.0);
        CHECK(dn.size() == 1 && dn[0].sig == OrbSignal::BUY && dn[0].why == "trend_fade_long", "hold_trend_fade: buys the open after a down trend day");
        auto small = fade_run(20000.0, 20120.0);               // 1.2 ATR range < 1.8
        CHECK(small.empty(), "hold_trend_fade: a 1.2 ATR day is not a trend day");
        TrendStrategy cold(tc, risk_cfg()); int nc = 0;
        cold.set_signal_callback([&](OrbSignal, double, const std::string&) { ++nc; });
        cold.reset_session(); cold.set_day_atr(100.0); path_at(cold, 0, std::vector<double>(6, 20000.0));
        CHECK(nc == 0 && cold.prev_trend_day_dir() == 0, "hold_trend_fade: no prior session → no entry");

        TrendConfig nm; nm.mode = "noise_momentum"; nm.tf_min = 1; nm.nm_days = 3; nm.nm_check_min = 30;
        nm.win_start = 930; nm.win_end = 1555;
        TrendStrategy s(nm, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session(); s.set_day_atr(100.0);
        std::vector<double> burst(31, 20010.0); for (int m = 5; m < 31; ++m) burst[m] = 20100.0;   // +90 by 09:35, held
        int64_t off = 0;
        for (int d = 0; d < 3; ++d, off += DAY) {               // quiet days: |close/open − 1| ≤ 0.0005
            day_path(s, off, 20000.0, 20010.0); s.check_eod(15, 55); s.reset_session(); out.clear();
        }
        {   // only two sessions of history → the same burst stays silent
            TrendStrategy y(nm, risk_cfg()); int ny = 0;
            y.set_signal_callback([&](OrbSignal, double, const std::string&) { ++ny; });
            y.reset_session(); y.set_day_atr(100.0);
            for (int d = 0; d < 2; ++d) { day_path(y, d * DAY, 20000.0, 20010.0); y.check_eod(15, 55); y.reset_session(); }
            path_at(y, 2 * DAY, burst);
            CHECK(ny == 0 && y.nm_history_days() == 2, "noise_momentum: silent while history < nm_days");
        }
        CHECK(s.nm_history_days() == 3, "noise_momentum: three sessions of history stored");
        CHECK(s.nm_sigma(29) > 0.0 && s.nm_sigma(29) < 0.001, "noise_momentum: sigma at 10:00 is the quiet days' move");
        std::vector<double> today = burst;                     // 10:00 check closes at 20100 > upper band ≈ 20011
        for (int m = 31; m < 61; ++m) today.push_back(19950.0); // back under the open → the 10:30 check exits
        today.push_back(19950.0);
        path_at(s, off, today);
        CHECK(!out.empty() && out[0].sig == OrbSignal::BUY && out[0].why == "noise_long", "noise_momentum: long when the 10:00 close is above the upper band");
        CHECK(out.size() >= 2 && out[1].sig == OrbSignal::FLATTEN_EOD && out[1].why == "noise_exit_long", "noise_momentum: exits at the 10:30 check below max(band, VWAP)");
    }
    // ── hold fear-day filters + dip entry (2026-10-11): prior RTH body / range in prior-day ATR units ──
    {
        constexpr int64_t DAY = 86400LL * 1'000'000LL;
        auto day_path = [](TrendStrategy& s, int64_t off, double open, double close) {   // 09:30–16:00, open → close
            for (int m = 0; m <= 390; ++m) {
                const int tm = 9 * 60 + 30 + m; const double p = open + (close - open) * m / 390.0;
                for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(tm / 60, tm % 60, k * 15) + off, p, 1, k % 2 == 0});
            }
        };
        TrendConfig tc; tc.mode = "hold"; tc.tf_min = 1; tc.hold_entry_hhmm = 930; tc.win_start = 930; tc.win_end = 1555;
        tc.hold_prev_body_max = -1.0;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session(); s.set_day_atr(100.0);
        feed_path(s, std::vector<double>(6, 20000.0), 9, 30);
        CHECK(out.empty(), "hold_prev_body_max: no prior day yet → no entry");
        s.check_eod(15, 55); s.reset_session(); out.clear();
        day_path(s, 0, 20000.0, 19950.0); s.check_eod(15, 55); s.reset_session(); out.clear();          // −0.5 ATR day
        feed_path(s, std::vector<double>(6, 19950.0), 9, 30);
        CHECK(out.empty(), "hold_prev_body_max: a −0.5 ATR prior day is not a fear day");
        s.check_eod(15, 55); s.reset_session(); out.clear();
        TrendStrategy s2(tc, risk_cfg()); std::vector<Rec> o2;
        s2.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { o2.push_back({g, p, w}); });
        s2.reset_session(); s2.set_day_atr(100.0);
        day_path(s2, 0, 20000.0, 19880.0); s2.check_eod(15, 55); s2.reset_session(); o2.clear();       // −1.2 ATR day
        feed_path(s2, std::vector<double>(6, 19880.0), 9, 30);
        CHECK(o2.size() == 1 && o2[0].sig == OrbSignal::BUY && o2[0].why == "hold_long", "hold_prev_body_max: buys the open after a −1.2 ATR day");
        // range filter: a 1.2 ATR down day fails range ≥ 1.5
        TrendConfig tr = tc; tr.hold_prev_body_max = 0.0; tr.hold_prev_range_min = 1.5; tr.hold_prev_down = true;
        TrendStrategy s3(tr, risk_cfg()); int n3 = 0;
        s3.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n3; });
        s3.reset_session(); s3.set_day_atr(100.0);
        day_path(s3, 0, 20000.0, 19880.0); s3.check_eod(15, 55); s3.reset_session();
        feed_path(s3, std::vector<double>(6, 19880.0), 9, 30);
        CHECK(n3 == 0, "hold_prev_range_min: range 1.2 ATR < 1.5 → no entry");
        // dip entry: after a fear day, waits for open − 0.5 ATR, then buys once
        TrendConfig td = tc; td.hold_dip_atr = 0.5; td.hold_dip_until = 1200;
        TrendStrategy s4(td, risk_cfg()); std::vector<Rec> o4;
        s4.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { o4.push_back({g, p, w}); });
        s4.reset_session(); s4.set_day_atr(100.0);
        day_path(s4, 0, 20000.0, 19880.0); s4.check_eod(15, 55); s4.reset_session(); o4.clear();
        feed_path(s4, {19880, 19870, 19860, 19850, 19845}, 9, 30);           // −35 from the open: not yet
        CHECK(o4.empty(), "hold_dip_atr: no entry before the dip level");
        feed_path(s4, {19828, 19820, 19825, 19815}, 9, 35);                  // −52 → buy on that bar's close
        CHECK(o4.size() == 1 && o4[0].sig == OrbSignal::BUY && o4[0].why == "hold_dip_long", "hold_dip_atr: buys once at open − 0.5 ATR");
        // hold_combo3: one unit per daily signal on (weak close & VIX ≥ 20, body ≤ −1 ATR, range ≥ 1.5 ATR & down)
        auto combo = [&](double open, double close, double vix, bool vix_known, std::vector<Rec>& o, bool stack = true) {
            TrendConfig c3; c3.mode = "hold"; c3.tf_min = 1; c3.hold_entry_hhmm = 930; c3.win_start = 930; c3.win_end = 1555;
            c3.hold_combo3 = true; c3.combo_stack = stack;
            auto s = std::make_unique<TrendStrategy>(c3, risk_cfg());
            s->set_signal_callback([&](OrbSignal g, double p, const std::string& w) { o.push_back({g, p, w}); });
            s->reset_session(); s->set_day_atr(100.0);
            day_path(*s, 0, open, close); s->check_eod(15, 55); s->reset_session(); o.clear();   // linear day: IBS 0 when down
            s->set_vix(vix, 0.0, 0.0, vix_known);
            feed_path(*s, std::vector<double>(6, close), 9, 30);
            return s->last_units();
        };
        { std::vector<Rec> o; const int u = combo(20000.0, 19880.0, 0.0, false, o);
          CHECK(o.size() == 1 && o[0].why == "hold_combo3" && u == 1, "hold_combo3: −1.2 ATR day, no VIX → 1 unit (big down)"); }
        { std::vector<Rec> o; const int u = combo(20000.0, 19880.0, 25.0, true, o);
          CHECK(o.size() == 1 && u == 2, "hold_combo3: −1.2 ATR day closing on its low, VIX 25 → 2 units"); }
        { std::vector<Rec> o; combo(20000.0, 19950.0, 15.0, true, o);
          CHECK(o.empty(), "hold_combo3: −0.5 ATR day, VIX 15 → no signal, no entry"); }
        { std::vector<Rec> o; const int u = combo(20000.0, 19880.0, 25.0, true, o, false);
          CHECK(o.size() == 1 && u == 0, "hold_combo3 combo_stack=false: 2 signals → entry at the config qty (units 0)"); }
        { std::vector<Rec> o; combo(20000.0, 19950.0, 15.0, true, o, false);
          CHECK(o.empty(), "hold_combo3 combo_stack=false: no signal → still no entry"); }
        // CME holiday / early close (calendar): a 15:55 flatten must not open on a day the market shuts earlier
        CHECK(market_close_et_min("holiday", "") == 0, "calendar: holiday → closed all day");
        CHECK(market_close_et_min("early_close", "12:15") == 13 * 60 + 15, "calendar: early close 12:15 CT → 13:15 ET");
        CHECK(market_close_et_min("early_close", "") == 0, "calendar: early close without a time → treated as closed");
        CHECK(market_close_et_min("fomc", "") == -1, "calendar: other kinds → normal day");
        CHECK(market_closes_before_flatten(13 * 60 + 15, 15 * 60 + 55), "calendar: 13:15 close blocks a 15:55 flatten");
        CHECK(market_closes_before_flatten(0, 15 * 60 + 55), "calendar: holiday blocks entries");
        CHECK(!market_closes_before_flatten(13 * 60 + 15, 10 * 60 + 30), "calendar: 13:15 close does not block a 10:30 flatten");
        CHECK(!market_closes_before_flatten(-1, 15 * 60 + 55), "calendar: normal day does not block");
        { std::vector<Rec> o; const int u = combo(20000.0, 19950.0, 22.0, true, o);
          CHECK(o.size() == 1 && u == 1, "hold_combo3: weak close with VIX 22 → 1 unit"); }
        { std::vector<Rec> o; combo(20000.0, 20050.0, 30.0, true, o);
          CHECK(o.empty(), "hold_combo3: up day closing on its high → no entry even with VIX 30"); }
        (void)DAY;
    }
    // ── multi (2026-11-02): pair (path_dir) + cascade (opening_drive) + weak-day (hold) in ONE engine, one position at a time ──
    {
        const std::string J = R"({ "mode": "multi", "tf_min": 1, "win_start": 930, "win_end": 1555, "modes": "hold, path_dir,opening_drive",
            "multi_qty_eval_path_dir": 4, "multi_qty_eval_opening_drive": 2, "multi_qty_eval_hold": 2,
            "multi_qty_funded_path_dir": 2, "multi_tp_r_path_dir": 1, "multi_tp_r_opening_drive": 3, "multi_tp_r_hold": 0, "multi_stop_hold": 1000,
            "pd_source": "both", "pd_at": 1000, "pd_min_eff": 0.55, "pd_stop_atr": 0.25, "hold_entry_hhmm": 930, "hold_prev_ibs_max": 0.3, "hold_vix_min": 20 })";
        TrendConfig mc = TrendConfig::from_json_string(J);
        CHECK(mc.multi_modes.size() == 3 && mc.multi_modes[0] == "hold" && mc.multi_modes[1] == "path_dir" && mc.multi_qty("path_dir") == 4
              && mc.multi_qty("hold") == 2 && mc.multi_error().empty(), "multi: parses the mode list (trimmed, in order) and the eval sizes");
        TrendConfig mf = TrendConfig::from_json_string(J + "");
        mf.multi_phase = "funded";
        CHECK(mf.multi_qty("path_dir") == 2 && mf.multi_qty("hold") == 0 && mf.multi_qty("opening_drive") == 0, "multi: funded phase sizes (0 = off)");
        { TrendConfig e = mc; e.multi_stop["hold"] = 0; CHECK(!e.multi_error().empty(), "multi: hold without multi_stop_hold is refused"); }
        { TrendConfig e = mc; e.tf_min = 5; CHECK(!e.multi_error().empty(), "multi: tf_min other than 1 is refused"); }
        { TrendConfig e = mc; e.multi_modes.push_back("flag5"); CHECK(!e.multi_error().empty(), "multi: a mode outside path_dir/opening_drive/hold/gap_or_retest is refused"); }
        { TrendConfig e = mc; e.multi_phase = "live"; CHECK(!e.multi_error().empty(), "multi: an unknown phase is refused"); }
        constexpr int64_t DAY = 86400LL * 1'000'000LL;
        struct Got { OrbSignal sig; std::string why; int units; double stop; double tpr; };
        // day 1: a weak close (IBS 0.1); day 2: VIX 25, opens 20000 (+0.8 ATR gap over 19920), runs straight up 1 pt / minute
        auto run_multi = [&](const std::string& phase, std::vector<Got>& got) {
            TrendConfig tc = mc; tc.multi_phase = phase;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 3;
            TrendStrategy s(tc, rc);
            s.set_signal_callback([&](OrbSignal g, double, const std::string& w) {
                if (g == OrbSignal::BUY || g == OrbSignal::SELL) got.push_back({g, w, s.last_units(), s.take_stop_dist(), s.take_tp_r()}); });
            s.reset_session(); s.set_day_atr(100.0);
            for (int m = 0; m <= 390; ++m) { const int tm = 9 * 60 + 30 + m; double p = 20000 + (19920 - 20000) * m / 390.0;
                if (m == 100) p = 20100; else if (m == 200) p = 19900;
                for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(tm / 60, tm % 60, k * 15), p, 1, k % 2 == 0}); }
            s.check_eod(15, 55); s.reset_session(); s.set_day_atr(100.0); s.set_vix(25.0, 0.0, 0.9, true);
            std::vector<double> up; for (int i = 0; i < 60; ++i) up.push_back(20000 + 1.0 * (i + 1));
            for (size_t i = 0; i < up.size(); ++i) { const int tm = 9 * 60 + 30 + (int)i;
                for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(tm / 60, tm % 60, k * 15) + DAY, up[i], 1, true}); }
            return s.pos_mode();
        };
        { std::vector<Got> g; const std::string pm = run_multi("eval", g);
          CHECK(g.size() == 1 && g[0].sig == OrbSignal::BUY && pm == "hold" && g[0].units == 2 && std::fabs(g[0].stop - 1000.0) < 1e-9 && g[0].tpr == 0.0,
                "multi eval: the weak-day hold enters at 09:30 (2 contracts, stop 1000 pts, no target) and blocks the 10:00 pair (one position at a time)"); }
        // regression (2026-11-02 end-to-end replay, 2020-02-25/26): a day the hold position blocks the cascade's 09:50 entry must not
        // leave the cascade's stop distance behind for the NEXT day's hold entry (it took a 29-pt stop instead of multi_stop_hold)
        {
            TrendConfig tc = mc; tc.drive_market = true; tc.drive_day_atr = true; tc.drive_minutes = 20; tc.drive_min_atr = 0.2;
            tc.drive_entry_from = 950; tc.drive_entry_to = 955; tc.drive_stop_atr = 0.25;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 3;
            TrendStrategy s(tc, rc); std::vector<Got> g;
            s.set_signal_callback([&](OrbSignal sg, double, const std::string& w) {
                if (sg == OrbSignal::BUY || sg == OrbSignal::SELL) g.push_back({sg, w, s.last_units(), s.take_stop_dist(), s.take_tp_r()}); });
            auto falling_day = [&](int64_t off) {       // opens 20000, falls 1.5 pt / minute (−30 by 09:50 = 0.3 ATR) to close near its low (IBS ≈ 0)
                for (int m = 0; m <= 390; ++m) { const int tm = 9 * 60 + 30 + m; const double p = 20000 - 1.5 * m;
                    for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(tm / 60, tm % 60, k * 15) + off, p, 1, false}); }
                s.check_eod(15, 55);
                if (!g.empty() && g.back().sig == OrbSignal::BUY) s.notify_trade_filled(OrbSignal::SELL, "eod", 0.0);
                s.reset_session(); s.set_day_atr(100.0); s.set_vix(25.0, 0.0, 0.9, true); };
            s.reset_session(); s.set_day_atr(100.0);
            falling_day(0);                    // day 0: sets up a weak close
            falling_day(DAY);                  // day 1: hold enters 09:30; at 09:50 the cascade wants SHORT but is blocked
            falling_day(2 * DAY);              // day 2: hold again
            bool ok = !g.empty(); for (auto& x : g) if (x.why.rfind("hold", 0) == 0 && std::fabs(x.stop - 1000.0) > 1e-9) ok = false;
            CHECK(ok && g.size() >= 2, "multi: every hold entry carries multi_stop_hold even after a day the cascade computed a stop it could not use");
        }
        { std::vector<Got> g; const std::string pm = run_multi("funded", g);
          CHECK(g.size() == 1 && g[0].why == "path_dir_long" && pm == "path_dir" && g[0].units == 2 && std::fabs(g[0].stop - 25.0) < 1e-9 && g[0].tpr == 1.0,
                "multi funded: weak-day off → the 10:00 pair takes the gap-side long (2 contracts, stop 0.25 ATR, 1R target)"); }
    }
    // ── multi + gap_or_retest (2026-11-02, funded phase): 5-minute bars built inside multi from the 1-minute stream ──
    {
        constexpr int64_t DAY = 86400LL * 1'000'000LL;
        const std::string J = R"({ "mode": "multi", "tf_min": 1, "win_start": 930, "win_end": 1555, "modes": "path_dir,gap_or_retest",
            "multi_qty_eval_path_dir": 4, "multi_qty_funded_gap_or_retest": 2, "multi_tp_r_path_dir": 1, "multi_tp_r_gap_or_retest": 0.75,
            "pd_source": "both", "pd_at": 1000, "pd_min_eff": 0.55, "pd_stop_atr": 0.25, "lf_stop_atr": 0.35, "gr_skip_rollwin": true })";
        const TrendConfig mc = TrendConfig::from_json_string(J);
        CHECK(mc.multi_error().empty() && mc.gr_skip_rollwin && mc.multi_tp_r_for("gap_or_retest") == 0.75,
              "multi: gap_or_retest is an allowed mode; gr_skip_rollwin and its 0.75R target parse");
        { TrendConfig e = mc; e.conv_size = true; CHECK(!e.multi_error().empty(), "multi: gap_or_retest with conv_size is refused (runs as researched)"); }
        struct Got { OrbSignal sig; double px; std::string why; int units; double stop; double tpr; };
        auto b1 = [&](TrendStrategy& s, int64_t off, int h, int m, double o, double hi, double lo, double c) {
            const double path[4] = {o, hi, lo, c};
            for (int k = 0; k < 8; ++k) s.on_tick(OrbTick{at(h, m, k * 7) + off, path[std::min(3, k / 2)], 10, k % 2 == 0}); };
        // the run_gr day: yesterday closed 20000, opens 20030 (+0.3 ATR), opening range 20025-20040, the 09:45-09:49 bar dips to 20038
        // and closes 20045 → LONG at that bar's close. day0 = days after 2025-04-30 (41 = 2025-06-10, inside the June roll window)
        auto run = [&](const std::string& phase, int day0, std::vector<Got>& got, bool skip_roll = true, double atr_ref = 0.0) {
            TrendConfig tc = mc; tc.multi_phase = phase; tc.gr_skip_rollwin = skip_roll; tc.multi_atr_ref = atr_ref;
            TrendStrategy s(tc, risk_cfg());
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) {
                if (g == OrbSignal::BUY || g == OrbSignal::SELL) got.push_back({g, p, w, s.last_units(), s.take_stop_dist(), s.take_tp_r()}); });
            const int64_t y = (day0 - 1) * DAY, d = day0 * DAY;
            s.reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) b1(s, y, mm / 60, mm % 60, 20000, 20001, 19999, 20000);
            s.reset_session(); s.set_day_atr(100.0);
            for (int mm = 0; mm < 15; ++mm) b1(s, d, 9, 30 + mm, 20030, mm == 7 ? 20040 : 20031, mm == 3 ? 20025 : 20029, 20030);
            for (int mm = 0; mm < 5; ++mm) b1(s, d, 9, 45 + mm, 20041, 20046, mm == 2 ? 20038 : 20041, mm == 4 ? 20045 : 20042);
            for (int mm = 50; mm < 56; ++mm) b1(s, d, 9, mm, 20045, 20046, 20044, 20045);
        };
        { std::vector<Got> g; run("funded", 0, g);
          CHECK(g.size() == 1 && g[0].why == "gap_or_retest_long" && g[0].units == 2 && std::fabs(g[0].stop - 35.0) < 1e-9 && g[0].tpr == 0.75
                && std::fabs(g[0].px - 20045.0) < 1e-9,
                "multi funded: the gap retest on 5-minute bars built from 1-minute bars → LONG at the 09:45 bar's close, 2 contracts, stop 0.35 ATR, 0.75R"); }
        { std::vector<Got> g; run("eval", 0, g);
          CHECK(g.empty(), "multi eval: gap_or_retest has size 0 there → no retest entry (and the 10:00 pair has not fired by 09:55)"); }
        { std::vector<Got> g; run("funded", 41, g);
          CHECK(g.empty(), "multi funded: gr_skip_rollwin → no gap retest inside the quarterly roll window (2025-06-10)"); }
        { std::vector<Got> g; run("funded", 41, g, false);
          CHECK(g.size() == 1 && g[0].why == "gap_or_retest_long", "multi funded: the same roll-window day trades when gr_skip_rollwin is off"); }
        // volatility sizing (multi_atr_ref): size × ref / day ATR, nearest contract, ≥ 1; 0 = fixed contracts
        {
            TrendConfig v = mc; v.multi_phase = "funded";
            CHECK(v.multi_units("gap_or_retest", 300.0) == 2, "multi_atr_ref 0 → fixed contracts whatever the ATR");
            v.multi_atr_ref = 300.0;
            CHECK(v.multi_units("gap_or_retest", 300.0) == 2 && v.multi_units("gap_or_retest", 600.0) == 1 && v.multi_units("gap_or_retest", 150.0) == 4
                  && v.multi_units("gap_or_retest", 240.0) == 3 && v.multi_units("gap_or_retest", 2400.0) == 1 && v.multi_units("path_dir", 300.0) == 0,
                  "multi_atr_ref 300: 2 contracts at ATR 300, 1 at 600, 4 at 150, 3 at 240 (2.5 rounds up), never below 1, a size-0 mode stays 0");
            CHECK(TrendConfig::from_json_string(R"({ "mode": "multi", "tf_min": 1, "modes": "path_dir", "multi_qty_eval_path_dir": 4, "multi_atr_ref": 307 })").multi_atr_ref == 307.0,
                  "multi_atr_ref parses");
            TrendConfig bad = mc; bad.multi_atr_ref = -1; CHECK(!bad.multi_error().empty(), "multi: a negative multi_atr_ref is refused");
        }
        { std::vector<Got> g; run("funded", 0, g, true, 200.0);
          CHECK(g.size() == 1 && g[0].units == 4, "multi funded entry: 2 contracts at ref 200 on a day ATR of 100 → 4 contracts sent"); }
        { std::vector<Got> g; run("funded", 0, g, true, 50.0);
          CHECK(g.size() == 1 && g[0].units == 1, "multi funded entry: ref 50 on a day ATR of 100 → 1 contract sent"); }
    }
    // ── hold daily-context filters + multi-day exits (2026-10-11 sweep): IBS, streak, RSI(2), Donchian, hold_days ──
    {
        constexpr int64_t DAY = 86400LL * 1'000'000LL;
        // one RTH session open → close with the given high/low touched mid-day, then the 15:55 check + the 18:00 reset
        auto session = [](TrendStrategy& s, int64_t off, double open, double hi, double lo, double close) {
            auto tick = [&](int tm, double p) { for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(tm / 60, tm % 60, k * 15) + off, p, 1, k % 2 == 0}); };
            for (int m = 0; m <= 390; ++m) {
                const int tm = 9 * 60 + 30 + m;
                double p = open + (close - open) * m / 390.0;
                if (m == 100) p = hi; else if (m == 200) p = lo;
                tick(tm, p);
            }
        };
        auto make = [](TrendConfig tc, std::vector<Rec>& out) {
            auto s = std::make_unique<TrendStrategy>(tc, risk_cfg());
            s->set_signal_callback([&out](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s->reset_session(); s->set_day_atr(100.0); return s;
        };
        TrendConfig base; base.mode = "hold"; base.tf_min = 1; base.hold_entry_hhmm = 930; base.win_start = 930; base.win_end = 1555;
        // 1. hold_prev_ibs_max: a close in the bottom 20 % of the range enters; a mid-range close does not
        {
            TrendConfig tc = base; tc.hold_prev_ibs_max = 0.2; std::vector<Rec> out; auto s = make(tc, out);
            session(*s, 0, 20000, 20100, 19900, 19920); s->check_eod(15, 55); s->reset_session(); out.clear();   // ibs 0.10
            feed_path(*s, std::vector<double>(6, 19920.0), 9, 30);
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY, "hold_prev_ibs_max: buys after a close at 10 % of the range");
            s->check_eod(15, 55); s->reset_session(); out.clear();
            session(*s, DAY, 19920, 20100, 19900, 20000); s->check_eod(15, 55); s->reset_session(); out.clear(); // ibs 0.50
            feed_path(*s, std::vector<double>(6, 20000.0), 9, 30);
            CHECK(out.empty(), "hold_prev_ibs_max: a mid-range close does not enter");
        }
        // 2. hold_down_streak: two lower closes in a row enter; an up close breaks the streak
        {
            TrendConfig tc = base; tc.hold_down_streak = 2; std::vector<Rec> out; auto s = make(tc, out);
            session(*s, 0, 20000, 20050, 19950, 20000); s->check_eod(15, 55); s->reset_session();
            session(*s, DAY, 20000, 20050, 19900, 19950); s->check_eod(15, 55); s->reset_session(); out.clear();   // 1 lower close
            feed_path(*s, std::vector<double>(6, 19950.0), 9, 30);
            CHECK(out.empty(), "hold_down_streak: one lower close is not a streak of two");
            std::vector<Rec> o2; auto s2 = make(tc, o2);                                                       // a fresh instance: 2 lower closes
            session(*s2, 0, 20000, 20050, 19950, 20000); s2->check_eod(15, 55); s2->reset_session();
            session(*s2, DAY, 20000, 20050, 19900, 19950); s2->check_eod(15, 55); s2->reset_session();
            session(*s2, 2 * DAY, 19950, 20000, 19850, 19900); s2->check_eod(15, 55); s2->reset_session(); o2.clear();
            feed_path(*s2, std::vector<double>(6, 19900.0), 9, 30);
            CHECK(o2.size() == 1 && o2[0].sig == OrbSignal::BUY, "hold_down_streak: buys after two consecutive lower closes");
        }
        // 3. hold_rsi2_max: three down closes → RSI(2) = 0 → entry; an up close lifts it above 20
        {
            TrendConfig tc = base; tc.hold_rsi2_max = 20.0; std::vector<Rec> out; auto s = make(tc, out);
            double c = 20000; for (int d = 0; d < 6; ++d) { session(*s, d * DAY, c, c + 20, c - 60, c - 50); s->check_eod(15, 55); s->reset_session(); c -= 50; }
            out.clear(); feed_path(*s, std::vector<double>(6, c), 9, 30);
            CHECK(out.empty(), "hold_rsi2_max: fewer than 10 closes of history never enters");
            close_rth(*s, c); s->check_eod(15, 55); s->reset_session();                                            // (that session counts as a close too)
            for (int d = 7; d < 10; ++d) { session(*s, d * DAY, c, c + 20, c - 60, c - 50); s->check_eod(15, 55); s->reset_session(); c -= 50; }
            out.clear(); feed_path(*s, std::vector<double>(6, c), 9, 30);                        // the 10th close is in: RSI(2) = 0
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY, "hold_rsi2_max: buys when RSI(2) of the closes is 0");
            s->check_eod(15, 55); s->notify_trade_filled(OrbSignal::FLATTEN_EOD, "session_end"); s->reset_session();
            session(*s, 11 * DAY, c, c + 120, c - 10, c + 100); s->check_eod(15, 55); s->reset_session(); out.clear();   // big up close
            feed_path(*s, std::vector<double>(6, c + 100), 9, 30);
            CHECK(out.empty(), "hold_rsi2_max: an up close lifts RSI(2) above the cap");
        }
        // 4. hold_donchian: a close above the highest of the previous 3 closes enters
        {
            TrendConfig tc = base; tc.hold_donchian = 3; std::vector<Rec> out; auto s = make(tc, out);
            const double cl[4] = {20000, 20050, 20020, 20100};
            for (int d = 0; d < 3; ++d) { session(*s, d * DAY, cl[d], cl[d] + 30, cl[d] - 30, cl[d]); s->check_eod(15, 55); s->reset_session(); }
            out.clear(); feed_path(*s, std::vector<double>(6, 20020.0), 9, 30);
            CHECK(out.empty(), "hold_donchian: 20020 is not above the prior 3 closes");
            s->check_eod(15, 55); s->reset_session();
            session(*s, 3 * DAY, 20020, 20120, 20000, cl[3]); s->check_eod(15, 55); s->reset_session(); out.clear();
            feed_path(*s, std::vector<double>(6, cl[3]), 9, 30);
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY, "hold_donchian: buys after a close above the prior 3 closes");
        }
        // 5. hold_days = 2: the first window end keeps the position, the second flattens it
        {
            TrendConfig tc = base; tc.hold_days = 2; std::vector<Rec> out; auto s = make(tc, out);
            feed_path(*s, std::vector<double>(6, 20000.0), 9, 30);
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY, "hold_days: enters at the clock time");
            out.clear(); s->check_eod(15, 55); s->check_eod(16, 30);
            CHECK(out.empty(), "hold_days=2: no FLATTEN_EOD at the first window end");
            s->reset_session();
            CHECK(s->session().in_position, "hold_days=2: the position survives the session reset");
            session(*s, DAY, 20000, 20050, 19950, 20010); s->check_eod(15, 55);
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::FLATTEN_EOD, "hold_days=2: FLATTEN_EOD at the second window end");
        }
        // 6. hold_exit_ibs_min: a strong close ends the hold early; a weak one runs to hold_days
        {
            TrendConfig tc = base; tc.hold_days = 5; tc.hold_exit_ibs_min = 0.6; std::vector<Rec> out; auto s = make(tc, out);
            session(*s, 0, 20000, 20100, 19900, 19920); s->check_eod(15, 55);                  // entry at 09:30, weak close (ibs 0.10)
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY, "hold_exit_ibs_min: weak session keeps the hold");
            s->reset_session(); out.clear();
            session(*s, DAY, 19920, 20100, 19900, 20080); s->check_eod(15, 55);                // ibs 0.90
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::FLATTEN_EOD, "hold_exit_ibs_min: a strong close flattens at that window end");
        }
        // 7. hold_exit_up_close: a close above the prior session's close ends the hold
        {
            TrendConfig tc = base; tc.hold_days = 5; tc.hold_exit_up_close = true; std::vector<Rec> out; auto s = make(tc, out);
            session(*s, 0, 20000, 20050, 19950, 20000); s->check_eod(15, 55); s->reset_session(); out.clear();   // prior close 20000
            session(*s, DAY, 20000, 20020, 19900, 19950); s->check_eod(15, 55);                 // entry 09:30; close 19950 < 20000 → keep
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY, "hold_exit_up_close: a lower close keeps the hold");
            s->reset_session(); out.clear();
            session(*s, 2 * DAY, 19950, 20100, 19940, 20060); s->check_eod(15, 55);            // 20060 > 19950 → exit
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::FLATTEN_EOD, "hold_exit_up_close: an up close flattens");
        }
        (void)DAY;
    }
    // ── hold VIX gates + hold_weak_any (2026-10-11): regime from set_vix, weakness filters under OR ──
    {
        constexpr int64_t DAY = 86400LL * 1'000'000LL;
        auto session = [](TrendStrategy& s, int64_t off, double open, double hi, double lo, double close) {
            auto tick = [&](int tm, double p) { for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(tm / 60, tm % 60, k * 15) + off, p, 1, k % 2 == 0}); };
            for (int m = 0; m <= 390; ++m) { const int tm = 9 * 60 + 30 + m; double p = open + (close - open) * m / 390.0; if (m == 100) p = hi; else if (m == 200) p = lo; tick(tm, p); }
        };
        auto make = [](TrendConfig tc, std::vector<Rec>& out) {
            auto s = std::make_unique<TrendStrategy>(tc, risk_cfg());
            s->set_signal_callback([&out](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s->reset_session(); s->set_day_atr(100.0); return s;
        };
        TrendConfig base; base.mode = "hold"; base.tf_min = 1; base.hold_entry_hhmm = 930; base.win_start = 930; base.win_end = 1555;
        // 1. VIX gate: no regime → no entry; VIX 15 → no entry; VIX 25 → entry
        {
            TrendConfig tc = base; tc.hold_vix_min = 20.0; std::vector<Rec> out; auto s = make(tc, out);
            feed_path(*s, std::vector<double>(6, 20000.0), 9, 30);
            CHECK(out.empty(), "hold_vix_min: unknown regime never enters");
            s->check_eod(15, 55); s->reset_session(); s->set_vix(15.0, 0.0, 0.3); out.clear();
            session(*s, DAY, 20000, 20050, 19950, 20000); s->check_eod(15, 55); s->reset_session(); out.clear();
            s->set_vix(15.0, 0.0, 0.3); feed_path(*s, std::vector<double>(6, 20000.0), 9, 30);
            CHECK(out.empty(), "hold_vix_min 20: VIX 15 blocks the entry");
            s->check_eod(15, 55); s->reset_session(); out.clear(); s->set_vix(25.0, 0.0, 0.8);
            feed_path(*s, std::vector<double>(6, 20000.0), 9, 30);
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY, "hold_vix_min 20: VIX 25 enters");
        }
        // 2. hold_vix_any: level 15 fails, but a +12 % rise passes under OR; under AND it does not
        {
            TrendConfig tc = base; tc.hold_vix_min = 20.0; tc.hold_vix_rise_min = 0.10; tc.hold_vix_any = true; std::vector<Rec> out; auto s = make(tc, out);
            s->set_vix(15.0, 0.12, 0.3); feed_path(*s, std::vector<double>(6, 20000.0), 9, 30);
            CHECK(out.size() == 1, "hold_vix_any: a rising VIX passes even below the level");
            TrendConfig ta = tc; ta.hold_vix_any = false; std::vector<Rec> o2; auto s2 = make(ta, o2);
            s2->set_vix(15.0, 0.12, 0.3); feed_path(*s2, std::vector<double>(6, 20000.0), 9, 30);
            CHECK(o2.empty(), "VIX gates under AND: level 15 blocks");
        }
        // 3. hold_weak_any: IBS fails (mid-range close) but RSI(2) is 0 after ten lower closes → enters; under AND it does not
        {
            TrendConfig tc = base; tc.hold_prev_ibs_max = 0.2; tc.hold_rsi2_max = 20.0; tc.hold_weak_any = true; std::vector<Rec> out; auto s = make(tc, out);
            double c = 20000; for (int d = 0; d < 10; ++d) { session(*s, d * DAY, c, c + 60, c - 100, c - 50); s->check_eod(15, 55); s->reset_session(); c -= 50; }   // closes at 31 % of the range (not weak by IBS), each lower
            out.clear(); feed_path(*s, std::vector<double>(6, c), 9, 30);
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY, "hold_weak_any: RSI(2)=0 enters although IBS is mid-range");
            TrendConfig ta = tc; ta.hold_weak_any = false; std::vector<Rec> o2; auto s2 = make(ta, o2);
            c = 20000; for (int d = 0; d < 10; ++d) { session(*s2, d * DAY, c, c + 60, c - 100, c - 50); s2->check_eod(15, 55); s2->reset_session(); c -= 50; }
            o2.clear(); feed_path(*s2, std::vector<double>(6, c), 9, 30);
            CHECK(o2.empty(), "weakness filters under AND: the mid-range IBS blocks");
        }
        // 4. hold_weak_any with the fear-body filter: a −1.2 ATR day enters even with IBS mid-range
        {
            TrendConfig tc = base; tc.hold_prev_ibs_max = 0.2; tc.hold_prev_body_max = -1.0; tc.hold_weak_any = true; std::vector<Rec> out; auto s = make(tc, out);
            session(*s, 0, 20000, 20010, 19800, 19880); s->check_eod(15, 55); s->reset_session(); out.clear();   // body −1.2 ATR, ibs 0.38
            feed_path(*s, std::vector<double>(6, 19880.0), 9, 30);
            CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY, "hold_weak_any: a fear day enters through the OR");
        }
        (void)DAY;
    }
    // ── generic VIX entry gate (2026-10-11): any mode, through can_enter ──
    {
        TrendConfig tc; tc.mode = "donchian"; tc.tf_min = 1; tc.donchian_n = 20; tc.vix_min = 20.0;
        TrendStrategy s(tc, risk_cfg()); int n = 0;
        s.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n; });
        s.reset_session();
        std::vector<double> path(26, 20000.0); for (int i = 22; i < 26; ++i) path[i] = 20010.0;   // the donchian test's own breakout path
        feed_path(s, path, 9, 30);
        CHECK(n == 0, "vix_min on donchian: no regime → the breakout is not taken");
        TrendStrategy s2(tc, risk_cfg()); int n2 = 0;
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n2; });
        s2.reset_session(); s2.set_vix(24.0, 0.05, 0.7); feed_path(s2, path, 9, 30);
        CHECK(n2 >= 1, "vix_min on donchian: VIX 24 lets the breakout through");
    }
    // ── conviction stack (2026-10-11): units from the prior close and the VIX fear state ──
    {
        auto session = [](TrendStrategy& s, int64_t off, double open, double hi, double lo, double close) {
            auto tick = [&](int tm, double p) { for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(tm / 60, tm % 60, k * 15) + off, p, 1, k % 2 == 0}); };
            for (int m = 0; m <= 390; ++m) { const int tm = 9 * 60 + 30 + m; double p = open + (close - open) * m / 390.0; if (m == 100) p = hi; else if (m == 200) p = lo; tick(tm, p); }
        };
        TrendConfig tc; tc.mode = "hold"; tc.tf_min = 1; tc.hold_entry_hhmm = 930; tc.win_start = 930; tc.win_end = 1555;
        tc.hold_prev_ibs_max = 0.5; tc.stack_wc_units = 1; tc.stack_vix_units = 1; tc.stack_both_units = 1; tc.stack_wc_ibs = 0.3; tc.stack_vix_min = 18.0;
        auto run = [&](double close_ibs_lo, double vix) {
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session(); s.set_day_atr(100.0); s.set_vix(vix, 0.0, 0.5);
            session(s, 0, 20000, 20100, 19900, close_ibs_lo); s.check_eod(15, 55); s.reset_session(); s.set_vix(vix, 0.0, 0.5); out.clear();
            feed_path(s, std::vector<double>(6, close_ibs_lo), 9, 30);
            return out.empty() ? -1 : s.last_units();
        };
        CHECK(run(19920.0, 25.0) == 4, "stack: weak close (ibs 0.10) + VIX 25 → 4 units");
        CHECK(run(19920.0, 14.0) == 2, "stack: weak close, calm VIX → 2 units");
        CHECK(run(19980.0, 25.0) == 2, "stack: mid close (ibs 0.40) + VIX 25 → 2 units");
        CHECK(run(19980.0, 14.0) == 1, "stack: mid close, calm → 1 unit");
        TrendConfig t0 = tc; t0.stack_wc_units = t0.stack_vix_units = t0.stack_both_units = 0;
        TrendStrategy s0(t0, risk_cfg()); s0.reset_session();
        CHECK(s0.last_units() == 0, "stack off → 0 (executor uses its config qty)");
    }
    // ── orb_retest (2026-09-28): break, then the pullback to the edge, enter on resumption ──
    {
        TrendConfig tc; tc.mode = "orb_retest"; tc.tf_min = 1; tc.ort_minutes = 5; tc.ort_tol_atr = 4.0; tc.ort_max_bars = 30;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        // 09:30–09:34 range at 20000 (±0.25), 09:35 closes 10 pts above (break — no entry),
        // 09:36 dips back near the edge and closes above it (retest → BUY), 09:37 closes the bar
        std::vector<double> path = {20000, 20000, 20000, 20000, 20000, 20010, 20003, 20003};
        feed_path(s, path, 9, 30);
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY && out[0].why == "orb_retest_long", "orb_retest: BUY on the retest, not the break");
        CHECK(out[0].px < 20005.0, "orb_retest: entry is the retest bar's close, not the breakout bar's");
        // one retest per break: a second identical pullback stays silent while flat again
        s.notify_trade_filled(OrbSignal::BUY, "test");
        feed_path(s, {20010, 20003, 20003}, 9, 38);
        CHECK(out.size() == 1, "orb_retest: long side used once per session");
    }
    // ── ib_break: first 10 minutes = balance, close beyond enters, extension target flattens ──
    {
        TrendConfig tc; tc.mode = "ib_break"; tc.tf_min = 1; tc.ib_minutes = 10; tc.ib_ext = 1.0;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(10, 20000.0);            // balance 19999.75–20000.25 (0.5 wide)
        path.push_back(20005.0);                           // 09:40 closes above → BUY, target 20000.25 + 0.5
        path.push_back(20005.0);                           // 09:41: high 20005.25 ≥ target → flatten when it closes
        path.push_back(20005.0);                           // 09:42 tick closes the 09:41 bar
        feed_path(s, path, 9, 30);
        CHECK(out.size() >= 1 && out[0].sig == OrbSignal::BUY && out[0].why == "ib_break_long", "ib_break: BUY on the balance break");
        CHECK(out.size() == 2 && out[1].sig == OrbSignal::FLATTEN_EOD && out[1].why == "ib_target", "ib_break: flattens at the extension target");
    }
    // ── news_break: range from 08:30 for 5 min, break within the window; event-only gate ──
    {
        TrendConfig tc; tc.mode = "news_break"; tc.tf_min = 1; tc.nb_hhmm = 830; tc.nb_range_min = 5; tc.nb_window_min = 30;
        tc.win_start = 800; tc.win_end = 1000;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path = {20000, 20000, 20000, 20000, 20000, 19990, 19990};
        feed_path(s, path, 8, 30);
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::SELL && out[0].why == "news_break_short", "news_break: SELL on the post-release range break");
        TrendConfig te = tc; te.nb_event_only = true;
        TrendStrategy s2(te, risk_cfg()); int n = 0;
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n; });
        s2.reset_session(); s2.set_event_day(false);
        feed_path(s2, path, 8, 30);
        CHECK(n == 0, "news_break: event-only variant stays silent on a non-event day");
        s2.reset_session(); s2.set_event_day(true);
        feed_path(s2, path, 8, 30);
        CHECK(n == 1, "news_break: event-only variant trades on an event day");
    }
    // ── gap_fade: day 1 sets the prior close; day 2 opens 30 pts higher, fades, flattens at 80 % filled ──
    {
        TrendConfig tc; tc.mode = "gap_fade"; tc.tf_min = 1; tc.gf_min_pts = 20; tc.gf_wait_min = 3; tc.gf_fill_frac = 0.8;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        feed_path(s, std::vector<double>(5, 20000.0), 9, 30);       // day 1: RTH close ≈ 20000
        close_rth(s, 20000.0);
        s.reset_session();                                          // 18:00 rollover: prior close = 20000
        const int64_t day = 86400LL * 1'000'000LL;
        auto tick2 = [&](int h, int m, int k, double p) { s.on_tick(OrbTick{at(h, m, k * 10) + day, p, 1, k % 2 == 0}); };
        for (int m = 0; m < 3; ++m) for (int k = 0; k < 6; ++k) tick2(9, 30 + m, k, 20030.0 + (k % 2 ? 0.25 : -0.25));   // gap +30, holds
        for (int k = 0; k < 6; ++k) tick2(9, 33, k, 20032.0 - k * 1.0);      // 09:33 opens 20032, closes 20027 (< open, < rth_open)
        for (int k = 0; k < 6; ++k) tick2(9, 34, k, 20026.0);                 // closes the 09:33 bar → SELL
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::SELL && out[0].why == "gap_fade_short", "gap_fade: SELL when the gap starts closing");
        for (int k = 0; k < 6; ++k) tick2(9, 35, k, 20004.0);                 // 80 % of 30 = 24 → target 20006; low 20004 reaches it
        for (int k = 0; k < 6; ++k) tick2(9, 36, k, 20004.0);                 // closes the 09:35 bar → flatten
        CHECK(out.size() == 2 && out[1].sig == OrbSignal::FLATTEN_EOD && out[1].why == "gap_filled", "gap_fade: flattens once the gap is 80 % filled");
    }
    // ── donchian: 20 flat bars on 1m then a close above the range ──────────
    {
        TrendConfig tc; tc.mode = "donchian"; tc.tf_min = 1; tc.donchian_n = 20;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(26, 20000.0);
        for (int i = 22; i < 26; ++i) path[i] = 20010.0;      // breakout bars
        feed_path(s, path, 9, 30);
        CHECK(!out.empty() && out[0].sig == OrbSignal::BUY, "donchian: BUY on close above 20-bar high");
        CHECK(out.size() == 1, "donchian: exactly one entry while in position");
        CHECK(s.session().trades_today == 1 && s.session().in_position, "donchian: session bookkeeping");
        // flat again → a break below fires a SELL
        s.notify_trade_filled(OrbSignal::BUY, "test");
        std::vector<double> down(4, 19980.0);
        feed_path(s, down, 9, 56);
        CHECK(out.size() == 2 && out[1].sig == OrbSignal::SELL, "donchian: SELL on close below 20-bar low after flat");
    }
    // ── window: same setup outside the entry window must stay silent ────────
    {
        TrendConfig tc; tc.mode = "donchian"; tc.tf_min = 1; tc.donchian_n = 5; tc.win_start = 1000; tc.win_end = 1100;
        TrendStrategy s(tc, risk_cfg()); int n = 0;
        s.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n; });
        s.reset_session();
        std::vector<double> path(8, 20000.0); for (int i = 6; i < 8; ++i) path[i] = 20020.0;
        feed_path(s, path, 9, 30);                             // 09:30–09:37 — before the window
        CHECK(n == 0, "window: no entries before win_start");
        // also: no entries when shorts disallowed
        TrendConfig tl = tc; tl.win_start = 930; tl.allow_shorts = false;
        TrendStrategy s2(tl, risk_cfg()); int n2 = 0; OrbSignal last{};
        s2.set_signal_callback([&](OrbSignal g, double, const std::string&) { ++n2; last = g; });
        s2.reset_session();
        std::vector<double> dn(8, 20000.0); for (int i = 6; i < 8; ++i) dn[i] = 19980.0;
        feed_path(s2, dn, 9, 30);
        CHECK(n2 == 0, "direction: short break ignored when allow_shorts=false");
    }
    // ── supertrend: trend flip produces an entry, opposite flip flattens ────
    {
        TrendConfig tc; tc.mode = "supertrend"; tc.tf_min = 1; tc.st_len = 5; tc.st_mult = 1.0; tc.exit_on_flip = true;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path;
        for (int i = 0; i < 12; ++i) path.push_back(20000.0 - i * 2);     // down-trend → first signal SELL
        feed_path(s, path, 9, 30);
        bool got_sell = false; for (auto& r : out) if (r.sig == OrbSignal::SELL) got_sell = true;
        CHECK(got_sell, "supertrend: SELL once the down-trend is established");
        std::vector<double> up; for (int i = 0; i < 12; ++i) up.push_back(19978.0 + i * 3);   // sharp reversal
        feed_path(s, up, 9, 42);
        bool got_flat = false; for (auto& r : out) if (r.sig == OrbSignal::FLATTEN_EOD && r.why == "supertrend_flip") got_flat = true;
        CHECK(got_flat, "supertrend: flatten on opposite flip while short");
        s.notify_trade_filled(OrbSignal::SELL, "signal_flatten");           // host reports the flatten fill
        std::vector<double> more; for (int i = 0; i < 4; ++i) more.push_back(20014.0 + i * 2);
        feed_path(s, more, 9, 54);
        bool got_buy = false; for (auto& r : out) if (r.sig == OrbSignal::BUY) got_buy = true;
        CHECK(got_buy, "supertrend: re-enters long on the next bar once flat (stop-and-reverse)");
    }
    // ── nr7 + session end flatten ───────────────────────────────────────────
    {
        TrendConfig tc; tc.mode = "nr7"; tc.tf_min = 1; tc.nr_n = 7; tc.win_end = 1000;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        // 8 wide bars (±0.25 ticks give range 0.5), then a narrow bar, then a break of its high
        std::vector<double> path(10, 20000.0);
        feed_path(s, path, 9, 30, 6);                          // ranges all 0.5 → not strictly narrowest
        // make bar 9 narrow by feeding a single flat tick, then a break bar
        s.on_tick(OrbTick{at(9, 40), 20000.0, 1, true});       // bar 09:40: range 0
        s.on_tick(OrbTick{at(9, 41), 20003.0, 1, true});       // closes 09:40 (narrowest) → bar 09:41 above its high
        s.on_tick(OrbTick{at(9, 42), 20003.0, 1, true});       // closes 09:41 → NR break → BUY
        bool got = false; for (auto& r : out) if (r.sig == OrbSignal::BUY) got = true;
        CHECK(got, "nr7: BUY on break of the narrowest bar's high");
        s.check_eod(10, 0);
        bool flat = false; for (auto& r : out) if (r.sig == OrbSignal::FLATTEN_EOD && r.why == "session_end") flat = true;
        CHECK(flat, "session end: flatten at win_end while in position");
    }
    // ── gap_go: needs a prior day; first day stays silent, second day fires ──
    {
        TrendConfig tc; tc.mode = "gap_go"; tc.gap_min_pts = 20; tc.gap_wait_min = 3;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> day1(6, 20000.0);
        feed_path(s, day1, 9, 30);
        CHECK(out.empty(), "gap_go: silent without a prior-day close");
        close_rth(s, 20000.0);
        // roll the day: prior close = 20000; open next day +40 and hold
        s.reset_session();
        std::vector<double> day2(6, 20040.0);
        // next calendar day: shift by 24h via ticks at same clock (test helper uses fixed date; simulate by direct ticks)
        for (int i = 0; i < 6; ++i)
            for (int k = 0; k < 6; ++k)
                s.on_tick(OrbTick{at(9, 30 + i, k * 10) + 86400LL * 1'000'000LL, day2[i] + (k % 2 ? 0.25 : -0.25), 1, true});
        bool got = false; for (auto& r : out) if (r.sig == OrbSignal::BUY && r.why == "gap_and_go_long") got = true;
        CHECK(got, "gap_go: BUY with an unfilled +40 gap after the wait");
    }
    // ── failed_breakout: a channel break that closes back inside is faded ───
    {
        TrendConfig tc; tc.mode = "failed_breakout"; tc.tf_min = 1; tc.donchian_n = 5; tc.fb_bars = 3;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(8, 20000.0); path.push_back(20020.0); path.push_back(19995.0); path.push_back(19995.0);
        feed_path(s, path, 9, 30);
        CHECK(!out.empty() && out[0].sig == OrbSignal::SELL && out[0].why == "failed_break_high", "failed_breakout: SELL when the high break closes back inside");
    }
    // ── keltner_ride: break out of the channel, flatten on the mid-line cross ─
    {
        TrendConfig tc; tc.mode = "keltner_ride"; tc.tf_min = 1; tc.kc_mult = 1.0; tc.exit_on_flip = true;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(25, 20000.0); path.push_back(20010.0); path.push_back(20011.0); path.push_back(19990.0); path.push_back(19990.0);
        feed_path(s, path, 9, 30);
        bool buy = false, flat = false; for (auto& r : out) { if (r.sig == OrbSignal::BUY) buy = true; if (r.why == "keltner_mid_cross") flat = true; }
        CHECK(buy, "keltner_ride: BUY on a close above the upper channel");
        CHECK(flat, "keltner_ride: flatten when the close falls back through the 20-EMA");
    }
    // ── vwap_fade: stretched from VWAP then turning back → fade, target VWAP ─
    {
        TrendConfig tc; tc.mode = "vwap_fade"; tc.tf_min = 1; tc.mr_dev_atr = 2.0; tc.mr_target_atr = 1.0;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(20, 20000.0); path.push_back(20010.0); path.push_back(20005.0);
        path.push_back(20001.0); path.push_back(20000.5);
        feed_path(s, path, 9, 30);
        bool sell = false, tgt = false; for (auto& r : out) { if (r.sig == OrbSignal::SELL && r.why == "vwap_fade_short") sell = true; if (r.why == "vwap_target") tgt = true; }
        CHECK(sell, "vwap_fade: SELL after a stretched bar turns back toward VWAP");
        CHECK(tgt, "vwap_fade: flatten once price is back at VWAP");
    }
    // ── band_fade: close outside the band then back inside → fade to the mid ─
    {
        TrendConfig tc; tc.mode = "band_fade"; tc.tf_min = 1; tc.bb_len = 5; tc.bb_mult = 1.0;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(6, 20000.0); path.push_back(20010.0); path.push_back(20004.0); path.push_back(20000.0); path.push_back(20000.0);
        feed_path(s, path, 9, 30);
        bool sell = false, tgt = false; for (auto& r : out) { if (r.why == "band_fade_short") sell = true; if (r.why == "band_mid_target") tgt = true; }
        CHECK(sell, "band_fade: SELL on the close back inside the upper band");
        CHECK(tgt, "band_fade: flatten at the band mid");
    }
    // ── rsi2_pullback: oversold dip inside an uptrend, exit when RSI recovers ─
    {
        TrendConfig tc; tc.mode = "rsi2_pullback"; tc.tf_min = 1; tc.ema_slow = 5; tc.rsi_len = 2; tc.rsi_buy = 10; tc.rsi_exit = 50;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path; for (int i = 0; i <= 10; ++i) path.push_back(20000.0 + 3 * i);   // 20000..20030
        path.push_back(20028.0); path.push_back(20027.0);                                         // two down closes → RSI(2)=0
        path.push_back(20031.0); path.push_back(20034.0);                                         // recovery → RSI(2)=100
        feed_path(s, path, 9, 30);
        bool buy = false, ex = false; for (auto& r : out) { if (r.why == "rsi2_oversold_in_uptrend") buy = true; if (r.why == "rsi_exit") ex = true; }
        CHECK(buy, "rsi2_pullback: BUY the oversold dip above the slow EMA");
        CHECK(ex, "rsi2_pullback: flatten when RSI crosses back above the exit level");
    }
    // ── trend_day: recognise an up trend day, buy the VWAP pullback ─────────
    {
        TrendConfig tc; tc.mode = "trend_day"; tc.tf_min = 1; tc.td_check_min = 10; tc.td_min_atr = 1.0; tc.td_pullback = "vwap"; tc.vwap_tol_atr = 0.5;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path; for (int i = 0; i < 13; ++i) path.push_back(20000.0 + 2 * i);   // steady climb, closes above VWAP
        feed_path(s, path, 9, 30);
        CHECK(out.empty(), "trend_day: no entry before a pullback");
        // pullback bar: dips well below VWAP then closes above it and above its open
        s.on_tick(OrbTick{at(9, 43, 0), 20004.0, 1, true});
        for (int k = 1; k < 6; ++k) s.on_tick(OrbTick{at(9, 43, k * 10), 20014.0, 1, true});
        s.on_tick(OrbTick{at(9, 44, 0), 20014.0, 1, true});                                       // closes the 09:43 bar
        bool buy = false; for (auto& r : out) if (r.why == "trend_day_pullback_long") buy = true;
        CHECK(buy, "trend_day: BUY the pullback that closes back above VWAP");
    }
    // ── delta_trend: price high confirmed by a cumulative-delta high ─────────
    {
        TrendConfig tc; tc.mode = "delta_trend"; tc.tf_min = 1; tc.dt_bars = 3;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(6, 20000.0);
        feed_path(s, path, 9, 30);                                   // balanced buys/sells → delta stays 0
        for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(9, 36, k * 10), 20020.0, 1, true});   // all aggressor buys
        s.on_tick(OrbTick{at(9, 37, 0), 20020.0, 1, true});
        bool buy = false; for (auto& r : out) if (r.why == "price_delta_high") buy = true;
        CHECK(buy, "delta_trend: BUY when price and cumulative delta both break out");
        // divergence: price high with balanced flow (delta not a new high) must not fire
        TrendStrategy s2(tc, risk_cfg()); int n2 = 0;
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n2; });
        s2.reset_session();
        std::vector<double> p2(6, 20000.0); p2.push_back(20020.0); p2.push_back(20020.0);
        feed_path(s2, p2, 9, 30);
        CHECK(n2 == 0, "delta_trend: price high WITHOUT a delta high is blocked (divergence)");
    }
    // ── fib_pullback: retrace into the zone, resume through the prior high ──
    {
        TrendConfig tc; tc.mode = "fib_pullback"; tc.tf_min = 1; tc.fib_swing_bars = 6; tc.ema_fast = 3; tc.ema_slow = 6;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path; for (int i = 0; i < 8; ++i) path.push_back(20000.0 + 2 * i);   // impulse to 20014
        path.push_back(20010.0);                                                                    // ~50% retrace of the 6-bar window (low 20006)
        path.push_back(20012.0); path.push_back(20012.0);                                           // resumes above the prior high (+1 bar to close it)
        feed_path(s, path, 9, 30);
        bool buy = false; for (auto& r : out) if (r.why == "fib_retrace_long") buy = true;
        CHECK(buy, "fib_pullback: BUY the resumption out of the retracement zone");
    }
    // ── ema_ribbon: 3-EMA stack pullback, then unstack flattens ──────────────
    {
        TrendConfig tc; tc.mode = "ema_ribbon"; tc.tf_min = 1;
        tc.ribbon_fast = 3; tc.ribbon_mid = 5; tc.ribbon_slow = 8;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path; for (int i = 0; i < 18; ++i) path.push_back(20000.0 + 3 * i);   // steady climb, stacks the ribbon
        path.push_back(20040.0);                                                                    // pullback bar: dips to the mid EMA
        path.push_back(20055.0);                                                                    // resumes above the pullback bar's high
        for (int i = 1; i <= 4; ++i) path.push_back(20055.0 - 15 * i);                              // sharp reversal → unstacks
        feed_path(s, path, 9, 30);
        bool buy = false, flat = false;
        for (auto& r : out) { if (r.why == "ribbon_pullback_long") buy = true; if (r.why == "ribbon_unstack") flat = true; }
        CHECK(buy, "ema_ribbon: BUY the pullback to the mid EMA while fast>mid>slow");
        CHECK(flat, "ema_ribbon: flatten once the stack unstacks");
    }
    // ── thrust_fade: a parabolic run that fails to extend gets faded ────────
    {
        TrendConfig tc; tc.mode = "thrust_fade"; tc.tf_min = 1;
        tc.thrust_bars = 3; tc.thrust_min_atr = 2.0; tc.thrust_retrace_frac = 0.5; tc.thrust_target_atr = 1.0;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(6, 20000.0);                                    // baseline (small ATR)
        path.push_back(20020.0); path.push_back(20040.0); path.push_back(20060.0); // 3-bar thrust, ~40pt run
        path.push_back(20055.0);                                                   // fails to extend, retraces past the mid — fade short
        path.push_back(20030.0); path.push_back(20030.0);                          // continues down to the fade target (+1 bar to close it)
        feed_path(s, path, 9, 30);
        bool sell = false, tgt = false;
        for (auto& r : out) { if (r.why == "thrust_exhaustion_fade_short") sell = true; if (r.why == "thrust_target") tgt = true; }
        CHECK(sell, "thrust_fade: SELL when the up-thrust fails to extend and retraces");
        CHECK(tgt, "thrust_fade: flatten once the fade reaches its ATR target");
    }
    // ── tape modes: bars with controlled volume / aggressor side ────────────
    // feed one 1m bar at (h, m): 4 prints o→l→h→c; buy volume = vol×share on the o/h
    // prints, sell volume on the l/c prints (sizes are integers, vol ≥ 4).
    auto feed_bar = [](TrendStrategy& s, int h, int m, double o, double hi, double lo, double c, int vol, double share) {
        int bv = (int)std::lround(vol * share), sv = vol - bv;
        int b1 = bv / 2, b2 = bv - b1, s1 = sv / 2, s2 = sv - s1;
        if (b1 > 0) s.on_tick(OrbTick{at(h, m, 0),  o,  (int64_t)b1, true});
        if (s1 > 0) s.on_tick(OrbTick{at(h, m, 15), lo, (int64_t)s1, false});
        if (b2 > 0) s.on_tick(OrbTick{at(h, m, 30), hi, (int64_t)b2, true});
        if (s2 > 0) s.on_tick(OrbTick{at(h, m, 45), c,  (int64_t)s2, false});
        else        s.on_tick(OrbTick{at(h, m, 45), c,  1, true});
    };
    auto minute = [](int i, int& h, int& m) { int t = 9 * 60 + 30 + i; h = t / 60; m = t % 60; };
    // absorption_reversal: 25 quiet bars, a 5-bar +15 run, then a huge-volume bar with no
    // range (buyers absorbed), then a close back below its midpoint → SELL.
    {
        TrendConfig tc; tc.mode = "absorption_reversal"; tc.tf_min = 1; tc.vol_avg_bars = 10;
        tc.abs_vol_mult = 2.0; tc.abs_max_range_atr = 0.5; tc.abs_min_move_atr = 1.5; tc.abs_move_bars = 5; tc.abs_delta_min = 0.6;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        int i = 0, h, m; double px = 20000.0;
        for (; i < 25; ++i) { minute(i, h, m); feed_bar(s, h, m, px, px + 1.0, px - 1.0, px, 60, 0.5); }
        for (int k = 0; k < 5; ++k, ++i) { minute(i, h, m); feed_bar(s, h, m, px, px + 3.2, px - 0.2, px + 3.0, 60, 0.5); px += 3.0; }
        minute(i++, h, m); feed_bar(s, h, m, px, px + 0.3, px - 0.2, px + 0.1, 240, 0.7);   // absorption: 4× volume, no range, buyers
        CHECK(out.empty(), "absorption: arms on the absorption bar, no entry yet");
        minute(i++, h, m); feed_bar(s, h, m, px + 0.1, px + 0.2, px - 1.5, px - 1.2, 60, 0.4);  // closes back through the midpoint
        minute(i++, h, m); feed_bar(s, h, m, px - 1.2, px - 1.0, px - 1.6, px - 1.4, 60, 0.5);  // completes that bar
        bool sell = false; for (auto& r : out) if (r.why == "absorption_fade_short") sell = true;
        CHECK(sell, "absorption: SELL when the next bar closes back through the absorption bar's midpoint");
    }
    // delta_divergence (dd_bars=5): a new 5-bar high with sellers on the breakout bar and a
    // 5-bar delta sum below its recent max → SELL.
    {
        TrendConfig tc; tc.mode = "delta_divergence"; tc.tf_min = 1; tc.dd_bars = 5;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        int i = 0, h, m; double px = 20000.0;
        for (; i < 12; ++i) { minute(i, h, m); feed_bar(s, h, m, px, px + 1.0, px - 1.0, px, 60, 0.5); }
        for (int k = 0; k < 5; ++k, ++i) { minute(i, h, m); feed_bar(s, h, m, px, px + 2.2, px - 0.2, px + 2.0, 60, 0.8); px += 2.0; }  // strong buying
        CHECK(out.empty(), "delta_divergence: confirmed buying makes no signal");
        minute(i++, h, m); feed_bar(s, h, m, px, px + 2.5, px - 0.5, px + 1.0, 60, 0.2);   // new high, sellers dominant
        minute(i++, h, m); feed_bar(s, h, m, px + 1.0, px + 1.2, px + 0.5, px + 0.8, 60, 0.5);
        bool sell = false; for (auto& r : out) if (r.why == "delta_divergence_short") sell = true;
        CHECK(sell, "delta_divergence: SELL a new high the delta does not confirm");
    }
    // volume_burst: a 4× volume bar closing at its high with 80% buy share in an uptrend → BUY.
    {
        TrendConfig tc; tc.mode = "volume_burst"; tc.tf_min = 1; tc.vol_avg_bars = 10; tc.vb_vol_mult = 2.5; tc.vb_trend_agree = true;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        int i = 0, h, m; double px = 20000.0;
        for (; i < 12; ++i) { minute(i, h, m); feed_bar(s, h, m, px, px + 1.0, px - 1.0, px, 60, 0.5); }
        for (int k = 0; k < 3; ++k, ++i) { minute(i, h, m); feed_bar(s, h, m, px, px + 1.2, px - 0.2, px + 1.0, 60, 0.55); px += 1.0; }  // mild uptrend
        minute(i++, h, m); feed_bar(s, h, m, px, px + 4.0, px - 0.2, px + 4.0, 240, 0.8);   // the burst, closes at its high
        minute(i++, h, m); feed_bar(s, h, m, px + 4.0, px + 4.2, px + 3.6, px + 3.9, 60, 0.5);
        bool buy = false; for (auto& r : out) if (r.why == "volume_burst_long") buy = true;
        CHECK(buy, "volume_burst: BUY a high-volume bar closing at its high with the aggressors long");
    }
    // book_imbalance with bi_invert: a bid-stacked book held for the hold time is FADED (SELL).
    {
        TrendConfig tc; tc.mode = "book_imbalance"; tc.bi_invert = true; tc.bi_min = 0.70; tc.bi_hold_secs = 2;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        s.on_tick(OrbTick{at(10, 0, 0), 20000.0, 1, true});
        s.on_quote(at(10, 0, 1), 19999.75, 90, 20000.0, 10);   // bid-stacked → side arms
        s.on_quote(at(10, 0, 4), 19999.75, 90, 20000.0, 10);   // held 3 s ≥ hold
        CHECK(!out.empty() && out[0].sig == OrbSignal::SELL && out[0].why == "book_fade_bid",
              "book_fade: SELL into a bid-stacked book (inverted imbalance)");
        s.on_quote(at(10, 0, 9), 19999.75, 50, 20000.0, 50);   // normalised → flat
        CHECK(out.size() == 2 && out[1].why == "imbalance_normalised", "book_fade: flattens when the book normalises");
    }
    // ── roc_momentum: accelerating move fires; flat tape does not ───────────
    {
        TrendConfig tc; tc.mode = "roc_momentum"; tc.tf_min = 1; tc.roc_bars = 3; tc.roc_min_atr = 1.0; tc.roc_hi_bars = 3;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(8, 20000.0); for (int i = 1; i <= 4; ++i) path.push_back(20000.0 + 6 * i);
        feed_path(s, path, 9, 30);
        bool buy = false; for (auto& r : out) if (r.why == "roc_new_high") buy = true;
        CHECK(buy, "roc_momentum: BUY when ROC is large and a fresh high");
    }
    // ── htf gate: a valid 1m breakout is blocked while the 5m close is not above its EMA ─
    {
        TrendConfig tc; tc.mode = "donchian"; tc.tf_min = 1; tc.donchian_n = 5; tc.htf_tf_min = 5; tc.htf_ema = 2;
        TrendStrategy s(tc, risk_cfg()); int n = 0;
        s.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n; });
        s.reset_session();
        std::vector<double> flat(12, 20000.0); flat.push_back(20020.0); flat.push_back(20020.0);
        feed_path(s, flat, 9, 30);
        CHECK(n == 0, "htf gate: flat 5-minute closes (close == EMA) block the long");
        TrendStrategy s2(tc, risk_cfg()); int n2 = 0;
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n2; });
        s2.reset_session();
        std::vector<double> rise; for (int i = 0; i < 14; ++i) rise.push_back(20000.0 + 2 * i);
        feed_path(s2, rise, 9, 30);
        CHECK(n2 >= 1, "htf gate: rising 5-minute closes above their EMA allow the long");
    }
    // ── chandelier exit: flatten when price gives back k×ATR from the best ──
    {
        TrendConfig tc; tc.mode = "donchian"; tc.tf_min = 1; tc.donchian_n = 5; tc.chandelier_mult = 2.0;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(8, 20000.0); path.push_back(20020.0); path.push_back(20021.0); path.push_back(20015.0); path.push_back(20015.0);
        feed_path(s, path, 9, 30);
        bool flat = false; for (auto& r : out) if (r.why == "chandelier") flat = true;
        CHECK(!out.empty() && out[0].sig == OrbSignal::BUY && flat, "chandelier: BUY on the break, flatten after the give-back");
    }
    // ── wrapped window (Asia 20:00–02:30): entries allowed after midnight, flat at 02:30 ─
    {
        TrendConfig tc; tc.mode = "donchian"; tc.tf_min = 1; tc.donchian_n = 5; tc.win_start = 2000; tc.win_end = 230; tc.session = "window";
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        // 00:10 ET next day = at(24, 10) via the helper's hour arithmetic
        std::vector<double> path(8, 20000.0); path.push_back(20020.0); path.push_back(20020.0);
        feed_path(s, path, 24, 10);
        CHECK(!out.empty() && out[0].sig == OrbSignal::BUY, "wrapped window: breakout at 00:18 ET is inside 20:00–02:30");
        s.check_eod(2, 30);
        bool flat = false; for (auto& r : out) if (r.why == "session_end") flat = true;
        CHECK(flat, "wrapped window: flatten at 02:30");
        // 12:00 ET (outside) must be silent
        TrendStrategy s2(tc, risk_cfg()); int n2 = 0;
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n2; });
        s2.reset_session(); feed_path(s2, path, 12, 0);
        CHECK(n2 == 0, "wrapped window: no entries at noon");
    }
    // ── session anchor: VWAP fade works at the London open when session=window ─
    {
        TrendConfig tc; tc.mode = "vwap_fade"; tc.tf_min = 1; tc.mr_dev_atr = 2.0; tc.mr_target_atr = 1.0;
        tc.win_start = 300; tc.win_end = 700; tc.session = "window";
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(20, 20000.0); path.push_back(20010.0); path.push_back(20005.0); path.push_back(20001.0); path.push_back(20000.5);
        feed_path(s, path, 3, 0);
        bool sell = false; for (auto& r : out) if (r.why == "vwap_fade_short") sell = true;
        CHECK(sell, "session=window: VWAP anchored at 03:00 lets the London fade fire");
    }
    // ── book gates + honest fills (paper_quote.hpp) ─────────────────────────
    {
        paper::QuoteState qs; OrbConfig c; const double tick = 0.25;
        paper::Quote q{1'000'000, 20000.00, 20000.50, 6, 2};       // 2-tick spread, bid-heavy (0.75)
        qs.on_quote(q, tick);
        CHECK(qs.gate(c, +1, 1'000'000, tick).empty(), "gate: nothing configured → allowed");
        c.spread_gate_ticks = 1.0;
        CHECK(qs.gate(c, +1, 1'000'000, tick) == "spread_ticks", "gate: spread 2 > 1 tick blocks");
        c.spread_gate_ticks = 0; c.imbalance_min = 0.6;
        CHECK(qs.gate(c, +1, 1'000'000, tick).empty() && qs.gate(c, -1, 1'000'000, tick) == "imbalance", "gate: imbalance 0.75 allows longs, blocks shorts");
        c.imbalance_min = 0; c.microprice_lead = true;
        CHECK(qs.gate(c, +1, 1'000'000, tick).empty() && qs.gate(c, -1, 1'000'000, tick) == "microprice", "gate: microprice leans to the ask → longs only");
        CHECK(qs.gate(c, +1, 20'000'000, tick) == "no_quote", "gate: a 19-second-old quote is no book");
        CHECK(qs.market_fill(+1, 1'000'000, 19999.0) == 20000.50 && qs.market_fill(-1, 1'000'000, 20001.0) == 20000.00, "fill: buy at ask, sell at bid");
        CHECK(qs.market_fill(-1, 1'000'000, 19999.75, 19999.75) == 19999.75, "fill: a stop exit never fills better than the touch");
        CHECK(qs.market_fill(+1, 1'000'000, 20003.0, 20002.5) == 20002.5, "fill: a buy never fills better than the print that triggered it (stale quote)");
        CHECK(qs.market_fill(+1, 30'000'000, 19999.0) == 19999.0, "fill: stale book → fallback fill");
        OrbConfig c2; c2.imbalance_max = 0.45;                       // inverted gate: only fade a stacked book
        CHECK(qs.gate(c2, +1, 1'000'000, tick) == "imbalance_inv" && qs.gate(c2, -1, 1'000'000, tick).empty(), "inverted gate: bid-heavy book blocks longs, allows shorts");
        OrbConfig c3; c3.book_exit_flip = 0.35; c3.book_tp_imbalance = 0.75;
        CHECK(qs.book_exit(c3, -1, 1'000'000, 1.0).empty() == false && qs.book_exit(c3, -1, 1'000'000, 1.0) == "book_flip", "book exit: a short with the book at 0.75 bid share flips out");
        CHECK(qs.book_exit(c3, +1, 1'000'000, 2.0) == "book_tp" && qs.book_exit(c3, +1, 1'000'000, -1.0).empty(), "book exit: a profitable long takes profit into a 0.75 stack, a losing one does not");
        CHECK(qs.agrees(+1) && !qs.agrees(-1) && qs.flipped_against(-1, 1'000'000) && !qs.flipped_against(+1, 1'000'000), "book agreement / flip helpers");
        CHECK(!qs.fill_ready(-1, 1'000'000, tick) && qs.fill_ready(+1, 1'000'000, tick) && qs.fill_ready(-1, 40'000'000, tick), "fill timing: 2-tick spread leaning to the ask → shorts wait, longs go, stale book never waits");
    }
    // ── book_imbalance mode: sustained bid-heavy book → long, normalising → flat ─
    {
        TrendConfig tc; tc.mode = "book_imbalance"; tc.bi_min = 0.7; tc.bi_hold_secs = 3; tc.bi_max_spread_ticks = 2;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        for (int k = 0; k < 6; ++k) s.on_quote(at(10, 0, k), 20000.0, 8, 20000.25, 2);      // 0.8 for 5 s
        CHECK(!out.empty() && out[0].sig == OrbSignal::BUY && out[0].why == "book_imbalance_bid", "book_imbalance: BUY after 3 s of 0.8 bid share");
        s.on_quote(at(10, 0, 8), 20000.0, 4, 20000.25, 4);                                     // 0.5 → normalised
        bool flat = false; for (auto& r : out) if (r.why == "imbalance_normalised") flat = true;
        CHECK(flat, "book_imbalance: flatten once the book normalises");
    }
    // ── config parsing ──────────────────────────────────────────────────────
    {
        auto c = TrendConfig::from_json_string(R"({"mode":"squeeze","tf_min":15,"win_start":935,"allow_shorts":false,"bb_mult":2.5})");
        CHECK(c.mode == "squeeze" && c.tf_min == 15 && c.win_start == 935 && !c.allow_shorts && std::fabs(c.bb_mult - 2.5) < 1e-9,
              "config: json fields parsed");
    }

    // ── live executor host: trading date + engine config ────────────────────
    {
        // the trading day rolls at 18:00 ET (Tradeify/CME), not at midnight
        CHECK(trading_date_str(1790200740) == "2026-09-23", "trading date: 17:59 ET belongs to the same day");
        CHECK(trading_date_str(1790200800) == "2026-09-24", "trading date: 18:00 ET rolls to the next day");
        CHECK(trading_date_str(1790222340) == "2026-09-24", "trading date: 23:59 ET is still the next day");
        CHECK(trading_date_str(1790224200) == "2026-09-24", "trading date: 00:30 ET keeps the calendar date");
        CHECK(trading_date_str(1790256600) == "2026-09-24", "trading date: 09:30 ET RTH keeps the calendar date");
        CHECK(trading_date_str(1796165940) == "2026-12-01" && trading_date_str(1796166000) == "2026-12-02",
              "trading date: EST (UTC-5) rolls at 23:00 UTC");

        OrbConfig c; c.account_label = "tradeify";
        bool threw = false;
        c.engine = "trend"; c.strategy = "ORB";
        try { c.validate(); } catch (const std::exception&) { threw = true; }
        CHECK(threw, "config: trend engine refuses the ORB strategy tag");
        threw = false; c.strategy = "TREND_ST";
        try { c.validate(); } catch (const std::exception&) { threw = true; }
        CHECK(!threw, "config: trend engine with its own tag validates");
        threw = false; c.engine = "scalp";
        try { c.validate(); } catch (const std::exception&) { threw = true; }
        CHECK(threw, "config: unknown engine refused");
    }
    // ── host release: a signal the order manager never executed ────────────
    {
        TrendConfig tc; tc.mode = "donchian"; tc.tf_min = 1; tc.donchian_n = 20;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(26, 20000.0);
        for (int i = 22; i < 26; ++i) path[i] = 20010.0;
        feed_path(s, path, 9, 30);
        CHECK(s.session().in_position, "release: engine books the entry it emitted");
        s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "not_executed:risk");
        CHECK(!s.session().in_position && s.session().trades_today == 0,
              "release: host notify frees the engine and gives the unexecuted trade back (2026-10-09)");
        s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "not_executed:risk");
        CHECK(s.session().trades_today == 0, "release: a second release while flat does not undercount");
    }
    // ── a gate-refused entry does not use up the cap (2026-10-09: refused 02:24 ET short → 02:36 long blocked at 2/2) ──
    {
        TrendConfig tc; tc.mode = "donchian"; tc.tf_min = 1; tc.donchian_n = 20;
        OrbConfig rc = risk_cfg(); rc.max_daily_trades = 1;
        TrendStrategy s(tc, rc); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> path(26, 20000.0);
        for (int i = 22; i < 26; ++i) path[i] = 20010.0;
        feed_path(s, path, 9, 30);
        CHECK(out.size() == 1 && s.session().trades_today == 1, "cap: first entry signal counts 1/1");
        s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "not_executed:book_gate:liq_vol_low");
        CHECK(s.session().trades_today == 0, "cap: refused entry gives the trade back");
        std::vector<double> p2(26, 20010.0);
        for (int i = 22; i < 26; ++i) p2[i] = 20030.0;
        feed_path(s, p2, 9, 56);
        CHECK(out.size() == 2 && s.session().trades_today == 1, "cap: the next signal is allowed at the cap");
        s.notify_trade_filled(OrbSignal::BUY, "exchange_stop");
        CHECK(s.session().trades_today == 1, "cap: an executed trade still counts");
    }

    // ── level_fade (2026-10-01): failed break of the prior-day high, fade it once ──
    {
        TrendConfig tc; tc.mode = "level_fade"; tc.tf_min = 1; tc.level = "prior_day"; tc.lf_max_poke_atr = 0.0;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        feed_path(s, {20000, 20020, 20050, 20010, 19980}, 9, 30);       // day 1 RTH: high ≈ 20050.25
        close_rth(s, 19980.0);
        s.on_tick(OrbTick{at(16, 1), 20000.0, 1, true});
        s.reset_session();                                              // 18:00 rollover → prior day = 20050.25 / 19979.75
        const int64_t day2 = 86400LL * 1'000'000LL;
        auto tick2 = [&](int h, int m, int sec, double px) { s.on_tick(OrbTick{at(h, m, sec) + day2, px, 1, true}); };
        for (int m = 0; m < 3; ++m) for (int k = 0; k < 6; ++k) tick2(9, 30 + m, k * 10, 20030.0 + (k % 2));   // warm the ATR inside the range
        tick2(9, 33, 0, 20040.0); tick2(9, 33, 20, 20060.0); tick2(9, 33, 40, 20045.0);                         // pokes above, closes back inside
        tick2(9, 34, 0, 20044.0);                                                                                // closes the 09:33 bar
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::SELL && out[0].why == "prior_day_high_fade", "level_fade: SELL the failed break of the prior-day high");
        s.notify_trade_filled(OrbSignal::SELL, "test");
        tick2(9, 35, 0, 20065.0); tick2(9, 35, 30, 20045.0); tick2(9, 36, 0, 20045.0);
        CHECK(out.size() == 1, "level_fade: the high side fades once per session");

        TrendConfig t2 = tc; t2.lf_max_poke_atr = 0.5;                  // a deep break is not a "poke"
        TrendStrategy s2(t2, risk_cfg()); std::vector<Rec> o2;
        s2.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { o2.push_back({g, p, w}); });
        s2.reset_session();
        feed_path(s2, {20000, 20020, 20050, 20010, 19980}, 9, 30);
        s2.on_tick(OrbTick{at(16, 1), 20000.0, 1, true}); s2.reset_session();
        auto t2k = [&](int h, int m, int sec, double px) { s2.on_tick(OrbTick{at(h, m, sec) + day2, px, 1, true}); };
        for (int m = 0; m < 3; ++m) for (int k = 0; k < 6; ++k) t2k(9, 30 + m, k * 10, 20030.0 + (k % 2));
        t2k(9, 33, 0, 20040.0); t2k(9, 33, 20, 20150.0); t2k(9, 33, 40, 20045.0); t2k(9, 34, 0, 20044.0);
        CHECK(o2.empty(), "level_fade: a break deeper than lf_max_poke_atr x ATR is not faded");
    }
    // ── vwap_reclaim (2026-10-01): N closes below VWAP, then a close back above → long ──
    {
        TrendConfig tc; tc.mode = "vwap_reclaim"; tc.tf_min = 1; tc.vr_min_bars = 4;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        auto bar = [&](int h, int m, double px, int vol) {
            for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(h, m, k * 15), px, vol, k % 2 == 0});
        };
        bar(9, 30, 20000.0, 5000);                                      // heavy volume pins VWAP near 20000
        for (int m = 31; m <= 35; ++m) bar(9, m, 19990.0, 10);          // five closes below VWAP
        bar(9, 36, 20010.0, 10);                                        // closes back above
        bar(9, 37, 20010.0, 10);                                        // closes the 09:36 bar
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY && out[0].why == "vwap_reclaim_long", "vwap_reclaim: BUY the reclaim after a stretch below");

        TrendStrategy s2(tc, risk_cfg()); int n2 = 0;
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n2; }); s2.reset_session();
        auto bar2 = [&](int h, int m, double px, int vol) { for (int k = 0; k < 4; ++k) s2.on_tick(OrbTick{at(h, m, k * 15), px, vol, k % 2 == 0}); };
        bar2(9, 30, 20000.0, 5000);
        for (int m = 31; m <= 32; ++m) bar2(9, m, 19990.0, 10);         // only two closes below
        bar2(9, 33, 20010.0, 10); bar2(9, 34, 20010.0, 10);
        CHECK(n2 == 0, "vwap_reclaim: silent when the stretch is shorter than vr_min_bars");
    }
    // ── open_scalp (2026-12-09, paper forward test): straight push above EMA 20 and VWAP + 1 SD on a busy bar → long ──
    {
        TrendConfig tc; tc.mode = "open_scalp"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1000; tc.allow_shorts = false; tc.session = "globex";   // VWAP since 18:00, as in the research
        auto run = [&](int last_vol, double last_px, int start_h, int start_m) {
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
            s.reset_session();
            auto bar = [&](int h, int m, double px, int vol) { for (int k = 0; k < 4; ++k) s.on_tick(OrbTick{at(h, m, k * 15), px + (k == 1 ? 1.0 : k == 2 ? -1.0 : 0.0), vol, k % 2 == 0}); };
            int h = start_h, m = start_m;
            auto step = [&](double px, int vol) { bar(h, m, px, vol); if (++m == 60) { m = 0; ++h; } };
            for (int i = 0; i < 24; ++i) step(20000.0 + (i % 2) * 0.5, 100);     // flat base: EMA, ATR, VWAP and the volume average settle
            for (int i = 1; i <= 5; ++i) step(20000.0 + 4.0 * i, 100);            // a straight push, normal volume
            step(last_px, last_vol);                                             // the signal bar
            step(last_px, 100);                                                  // closes it
            return out;
        };
        const auto ok = run(400, 20026.0, 9, 5);                                 // signal bar 09:34
        CHECK(ok.size() == 1 && ok[0].sig == OrbSignal::BUY && ok[0].why == "open_scalp_long", "open_scalp: BUY a straight, busy close above EMA 20 and VWAP + 1 SD");
        CHECK(run(100, 20026.0, 9, 5).empty(), "open_scalp: silent when the bar is not busy (volume under 1.5x its average)");
        CHECK(run(400, 20001.0, 9, 5).empty(), "open_scalp: silent when the push has been given back (not above EMA 20 by 1 ATR)");
        CHECK(run(400, 20026.0, 10, 5).empty(), "open_scalp: silent outside the 09:30-10:00 window");
    }
    // ── range_break (2026-10-01): a 02:00-03:00 range, broken in the 03:00-05:00 window ──
    {
        TrendConfig tc; tc.mode = "range_break"; tc.tf_min = 1; tc.rb_from = 200; tc.rb_to = 300;
        tc.win_start = 300; tc.win_end = 500; tc.session = "globex";
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        std::vector<double> rng; for (int i = 0; i < 60; ++i) rng.push_back(20000.0 + (i % 5) * 2.0);   // 20000..20008
        feed_path(s, rng, 2, 0);
        CHECK(out.empty(), "range_break: no entry while the range is forming");
        feed_path(s, {20005, 20006, 20007, 20020, 20025}, 3, 0);       // 03:03 closes above 20008.25
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY && out[0].why == "range_break_long", "range_break: BUY the first close above the completed range");
        s.notify_trade_filled(OrbSignal::BUY, "test");
        feed_path(s, {20005, 20030}, 3, 5);
        CHECK(out.size() == 1, "range_break: the long side fires once per day");
        feed_path(s, {19990, 19980}, 3, 7);
        CHECK(out.size() == 2 && out[1].sig == OrbSignal::SELL && out[1].why == "range_break_short", "range_break: the short side still fires");

        TrendStrategy s2(tc, risk_cfg()); int n2 = 0;                   // break outside the entry window
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n2; }); s2.reset_session();
        feed_path(s2, rng, 2, 0);
        feed_path(s2, std::vector<double>(120, 20004.0), 3, 0);         // quiet until 05:00
        feed_path(s2, {20004, 20030, 20030}, 5, 0);
        CHECK(n2 == 0, "range_break: no entry outside win_start..win_end");
    }
    // ── order-flow ORB (2026-10-14): NY 09:30-09:35 range, rb_of_filter +1, first break only, range-side stop ──
    {
        TrendConfig tc; tc.mode = "range_break"; tc.tf_min = 1; tc.rb_from = 930; tc.rb_to = 935;
        tc.win_start = 935; tc.win_end = 1555; tc.rb_last_entry = 1525; tc.rb_of_filter = 1; tc.rb_first_only = true; tc.rb_stop_range = true;
        // minutes of 6 ticks each; buys = how many of the 6 are aggressor buys
        auto run = [&](int window_buys, const std::vector<double>& after, std::vector<Rec>& out, double& hint) {
            TrendStrategy s(tc, risk_cfg());
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); if (g == OrbSignal::BUY || g == OrbSignal::SELL) hint = s.take_stop_hint(); });
            s.reset_session();
            for (int m = 30; m < 35; ++m)                                  // range 19995..20005
                for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(9, m, k * 10), 20000.0 + (k % 2 ? 5.0 : -5.0), 1, k < window_buys});
            for (size_t i = 0; i < after.size(); ++i)
                for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(9, 35 + (int)i, k * 10), after[i], 1, k % 2 == 0});
        };
        std::vector<Rec> o1; double h1 = 0; run(5, {20001, 20012, 20013, 20014}, o1, h1);   // buyers, break up
        CHECK(o1.size() == 1 && o1[0].sig == OrbSignal::BUY, "of_orb: buyers in the range + break up = BUY");
        CHECK(h1 == 19995.0, "of_orb: stop hint = the other side of the range");
        std::vector<Rec> o2; double h2 = 0; run(1, {20001, 20012, 20013, 19980, 19970, 19960}, o2, h2);  // sellers, break up then down
        CHECK(o2.empty(), "of_orb: sellers + break up = no trade, and the first break ends the day");
        std::vector<Rec> o3; double h3 = 0; run(1, {20001, 19985, 19980, 19979}, o3, h3);   // sellers, break down
        CHECK(o3.size() == 1 && o3[0].sig == OrbSignal::SELL && h3 == 20005.0, "of_orb: sellers + break down = SELL, stop at the range high");
        std::vector<Rec> o4; double h4 = 0; run(3, {20001, 20012, 20013}, o4, h4);          // balanced flow
        CHECK(o4.empty(), "of_orb: zero net aggressor = no trade");
        tc.rb_last_entry = 936;                                            // cutoff before the 09:36 break
        std::vector<Rec> o5; double h5 = 0; run(5, {20001, 20012, 20013, 20014}, o5, h5);
        CHECK(o5.empty(), "of_orb: no break entry at/after rb_last_entry");
        tc.rb_last_entry = 1525; tc.vix_chg1_max = -0.03;                // VIX-fall copy (2x size on those days)
        auto run_v = [&](bool known, double chg1) {
            TrendStrategy s(tc, risk_cfg()); int n = 0;
            s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY) ++n; });
            s.reset_session(); s.set_vix(18.0, 0.0, 0.5, known, chg1);
            for (int m = 30; m < 35; ++m) for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(9, m, k * 10), 20000.0 + (k % 2 ? 5.0 : -5.0), 1, k < 5});
            std::vector<double> after = {20001, 20012, 20013, 20014};
            for (size_t i = 0; i < after.size(); ++i) for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(9, 35 + (int)i, k * 10), after[i], 1, k % 2 == 0});
            return n;
        };
        CHECK(run_v(true, -0.05) == 1, "vix_chg1_max: enters after VIX fell 5%");
        CHECK(run_v(true, -0.01) == 0, "vix_chg1_max: no entry after VIX fell only 1%");
        CHECK(run_v(false, -0.05) == 0, "vix_chg1_max: no entry without a VIX regime");
        tc.vix_chg1_max = 0.0; tc.rb_min_range_atr = 0.21;                // wide-range copy: range 10 pts
        auto run_w = [&](double day_atr) {
            TrendStrategy s(tc, risk_cfg()); int n = 0;
            s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY) ++n; });
            s.reset_session(); s.set_day_atr(day_atr);
            for (int m = 30; m < 35; ++m) for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(9, m, k * 10), 20000.0 + (k % 2 ? 5.0 : -5.0), 1, k < 5});
            std::vector<double> after = {20001, 20012, 20013, 20014};
            for (size_t i = 0; i < after.size(); ++i) for (int k = 0; k < 6; ++k) s.on_tick(OrbTick{at(9, 35 + (int)i, k * 10), after[i], 1, k % 2 == 0});
            return n;
        };
        CHECK(run_w(40.0) == 1, "rb_min_range_atr: 10-pt range >= .21 x 40 ATR -> trade");
        CHECK(run_w(60.0) == 0, "rb_min_range_atr: 10-pt range < .21 x 60 ATR -> no trade");
        CHECK(run_w(0.0) == 0, "rb_min_range_atr: unknown ATR -> no trade");
        tc.rb_min_range_atr = 0.0;
        {   // VixRegime: chg1 maths, weekend lookup, staleness
            char dir[] = "/tmp/vixtestXXXXXX"; CHECK(mkdtemp(dir) != nullptr, "vix regime: temp dir");
            FILE* f = std::fopen((std::string(dir) + "/VIX_History.csv").c_str(), "w");
            std::fputs("DATE,OPEN,HIGH,LOW,CLOSE\n10/08/2026,1,1,1,20.0\n10/09/2026,1,1,1,19.0\n", f); std::fclose(f);
            paper::VixRegime v; CHECK(v.reload_if_changed(dir), "vix regime: loads");
            auto mon = v.before("2026-10-12");
            CHECK(mon.known && std::fabs(mon.chg1 + 0.05) < 1e-9 && mon.level == 19.0, "vix regime: Monday reads Friday's close, chg1 = -5%");
            CHECK(!v.before("2026-10-16").known, "vix regime: a close 7 days old is stale -> unknown");
            CHECK(!v.reload_if_changed(dir), "vix regime: unchanged file is not reloaded");
        }
    }


    // ── absorption_zone (2026-10-07, founder spec) ──
    {   // balance fade at VWAP - 2 SD: absorption then trigger → LONG; VWAP target exits it
        TrendStrategy s(az_balance_cfg(), risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        int t = az_feed_balance(s, 19986, 19987, 300, 19989.5);
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY && out[0].why == "az_balance_fade",
              "absorption_zone: balance fade fires LONG after absorption + trigger");
        az_bar(s, t / 60, t % 60, 19990, 20001, 19990, 20000, 100, 0.6);                // rallies through VWAP
        CHECK(out.size() == 2 && out[1].sig == OrbSignal::FLATTEN_EOD && out[1].why == "az_target1",
              "absorption_zone: exits at target 1 (VWAP)");
    }
    {   // near-miss on volume: 110 < 1.2 x average → no setup
        TrendStrategy s(az_balance_cfg(), risk_cfg()); int n = 0;
        s.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n; }); s.reset_session();
        az_feed_balance(s, 19986, 19987, 110, 19989.5);
        CHECK(n == 0, "absorption_zone: volume near-miss does not fire");
    }
    {   // the absorption bar closes BELOW the zone (selling won) → no setup
        TrendStrategy s(az_balance_cfg(), risk_cfg()); int n = 0;
        s.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n; }); s.reset_session();
        az_feed_balance(s, 19974, 19974.5, 300, 19989.5);
        CHECK(n == 0, "absorption_zone: a close below the zone is not absorption");
    }
    {   // stop: entry then a drop through absorption low - 2 ticks
        TrendStrategy s(az_balance_cfg(), risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        int t = az_feed_balance(s, 19986, 19987, 300, 19989.5);
        az_bar(s, t / 60, t % 60, 19989, 19989, 19984, 19985, 100, 0.3);
        CHECK(out.size() == 2 && out[1].why == "az_stop", "absorption_zone: structural stop exits");
    }
    {   // t2 exit style: target 1 moves the stop to entry; a return to entry exits at break-even
        TrendConfig tc = az_balance_cfg(); tc.az_exit = "t2";
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        int t = az_feed_balance(s, 19986, 19987, 300, 19989.5);
        az_bar(s, t / 60, t % 60, 19990, 20001, 19990, 20000, 100, 0.6); ++t;         // t1 reached, no exit
        CHECK(out.size() == 1, "absorption_zone: t2 style holds through target 1");
        az_bar(s, t / 60, t % 60, 20000, 20000, 19988, 19988, 100, 0.3);
        CHECK(out.size() == 2 && out[1].why == "az_breakeven", "absorption_zone: t2 style exits at break-even after t1");
    }
    {   // day type: a steady one-way climb after the opening range → TREND up at +30 min
        TrendConfig tc; tc.mode = "absorption_zone"; tc.tf_min = 1; tc.az_or_bars = 3; tc.win_start = 930; tc.win_end = 1555;
        TrendStrategy s(tc, risk_cfg()); s.set_signal_callback([](OrbSignal, double, const std::string&) {}); s.reset_session();
        for (int i = 0; i < 3; ++i) az_bar(s, 9, 30 + i, 20000, 20005, 19995, 20000, 100, 0.5);
        for (int i = 0; i < 27; ++i) { const double o = 20006 + 3.0 * i; az_bar(s, 9, 33 + i, o, o + 4, o - 1, o + 3, 100, 0.75); }
        s.on_tick(OrbTick{at(10, 0, 0), 20090, 1, true});                               // closes the bar ending at +30 min
        CHECK(s.az_daytype() == 1 && s.az_daytype_dir() == 1, "absorption_zone: one-way climb classifies TREND up");
    }
    {   // day type: chop across the opening range and VWAP → BALANCE
        TrendConfig tc; tc.mode = "absorption_zone"; tc.tf_min = 1; tc.az_or_bars = 3; tc.win_start = 930; tc.win_end = 1555;
        TrendStrategy s(tc, risk_cfg()); s.set_signal_callback([](OrbSignal, double, const std::string&) {}); s.reset_session();
        for (int i = 0; i < 3; ++i) az_bar(s, 9, 30 + i, 20000, 20005, 19995, 20000, 100, 0.5);
        for (int i = 0; i < 27; ++i) {
            const bool up = (i / 2) % 2 == 0;
            az_bar(s, 9, 33 + i, 20000, up ? 20008 : 20002, up ? 19998 : 19992, up ? 20003 : 19997, 100, up ? 0.8 : 0.2);
        }
        s.on_tick(OrbTick{at(10, 0, 0), 20000, 1, true});                               // closes the bar ending at +30 min
        CHECK(s.az_daytype() == 2, "absorption_zone: two-sided chop classifies BALANCE");
    }


    // ── trend_confirm (2026-10-07): trend/momentum entries only when every confirmation agrees ──
    {   // clean uptrend + pullback to ema_fast + trigger → LONG at the trigger close
        TrendStrategy s(tcf_cfg(), risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session(); tcf_feed(s, 1, 0.7, 0.55, false);
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY && out[0].why == "tcf_pullback_long" && std::fabs(out[0].px - 20061.5) < 1e-9,
              "trend_confirm: uptrend pullback + trigger → LONG at the trigger close");
        // the signal row must record what the DECISION saw (2026-10-08: the fill-time read of a fresh,
        // empty forming bar reported vol_ok=false / vol_ratio 0 for an entry that passed at 1.44x)
        const TrendStrategy::TcfStatus* snap = s.tcf_entry_snapshot();
        CHECK(snap && snap->vol_ok && snap->vol_ratio > 0 && snap->er_ok && snap->flow_ok && snap->stage == "signal" && snap->bias == 1,
              "trend_confirm: entry snapshot keeps the trigger bar's confirmations");
    }
    {   // flat chop: no EMA stack, low efficiency → nothing
        TrendStrategy s(tcf_cfg(), risk_cfg()); int n = 0;
        s.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n; }); s.reset_session();
        tcf_feed(s, 1, 0.7, 0.55, true);
        CHECK(n == 0, "trend_confirm: chop does not enter");
    }
    {   // uptrend in price but the aggressors are selling (buy share 0.3) → no long
        TrendStrategy s(tcf_cfg(), risk_cfg()); int n = 0;
        s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY) ++n; }); s.reset_session();
        tcf_feed(s, 1, 0.3, 0.3, false);
        CHECK(n == 0, "trend_confirm: selling flow blocks the long");
    }
    {   // breakout entry: a new 10-bar high with volume inside a confirmed uptrend
        TrendConfig tc = tcf_cfg(); tc.tcf_entry = "breakout"; tc.tcf_vol_mult = 0.0;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session(); tcf_feed(s, 1, 0.7, 0.55, false);
        CHECK(!out.empty() && out[0].sig == OrbSignal::BUY && out[0].why == "tcf_breakout_long", "trend_confirm: breakout entry fires LONG");
    }
    {   // structural stop: entry at 20061.50, then a drop through the pullback low - 0.25 ATR
        TrendStrategy s(tcf_cfg(), risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session(); int t = tcf_feed(s, 1, 0.7, 0.55, false);
        az_bar(s, t / 60, t % 60, 20061, 20061, 20040, 20041, 100, 0.2);
        CHECK(out.size() == 2 && out[1].why == "tcf_stop", "trend_confirm: structural stop exits");
    }
    {   // trail: +1R and more, then a pullback of one ATR from the best price
        TrendStrategy s(tcf_cfg(), risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session(); int t = tcf_feed(s, 1, 0.7, 0.55, false);
        az_bar(s, t / 60, t % 60, 20062, 20085, 20062, 20084, 100, 0.8); ++t;         // +23 pts (> 1R)
        az_bar(s, t / 60, t % 60, 20084, 20084, 20060, 20062, 100, 0.2);               // gives it back
        CHECK(out.size() == 2 && out[1].why == "tcf_trail", "trend_confirm: trail exits after +1R");
    }
    {   // volatility confirmation: tf ATR in points must sit inside [tcf_min_atr, tcf_max_atr]
        TrendConfig lo = tcf_cfg(); lo.tcf_min_atr = 50.0;                              // fixture ATR is ~4-5 pts
        TrendStrategy s1(lo, risk_cfg()); int n1 = 0;
        s1.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n1; }); s1.reset_session();
        tcf_feed(s1, 1, 0.7, 0.55, false);
        TrendConfig hi = tcf_cfg(); hi.tcf_max_atr = 1.0;
        TrendStrategy s2(hi, risk_cfg()); int n2 = 0;
        s2.set_signal_callback([&](OrbSignal, double, const std::string&) { ++n2; }); s2.reset_session();
        tcf_feed(s2, 1, 0.7, 0.55, false);
        CHECK(n1 == 0 && n2 == 0, "trend_confirm: ATR below tcf_min_atr / above tcf_max_atr blocks the entry");
    }
    {   // mirror: downtrend + pullback up to ema_fast + trigger → SHORT
        TrendStrategy s(tcf_cfg(), risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session(); tcf_feed(s, -1, 0.7, 0.55, false);
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::SELL && out[0].why == "tcf_pullback_short", "trend_confirm: downtrend fires SHORT");
    }

    // ── trend_confirm live status (manual-signal dashboard, 2026-10-07): stage progression ──
    {
        TrendConfig tc = tcf_cfg(); tc.tcf_ema_fast = 2; tc.tcf_pb_tol_atr = 0.0; tc.tcf_vol_mult = 0.0;
        TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out;
        s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); });
        s.reset_session();
        int t = 9 * 60 + 30; double px = 20000;
        auto B = [&](double o, double h, double l, double c, double share) { az_bar(s, t / 60, t % 60, o, h, l, c, 100, share); ++t; };
        auto close_now = [&](double p) { s.on_tick(OrbTick{at(t / 60, t % 60, 0), p, 1, true}); };
        for (int i = 0; i < 3; ++i) { B(px, px + 1, px, px + 1, 0.8); px += 6; }
        close_now(px);
        CHECK(s.tcf_status(at(t / 60, t % 60, 1)).stage == "no_trend", "tcf_status: too few bars → no_trend");
        // narrow gap-up bars: price stays ABOVE EMA-fast (no touch) → trend
        for (int i = 0; i < 22; ++i) { B(px, px + 1, px, px + 1, 0.8); px += 6; }
        close_now(px);
        auto st = s.tcf_status(at(t / 60, t % 60, 1));
        CHECK(st.stage == "trend" && st.bias == 1 && st.ema_stack && st.er_ok && !st.touched, "tcf_status: clean climb, no touch → trend");
        // pullback into EMA-fast on SELLING flow → pullback (waiting: flow not back yet)
        const double top = px - 5;
        B(top, top, top - 4, top - 3, 0.1);                                 // shallow dip into EMA-fast
        B(top - 3, top - 2, top - 4, top - 3, 0.1);
        close_now(top - 3);
        st = s.tcf_status(at(t / 60, t % 60, 1));
        CHECK(st.stage == "pullback" && st.touched && !st.flow_ok, "tcf_status: EMA touch with sellers → pullback");
        // buyers return but no close above the prior high yet → trigger_ready (only the trigger close missing)
        B(top - 3, top - 2.5, top - 3.5, top - 2.75, 0.95);
        B(top - 2.75, top - 2.5, top - 3.25, top - 3, 0.95);                 // closes below the prior high: no trigger
        close_now(top - 3);
        st = s.tcf_status(at(t / 60, t % 60, 1));
        CHECK(st.stage == "trigger_ready" && st.flow_ok && st.trigger_dist > 0, "tcf_status: flow back, trigger pending → trigger_ready");
        CHECK(out.empty(), "tcf_status: no signal while a stage is incomplete");
    }

    // ── vwap_wave (2026-10-27): pierce VWAP + 2 SD, close back inside, EMA cross toward VWAP → fade; sign -1 = the buy mirror ──
    {
        // 40 heavy two-sided bars pin VWAP at 20000 (SD ~5, 2 SD band ~20010), a light ramp through the band, a close-back
        // bar with the wave top at 20030, then lower closes until EMA3 crosses below EMA8. `fall_to` = the final close.
        auto ww_run = [&](int sign, double fall_to, int last_entry, double& stop_pts, std::string& why, bool skip_fomc = false, bool fomc_day = false) {
            TrendConfig tc; tc.mode = "vwap_wave"; tc.tf_min = 1; tc.ema_fast = 3; tc.ema_slow = 8; tc.ww_k = 2.0;
            tc.ww_last_entry = last_entry; tc.win_start = 930; tc.win_end = 1555; tc.skip_fomc_day = skip_fomc;
            TrendStrategy s(tc, risk_cfg()); std::vector<Rec> out; stop_pts = 0; why.clear();
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) {
                out.push_back({g, p, w}); if (g == OrbSignal::BUY || g == OrbSignal::SELL) stop_pts = s.take_stop_dist(); });
            s.reset_session();
            s.set_event_day(fomc_day, fomc_day);
            int t = 9 * 60 + 30;
            auto B = [&](double o, double h, double l, double c, int v) {
                auto m = [&](double x) { return sign > 0 ? x : 40000 - x; };
                if (sign > 0) az_bar(s, t / 60, t % 60, m(o), m(h), m(l), m(c), v, 0.5);
                else          az_bar(s, t / 60, t % 60, m(o), m(l), m(h), m(c), v, 0.5);
                ++t;
            };
            for (int i = 0; i < 40; ++i) B(20000, 20005, 19995, i % 2 ? 20005 : 19995, 2000);
            B(20000, 20016, 20000, 20015, 8); B(20015, 20026, 20015, 20025, 8);   // through the band, closing beyond it
            B(20025, 20030, 20005, 20005, 8);                                     // wave top 20030, closes back inside
            B(20005, 20006, 20003, 20003, 8); B(20003, 20004, fall_to, fall_to, 8);
            s.on_tick(OrbTick{at(t / 60, t % 60, 0), sign > 0 ? fall_to : 40000 - fall_to, 1, true});
            int n = 0; for (const Rec& r : out) if (r.sig == OrbSignal::BUY || r.sig == OrbSignal::SELL) { ++n; why = r.why; }
            return n;
        };
        double sd = 0; std::string why;
        CHECK(ww_run(+1, 20002, 0, sd, why) == 1 && why == "vwap_wave_short", "vwap_wave: SELL the EMA cross after the close back inside the upper band");
        CHECK(std::fabs(sd - (20030 - 20002 + 0.25)) < 1e-6, "vwap_wave: stop distance = the wave top + 1 tick");
        CHECK(ww_run(-1, 20002, 0, sd, why) == 1 && why == "vwap_wave_long", "vwap_wave: BUY the mirror at the lower band");
        CHECK(std::fabs(sd - 28.25) < 1e-6, "vwap_wave: buy stop below the wave low + 1 tick");
        CHECK(ww_run(+1, 19990, 0, sd, why) == 0, "vwap_wave: silent when the cross bar already closed through VWAP");
        CHECK(ww_run(+1, 20002, 1000, sd, why) == 0, "vwap_wave: silent after ww_last_entry");
        // FOMC skip (2026-10-28, founder: the London wave lost on FOMC days in every period — ww_ldn5_* set skip_fomc_day)
        CHECK(ww_run(+1, 20002, 0, sd, why, true, true) == 0, "vwap_wave: skip_fomc_day → no entry on an FOMC decision day");
        CHECK(ww_run(+1, 20002, 0, sd, why, true, false) == 1, "vwap_wave: skip_fomc_day → a normal day still trades");
        CHECK(ww_run(+1, 20002, 0, sd, why, false, true) == 1, "vwap_wave: skip_fomc_day off → an FOMC day trades (default unchanged)");
    }

    {
        // vwap_level (2026-10-30, the NY VWAP trend book — research/programs/ny_e2e.cpp): 1-minute bars as 8 ticks of 10 lots; the
        // harness keeps its own tick VWAP / SD of today's session so the expected stop (level − 0.5 SD) is exact.
        std::printf("\n[vwap_level]\n");
        const int64_t DAY = 86'400'000'000LL;
        struct Vw { double pv = 0, pv2 = 0, v = 0; double vwap() const { return v > 0 ? pv / v : 0; }
                    double sd() const { const double m = pv / v; return std::sqrt(std::max(0.0, pv2 / v - m * m)); } };
        // ticks k0 .. 7 of a bar (k0 > 0 = the first ticks were fed by hand)
        auto vbar = [&](TrendStrategy& s, Vw* w, int day_off, int h, int m, double o, double hi, double lo, double c, int k0 = 0) {
            const double path[4] = {o, hi, lo, c};
            for (int k = k0; k < 8; ++k) {
                const double p = path[std::min(3, k / 2)];
                s.on_tick(OrbTick{at(h, m, k * 7) + day_off * DAY, p, 10, k % 2 == 0});
                if (w && h * 60 + m >= 9 * 60 + 30) { w->pv += p * 10; w->pv2 += p * p * 10; w->v += 10; }
            }
        };
        // the engine books a bar on the next minute's first tick, which is already in its session VWAP by then
        auto first_tick = [&](TrendStrategy& s, Vw& w, int h, int m, double p) {
            s.on_tick(OrbTick{at(h, m, 0), p, 10, true}); w.pv += p * 10; w.pv2 += p * p * 10; w.v += 10;
        };
        auto make = [&](const std::string& cells, std::vector<Rec>& out, double& sd) {
            TrendConfig tc; tc.mode = "vwap_level"; tc.tf_min = 1; tc.win_start = 930; tc.win_end = 1555; tc.vl_cells = cells;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            auto s = std::make_unique<TrendStrategy>(tc, rc);
            TrendStrategy* sp = s.get();
            s->set_signal_callback([&out, &sd, sp](OrbSignal g, double p, const std::string& w) { out.push_back({g, p, w}); if (g == OrbSignal::BUY || g == OrbSignal::SELL) sd = sp->take_stop_dist(); });
            s->reset_session();
            for (int mm = 9 * 60 + 30; mm < 16 * 60; ++mm) vbar(*s, nullptr, -1, mm / 60, mm % 60, 20000, 20000.25, 19999.75, 20000);   // yesterday: flat, closes 20000
            s->reset_session(); s->set_day_atr(100.0);
            return s;
        };
        // rising session: close +1 pt/min from `open`; a wick bar at minute `wick_at` (0 = none) dips below VWAP and closes back above
        auto rising = [&](TrendStrategy& s, Vw& w, double open, int from_min, int to_min, int wick_at, double& wick_close, double& exp_stop) {
            double prev = open; wick_close = 0; exp_stop = 0; bool pend = false;
            for (int mm = from_min; mm <= to_min; ++mm) {
                int k0 = 0;
                if (pend) {   // the bar after the wick: its first tick books the wick bar — the engine's VWAP / SD then include it
                    first_tick(s, w, mm / 60, mm % 60, prev); k0 = 1; pend = false;
                    exp_stop = wick_close - (w.vwap() - 0.5 * w.sd());
                }
                if (mm == to_min) { vbar(s, &w, 0, mm / 60, mm % 60, prev, prev + 0.25, prev - 0.25, prev, k0); break; }   // closes the last one
                const double c = prev + 1.0;
                if (mm == wick_at) {
                    const double lo = w.vwap() - 1.0, cl = prev + 0.5;
                    vbar(s, &w, 0, mm / 60, mm % 60, prev, cl + 0.25, lo, cl, k0); prev = cl; wick_close = cl; pend = true;
                } else { vbar(s, &w, 0, mm / 60, mm % 60, prev, c + 0.25, prev - 0.25, c, k0); prev = c; }
            }
        };
        std::vector<Rec> out; double sd = 0, wc = 0, es = 0; Vw w;
        auto s = make("0935:G0:EW,EB", out, sd); rising(*s, w, 20000, 9 * 60 + 30, 9 * 60 + 50, 9 * 60 + 45, wc, es);
        CHECK(out.size() == 1 && out[0].sig == OrbSignal::BUY && out[0].why == "vwap_level_wick_long" && std::fabs(out[0].px - wc) < 1e-9,
              "vwap_level: rising VWAP, a wick through VWAP that closes back above → LONG at the wick bar's close (09:35 slot, G0)");
        CHECK(std::fabs(sd - es) < 1e-6, "vwap_level: stop = the level (VWAP) − 0.5 SD, handed over as the per-trade distance");
        out.clear(); w = Vw{}; s = make("0935:G0:EW,EB", out, sd); rising(*s, w, 20000, 9 * 60 + 30, 9 * 60 + 50, 0, wc, es);
        CHECK(out.empty(), "vwap_level: the same rise with no wick → no entry");
        out.clear(); w = Vw{}; s = make("0935:G0:EW,EB", out, sd);
        for (int mm = 9 * 60 + 30; mm < 9 * 60 + 45; ++mm) vbar(*s, &w, 0, mm / 60, mm % 60, 20000, 20000.25, 19999.75, 20000);
        vbar(*s, &w, 0, 9, 45, 20000, 20000.75, 19997, 20000.5); vbar(*s, &w, 0, 9, 46, 20000.5, 20000.75, 20000.25, 20000.5);
        CHECK(out.empty(), "vwap_level: a wick with no VWAP slope (G0 fails) → no entry");
        out.clear(); w = Vw{}; s = make("1000:G1:EW", out, sd); rising(*s, w, 20000, 9 * 60 + 30, 9 * 60 + 50, 9 * 60 + 45, wc, es);
        CHECK(out.empty(), "vwap_level: the 09:35 slot has no cell → the 09:45 wick is ignored");
        out.clear(); w = Vw{}; s = make("1000:G1:EW", out, sd); rising(*s, w, 20030, 9 * 60 + 30, 10 * 60 + 10, 10 * 60 + 5, wc, es);
        CHECK(out.size() == 1 && out[0].why == "vwap_level_wick_long" && std::fabs(out[0].px - wc) < 1e-9 && std::fabs(sd - es) < 1e-6,
              "vwap_level G1: +0.3 ATR gap up, a straight path to 10:00 on the gap side → the 10:05 wick trades");
        out.clear(); w = Vw{}; s = make("1000:G1:EW", out, sd); rising(*s, w, 20000, 9 * 60 + 30, 10 * 60 + 10, 10 * 60 + 5, wc, es);
        CHECK(out.empty(), "vwap_level G1: no open gap → the G1 cell stays closed (the same wick, no trade)");
        // EB: the wick's break, taken on the tick that crosses the wick bar's high + 1 tick
        out.clear(); w = Vw{}; s = make("0935:G0:EB", out, sd); rising(*s, w, 20000, 9 * 60 + 30, 9 * 60 + 46, 9 * 60 + 45, wc, es);
        CHECK(out.empty(), "vwap_level EB: the wick bar alone (EW not in the cell) → nothing yet");
        s->on_tick(OrbTick{at(9, 47, 0), wc, 10, true}); s->on_tick(OrbTick{at(9, 47, 5), wc + 0.5, 10, true});
        CHECK(out.size() == 1 && out[0].why == "vwap_level_wick_break_long" && std::fabs(out[0].px - (wc + 0.5)) < 1e-9 && sd > es,
              "vwap_level EB: the next bar trades through the wick high + 1 tick → LONG at that tick, stop from the wick's level");
        out.clear(); w = Vw{}; s = make("0935:G0:EB", out, sd); rising(*s, w, 20000, 9 * 60 + 30, 9 * 60 + 46, 9 * 60 + 45, wc, es);
        s->on_tick(OrbTick{at(9, 47, 0), wc - 20.0, 10, false}); s->on_tick(OrbTick{at(9, 47, 5), wc + 0.5, 10, true});
        CHECK(out.empty(), "vwap_level EB: the wick low gives way first → the pending break is cancelled");
        // EC: a rise, a four-bar dip that drags EMA 7 under EMA 9, then the recovery bar whose close crosses them back → LONG at that
        // close (the harness runs the same EMAs to name the bar), stop 0.10 × the prior-day ATR
        out.clear(); w = Vw{}; s = make("0935:G0:EC", out, sd);
        std::vector<double> ec; for (int i = 1; i <= 15; ++i) ec.push_back(20000 + i);
        for (double c : {20012.0, 20009.0, 20006.0, 20003.0, 20010.0, 20014.0, 20018.0, 20022.0}) ec.push_back(c);
        double e7 = 0, e9 = 0, pd = 0, exp_px = 0, prev = 20000;
        for (size_t i = 0; i < ec.size(); ++i) {
            const int mm = 9 * 60 + 30 + (int)i; const double c = ec[i];
            vbar(*s, &w, 0, mm / 60, mm % 60, prev, std::max(prev, c) + 0.25, std::min(prev, c) - 0.25, c); prev = c;
            if (i == 0) { e7 = e9 = c; pd = 0; continue; }
            e7 += (c - e7) * 0.25; e9 += (c - e9) * 0.2; const double d = e7 - e9;
            if (exp_px == 0 && i >= 5 && d > 0 && pd <= 0) exp_px = c;
            pd = d;
        }
        vbar(*s, &w, 0, 9, 30 + (int)ec.size(), prev, prev + 0.25, prev - 0.25, prev);
        CHECK(exp_px > 20005 && out.size() == 1 && out[0].why == "vwap_level_ema_cross_long" && std::fabs(out[0].px - exp_px) < 1e-9 && std::fabs(sd - 10.0) < 1e-9,
              "vwap_level EC: the EMA 7/9 cross after the dip, above a rising VWAP → LONG at that close, stop 0.10 × ATR");
        out.clear(); w = Vw{}; s = make("0935:G0:EW", out, sd); prev = 20000;
        for (size_t i = 0; i < ec.size(); ++i) { const int mm = 9 * 60 + 30 + (int)i; const double c = ec[i];
            vbar(*s, &w, 0, mm / 60, mm % 60, prev, std::max(prev, c) + 0.25, std::min(prev, c) - 0.25, c); prev = c; }
        vbar(*s, &w, 0, 9, 30 + (int)ec.size(), prev, prev + 0.25, prev - 0.25, prev);
        CHECK(out.empty(), "vwap_level: the same path with only EW in the cell → the EMA cross alone does not trade");
    }


    // ── wick_flag (2026-11-04, docs/flags_playbook.md): a 1m bull flag in a straight up-session → buy stop past the wick candle ──
    {
        struct Out { OrbSignal g; double px, stop, tgt, tpr; std::string why; };
        double max_stop = 0.0, pass_usd = 0.0, pass_seed = 0.0; int qty = 1;     // 2026-11-29: the wide-stop skip and the pass exit
        std::string ahead_file;                                                  // 2026-12-14: the level-ahead skip
        auto run = [&](bool trigger, bool wick_breaks_first, double pnl_before, std::vector<Out>& out) {
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth";
            tc.wf_max_stop_pts = max_stop; tc.wf_pass_usd = pass_usd; tc.wf_ahead_file = ahead_file;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5; rc.qty = qty;
            auto s = std::make_unique<TrendStrategy>(tc, rc);
            s->seed_pass_pnl(pass_seed);
            s->set_signal_callback([&, sp = s.get()](OrbSignal g, double p, const std::string& w) {
                if (g == OrbSignal::BUY || g == OrbSignal::SELL) out.push_back({g, p, sp->take_stop_hint(), sp->take_target_px(), sp->take_tp_r(), w}); });
            s->reset_session();
            if (pnl_before != 0) s->notify_trade_filled(OrbSignal::FLATTEN_EOD, "test", pnl_before);
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(*s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }   // 09:30-09:44 slow rise
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(*s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); } // pole to 127.75
            az_bar(*s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5);           // flag bar 1
            az_bar(*s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);             // the wick candle: low 120, close in the upper half
            if (wick_breaks_first) s->on_tick(OrbTick{at(9, 52, 1), 119.5, 1, false});
            s->on_tick(OrbTick{at(9, 52, 5), trigger ? 125.5 : 124.75, 1, true});
            s->on_tick(OrbTick{at(9, 53, 1), 125.0, 1, true});
        };
        std::vector<Out> a; run(true, false, 0, a);
        CHECK(a.size() == 1 && a[0].g == OrbSignal::BUY && std::fabs(a[0].px - 125.25) < 1e-9 && std::fabs(a[0].stop - 119.75) < 1e-9 && a[0].why == "wick_flag_1m",
              "wick_flag: BUY at the wick candle high + 1 tick (125.25), stop 1 tick under the wick (119.75)");
        CHECK(!a.empty() && std::fabs(a[0].tgt - (125.25 + 26.0)) < 1e-9 && std::fabs(a[0].tpr - 26.0 / 5.5) < 1e-9,
              "wick_flag: target = entry + the pole (26 pts) as a price (paper) and as 26 / 5.5 R (live)");
        std::vector<Out> b; run(false, false, 0, b);
        CHECK(b.empty(), "wick_flag: no trade until the wick candle's high is taken out");
        std::vector<Out> c; run(true, true, 0, c);
        CHECK(c.empty(), "wick_flag: the wick's low trades first → the stop order is cancelled");
        std::vector<Out> d; run(true, false, 50.0, d);
        CHECK(d.empty(), "wick_flag: the day is already green (+$50 closed) → no new flag (wf_green_stop)");
        std::vector<Out> e; run(true, false, -50.0, e);
        CHECK(e.size() == 1, "wick_flag: a red day keeps trading flags");
        // the stop is 5.5 pts from the entry (125.25 → 119.75)
        std::vector<Out> k1; max_stop = 5.0; run(true, false, 0, k1); max_stop = 0.0;
        CHECK(k1.empty(), "wick_flag: stop 5.5 pts > wf_max_stop_pts 5 → the flag is skipped");
        std::vector<Out> k2; max_stop = 5.5; run(true, false, 0, k2); max_stop = 0.0;
        CHECK(k2.size() == 1, "wick_flag: stop 5.5 pts = wf_max_stop_pts 5.5 → taken (only OVER the limit is skipped)");
        // wf_ahead_file (2026-12-14): the entry is 125.25 long; a level above it within the band skips the flag
        { const time_t sec = (time_t)(at(9, 30) / 1'000'000LL) - 5 * 3600; struct tm g{}; gmtime_r(&sec, &g);   // the session's ET date (EST or EDT: same day)
          char day[16]; std::snprintf(day, sizeof day, "%04d-%02d-%02d", g.tm_year + 1900, g.tm_mon + 1, g.tm_mday);
          const std::string path = "/tmp/test_wf_ahead_" + std::to_string((long)getpid()) + ".txt";
          auto with = [&](const char* rest, std::vector<Out>& o) {
              std::FILE* f = std::fopen(path.c_str(), "w"); if (rest) std::fprintf(f, "# date,level,band\n%s,%s\n", day, rest); else std::fprintf(f, "# empty\n"); std::fclose(f);
              ahead_file = path; run(true, false, 0, o); ahead_file.clear(); };
          std::vector<Out> h1; with("127.25,3.0", h1);
          CHECK(h1.empty(), "wick_flag: wf_ahead_file — level 2 pts ahead of a long entry, band 3 → the flag is skipped");
          std::vector<Out> h2; with("130.25,3.0", h2);
          CHECK(h2.size() == 1, "wick_flag: wf_ahead_file — level 5 pts ahead, band 3 → taken");
          std::vector<Out> h3; with("124.25,3.0", h3);
          CHECK(h3.size() == 1, "wick_flag: wf_ahead_file — level BEHIND the long entry → taken");
          std::vector<Out> h4; with(nullptr, h4);
          CHECK(h4.size() == 1, "wick_flag: wf_ahead_file — no line for the session → no skip");
          std::remove(path.c_str()); }
        // pass exit: $ per point × contracts from the risk config; the flag's own target is +26 pts (151.25)
        { const double pv = risk_cfg().point_value;
          std::vector<Out> p1; qty = 2; pass_usd = 10.0 * pv * 2; run(true, false, 0, p1);        // 10 pts at 2 contracts + 0.5 pad → 135.75
          CHECK(p1.size() == 1 && std::fabs(p1[0].tgt - 135.75) < 1e-9 && std::fabs(p1[0].tpr - 10.5 / 5.5) < 1e-9,
                "wick_flag pass exit: target moved to entry + remaining $ ÷ ($/pt × qty) + 0.5 pt (135.75), in R for the live bracket");
          std::vector<Out> p2; pass_usd = 100.0 * pv * 2; run(true, false, 0, p2);
          CHECK(p2.size() == 1 && std::fabs(p2[0].tgt - 151.25) < 1e-9, "wick_flag pass exit: the flag's own target is nearer → unchanged");
          std::vector<Out> p3; pass_usd = 10.0 * pv * 2; pass_seed = 4.0 * pv * 2; run(true, false, 0, p3);   // 4 of the 10 pts already banked → 6.5 pts
          CHECK(p3.size() == 1 && std::fabs(p3[0].tgt - 131.75) < 1e-9, "wick_flag pass exit: closed profit so far shortens the distance (131.75)");
          std::vector<Out> p4; pass_seed = 10.0 * pv * 2; run(true, false, 0, p4);
          CHECK(p4.empty(), "wick_flag pass exit: target already reached → no new flag");
          std::vector<Out> p5; pass_seed = -3.3 * pv * 2; run(true, false, 0, p5);                // 13.3 + 0.5 = 13.8 → rounded UP to a tick: 139.25
          CHECK(p5.size() == 1 && std::fabs(p5[0].tgt - 139.25) < 1e-9, "wick_flag pass exit: after a loss the distance grows and is rounded away from the entry to a tick (139.25)");
          qty = 1; pass_usd = 0.0; pass_seed = 0.0; }
        // wf_sess_start / wf_sess_len (2026-11-09): the same flag in a session that starts at 03:00 — traded only when the flag session
        // starts there (the default 09:30 session ignores 03:00 bars)
        auto sess_run = [&](int sess_start, int h0) {
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.wf_from = 15; tc.wf_to = 90; tc.session = "rth";
            tc.wf_sess_start = sess_start; tc.wf_sess_len = 385; tc.win_start = 300; tc.win_end = 925;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            auto s = std::make_unique<TrendStrategy>(tc, rc); int n = 0; double px = 0;
            s->set_signal_callback([&](OrbSignal g, double p, const std::string&) { if (g == OrbSignal::BUY || g == OrbSignal::SELL) { ++n; px = p; } });
            s->reset_session();
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(*s, h0, i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(*s, h0, 15 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(*s, h0, 20, 127.5, 127.5, 123, 124, 80, 0.5);
            az_bar(*s, h0, 21, 124, 125, 120, 124.5, 80, 0.5);
            s->on_tick(OrbTick{at(h0, 22, 5), 125.5, 1, true});
            s->on_tick(OrbTick{at(h0, 23, 1), 125.0, 1, true});
            return std::make_pair(n, px);
        };
        const auto s03 = sess_run(300, 3), s0930 = sess_run(930, 3);
        CHECK(s03.first == 1 && std::fabs(s03.second - 125.25) < 1e-9, "wick_flag: wf_sess_start 0300 trades the 03:00 flag (BUY 125.25)");
        CHECK(s0930.first == 0, "wick_flag: the default 09:30 flag session ignores the same bars at 03:00");
        // wf_trail_r (2026-11-09): no target; the stop trails 0.5 R behind the best high at each completed 1-minute bar, never loosens
        {
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth"; tc.wf_trail_r = 0.5;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            auto s = std::make_unique<TrendStrategy>(tc, rc); double tgt = -1, tpr = -1; int n = 0;
            s->set_signal_callback([&, sp = s.get()](OrbSignal g, double, const std::string&) {
                if (g == OrbSignal::BUY || g == OrbSignal::SELL) { ++n; sp->take_stop_hint(); tgt = sp->take_target_px(); tpr = sp->take_tp_r(); } });
            s->reset_session();
            CHECK(std::isnan(s->wf_trail_stop()) && s->wf_trail_on(), "wick_flag trail: no stop before an entry, trail mode on");
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(*s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(*s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(*s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5);
            az_bar(*s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            s->on_tick(OrbTick{at(9, 52, 5), 125.5, 1, true});                       // entry 125.25, R = 5.5
            CHECK(n == 1 && tgt == 0.0 && tpr == 0.0, "wick_flag trail: the entry carries no target (price 0, R 0)");
            CHECK(std::fabs(s->wf_trail_stop() - 119.75) < 1e-9, "wick_flag trail: starts at the wick stop (119.75)");
            s->on_tick(OrbTick{at(9, 53, 1), 125.0, 1, true});                       // closes the 09:52 bar (high 125.5)
            CHECK(std::fabs(s->wf_trail_stop() - 122.75) < 1e-9, "wick_flag trail: after the entry bar the stop = 125.50 − 2.75 = 122.75");
            az_bar(*s, 9, 53, 125.0, 130.0, 124.5, 129.5, 80, 0.5);
            s->on_tick(OrbTick{at(9, 54, 1), 129.0, 1, true});
            CHECK(std::fabs(s->wf_trail_stop() - 127.25) < 1e-9, "wick_flag trail: a new high 130 → stop 127.25");
            az_bar(*s, 9, 54, 129.0, 128.5, 127.5, 128.0, 80, 0.5);
            s->on_tick(OrbTick{at(9, 55, 1), 128.0, 1, true});
            CHECK(std::fabs(s->wf_trail_stop() - 127.25) < 1e-9, "wick_flag trail: a lower bar never loosens the stop");
            s->notify_trade_filled(OrbSignal::FLATTEN_EOD, "stop", 40.0);
            CHECK(std::isnan(s->wf_trail_stop()), "wick_flag trail: no stop once the position is closed");
        }
        // risk sizing: $55 at the 5.5-pt stop on MNQ ($2/pt) → 5 contracts; $1,000 → capped at qty_max 10; off → 0 (config qty)
        auto units = [&](double risk_usd) {
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.wf_risk_usd = risk_usd;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5; rc.point_value = 2.0; rc.qty_max = 10;
            TrendStrategy s(tc, rc); int u = -1;
            s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY) u = s.last_units(); });
            s.reset_session();
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            s.on_tick(OrbTick{at(9, 52, 5), 125.5, 1, true});
            return u;
        };
        CHECK(units(55.0) == 5 && units(1000.0) == 10 && units(0.0) == 0, "wick_flag: wf_risk_usd sizes to the stop (5 contracts), capped by qty_max (10), off = config qty");
        // wf_first_pb: flag 1 (pole top 09:49) never triggers (09:52 stays under its 125.25 trigger); a second pole to 145.00 then
        // flags again → with wf_first_pb that is the leg's SECOND flag and is skipped; without it, it trades (BUY 141.50, stop 136.00)
        auto second = [&](bool first_pb) {
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.wf_first_pb = first_pb;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            TrendStrategy s(tc, rc); std::vector<Out> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) {
                if (g == OrbSignal::BUY || g == OrbSignal::SELL) out.push_back({g, p, s.take_stop_hint(), s.take_target_px(), s.take_tp_r(), w}); });
            s.reset_session();
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);   // flag 1
            az_bar(s, 9, 52, 124.5, 125, 124.25, 124.75, 80, 0.5);                                              // flag 1's order expires
            for (int j = 0; j < 5; ++j) { const double o = 124.75 + 4 * j; az_bar(s, 9, 53 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); } // pole 2 → 145.00
            az_bar(s, 9, 58, 144.75, 144.75, 139.25, 140.25, 80, 0.5); az_bar(s, 9, 59, 140.25, 141.25, 136.25, 140.75, 80, 0.5);
            s.on_tick(OrbTick{at(10, 0, 5), 141.75, 1, true});
            return out;
        };
        const auto f0 = second(false), f1 = second(true);
        CHECK(f0.size() == 1 && std::fabs(f0[0].px - 141.5) < 1e-9 && std::fabs(f0[0].stop - 136.0) < 1e-9,
              "wick_flag: without wf_first_pb the leg's second flag trades (BUY 141.50, stop 136.00)");
        CHECK(f1.empty(), "wick_flag: wf_first_pb skips the second flag of the same leg");
        { std::vector<Out> g; TrendConfig tc; (void)tc; run(true, false, 0, g);
          CHECK(g.size() == 1, "wick_flag: the leg's first flag still trades (re-run of the base case)"); }
        // wf_gap: a full prior session closing at pc, then the base bull flag (09:30 open 100). Prior close 95 → gap up → the bull
        // flag trades; 105 → gap down → no bull flag; no prior session → no flag at all.
        auto gap_run = [&](double pc, bool prior) {
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth"; tc.wf_gap = true;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            TrendStrategy s(tc, rc); int n = 0;
            s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY || g == OrbSignal::SELL) ++n; });
            const int64_t day = 86400LL * 1'000'000LL;
            if (prior) { s.on_tick(OrbTick{at(9, 30) - day, pc, 1, true}); close_rth(s, pc, -day); }
            s.reset_session();
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            s.on_tick(OrbTick{at(9, 52, 5), 125.5, 1, true});
            return n;
        };
        CHECK(gap_run(95.0, true) == 1, "wick_flag: wf_gap takes a bull flag after a gap up (prior close 95, open 100)");
        CHECK(gap_run(105.0, true) == 0, "wick_flag: wf_gap skips a bull flag after a gap down (prior close 105)");
        CHECK(gap_run(95.0, false) == 0, "wick_flag: wf_gap takes no flag without a prior full session");
        // wf_entry (2026-11-06_flag_pullback_entry.md): the same 1m bull flag (pole 101.75→127.75, flag low 120, wick candle 120-125)
        // with a LIMIT inside it instead of the break. wickmid = (125 + 120) / 2 = 122.50; flagmid = (127.75 + 120) / 2 → 124.00 with the
        // stop 1 tick under the flag low (119.75). The target stays at the break's price (125.25 + 26 = 151.25).
        auto pb_run = [&](const char* mode, std::vector<double> ticks) {
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth"; tc.wf_entry = mode;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            TrendStrategy s(tc, rc); std::vector<Out> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) {
                if (g == OrbSignal::BUY || g == OrbSignal::SELL) out.push_back({g, p, s.take_stop_hint(), s.take_target_px(), s.take_tp_r(), w}); });
            s.reset_session();
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            int sec = 1; for (double px : ticks) s.on_tick(OrbTick{at(9, 52, sec++), px, 1, true});
            return out;
        };
        { auto w = pb_run("wickmid", {124.0, 122.5, 125.5});
          CHECK(w.size() == 1 && std::fabs(w[0].px - 122.5) < 1e-9 && std::fabs(w[0].stop - 119.75) < 1e-9 && std::fabs(w[0].tgt - 151.25) < 1e-9
                && std::fabs(w[0].tpr - 28.75 / 2.75) < 1e-9, "wick_flag: wf_entry wickmid — limit fill at the wick candle's middle (122.50), same stop and target"); }
        { auto w = pb_run("wickmid", {125.5, 122.5});
          CHECK(w.empty(), "wick_flag: wf_entry wickmid — the break trades first → no pullback, no trade"); }
        { auto f = pb_run("flagmid", {124.25, 124.0});
          CHECK(f.size() == 1 && std::fabs(f[0].px - 124.0) < 1e-9 && std::fabs(f[0].stop - 119.75) < 1e-9 && std::fabs(f[0].tgt - 151.25) < 1e-9,
                "wick_flag: wf_entry flagmid — limit at the flag's middle (124.00), stop 1 tick under the flag low"); }
        { auto b0 = pb_run("break", {122.5, 125.5});
          CHECK(b0.size() == 1 && std::fabs(b0[0].px - 125.25) < 1e-9, "wick_flag: wf_entry break (default) — unchanged, buys the 125.25 break"); }
        // wf_trig_ticks / wf_confirm (2026-11-06_flag_battery7.md) on the same flag (wick candle 120-125)
        auto kn_run = [&](int ticks, bool confirm, std::vector<std::pair<int, double>> prints) {   // (second offset from 09:52:00, price)
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth";
            tc.wf_trig_ticks = ticks; tc.wf_confirm = confirm;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            TrendStrategy s(tc, rc); std::vector<Out> out;
            s.set_signal_callback([&](OrbSignal g, double p, const std::string& w) {
                if (g == OrbSignal::BUY || g == OrbSignal::SELL) out.push_back({g, p, s.take_stop_hint(), s.take_target_px(), s.take_tp_r(), w}); });
            s.reset_session();
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            for (auto [sec, px] : prints) s.on_tick(OrbTick{at(9, 52, sec), px, 1, true});
            return out;
        };
        { auto o = kn_run(3, false, {{5, 125.5}, {6, 125.75}});
          CHECK(o.size() == 1 && std::fabs(o[0].px - 125.75) < 1e-9, "wick_flag: wf_trig_ticks 3 — the break trigger is 3 ticks past the wick (125.75), not 125.25"); }
        { auto o = kn_run(1, true, {{5, 125.5}, {40, 125.75}, {65, 125.5}});
          CHECK(o.size() == 1 && std::fabs(o[0].px - 125.75) < 1e-9 && std::fabs(o[0].stop - 119.75) < 1e-9,
                "wick_flag: wf_confirm — the 09:52 bar closes beyond the trigger → enter at that close (125.75), same stop"); }
        { auto o = kn_run(1, true, {{5, 125.5}, {40, 124.75}, {65, 125.0}});
          CHECK(o.empty(), "wick_flag: wf_confirm — the bar closes back inside the flag → no entry"); }
        // wf_skip_news (2026-11-05_flag_earnings_gaps.md): a release accepted from the prior session's 16:00 to this session's 09:30
        // (prior session 2025-04-29, this one 2025-04-30) stands the session aside; one before the prior close or after 09:30 does not.
        auto news_run = [&](const char* line, const char* later = nullptr, const char* second = nullptr) {
            const std::string path = "/tmp/test_wf_skip_news_" + std::to_string((long)getpid()) + ".txt";
            if (line) { std::FILE* f = std::fopen(path.c_str(), "w"); std::fprintf(f, "# release times ET\n%s\n", line); std::fclose(f); }
            else std::remove(path.c_str());
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth"; tc.wf_gap = true;
            const std::string path2 = path + ".cpi";
            if (second) { std::FILE* f2 = std::fopen(path2.c_str(), "w"); std::fprintf(f2, "%s\n", second); std::fclose(f2); tc.wf_skip_news = path + "," + path2; }
            else tc.wf_skip_news = path;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            TrendStrategy s(tc, rc); int n = 0;
            s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY || g == OrbSignal::SELL) ++n; });
            const int64_t day = 86400LL * 1'000'000LL;
            s.on_tick(OrbTick{at(9, 30) - day, 95.0, 1, true}); close_rth(s, 95.0, -day);
            if (later) {   // the daily refresh rewrites the file while the engine runs: picked up at the next session start
                std::FILE* f = std::fopen(path.c_str(), "w"); std::fprintf(f, "%s\n", later); std::fclose(f);
                struct stat st{}; ::stat(path.c_str(), &st); struct timeval tv[2] = {{st.st_mtime + 5, 0}, {st.st_mtime + 5, 0}}; ::utimes(path.c_str(), tv);
            }
            s.reset_session();
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            s.on_tick(OrbTick{at(9, 52, 5), 125.5, 1, true});
            std::remove(path.c_str()); std::remove(path2.c_str());
            return n;
        };
        // wf_gap_max_file (2026-12-06_eval_from_962.md 1a): flags only when |09:30 open − prior RTH close| is under the session's
        // limit. Same session as news_run: prior close 95, open 100 → gap 5 points, session 2025-04-30.
        auto gapmax_run = [&](const char* line, bool stray = false) {
            const std::string path = "/tmp/test_wf_gap_max_" + std::to_string((long)getpid()) + ".txt";
            if (line) { std::FILE* f = std::fopen(path.c_str(), "w"); std::fprintf(f, "# date,max gap pts\n%s\n", line); std::fclose(f); }
            else std::remove(path.c_str());
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth"; tc.wf_gap = true;
            tc.wf_gap_max_file = path;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            TrendStrategy s(tc, rc); int n = 0;
            s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY || g == OrbSignal::SELL) ++n; });
            const int64_t day = 86400LL * 1'000'000LL;
            if (!stray) { s.on_tick(OrbTick{at(9, 30) - day, 95.0, 1, true}); close_rth(s, 95.0, -day); s.reset_session(); }
            else {   // 2026-12-06: the collector wrote one print on a closed day at 10:35 ET; the 18:00 rollover came first, then that
                     // minute completed — the filter was judged on a day with no line. The 09:30 bar must judge the real session again.
                s.on_tick(OrbTick{at(9, 30) - 2 * day, 95.0, 1, true}); close_rth(s, 95.0, -2 * day); s.reset_session();
                s.on_tick(OrbTick{at(10, 35, 55) - day, 95.0, 1, true});
                s.reset_session();
                s.on_tick(OrbTick{at(18, 0) - day, 95.0, 1, true});
            }
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            s.on_tick(OrbTick{at(9, 52, 5), 125.5, 1, true});
            std::remove(path.c_str());
            return n;
        };
        // wf_straight_file (2026-12-08_straight_size_eval.md B90): a flag is taken only when the last wf_straight_bars 1-minute closes
        // before it ran straight in its direction. Same bars as gapmax_run: the 20 closes 09:32 … 09:51 go 101.5 → 124.5 over a path
        // of 30 points = 0.767 for the long flag at 09:52.
        auto straight_run = [&](const char* line, int bars = 20) {
            const std::string path = "/tmp/test_wf_straight_" + std::to_string((long)getpid()) + ".txt";
            if (line) { std::FILE* f = std::fopen(path.c_str(), "w"); std::fprintf(f, "# date,min straightness\n%s\n", line); std::fclose(f); }
            else std::remove(path.c_str());
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth"; tc.wf_gap = true;
            tc.wf_straight_file = path; tc.wf_straight_bars = bars;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            TrendStrategy s(tc, rc); int n = 0;
            s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY || g == OrbSignal::SELL) ++n; });
            const int64_t day = 86400LL * 1'000'000LL;
            s.on_tick(OrbTick{at(9, 30) - day, 95.0, 1, true}); close_rth(s, 95.0, -day); s.reset_session();
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            s.on_tick(OrbTick{at(9, 52, 5), 125.5, 1, true});
            std::remove(path.c_str());
            return n;
        };
        CHECK(straight_run("2025-04-30,0.5") == 1, "wick_flag: wf_straight_file — a 0.77 path over a 0.5 minimum takes the flag");
        CHECK(straight_run("2025-04-30,0.8") == 0, "wick_flag: wf_straight_file — a 0.77 path under a 0.8 minimum skips the flag");
        CHECK(straight_run("2025-04-29,0.1") == 0, "wick_flag: wf_straight_file — no line for this session: flag skipped (fail closed)");
        CHECK(straight_run(nullptr) == 0, "wick_flag: wf_straight_file — an unreadable file: flag skipped (fail closed)");
        CHECK(straight_run("2025-04-30,0.5", 90) == 0, "wick_flag: wf_straight_file — fewer bars than the window: flag skipped (fail closed)");
        CHECK(straight_run("2025-04-29,0.9\n2025-04-30,0.5\ngarbage") == 1, "wick_flag: wf_straight_file — the session's own line is used, bad lines are skipped");
        CHECK(gapmax_run("2025-04-30,6.0", true) == 1, "wick_flag: wf_gap_max_file — a stray print on a closed day does not stand the next session aside");
        CHECK(gapmax_run("2025-04-30,4.0", true) == 0, "wick_flag: wf_gap_max_file — after a stray print the real session's gap is still judged (over the limit: no flags)");
        CHECK(gapmax_run("2025-04-30,6.0") == 1, "wick_flag: wf_gap_max_file — a 5-point gap under a 6-point limit takes the flag");
        CHECK(gapmax_run("2025-04-30,5.0") == 0, "wick_flag: wf_gap_max_file — a gap equal to the limit is not under it: no flags");
        CHECK(gapmax_run("2025-04-30,4.0") == 0, "wick_flag: wf_gap_max_file — a gap over the limit stands the session aside");
        CHECK(gapmax_run("2025-04-29,50.0") == 0, "wick_flag: wf_gap_max_file — no line for this session: no flags (fail closed)");
        CHECK(gapmax_run(nullptr) == 0, "wick_flag: wf_gap_max_file — an unreadable file: no flags (fail closed)");
        CHECK(gapmax_run("2025-04-29,1.0\n2025-04-30,6.0\ngarbage") == 1, "wick_flag: wf_gap_max_file — the session's own line is used, bad lines are skipped");
        CHECK(news_run("2025-04-29 16:05,AAPL,after_close") == 0, "wick_flag: wf_skip_news — a release after the prior close stands the session aside");
        CHECK(news_run("2025-04-30 07:00,X,before_open") == 0, "wick_flag: wf_skip_news — a release before this session's 09:30 stands it aside");
        CHECK(news_run("2025-04-29 16:00,X") == 0, "wick_flag: wf_skip_news — 16:00 sharp counts as after the close");
        CHECK(news_run("2025-04-29 15:00,X") == 1, "wick_flag: wf_skip_news — a release during the prior session does not");
        CHECK(news_run("2025-04-30 09:30,X") == 1, "wick_flag: wf_skip_news — a release at or after this session's 09:30 does not");
        CHECK(news_run("2025-04-28 16:05,X") == 1, "wick_flag: wf_skip_news — an older release does not");
        CHECK(news_run(nullptr) == 1, "wick_flag: wf_skip_news — a missing file is logged and trades as before");
        CHECK(news_run("2025-04-28 16:05,X", "2025-04-29 16:05,AAPL") == 0, "wick_flag: wf_skip_news — a file refreshed after start-up is re-read at the next session");
        // two files (2026-11-09: earnings + CPI): a CPI morning in the second file stands the session aside; a missing first file is skipped
        CHECK(news_run("2025-04-28 16:05,X", nullptr, "2025-04-30 08:30,CPI") == 0, "wf_skip_news list: a CPI release at 08:30 in the second file stands the session aside");
        CHECK(news_run(nullptr, nullptr, "2025-04-30 08:30,CPI") == 0, "wf_skip_news list: the first file missing — the second still applies");
        CHECK(news_run("2025-04-28 16:05,X", nullptr, "2025-05-13 08:30,CPI") == 1, "wf_skip_news list: no release in either file for this session → trades");
        // seed_day_pnl (restart recovery): a green realised day seeded after the session reset blocks new flags; a red one does not
        auto seeded = [&](double pnl) {
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth";
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            TrendStrategy s(tc, rc); int n = 0;
            s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY || g == OrbSignal::SELL) ++n; });
            s.reset_session(); s.seed_day_pnl(pnl);
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            s.on_tick(OrbTick{at(9, 52, 5), 125.5, 1, true});
            return n;
        };
        {   // wf_tgt_k 1.25: the base flag's target = 125.25 + 1.25 × 26 = 157.75, tp_r = 32.5 / 5.5
            TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = "1"; tc.win_start = 930; tc.win_end = 1555; tc.session = "rth"; tc.wf_tgt_k = 1.25;
            OrbConfig rc = risk_cfg(); rc.max_daily_trades = 5;
            TrendStrategy s(tc, rc); double tgt = 0, tpr = 0;
            s.set_signal_callback([&](OrbSignal g, double, const std::string&) { if (g == OrbSignal::BUY) { tgt = s.take_target_px(); tpr = s.take_tp_r(); } });
            s.reset_session();
            for (int i = 0; i < 15; ++i) { const double o = 100 + i * 0.5; az_bar(s, 9, 30 + i, o, o + 0.75, o - 0.25, o + 0.5, 80, 0.5); }
            for (int j = 0; j < 5; ++j) { const double o = 107.5 + 4 * j; az_bar(s, 9, 45 + j, o, o + 4.25, o - 0.25, o + 4, 80, 0.5); }
            az_bar(s, 9, 50, 127.5, 127.5, 123, 124, 80, 0.5); az_bar(s, 9, 51, 124, 125, 120, 124.5, 80, 0.5);
            s.on_tick(OrbTick{at(9, 52, 5), 125.5, 1, true});
            CHECK(std::fabs(tgt - 157.75) < 1e-9 && std::fabs(tpr - 32.5 / 5.5) < 1e-9, "wick_flag: wf_tgt_k 1.25 puts the target at entry + 1.25 × the pole (157.75)");
        }
        CHECK(seeded(120.0) == 0 && seeded(-80.0) == 1, "wick_flag: seed_day_pnl after a restart — green day (+$120) takes no flag, red day (−$80) does");
    }
    std::printf(g_fail ? "FAILED (%d)\n" : "ALL PASSED\n", g_fail);
    return g_fail ? 1 : 0;
}
