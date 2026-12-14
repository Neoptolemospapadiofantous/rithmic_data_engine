// wick_flag_replay.cpp (2026-11-04) — replays a wick_flag executor config (config/lucid50flex_flags*_config.json) over 1-minute NQ
// bars from an edge_lab-style cache (ET wall-clock epochs: ep,o,h,l,c,v[,buy_v]) the way the dry executor trades it: every chart in
// ONE TrendStrategy, one position at a time, entry at the stop-order trigger, stop / measured-move target checked on the bar's tick
// path (open, low/high, high/low, close — the same order the parity harness and the bot's own replays use), flat at 15:55, the
// strategy told each trade's $ P&L (wf_green_stop), entries refused once the day's closed P&L ≤ daily_loss_limit. Book gates
// (imbalance_max) cannot be replayed from bars — arm C's skips come from its log. Used by scripts/flags_daily.sh.
// usage: wick_flag_replay CONFIG CACHE_DIR FROM TO [trail]   (dates YYYYMMDD) → CSV
//   trail (2026-11-04): the research's other exit (flag_wickentry.cpp exitF mode 0) instead of the measured move — no target; once a
//   1-minute close is ≥ +1 R the stop trails 1 tick past the previous completed chart bar (bull: its low − 0.25), ratcheting at every
//   chart bar close of the trade's chart; 15:55 flat.
//   FEAT=1 in the environment (2026-11-04 cluster study): 13 more columns per trade = TrendStrategy::wf_last_feat() of the entry —
//   tf,mm,pole_bars,flag_bars,pole_x_bar,pull,flag_range,wick,close_pos,pole_up,straight,vwap_dist,risk_x_bar
//   EXIT_STOP=wick|flag|cap  EXIT_TGT=0.75|1|1.25|split  EXIT_TIME=0|15|30|60 (2026-11-05 R levers, measured-move mode only): stop 1 tick
//   past the wick candle (the bot) / past the flag's extreme / the wick stop capped at 1.5 average bars; target k × the pole, or split
//   (half at 1.0, half at 1.5 — pts and usd are the average of the halves); exit at the close of the minute when N minutes passed
//   without a 1-minute close ≥ +1 R. EXIT_TGT=r1.5|r2|r3 = target k × R instead of the pole; EXIT_TGT=p10|p15|p20 = target that many points from the entry; EXIT_BE=1 = stop to the entry once a
//   1-minute close is ≥ +1 R (the CSV stop column keeps the initial stop, so R stays the risk taken).
//   fixed PTS ATR_CSV [flip] (2026-11-04, founder: "test 1 R on the day 20 points"): stop AND target PTS points from the entry, PTS
//   scaled to the day (PTS × the day's ATR ÷ 307, ATR_CSV = date,atr); `flip` = the random-direction control's extreme: the opposite
//   side at the same trigger and distances.
//   date,why,dir,HH:MM,entry,stop (the initial stop),target,units,exit,pts,usd,reason (stop / trail / target / eod)
// Build: g++ -O2 -std=c++20 -Isrc/execution -Isrc research/programs/wick_flag_replay.cpp -o <bin>
#include "trend_strategy.hpp"   // build with -Isrc/execution first (its log.hpp stub logs to stderr)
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
static int64_t utc_us(long et_ep) {   // ET wall clock → UTC microseconds (EDT +4 h / EST +5 h)
    for (int off : {4, 5}) { time_t u = et_ep + off * 3600; struct tm g; gmtime_r(&u, &g); if (us_et_offset(g) == off) return (int64_t)u * 1'000'000LL; }
    return (int64_t)(et_ep + 5 * 3600) * 1'000'000LL;
}
int main(int argc, char** argv) {
    if (argc < 5) { std::fprintf(stderr, "usage: wick_flag_replay CONFIG CACHE_DIR FROM TO\n"); return 2; }
    std::ifstream cf(argv[1]); std::stringstream ss; ss << cf.rdbuf();
    const TrendConfig tc = TrendConfig::from_json_string(ss.str());
    const OrbConfig rc = OrbConfig::from_file(argv[1]);
    if (tc.mode != "wick_flag") { std::fprintf(stderr, "%s is not a wick_flag config\n", argv[1]); return 2; }
    auto envs = [](const char* k, const char* d) { const char* v = std::getenv(k); return std::string(v && *v ? v : d); };
    const int from = std::atoi(argv[3]), to = std::atoi(argv[4]); const bool TRAIL = argc > 5 && std::string(argv[5]) == "trail";
    const bool FIXED = argc > 7 && std::string(argv[5]) == "fixed"; const double FPTS = FIXED ? std::atof(argv[6]) : 0.0;
    const bool FLIP = FIXED && argc > 8 && std::string(argv[8]) == "flip";
    std::map<int, double> FATR; if (FIXED) { std::ifstream af(argv[7]); std::string ln; int d; double a;
        while (std::getline(af, ln)) if (std::sscanf(ln.c_str(), "%d,%lf", &d, &a) == 2) FATR[d] = a; }
    // GATE_FILE=csv of date,minute,dir (2026-11-25, research/preregistered/2026-11-25_flag_turn_after_fail.md): a signal is taken only on a
    // listed day, in a bar AFTER that minute of the day (minutes from midnight ET) and on that side (1 / -1); every other signal is
    // released as not executed (it does not count toward max_daily_trades). Unset = no gate.
    std::map<int, std::pair<int, int>> GATE; const bool GATED = std::getenv("GATE_FILE") != nullptr;
    if (GATED) { std::ifstream gf(std::getenv("GATE_FILE")); std::string ln; int gd, gm, gs;
        while (std::getline(gf, ln)) if (std::sscanf(ln.c_str(), "%d,%d,%d", &gd, &gm, &gs) == 3) GATE[gd] = {gm, gs}; }
    // SESS_START=HHMM SESS_LEN=minutes (2026-11-09, research/preregistered/2026-11-09_flag_sessions.md): replay a window outside the NY
    // session by relabelling its bars to start at 09:30 of the window's start date (minute off → 09:30 + off, kept while off < SESS_LEN ≤
    // 384); the last NY 16:00 close before the window is fed as a 15:59 bar of the previous relabelled day, so the engine's prior close
    // (wf_gap) = the real NY close. The window's own open / high-low / VWAP drive the rule. wf_skip_news must be off (its clock is NY).
    const int SST = std::atoi(envs("SESS_START", "-1").c_str()), SLEN = std::atoi(envs("SESS_LEN", "0").c_str());
    const int SSM = SST >= 0 ? SST / 100 * 60 + SST % 100 : -1;
    std::vector<B> bars; { std::ifstream f(std::string(argv[2]) + "/NQ.csv"); std::string ln; double last_rth = NAN; long cur_sess = -1;
        while (std::getline(f, ln)) { B b; if (std::sscanf(ln.c_str(), "%ld,%lf,%lf,%lf,%lf,%lf", &b.ep, &b.o, &b.h, &b.l, &b.c, &b.v) == 6) {
            const int m = hm(b.ep), d = ymd(b.ep);
            if (SSM < 0) { if (m >= 570 && m < 960 && d >= from && d <= to) bars.push_back(b); continue; }
            const int off = (m - SSM + 1440) % 1440; const long day0 = b.ep - b.ep % 86400 - (m < SSM ? 86400 : 0);   // the window's start date
            if (off < SLEN && ymd(day0) >= from && ymd(day0) <= to) {
                if (day0 != cur_sess) { cur_sess = day0;
                    if (!std::isnan(last_rth)) { B a{day0 - 86400 + 959 * 60, last_rth, last_rth, last_rth, last_rth, 1}; bars.push_back(a); } }
                B r = b; r.ep = day0 + (570 + off) * 60; bars.push_back(r); }
            if (m >= 570 && m < 960) last_rth = b.c; } }
        std::stable_sort(bars.begin(), bars.end(), [](const B& x, const B& y) { return x.ep < y.ep; }); }
    if (bars.empty()) { std::fprintf(stderr, "no RTH bars %d-%d in %s\n", from, to, argv[2]); return 1; }
    std::map<int, std::vector<size_t>> day; for (size_t i = 0; i < bars.size(); ++i) day[ymd(bars[i].ep)].push_back(i);
    const double pv = rc.point_value > 0 ? rc.point_value : 2.0, com = rc.commission_rt;
    TrendStrategy s(tc, rc);
    const bool FEAT = std::getenv("FEAT") != nullptr;
    const std::string XSTOP = envs("EXIT_STOP", "wick"), XTGT = envs("EXIT_TGT", "1"); const int XTIME = std::atoi(envs("EXIT_TIME", "0").c_str());
    // SPLIT_FIRST=<x> (2026-11-06, research/preregistered/2026-11-06_flag_scaleout.md): half off at x × R from the entry (a few points),
    // the other half keeps the strategy's own target (the measured move); SPLIT_REST be / trail then act on that second half.
    const double SFIRST = std::atof(envs("SPLIT_FIRST", "0").c_str());
    const bool SPLIT = XTGT == "split" || SFIRST > 0; const bool RTGT = !XTGT.empty() && XTGT[0] == 'r';   // r1.5 / r2 / r3 = target k × R
    const bool PTGT = !XTGT.empty() && XTGT[0] == 'p';   // p10 / p15 / p20 = target that many points from the entry (2026-11-09)
    const double TGTK = SPLIT ? 1.0 : (RTGT || PTGT) ? std::atof(XTGT.c_str() + 1) : std::atof(XTGT.c_str());
    const bool XBE = envs("EXIT_BE", "0") == "1";   // stop to the entry once a 1-minute close is ≥ +1 R
    // SPLIT_REST (2026-11-06, research/preregistered/2026-11-06_flag_battery2.md; only with EXIT_TGT=split): what the second half does
    // after the first half is banked at 1 × pole — "" = its 1.5 × pole target (default, unchanged), "be" = stop to the entry, "trail" = no
    // second target, the stop trails 1 tick past the previous completed chart bar (as `trail`), ratcheting.
    const std::string SREST = envs("SPLIT_REST", "");
    // SECOND=1 (2026-11-06, research/preregistered/2026-11-06_flag_battery4.md): after a stop-out, a stop order at the same entry price
    // with the same stop and target, valid for 2 chart bars, cancelled if the stop price trades first; once per flag; skipped once the
    // day is green (the strategy's own stop-once-green rule).
    const bool SECOND = envs("SECOND", "0") == "1";
    // EXIT_AT=HHMM (2026-11-06, research/preregistered/2026-11-06_flag_battery7.md): flat at the close of the minute ending at HHMM.
    const int XAT = std::atoi(envs("EXIT_AT", "0").c_str()); const int XAT_M = XAT > 0 ? XAT / 100 * 60 + XAT % 100 - 1 : 100000;
    // TGT_CAP=<atr csv> (2026-11-06, research/preregistered/2026-11-06_flag_battery5.md): the target distance becomes
    // min(the strategy's target distance, max(R, ATR − the session's range so far)) — exit where the day has used its normal range.
    // LADDER=k1,k2,… (2026-11-07, research/preregistered/2026-11-07_flag_ladder_addon.md): equal parts off at k × the pole from the
    // entry (a grid of targets); the rest keeps the wick stop; after the last target the trade is flat. Measured-move mode only.
    std::vector<double> LAD; { std::string l = envs("LADDER", ""); size_t q = 0;
        while (!l.empty() && q != std::string::npos) { size_t n = l.find(',', q); LAD.push_back(std::atof(l.substr(q, n == std::string::npos ? n : n - q).c_str()));
            q = n == std::string::npos ? n : n + 1; } }
    // ADD=strength|retest, ADD_AT=x (same file): one extra unit, same stop and target, once per trade. strength = a stop order at
    // entry + x R; retest = after price has been at +x R, a limit at the entry (the break level). An added trade prints a 13th column 1.
    const std::string ADD = envs("ADD", ""); const double ADDAT = std::atof(envs("ADD_AT", "0.5").c_str());
    // battery 12 (2026-11-07, research/preregistered/2026-11-07_flag_battery12.md): STOP_BUF=n moves the stop n ticks further past the
    // wick candle (R grows with it); ADD_TIGHT=1 with ADD: when the add fills, both units' stop goes to entry − 0.25 R (total risk stays
    // 1 R); TGT_THRU=n: the measured-move target fills only once a print is n ticks through it (fill at the target).
    const int STOPBUF = std::atoi(envs("STOP_BUF", "0").c_str()); const bool ADDTIGHT = envs("ADD_TIGHT", "0") == "1";
    const int TGTTHRU = std::atoi(envs("TGT_THRU", "0").c_str());
    // stop distance variants (2026-12-14, research/preregistered/2026-12-14_flag_atr_stops.md; unset = unchanged; measured-move mode):
    // STOP_BARX=k: stop k × the rule's average chart bar (wf_last_feat avg_bar, its 1-minute ATR stand-in) from the entry;
    // STOP_WIDE=k: the wick stop's distance × (1 + k); STOP_DATR=k with STOP_ATR_CSV (date,atr): stop k × the day's ATR14 from the entry.
    // The target price and the flags taken are unchanged (the engine's wf_max_stop_pts skip still reads the wick stop).
    const double SBARX = std::atof(envs("STOP_BARX", "0").c_str()), SWIDE = std::atof(envs("STOP_WIDE", "0").c_str()), SDATR = std::atof(envs("STOP_DATR", "0").c_str());
    std::map<int, double> SATR; { const std::string f = envs("STOP_ATR_CSV", ""); if (!f.empty()) { std::ifstream af(f); std::string ln; int dd; double aa;
        while (std::getline(af, ln)) if (std::sscanf(ln.c_str(), "%d,%lf", &dd, &aa) == 2) SATR[dd] = aa; } }
    // trail variants (2026-11-08, research/preregistered/2026-11-08_flag_trail_variants.md): with `trail`, TRAIL_FROM=entry arms the trail
    // at the entry (default: once a 1-minute close is ≥ +1 R) and TRAIL_BAR=1m trails the previous 1-MINUTE bar (default: the previous
    // completed chart bar). TGT_TRAIL=1 (measured-move mode): at the target nothing is taken — from there the stop trails the previous
    // completed chart bar, no target.
    // TRAIL_R=k / TRAIL_ARM=a / TRAIL_NOTGT=1 (2026-11-09, research/preregistered/2026-11-09_flag_volume_rtrail.md, measured-move mode):
    // after each completed 1-minute bar the stop ratchets to the best high/low since the entry − k × R, once that best is ≥ a × R past
    // the entry; TRAIL_NOTGT=1 drops the target. Stop column keeps the initial stop.
    // a config with wf_trail_r (the engine's own trail) runs the same trail here: no target, k = wf_trail_r
    const double TRK = std::getenv("TRAIL_R") ? std::atof(envs("TRAIL_R", "0").c_str()) : tc.wf_trail_r, TRA = std::atof(envs("TRAIL_ARM", "0").c_str());
    const bool TRNOTGT = envs("TRAIL_NOTGT", "0") == "1" || tc.wf_trail_r > 0.0;
    // GAP_FILL=1 (research option, 2026-11-28; unset = unchanged): the executor exits at the market when the 1-minute-close trail lands
    // on a stop the price has already passed (dry trade 381, 2026-11-20: stop 25254.75, exit 25270.00) — this replay booked the stop price
    const bool GAPFILL = envs("GAP_FILL", "0") == "1";
    const bool TRAILENTRY = envs("TRAIL_FROM", "1r") == "entry", TRAIL1M = envs("TRAIL_BAR", "chart") == "1m", TGTTRAIL = envs("TGT_TRAIL", "0") == "1";
    std::map<int, double> CATR; const std::string TCAP = envs("TGT_CAP", "");
    if (!TCAP.empty()) { std::ifstream af(TCAP); std::string ln; int dd; double aa;
        while (std::getline(af, ln)) if (std::sscanf(ln.c_str(), "%d,%lf", &dd, &aa) == 2) CATR[dd] = aa; }
    struct Pos { bool trail_on = false; std::vector<double> lt; size_t li = 0; double lbank = 0, lrem = 1; bool add_on = false, add_armed = false; double add_px = 0;
                 TrendStrategy::WfFeat f; double tgt2 = 0; bool half = false; double banked = 0; int64_t t_ent = 0; bool reached = false; bool open = false; int dir = 0, units = 0; double ent = 0, stop = 0, tgt = 0; std::string why, hhmm; int tf = 1; bool armed = false;
                 double R = 0, bh = -1e18, bl = 1e18, ph = NAN, pl = NAN; bool second = false; } P;
    struct Re { bool on = false; Pos p; int64_t until = 0; } re; int64_t cur_t0 = 0;
    bool sig = false; int sdir = 0; double spx = 0; std::string swhy;
    s.set_signal_callback([&](OrbSignal g, double px, const std::string& w) {
        if (g == OrbSignal::BUY || g == OrbSignal::SELL) { sig = true; sdir = g == OrbSignal::BUY ? 1 : -1; spx = px; swhy = w; } });
    for (auto& [d, I] : day) {
        s.reset_session(); P = Pos{}; re = Re{}; double day_usd = 0; double dhi = -1e18, dlo = 1e18;
        auto close_pos = [&](double px, const char* why) {
            if ((TRAIL || P.trail_on) && P.armed && std::string(why) == "stop") why = "trail";
            if (SECOND && !P.second && std::string(why) == "stop") {   // arm the second chance: the same flag, the same prices
                re.on = true; re.p = P; re.p.second = true; re.p.half = false; re.p.banked = 0; re.p.stop = P.ent - P.dir * P.R;
                re.p.why = P.why + "_2nd"; re.until = cur_t0 + (int64_t)(2 * P.tf) * 60'000'000LL; }
            double pts = !P.lt.empty() ? P.lbank + P.lrem * P.dir * (px - P.ent)
                       : P.half ? P.banked + 0.5 * P.dir * (px - P.ent) : P.dir * (px - P.ent);   // split: half banked at 1.0 × pole
            if (P.add_on) pts += P.dir * (px - P.add_px);                                          // the added unit, same exit
            const double usd = pts * pv * P.units - com * P.units * (P.add_on ? 2 : 1); day_usd += usd;
            std::printf("%d,%s,%s,%s,%.2f,%.2f,%.2f,%d,%.2f,%.2f,%.2f,%s", d, P.why.c_str(), P.dir > 0 ? "LONG" : "SHORT", P.hhmm.c_str(),
                        P.ent, P.ent - P.dir * P.R, P.tgt, P.units, px, pts, usd, why);
            if (!ADD.empty()) std::printf(",%d", P.add_on ? 1 : 0);
            if (FEAT) std::printf(",%d,%d,%d,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f", P.f.tf, P.f.mm, P.f.pole_bars, P.f.flag_bars, P.f.pole_x_bar,
                                  P.f.pull, P.f.flag_range, P.f.wick, P.f.close_pos, P.f.pole_up, P.f.straight, P.f.vwap_dist, P.f.risk_x_bar);
            std::printf("\n");
            s.notify_trade_filled(OrbSignal::FLATTEN_EOD, why, usd); P = Pos{}; };
        for (size_t k = 0; k < I.size(); ++k) {
            const B& b = bars[I[k]]; const int64_t t0 = utc_us(b.ep);
            const double path[4] = {b.o, b.c >= b.o ? b.l : b.h, b.c >= b.o ? b.h : b.l, b.c};
            for (int j = 0; j < 4; ++j) {
                const double px = path[j]; cur_t0 = t0 + j * 15'000'000LL; dhi = std::max(dhi, px); dlo = std::min(dlo, px);
                if (re.on && !P.open) {
                    if (cur_t0 >= re.until || day_usd > 0.0 || (re.p.dir > 0 ? px <= re.p.stop : px >= re.p.stop)) re.on = false;
                    else if (re.p.dir > 0 ? px >= re.p.ent : px <= re.p.ent) {
                        char hh[8]; std::snprintf(hh, 8, "%02d:%02d", hm(b.ep) / 60, hm(b.ep) % 60);
                        P = re.p; P.open = true; P.hhmm = hh; P.t_ent = cur_t0; re.on = false; }
                }
                if (P.open) {   // stop first, then target, on every print
                    if (P.dir > 0 ? px <= P.stop : px >= P.stop) { close_pos(GAPFILL && j == 0 ? px : P.stop, "stop"); }   // GAP_FILL: a stop already passed at the bar's first print fills at that print
                    else if (!TRAIL && SPLIT && P.half && (P.dir > 0 ? px >= P.tgt2 : px <= P.tgt2)) { close_pos(P.tgt2, "target"); }
                    else if (!TRAIL && SPLIT && !P.half && (P.dir > 0 ? px >= P.tgt : px <= P.tgt)) { P.half = true; P.banked = 0.5 * P.dir * (P.tgt - P.ent);
                        if (SREST == "be") P.stop = P.ent;
                        if (SREST == "trail" || SREST == "betrail") { P.tgt2 = P.dir > 0 ? 1e18 : -1e18; P.armed = true; }
                        if (SREST == "betrail") P.stop = P.ent; }   // betrail: stop to the entry, then trail (never below the entry)
                    else if (!P.lt.empty()) {                                       // ladder: take every target this print reached
                        while (P.li < P.lt.size() && (P.dir > 0 ? px >= P.lt[P.li] : px <= P.lt[P.li])) {
                            const double fr = 1.0 / P.lt.size(); P.lbank += fr * P.dir * (P.lt[P.li] - P.ent); P.lrem -= fr; ++P.li; }
                        if (P.li == P.lt.size()) { P.lrem = 0; close_pos(P.lt.back(), "target"); }
                    }
                    else if (!TRAIL && !SPLIT && (P.dir > 0 ? px >= P.tgt + 0.25 * TGTTHRU : px <= P.tgt - 0.25 * TGTTHRU)) {
                        if (!TGTTRAIL) close_pos(P.tgt, "target");
                        else { P.trail_on = true; P.armed = true; P.tgt = P.dir > 0 ? 1e18 : -1e18;     // the target becomes the start of a trail
                               if (!std::isnan(P.pl)) { const double ns = P.dir > 0 ? P.pl - 0.25 : P.ph + 0.25; P.stop = P.dir > 0 ? std::max(P.stop, ns) : std::min(P.stop, ns); } } }
                }
                if (P.open && !ADD.empty() && !P.add_on) {                          // the add-on unit
                    const double lvl = P.ent + P.dir * ADDAT * P.R;
                    if (ADD == "strength" && (P.dir > 0 ? px >= lvl : px <= lvl)) { P.add_on = true; P.add_px = lvl;
                        if (ADDTIGHT) { const double ns = P.ent - P.dir * 0.25 * P.R; P.stop = P.dir > 0 ? std::max(P.stop, ns) : std::min(P.stop, ns); } }
                    else if (ADD == "retest") {
                        if (!P.add_armed && (P.dir > 0 ? px >= lvl : px <= lvl)) P.add_armed = true;
                        else if (P.add_armed && (P.dir > 0 ? px <= P.ent : px >= P.ent)) { P.add_on = true; P.add_px = P.ent; }
                    }
                }
                sig = false; s.on_tick(OrbTick{t0 + j * 15'000'000LL, px, 1, true});
                if (sig) {
                    if (GATED) { auto g = GATE.find(d);
                        if (g == GATE.end() || hm(b.ep) <= g->second.first || sdir != g->second.second) { s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "not_executed", NAN); continue; } }
                    if (P.open || day_usd <= rc.daily_loss_limit) { s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "not_executed", NAN); continue; }
                    int u = s.last_units(); if (u <= 0) u = rc.qty > 0 ? rc.qty : 1; if (rc.qty_max > 0 && u > rc.qty_max) u = rc.qty_max;
                    char hh[8]; std::snprintf(hh, 8, "%02d:%02d", hm(b.ep) / 60, hm(b.ep) % 60);
                    P = Pos{}; P.open = true; P.dir = sdir; P.units = u; P.ent = spx; P.stop = s.take_stop_hint(); P.tgt = s.take_target_px();
                    if (FIXED) { if (!FATR.count(d)) { s.notify_trade_filled(OrbSignal::FLATTEN_EOD, "not_executed", NAN); P = Pos{}; continue; }
                        const double dist = FPTS * FATR[d] / 307.0; if (FLIP) P.dir = -P.dir;
                        P.stop = P.ent - P.dir * dist; P.tgt = P.ent + P.dir * dist; }
                    P.f = s.wf_last_feat(); P.why = swhy; P.hhmm = hh; P.tf = std::max(1, std::atoi(swhy.c_str() + std::string("wick_flag_").size())); P.R = P.dir * (P.ent - P.stop);
                    if (TRAIL && TRAILENTRY) P.armed = true;
                    if (!TRAIL && !FIXED) {
                        if (XSTOP == "flag") P.stop = P.f.flag_ext - P.dir * 0.25;
                        else if (XSTOP == "cap" && P.R > 1.5 * P.f.avg_bar) P.stop = P.ent - P.dir * std::max(0.25, std::round(1.5 * P.f.avg_bar * 4) / 4);
                        if (STOPBUF > 0) P.stop -= P.dir * 0.25 * STOPBUF;
                        if (SBARX > 0) P.stop = P.ent - P.dir * std::max(0.25, std::round(SBARX * P.f.avg_bar * 4) / 4);
                        if (SWIDE > 0) P.stop = P.ent - P.dir * std::max(0.25, std::round((1.0 + SWIDE) * P.R * 4) / 4);
                        if (SDATR > 0 && SATR.count(d)) P.stop = P.ent - P.dir * std::max(0.25, std::round(SDATR * SATR[d] * 4) / 4);
                        P.R = P.dir * (P.ent - P.stop);
                        if (std::getenv("EXIT_TGT")) {   // only an explicit EXIT_TGT replaces the strategy's own target (wf_tgt_k)
                            P.tgt = P.ent + P.dir * TGTK * (PTGT ? 1.0 : RTGT ? P.R : P.f.pole); if (SPLIT) P.tgt2 = P.ent + P.dir * 1.5 * P.f.pole; }
                        if (SFIRST > 0) { P.tgt2 = P.tgt; P.tgt = P.ent + P.dir * SFIRST * P.R; }
                        if (!LAD.empty()) { P.lt.clear(); for (double k : LAD) P.lt.push_back(P.ent + P.dir * k * P.f.pole); P.tgt = P.lt.back(); }
                        P.t_ent = t0; if (TRK > 0 && TRNOTGT) P.tgt = P.ent + P.dir * 1e9;
                        if (!TCAP.empty() && !SPLIT && CATR.count(d)) {
                            const double cur = P.dir * (P.tgt - P.ent), rem = CATR[d] - (dhi - dlo);
                            const double nd = std::min(cur, std::max(P.R, rem)); P.tgt = P.ent + P.dir * nd;
                        }
                    }
                    if (P.dir > 0 ? px <= P.stop : px >= P.stop) close_pos(P.stop, "stop");
                }
            }
            if (P.open && (TRAIL || TGTTRAIL)) {   // research exitF mode 0, evaluated at this 1-minute bar's close (the entry bar included, as the
                P.bh = std::max(P.bh, b.h); P.bl = std::min(P.bl, b.l);                  // research starts from the bar after the entry: harmless here)
                const int mm = hm(b.ep) - 570; const int tfb = TRAIL1M ? 1 : P.tf;
                if ((mm + 1) % tfb == 0) { P.ph = P.bh; P.pl = P.bl; P.bh = -1e18; P.bl = 1e18;
                    if (P.armed) { const double ns = P.dir > 0 ? P.pl - 0.25 : P.ph + 0.25; P.stop = P.dir > 0 ? std::max(P.stop, ns) : std::min(P.stop, ns); } }
                if (TRAIL && !P.armed && P.dir * (b.c - P.ent) >= P.R) { P.armed = true;
                    if (!std::isnan(P.pl)) { const double ns = P.dir > 0 ? P.pl - 0.25 : P.ph + 0.25; P.stop = P.dir > 0 ? std::max(P.stop, ns) : std::min(P.stop, ns); } }
            }
            if (P.open && SPLIT && P.half && (SREST == "trail" || SREST == "betrail")) {   // the second half trails past the previous completed chart bar
                P.bh = std::max(P.bh, b.h); P.bl = std::min(P.bl, b.l);
                if ((hm(b.ep) - 570 + 1) % P.tf == 0) { P.ph = P.bh; P.pl = P.bl; P.bh = -1e18; P.bl = 1e18;
                    const double ns = P.dir > 0 ? P.pl - 0.25 : P.ph + 0.25; P.stop = P.dir > 0 ? std::max(P.stop, ns) : std::min(P.stop, ns); }
            }
            if (P.open && TRK > 0 && !TRAIL && !FIXED) {   // R-distance trail at the 1-minute close
                P.bh = std::max(P.bh, b.h); P.bl = std::min(P.bl, b.l); const double best = P.dir > 0 ? P.bh : P.bl;
                if (P.dir * (best - P.ent) >= TRA * P.R) { const double ns = best - P.dir * TRK * P.R;
                    P.stop = P.dir > 0 ? std::max(P.stop, ns) : std::min(P.stop, ns); } }
            if (P.open && XBE && !TRAIL && !FIXED && P.dir * (b.c - P.ent) >= P.R && P.dir * (P.stop - P.ent) < 0) P.stop = P.ent;   // break-even
            if (P.open && XTIME > 0 && !P.reached) {   // time stop: N minutes without a 1-minute close at +1 R
                if (P.dir * (b.c - P.ent) >= P.R) P.reached = true;
                else if (t0 + 60'000'000LL - P.t_ent >= (int64_t)XTIME * 60'000'000LL) close_pos(b.c, "time");
            }
            if (P.open && hm(b.ep) >= XAT_M) close_pos(b.c, "time");
            if (P.open && hm(b.ep) >= 954) close_pos(b.c, "eod");
        }
        if (P.open) close_pos(bars[I.back()].c, "eod");
    }
    return 0;
}
