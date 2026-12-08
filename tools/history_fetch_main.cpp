// history_fetch — 1-minute history of other CME-Group markets from Rithmic's HISTORY_PLANT, free with the existing login
// (2026-11-01, founder: "find uncorrelated ways to trade on that same account" → "go ahead").
//
//   history_fetch fetch  --root GC --exchange COMEX --months GJMQVZ --from 2018-01-01 --to 2021-12-31
//       → data/history/rithmic/<ROOT>/raw.csv   (contract,bar_end_unix,o,h,l,c,volume,bid_volume,ask_volume,trades)
//   history_fetch stitch --root GC [--from 2018-01-01 --to 2021-12-31]
//       → data/edge_lab/cache/<ROOT>.csv         (edge_lab format: bar START as New-York wall clock "epoch", o,h,l,c,v,buy_v)
//
// fetch: one HISTORY_PLANT session (no TICKER_PLANT — the collector's market-data session is untouched), one request per
// calendar week per candidate contract (the next two listed months whose month is after the week). Contract code =
// root + month letter + last digit of the year (Rithmic's convention for expired contracts too). Coverage found by probing
// 2026-11-01: GC / SI / 6E / CL answer for 2018-2021, nothing for 2022-2025 or CBOT (ZN / ZB) — the tool records what it gets.
// stitch: per trading day (18:00 → 17:00 ET) the contract with the most volume is the front; earlier days are RATIO
// back-adjusted at each roll so returns and ranges stay right and the day gap is not a contract jump. buy_v = ask volume
// (trades at the ask = buyer-initiated). Read-only on Postgres; never touches a live config.
#include "client.hpp"
#include "config.hpp"
#include "log.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <map>
#include <set>
#include <sstream>

namespace fs = std::filesystem;
// own lines to stderr (LOG would append to the collector's data/logs/collector.log; the client's "Login OK" still goes there)
#define HLOG(fmt, ...) fprintf(stderr, fmt "\n", ##__VA_ARGS__)

static int64_t parse_date_utc(const std::string& s) {   // YYYY-MM-DD → 00:00 UTC
    std::tm tm{}; if (sscanf(s.c_str(), "%d-%d-%d", &tm.tm_year, &tm.tm_mon, &tm.tm_mday) != 3) throw std::runtime_error("bad date " + s);
    tm.tm_year -= 1900; tm.tm_mon -= 1; return timegm(&tm);
}
static int64_t ny_wall(int64_t unix_s) {               // unix → New-York wall clock expressed as seconds (edge_lab convention)
    std::time_t t = unix_s; std::tm tm{}; localtime_r(&t, &tm); return timegm(&tm);
}
static const char* kMonthCodes = "FGHJKMNQUVXZ";

