// flag_stop_slippage.cpp — research/preregistered/2026-11-29_flag_stop_slippage.md. Read-only research.
// For every deployed-rule 1-minute flag in the MBO window: the real fill of a 2-contract buy/sell-stop entry and of a 2-contract stop
// exit, from the MBO trade stream (hist::MboFeed), one pass per month file.
//   flag_stop_slippage FLAGS_CSV MBO_DIR OUT_CSV
// Build: g++ -O2 -std=c++20 -Isrc research/programs/flag_stop_slippage.cpp -lzstd -o <bin>
#include "history/mbo_feed.hpp"
#include <cmath>
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

static int64_t days_from_civil(int y, unsigned m, unsigned d) {
    y -= m <= 2; const int64_t era = (y >= 0 ? y : y - 399) / 400; const unsigned yoe = (unsigned)(y - era * 400);
    const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1; const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    return era * 146097 + (int64_t)doe - 719468;
}
static int weekday(int64_t days) { return (int)((days % 7 + 11) % 7); }   // 0 = Sunday (1970-01-01 was a Thursday)
static int nth_sunday(int y, int m, int n) {                              // day of month of the n-th Sunday
    int64_t d1 = days_from_civil(y, m, 1); int w = weekday(d1); return 1 + (7 - w) % 7 + 7 * (n - 1);
}
static int64_t et_to_utc_us(int ymd, int hh, int mi) {                    // US Eastern wall clock → UTC µs
    const int y = ymd / 10000, m = ymd / 100 % 100, d = ymd % 100;
    const int64_t day = days_from_civil(y, m, d);
    const int64_t dst0 = days_from_civil(y, 3, nth_sunday(y, 3, 2)), dst1 = days_from_civil(y, 11, nth_sunday(y, 11, 1));
    const int off_h = (day >= dst0 && day < dst1) ? 4 : 5;
    return ((day * 86400) + (int64_t)(hh + off_h) * 3600 + (int64_t)mi * 60) * 1000000LL;
}

struct Flag {
    int date = 0, side = 0; std::string hhmm, reason; double entry = 0, stop = 0;
    int64_t t0 = 0, t_end = 0;
    int phase = 0;   // 0 wait entry, 1 filling entry, 2 wait stop, 3 filling stop, 4 done
    double eq = 0, ev = 0, sq = 0, sv = 0; int64_t t_entry = 0;
};

int main(int argc, char** argv) {
    if (argc < 4) { std::fprintf(stderr, "usage: flag_stop_slippage FLAGS_CSV MBO_DIR OUT_CSV\n"); return 2; }
    std::ifstream in(argv[1]); std::string ln; std::map<int, std::vector<Flag>> by_month;
    while (std::getline(in, ln)) {
        std::stringstream ss(ln); std::string c[12]; for (int i = 0; i < 12 && std::getline(ss, c[i], ','); ++i) {}
        Flag f; f.date = std::stoi(c[0]); f.side = c[2] == "LONG" ? 1 : -1; f.hhmm = c[3]; f.entry = std::stod(c[4]); f.stop = std::stod(c[5]);
        f.reason = c[11];
        if (f.date < 20230301 || f.date > 20260318) continue;
        f.t0 = et_to_utc_us(f.date, std::stoi(f.hhmm.substr(0, 2)), std::stoi(f.hhmm.substr(3, 2)));
        f.t_end = et_to_utc_us(f.date, 16, 0);
        by_month[f.date / 100].push_back(f);
    }
    std::FILE* out = std::fopen(argv[3], "w");
    std::fprintf(out, "date,side,hhmm,reason,entry,stop,entry_fill,entry_slip_ticks,stop_fill,stop_slip_ticks,status\n");
    for (auto& [ym, flags] : by_month) {
        char path[512]; std::snprintf(path, sizeof path, "%s/%04d-%02d.dbn.zst", argv[2], ym / 100, ym % 100);
        if (!std::ifstream(path).good()) { for (auto& f : flags) std::fprintf(out, "%d,%d,%s,%s,%.2f,%.2f,,,,,no_file\n", f.date, f.side, f.hhmm.c_str(), f.reason.c_str(), f.entry, f.stop); continue; }
        hist::MboFeed feed({path}, INT64_MIN / 2, INT64_MAX / 2);
        std::vector<hist::Tick> ticks; std::deque<hist::Quote> quotes;
        while (feed.next_batch(ticks, quotes, 200000)) {
            for (const auto& t : ticks) {
                for (auto& f : flags) {
                    if (f.phase == 4 || t.ts_us < f.t0 || t.ts_us > f.t_end) continue;
                    const double s = f.side;
                    if (f.phase <= 1) {
                        if (s * (t.price - f.entry) >= -1e-9) {
                            f.phase = 1; const double take = std::min<double>(2.0 - f.eq, (double)t.size);
                            f.eq += take; f.ev += take * t.price;
                            if (f.eq >= 2.0 - 1e-9) { f.phase = f.reason == "stop" ? 2 : 4; f.t_entry = t.ts_us; }
                        }
                    } else if (t.ts_us > f.t_entry) {
                        if (s * (f.stop - t.price) >= -1e-9) {
                            f.phase = 3; const double take = std::min<double>(2.0 - f.sq, (double)t.size);
                            f.sq += take; f.sv += take * t.price;
                            if (f.sq >= 2.0 - 1e-9) f.phase = 4;
                        }
                    }
                }
            }
            ticks.clear(); quotes.clear();
        }
        for (auto& f : flags) {
            const bool eok = f.eq >= 2.0 - 1e-9, sneed = f.reason == "stop", sok = f.sq >= 2.0 - 1e-9;
            const double ef = eok ? f.ev / f.eq : NAN, sf = sok ? f.sv / f.sq : NAN;
            const char* st = !eok ? "entry_not_found" : (sneed && !sok) ? "stop_not_found" : "ok";
            std::fprintf(out, "%d,%d,%s,%s,%.2f,%.2f,", f.date, f.side, f.hhmm.c_str(), f.reason.c_str(), f.entry, f.stop);
            if (eok) std::fprintf(out, "%.4f,%.3f,", ef, f.side * (ef - f.entry) / 0.25); else std::fprintf(out, ",,");
            if (sneed && sok) std::fprintf(out, "%.4f,%.3f,", sf, f.side * (f.stop - sf) / 0.25); else std::fprintf(out, ",,");
            std::fprintf(out, "%s\n", st);
        }
        std::fprintf(stderr, "[flag_stop_slippage] %d done (%zu flags)\n", ym, flags.size());
    }
    std::fclose(out);
    return 0;
}
