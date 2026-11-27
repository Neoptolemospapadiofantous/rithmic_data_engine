// wick_flag_parity.cpp — 2026-11-04 (founder: "we will run the flags" → bot dry run). Replays NQ 1-minute bars (edge_lab cache,
// ET wall-clock epochs) through TrendStrategy mode "wick_flag", one chart at a time (as the research generator does), with the
// research exit (measured move / stop, pessimistic same-bar stop, session end 15:55), and compares the entries with
// research/programs/inputs_20261019/flag_wickentry_full.csv (NY, W2, exit "measured move") for wick candles 09:45-10:59 ET.
// Build: g++ -O2 -std=c++20 -Isrc/execution -Isrc research/programs/wick_flag_parity.cpp -o build-exp/wick_flag_parity
// Run from the repo root. Read-only. Prints per chart: research n, engine n, matched (date + entry minute + side), entry price diffs.
#include "trend_strategy.hpp"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <tuple>
#include <vector>
struct B { long ep; double o, h, l, c, v; };
static int ymd(long ep) { time_t t = ep; struct tm g; gmtime_r(&t, &g); return (g.tm_year + 1900) * 10000 + (g.tm_mon + 1) * 100 + g.tm_mday; }
static int hm(long ep) { return (int)((ep % 86400) / 60); }
static int64_t utc_us(long et_ep) {   // ET wall clock → UTC microseconds (EDT +4 h / EST +5 h)
    for (int off : {4, 5}) { time_t u = et_ep + off * 3600; struct tm g; gmtime_r(&u, &g); if (us_et_offset(g) == off) return (int64_t)u * 1'000'000LL; }
    return (int64_t)(et_ep + 5 * 3600) * 1'000'000LL;
}
int main() {
    const char* mk = std::getenv("MKT"); const std::string MKT = mk && *mk ? mk : "NQ"; const bool ES = MKT != "NQ";   // 2026-11-04: MKT=ES (second market)

    std::vector<B> bars; { std::ifstream f("data/edge_lab/cache/" + MKT + ".csv"); std::string ln;
        while (std::getline(f, ln)) { B b; if (std::sscanf(ln.c_str(), "%ld,%lf,%lf,%lf,%lf,%lf", &b.ep, &b.o, &b.h, &b.l, &b.c, &b.v) == 6) { int m = hm(b.ep); if (m >= 570 && m < 960) bars.push_back(b); } } }
    std::map<int, std::vector<size_t>> day; for (size_t i = 0; i < bars.size(); ++i) day[ymd(bars[i].ep)].push_back(i);
    // research rows: (tf) → set of (date, entry HH:MM, side) for wick candles whose last minute starts 09:45-10:59
    std::map<int, std::map<std::tuple<int, std::string, int>, double>> R; std::set<int> rdays;
    { std::ifstream f("research/programs/inputs_20261019/flag_wickentry_full.csv"); std::string ln; std::getline(f, ln);
      while (std::getline(f, ln)) { std::vector<std::string> c; std::stringstream ss(ln); std::string x; while (std::getline(ss, x, ',')) c.push_back(x);
        if (c.size() < 21 || c[0] != "NY" || c[20] != "measured move") continue; int tf = std::stoi(c[1]); if (tf > 5) continue; rdays.insert(std::stoi(c[3]));
        const std::string wk = c[18].substr(11, 5); int wm = std::stoi(wk.substr(0, 2)) * 60 + std::stoi(wk.substr(3, 2)) + tf - 1;
        if (wm < 585 || wm >= 660) continue;
        R[tf][{std::stoi(c[3]), c[5], c[2] == "bull" ? 1 : -1}] = std::stod(c[6]); } }
    for (int tf = 1; tf <= 5; ++tf) {
        TrendConfig tc; tc.mode = "wick_flag"; tc.wf_tfs = std::to_string(tf); tc.wf_green_stop = false; tc.win_start = 930; tc.win_end = 1555;
        OrbConfig rc; rc.max_daily_trades = 99; TrendStrategy s(tc, rc);
        struct Pos { bool open = false; int dir = 0; double ent = 0, stop = 0, tgt = 0; size_t k = 0; std::tuple<int, std::string, int> key; long eep = 0; double risk = 0; } P;
        std::map<std::tuple<int, std::string, int>, double> PTS;
        static FILE* TL = std::fopen(ES ? ("research/programs/out/wick_flag_engine_trades_" + MKT + ".csv").c_str() : "research/programs/out/wick_flag_engine_trades.csv", "w"); if (tf == 1) std::fprintf(TL, "tf,date,entry_ep,exit_ep,dir,pts,risk,research,entry_px,tgt_dist,entry_bar_ep\n");
        auto rec = [&](double pts, long xep) { PTS[P.key] = pts; std::fprintf(TL, "%d,%d,%ld,%ld,%d,%.2f,%.2f,%d,%.2f,%.2f,%ld\n", tf, std::get<0>(P.key), P.eep, xep, P.dir, pts, P.risk, (int)R[tf].count(P.key), P.ent, P.dir * (P.tgt - P.ent), P.eep - 60); };
        std::map<std::tuple<int, std::string, int>, double> E; int curd = 0;
        s.set_signal_callback([&](OrbSignal g, double px, const std::string&) {
            if (g != OrbSignal::BUY && g != OrbSignal::SELL) return; P.open = true; P.dir = g == OrbSignal::BUY ? 1 : -1; P.ent = px; P.stop = s.take_stop_hint(); P.tgt = s.take_target_px(); });
        for (auto& [d, I] : day) {
            if (!ES && !rdays.count(d)) continue;
            s.reset_session(); curd = d; P = Pos{};
            for (size_t k = 0; k < I.size(); ++k) {
                const B& b = bars[I[k]];
                const int64_t t0 = utc_us(b.ep);
                const double path[4] = {b.o, b.c >= b.o ? b.l : b.h, b.c >= b.o ? b.h : b.l, b.c};
                const bool was = P.open;
                for (int j = 0; j < 4; ++j) {
                    s.on_tick(OrbTick{t0 + j * 15'000'000LL, path[j], 1, true});
                    if (P.open && !was && P.k == 0) {        // entered on this bar: research timestamps the bar's END minute
                        P.k = k + 1; char hh[8]; long e = b.ep + 60; std::snprintf(hh, 8, "%02d:%02d", hm(e) / 60, hm(e) % 60);
                        E[{curd, hh, P.dir}] = P.ent; P.key = {curd, hh, P.dir}; P.eep = b.ep + 60; P.risk = P.dir * (P.ent - P.stop);
                        if (P.dir > 0 ? b.l <= P.stop : b.h >= P.stop) { rec(P.dir * (P.stop - P.ent), b.ep + 60); s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "stop", -1); P = Pos{}; break; }
                    }
                }
                if (P.open && P.k && P.k <= k) {            // research exitF: stop first, then target, from the bar after entry
                    bool out = P.dir > 0 ? (b.l <= P.stop || b.h >= P.tgt) : (b.h >= P.stop || b.l <= P.tgt);
                    if (out || hm(b.ep) >= 954) { const bool st = P.dir > 0 ? b.l <= P.stop : b.h >= P.stop, tg = P.dir > 0 ? b.h >= P.tgt : b.l <= P.tgt;
                        rec(P.dir * ((st ? P.stop : tg ? P.tgt : b.c) - P.ent), b.ep + 60); s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "exit", -1); P = Pos{}; }
                }
            }
            if (P.open) { rec(P.dir * (bars[I.back()].c - P.ent), bars[I.back()].ep + 60); s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "eod", -1); P = Pos{}; }
        }
        double pm = 0, px_ = 0; int nm = 0, nx = 0; for (auto& [key, pt] : PTS) { if (R[tf].count(key)) { pm += pt; ++nm; } else { px_ += pt; ++nx; } }
        std::printf("    raw pts/trade (no cost): matched %+.2f (%d) · engine-only %+.2f (%d)\n", pm / std::max(1, nm), nm, px_ / std::max(1, nx), nx);
        int both = 0, pxok = 0; for (auto& [key, px] : E) { auto it = R[tf].find(key); if (it != R[tf].end()) { ++both; if (std::fabs(it->second - px) < 0.01) ++pxok; } }
        std::fflush(TL); std::printf("%dm: research %zu, engine %zu, matched %d (%.1f %% of research, %.1f %% of engine), same entry price %d\n", tf, R[tf].size(), E.size(), both,
                    100.0 * both / std::max<size_t>(1, R[tf].size()), 100.0 * both / std::max<size_t>(1, E.size()), pxok);
    }
}