int main(int argc, char** argv) {
    setenv("TZ", "America/New_York", 1); tzset();
    if (argc < 2) { fprintf(stderr, "usage: history_fetch fetch|stitch --root R [--exchange X --months CODES] [--from D --to D]\n"); return 2; }
    const std::string mode = argv[1];
    std::string root, exch, months, contract, from = "2018-01-01", to = "2021-12-31";   // --contract NQZ6: that one contract for the whole range (gap fills)
    for (int i = 2; i + 1 < argc; i += 2) {
        const std::string a = argv[i], v = argv[i + 1];
        if (a == "--root") root = v; else if (a == "--exchange") exch = v; else if (a == "--months") months = v;
        else if (a == "--from") from = v; else if (a == "--to") to = v; else if (a == "--contract") contract = v;
        else { fprintf(stderr, "unknown arg %s\n", a.c_str()); return 2; }
    }
    if (root.empty()) { fprintf(stderr, "--root required\n"); return 2; }
    const fs::path dir = fs::path("data/history/rithmic") / root; fs::create_directories(dir);
    const fs::path raw = dir / "raw.csv";

    if (mode == "fetch") {
        if (exch.empty() || (months.empty() && contract.empty())) { fprintf(stderr, "fetch needs --exchange and --months (or --contract)\n"); return 2; }
        const int64_t t0 = parse_date_utc(from), t1 = parse_date_utc(to) + 86400;
        std::vector<RithmicClient::BarRequest> reqs;
        if (!contract.empty()) reqs.push_back({contract, exch, t0, t1});
        for (int64_t w = t0; contract.empty() && w < t1; w += 7 * 86400) {
            std::time_t tt = w; std::tm tm{}; gmtime_r(&tt, &tm);
            int y = tm.tm_year + 1900, m = tm.tm_mon + 1, picked = 0;
            for (int k = 0; k < 24 && picked < 2; ++k) {                      // the next two listed months after this week's month
                int mm = m + k + 1, yy = y + (mm - 1) / 12; mm = (mm - 1) % 12 + 1;
                const char code = kMonthCodes[mm - 1];
                if (months.find(code) == std::string::npos) continue;
                reqs.push_back({root + code + std::to_string(yy % 10), exch, w, std::min<int64_t>(w + 7 * 86400, t1)});
                ++picked;
            }
        }
        Config cfg = Config::from_env(".env");
        HLOG("[HIST] %s %s: %zu requests %s → %s (login %s, HISTORY_PLANT only)", root.c_str(), exch.c_str(), reqs.size(),
            from.c_str(), to.c_str(), cfg.user.c_str());
        std::ofstream out(raw, std::ios::trunc); out.precision(10);
        long total = 0, empty = 0;
        asio::io_context ioc; RithmicClient cli(ioc, cfg);
        asio::co_spawn(ioc, cli.fetch_time_bars(reqs,
            [&](size_t i, const RithmicClient::TimeBar& b) {
                out << reqs[i].symbol << ',' << b.end_ts << ',' << b.o << ',' << b.h << ',' << b.l << ',' << b.c << ','
                    << b.volume << ',' << b.bid_volume << ',' << b.ask_volume << ',' << b.trades << '\n'; ++total; },
            [&](size_t i, int n, const std::string& rp) {
                if (n == 0) ++empty;
                if (i % 25 == 0 || n == 0) HLOG("[HIST] %zu/%zu %s week of %lld: %d bars (rp %s)", i + 1, reqs.size(),
                                               reqs[i].symbol.c_str(), (long long)reqs[i].start, n, rp.c_str()); }),
            [](std::exception_ptr e) { if (e) { try { std::rethrow_exception(e); } catch (const std::exception& x) { HLOG("[HIST] FAILED: %s", x.what()); } } });
        ioc.run();
        HLOG("[HIST] done: %ld bars, %ld empty requests → %s", total, empty, raw.c_str());
        return total > 0 ? 0 : 1;
    }

    if (mode == "stitch") {
        struct Bar { int64_t start_unix; double o, h, l, c; uint64_t v, askv; };
        std::map<std::string, std::map<int64_t, Bar>> byc;   // contract → start → bar
        { std::ifstream f(raw); std::string l;
          while (std::getline(f, l)) { std::stringstream ss(l); std::string c, s; std::vector<std::string> x;
            while (std::getline(ss, s, ',')) x.push_back(s);
            if (x.size() < 10) continue;
            Bar b{std::stoll(x[1]) - 60, std::stod(x[2]), std::stod(x[3]), std::stod(x[4]), std::stod(x[5]), std::stoull(x[6]), std::stoull(x[8])};
            if (!(b.o > 0 && b.h >= b.l)) continue;
            byc[x[0]][b.start_unix] = b; } }
        if (byc.empty()) { fprintf(stderr, "no bars in %s\n", raw.c_str()); return 1; }
        // trading day = New-York date of (wall clock + 6 h): 18:00 ET belongs to the next day
        auto tday = [](int64_t start_unix) { const int64_t w = ny_wall(start_unix) + 6 * 3600; return w / 86400; };
        std::map<int64_t, std::map<std::string, uint64_t>> vol;   // day → contract → volume
        for (auto& [c, m] : byc) for (auto& [t, b] : m) vol[tday(t)][c] += b.v;
        const int64_t d0 = from.empty() ? 0 : parse_date_utc(from) / 86400, d1 = to.empty() ? INT64_MAX : parse_date_utc(to) / 86400;
        std::vector<std::pair<int64_t, std::string>> front;
        for (auto& [d, cv] : vol) { if (d < d0 || d > d1) continue;
            auto it = std::max_element(cv.begin(), cv.end(), [](auto& a, auto& b) { return a.second < b.second; });
            if (it->second > 0) front.push_back({d, it->first}); }
        // ratio back-adjustment: walking backwards, at a roll day d (front changes from A on d-1 to B on d) multiply every
        // earlier day by close_B / close_A at the last minute of d-1 that both contracts traded
        std::vector<double> factor(front.size(), 1.0); double f = 1.0; int rolls = 0, missing = 0;
        for (int i = (int)front.size() - 1; i >= 0; --i) {
            factor[i] = f;
            if (i == 0 || front[i].second == front[i - 1].second) continue;
            const auto& A = byc[front[i - 1].second]; const auto& B = byc[front[i].second];
            double ca = 0, cb = 0;
            for (auto it = A.rbegin(); it != A.rend(); ++it) { if (tday(it->first) != front[i - 1].first) continue;
                auto jb = B.find(it->first); if (jb != B.end()) { ca = it->second.c; cb = jb->second.c; break; } }
            if (ca > 0 && cb > 0) { f *= cb / ca; ++rolls; } else ++missing;
        }
        const fs::path cache = fs::path("data/edge_lab/cache") / (root + ".csv");
        if (fs::exists(cache)) {   // never overwrite a cache this tool did not write
            std::ifstream marker(dir / "cache_written_by_history_fetch");
            if (!marker) { fprintf(stderr, "%s exists and was not written by history_fetch — refusing\n", cache.c_str()); return 1; }
        }
        std::ofstream out(cache, std::ios::trunc); out.precision(10); long n = 0;
        for (size_t i = 0; i < front.size(); ++i) {
            const double k = factor[i];
            for (auto& [t, b] : byc[front[i].second]) { if (tday(t) != front[i].first) continue;
                out << ny_wall(t) << ',' << b.o * k << ',' << b.h * k << ',' << b.l * k << ',' << b.c * k << ',' << b.v << ',' << b.askv << '\n'; ++n; }
        }
        std::ofstream(dir / "cache_written_by_history_fetch") << "1\n";
        fs::remove(fs::path("data/edge_lab/cache") / (root + ".bin"));   // edge_lab's binary cache is rebuilt from the csv
        printf("%s: %zu trading days, %d rolls (%d without an overlapping minute), %ld bars → %s (adjust factor at the start %.4f)\n",
               root.c_str(), front.size(), rolls, missing, n, cache.c_str(), factor.empty() ? 1.0 : factor[0]);
        return 0;
    }
    fprintf(stderr, "unknown mode %s\n", mode.c_str()); return 2;
}
