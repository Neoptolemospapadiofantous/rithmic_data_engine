// Market features per coin-day over a window (research; reads archives only). Usage: mkt_features VENUE FROM TO [COIN...]
#include "dex/mm_lab.hpp"
#include <cstdio>
using namespace mmlab;
int main(int argc, char** argv) {
    if (argc < 4) return 2;
    Env env; env.params_dir = "/home/theone/Desktop/rithmic_engine/data/mm_gates";
    const auto V = venue_of(argv[1], env);
    const int64_t w0 = parse_time(argv[2]), w1 = parse_time(argv[3]);
    std::set<std::string> only; for (int i = 4; i < argc; ++i) only.insert(argv[i]);
    const json pf = V->params_file.empty() ? json::object() : load_params_file(*V);
    std::printf("venue,coin,day,hours,spread_bps,spread_ticks,tick_bps,trades_per_min,usd_per_day,vol1m_bps,top_usd,mid\n");
    for (const auto& f : venue_days(*V)) {
        const int64_t ds = day_start_ms(f.day);
        if (ds + 86'400'000 <= w0 || ds >= w1) continue;
        if (!only.empty() && !only.count(f.coin)) continue;
        if (f.day == "2026-10-25") continue;
        const auto p = frozen_params(*V, pf, f.coin, true);
        if (!p) continue;
        auto ev = hl::load_day(f);
        double wsum = 0, sbps = 0, stk = 0, tbps = 0, top = 0, usd = 0, midl = 0; int64_t ntr = 0, last_t = -1, t_first = -1, t_last = -1;
        double prev_mid = 0, cur_mid = 0; int64_t next_min = -1; std::vector<double> rets;
        for (const auto& e : ev) {
            if (e.t_ms < w0 || e.t_ms >= w1) continue;
            if (t_first < 0) t_first = e.t_ms; t_last = e.t_ms;
            if (!e.is_book) { ++ntr; usd += e.trade.px * e.trade.sz; continue; }
            const auto& b = e.book; if (!b.valid()) continue;
            const double m = b.mid(), tk = strat_tick(*p, b), sp = b.asks[0].px - b.bids[0].px;
            if (last_t >= 0) {
                const double w = std::min<int64_t>(e.t_ms - last_t, 60'000) / 1000.0;
                wsum += w; sbps += w * sp / m * 1e4; stk += w * (tk > 0 ? sp / tk : 0); tbps += w * tk / m * 1e4;
                top += w * (b.bids[0].px * b.bids[0].sz + b.asks[0].px * b.asks[0].sz) / 2; midl += w * m;
            }
            last_t = e.t_ms; cur_mid = m;
            if (next_min < 0) { next_min = e.t_ms - e.t_ms % 60'000 + 60'000; prev_mid = m; }
            while (e.t_ms >= next_min) { if (prev_mid > 0) rets.push_back(std::log(cur_mid / prev_mid) * 1e4); prev_mid = cur_mid; next_min += 60'000; }
        }
        ev.clear(); ev.shrink_to_fit();
        if (wsum <= 0) continue;
        const double hrs = (t_last - t_first) / 3.6e6;
        double sd = 0; if (rets.size() > 2) { double mu = 0; for (double r : rets) mu += r; mu /= rets.size(); for (double r : rets) sd += (r - mu) * (r - mu); sd = std::sqrt(sd / (rets.size() - 1)); }
        std::printf("%s,%s,%s,%.2f,%.3f,%.3f,%.4f,%.3f,%.0f,%.3f,%.0f,%.6g\n", argv[1], f.coin.c_str(), f.day.c_str(), hrs, sbps / wsum, stk / wsum, tbps / wsum,
                    hrs > 0 ? ntr / (hrs * 60) : 0, hrs > 0 ? usd * 24 / hrs : 0, sd, top / wsum, midl / wsum);
        std::fflush(stdout);
    }
}
