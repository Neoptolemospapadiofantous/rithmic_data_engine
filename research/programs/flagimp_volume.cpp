// flagimp_volume.cpp (2026-11-08, research/preregistered/2026-11-08_flagimp_volume.md) — arm D 1m wick flag with a VOLUME gate.
// A copy of wick_flag_replay.cpp's default measured-move path (stop first, then target, on the open/low/high/close print path;
// flat 15:55; one position; strategy told each trade's $ so stop-once-green works; daily_loss_limit refusals) plus:
//   GATE=base|V1|V2|V3|V4|V5|V6   (env; base = no gate, must equal wick_flag_replay)
// Volume features per signal, time-of-day matched (baseline = mean volume at the same session minute over the previous 20
// trading days, ≥ 10 needed): POLE_RV, CONTRACT, ENTRY_RV, DAY_RV and prior-day placebos of POLE_RV / CONTRACT / DAY_RV.
// usage: flagimp_volume CONFIG CACHE_DIR FROM TO   → CSV rows:
//   date,dir,hhmm,entry,stop,target,exit,pts,reason,mm,pole_bars,flag_bars,pole_rv,contract,entry_rv,day_rv,p_pole_rv,p_contract,p_day_rv
//   (NaN = undefined). Build: g++ -O2 -std=c++20 -Isrc/execution -Isrc research/programs/flagimp_volume.cpp -o <bin>
#include "trend_strategy.hpp"
#include <cmath>
#include <cstdlib>
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
struct B { long ep; double o, h, l, c, v; };
static int ymd(long ep) { time_t t = ep; struct tm g; gmtime_r(&t, &g); return (g.tm_year + 1900) * 10000 + (g.tm_mon + 1) * 100 + g.tm_mday; }
static int hm(long ep) { return (int)((ep % 86400) / 60); }
static int64_t utc_us(long et_ep) {
    for (int off : {4, 5}) { time_t u = et_ep + off * 3600; struct tm g; gmtime_r(&u, &g); if (us_et_offset(g) == off) return (int64_t)u * 1'000'000LL; }
    return (int64_t)(et_ep + 5 * 3600) * 1'000'000LL;
}
int main(int argc, char** argv) {
    if (argc < 5) { std::fprintf(stderr, "usage: flagimp_volume CONFIG CACHE_DIR FROM TO\n"); return 2; }
    std::ifstream cf(argv[1]); std::stringstream ss; ss << cf.rdbuf();
    const TrendConfig tc = TrendConfig::from_json_string(ss.str());
    const OrbConfig rc = OrbConfig::from_file(argv[1]);
    const int from = std::atoi(argv[3]), to = std::atoi(argv[4]);
    const char* ge = std::getenv("GATE"); const std::string GATE = ge && *ge ? ge : "base";
    // all RTH bars (every date — the baselines need the 20 days before FROM)
    std::vector<B> bars; { std::ifstream f(std::string(argv[2]) + "/NQ.csv"); std::string ln;
        while (std::getline(f, ln)) { B b; if (std::sscanf(ln.c_str(), "%ld,%lf,%lf,%lf,%lf,%lf", &b.ep, &b.o, &b.h, &b.l, &b.c, &b.v) == 6) {
            const int m = hm(b.ep); if (m >= 570 && m < 960 && ymd(b.ep) <= to) bars.push_back(b); } } }
    std::map<int, std::vector<size_t>> day; for (size_t i = 0; i < bars.size(); ++i) day[ymd(bars[i].ep)].push_back(i);
    std::vector<int> dlist; for (auto& [d, I] : day) dlist.push_back(d);
    const int ND = (int)dlist.size(); std::map<int, int> didx; for (int i = 0; i < ND; ++i) didx[dlist[i]] = i;
    std::vector<std::vector<double>> vol(ND, std::vector<double>(390, NAN)), base(ND, std::vector<double>(390, NAN));
    for (int i = 0; i < ND; ++i) for (size_t k : day[dlist[i]]) vol[i][hm(bars[k].ep) - 570] = bars[k].v;
    for (int m = 0; m < 390; ++m) for (int i = 0; i < ND; ++i) {
        double s = 0; int n = 0; for (int j = i - 1; j >= 0 && n < 20; --j) if (!std::isnan(vol[j][m])) { s += vol[j][m]; ++n; }
        if (n >= 10) base[i][m] = s / n; }
    auto rvsum = [&](int di, const std::vector<int>& mins) -> double {   // Σ vol ÷ Σ base over minutes where both exist
        double sv = 0, sb = 0; if (di < 0) return (double)NAN;
        for (int m : mins) if (m >= 0 && m < 390 && !std::isnan(vol[di][m]) && !std::isnan(base[di][m])) { sv += vol[di][m]; sb += base[di][m]; }
        return sb > 0 ? sv / sb : NAN; };
    const double pv = rc.point_value > 0 ? rc.point_value : 2.0, com = rc.commission_rt;
    TrendStrategy s(tc, rc);
    struct Pos { bool open = false; int dir = 0; double ent = 0, stop = 0, tgt = 0; std::string hhmm; int64_t t_ent = 0; int mm = 0, pb = 0, fb = 0;
                 double f[7] = {NAN, NAN, NAN, NAN, NAN, NAN, NAN}; int emin = -1, units = 1; } P;
    bool sig = false; int sdir = 0; double spx = 0;
    s.set_signal_callback([&](OrbSignal g, double px, const std::string&) {
        if (g == OrbSignal::BUY || g == OrbSignal::SELL) { sig = true; sdir = g == OrbSignal::BUY ? 1 : -1; spx = px; } });
    for (auto& [d, I] : day) {
        if (d < from) continue;
        const int di = didx[d];
        std::vector<int> bmin; for (size_t k : I) bmin.push_back(hm(bars[k].ep) - 570);   // session minute of each bar in the list
        s.reset_session(); P = Pos{}; double day_usd = 0;
        auto close_pos = [&](double px, const char* why) {
            const double pts = P.dir * (px - P.ent); const double usd = pts * pv * P.units - com * P.units; day_usd += usd;   // risk-sized as the bot (daily_loss_limit, green stop)
            std::printf("%d,%s,%s,%.2f,%.2f,%.2f,%.2f,%.2f,%s,%d,%d,%d", d, P.dir > 0 ? "LONG" : "SHORT", P.hhmm.c_str(), P.ent, P.stop, P.tgt, px, pts, why, P.mm, P.pb, P.fb);
            for (double x : P.f) std::printf(",%.4f", x);
            std::printf("\n");
            s.notify_trade_filled(OrbSignal::FLATTEN_EOD, why, usd); P = Pos{}; };
        for (size_t k = 0; k < I.size(); ++k) {
            const B& b = bars[I[k]]; const int64_t t0 = utc_us(b.ep);
            const double path[4] = {b.o, b.c >= b.o ? b.l : b.h, b.c >= b.o ? b.h : b.l, b.c};
            for (int j = 0; j < 4; ++j) {
                const double px = path[j];
                if (P.open) {
                    if (P.dir > 0 ? px <= P.stop : px >= P.stop) close_pos(P.stop, "stop");
                    else if (P.dir > 0 ? px >= P.tgt : px <= P.tgt) close_pos(P.tgt, "target");
                }
                sig = false; s.on_tick(OrbTick{t0 + j * 15'000'000LL, px, 1, true});
                if (sig) {
                    if (P.open || day_usd <= rc.daily_loss_limit) { s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "not_executed", NAN); continue; }
                    const auto f = s.wf_last_feat();
                    // locate the wick candle q (session minute f.mm) in the day's bar list, then h and l by bar counts
                    int q = -1; for (int z = (int)k; z >= 0; --z) if (bmin[z] == f.mm) { q = z; break; }
                    double fe[7] = {NAN, NAN, NAN, NAN, NAN, NAN, NAN};
                    if (q >= 0) {
                        const int h = q - f.flag_bars, l = h - f.pole_bars + 1;
                        if (l >= 0) {
                            std::vector<int> pole, flag, sofar; for (int z = l; z <= h; ++z) pole.push_back(bmin[z]);
                            for (int z = h + 1; z <= q; ++z) flag.push_back(bmin[z]); for (int z = 0; z <= q; ++z) sofar.push_back(bmin[z]);
                            fe[0] = rvsum(di, pole); const double fr = rvsum(di, flag); fe[1] = fe[0] > 0 ? fr / fe[0] : NAN;
                            fe[3] = rvsum(di, sofar);
                            fe[4] = rvsum(di - 1, pole); const double pfr = rvsum(di - 1, flag); fe[5] = fe[4] > 0 ? pfr / fe[4] : NAN;
                            fe[6] = rvsum(di - 1, sofar);
                        }
                    }
                    const int em = bmin[k]; fe[2] = rvsum(di, {em});   // entry minute rv: used only at that minute's close (V4)
                    auto ge_ = [](double x, double t) { return std::isnan(x) || x >= t; };
                    auto le_ = [](double x, double t) { return std::isnan(x) || x <= t; };
                    bool pass = true;
                    if (GATE == "V1") pass = ge_(fe[0], 1.0);
                    else if (GATE == "V2") pass = ge_(fe[0], 1.5);
                    else if (GATE == "V3") pass = le_(fe[1], 0.7);
                    else if (GATE == "V5") pass = ge_(fe[3], 1.0);
                    else if (GATE == "V6") pass = ge_(fe[0], 1.0) && le_(fe[1], 0.7);
                    if (!pass) { s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "not_executed", NAN); continue; }
                    char hh[8]; std::snprintf(hh, 8, "%02d:%02d", hm(b.ep) / 60, hm(b.ep) % 60);
                    P = Pos{}; P.open = true; P.dir = sdir; P.ent = spx; P.stop = s.take_stop_hint(); P.tgt = s.take_target_px();
                    int u = s.last_units(); if (u <= 0) u = rc.qty > 0 ? rc.qty : 1; if (rc.qty_max > 0 && u > rc.qty_max) u = rc.qty_max; P.units = u;
                    P.hhmm = hh; P.t_ent = t0; P.mm = f.mm; P.pb = f.pole_bars; P.fb = f.flag_bars; P.emin = em; for (int z = 0; z < 7; ++z) P.f[z] = fe[z];
                    if (P.dir > 0 ? px <= P.stop : px >= P.stop) close_pos(P.stop, "stop");
                }
            }
            if (P.open && GATE == "V4" && bmin[k] == P.emin && !std::isnan(P.f[2]) && P.f[2] < 1.0) close_pos(b.c, "volexit");
            if (P.open && hm(b.ep) >= 954) close_pos(b.c, "eod");
        }
        if (P.open) close_pos(bars[I.back()].c, "eod");
    }
    return 0;
}
