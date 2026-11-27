// tick_flag_paper.cpp (2026-11-08) — forward PAPER test of the tick-bar / time-bar flag ladder on the collector's NQ ticks
// (Postgres `ticks`, symbol NQ). Same engine as the MBO grid (src/paper/tick_flag_engine.hpp); rules
// research/preregistered/2026-11-08_flag_tick_grid.md. Paper only: no broker session, no orders. Read-only on Postgres.
//
//   tick_flag_paper --replay YYYY-MM-DD YYYY-MM-DD   replay the collector's ticks between two ET dates (label "replay")
//   tick_flag_paper --live                            warm up on today's session from the DB, then follow new ticks (label "live")
// Options: --out DIR (default data/tick_flags) · --tick-scale X (default 1.25: the collector reports ~1.25× as many prints per
//   contract as the Databento MBO the grid used — measured 2026-11-08 — so N-tick bars use round(N × X) collector prints).
// Trades append to DIR/trades.csv (deduped on label+cell+fill time, so a restart's warm-up never writes a trade twice);
// DIR/status.json is rewritten every poll. Fills: trigger / stop / target / print (no book on this feed); commission is added by
// the report, not here. PG_* come from the environment or ./.env.
#include "paper/tick_flag_engine.hpp"
#include <libpq-fe.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <set>
#include <string>
#include <thread>
#include <vector>

namespace {
constexpr int64_t HOUR_US = 3600LL * 1'000'000;
const std::vector<int> NS = {300, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000, 6000, 8000};
const std::vector<int> SECS = {60, 120, 180, 300};
const char* KN[4] = {"3", "4", "5", "6"}; const char* PN[2] = {"15-50", "15-35"}; const char* FN[3] = {"strict", "loose", "none"};
const char* TN[4] = {"MM", "1R", "1.5R", "2R"};

std::string env_or_dotenv(const char* key) {
    if (const char* v = std::getenv(key)) return v;
    std::ifstream f(".env"); std::string ln; const std::string k = std::string(key) + "=";
    while (std::getline(f, ln)) {
        if (ln.rfind(k, 0) != 0) continue;
        std::string v = ln.substr(k.size());
        if (v.size() >= 2 && (v.front() == '"' || v.front() == '\'') && v.back() == v.front()) v = v.substr(1, v.size() - 2);
        return v;
    }
    return "";
}
std::string conninfo() {
    auto q = [](const std::string& v) { std::string o = "'"; for (char c : v) { if (c == '\'' || c == '\\') o += '\\'; o += c; } return o + "'"; };
    return "host=" + q(env_or_dotenv("PG_HOST")) + " port=" + q(env_or_dotenv("PG_PORT")) + " dbname=" + q(env_or_dotenv("PG_DB")) +
           " user=" + q(env_or_dotenv("PG_USER")) + " password=" + q(env_or_dotenv("PG_PASSWORD")) + " connect_timeout=10 application_name=tick_flag_paper";
}
std::string bar_label(size_t bs) { return bs < NS.size() ? "N" + std::to_string(NS[bs]) : "T" + std::to_string(SECS[bs - NS.size()] / 60) + "m"; }
std::string cell_name(const tickflag::Cell& c) {
    const int t = c.id % 4, f = c.id / 4 % 3, p = c.id / 12 % 2, k = c.id / 24 % 4;
    return bar_label((size_t)c.bs) + ",pole" + KN[k] + "x,pb" + PN[p] + "," + FN[f] + "," + TN[t];
}
// ET date (YYYY-MM-DD) at 00:00 ET → UTC microseconds; ET offset from the engine's DST rule
int64_t et_midnight_us(const std::string& ymd) {
    int y, m, d; if (std::sscanf(ymd.c_str(), "%d-%d-%d", &y, &m, &d) != 3) return -1;
    const int64_t day = tickflag::days_from_civil(y, (unsigned)m, (unsigned)d) * 86400;
    int64_t utc = day + 5 * 3600; if (tickflag::et_sec(utc) % 86400 != 0) utc = day + 4 * 3600;   // 05:00 UTC in winter, 04:00 in summer
    return utc * 1'000'000;
}
struct Out {
    std::string dir, label; std::set<std::string> seen; FILE* f = nullptr; long written = 0;
    void open() {
        std::filesystem::create_directories(dir); const std::string p = dir + "/trades.csv"; const bool fresh = !std::filesystem::exists(p);
        { std::ifstream in(p); std::string ln; while (std::getline(in, ln)) { auto a = ln.find(','); if (a == std::string::npos) continue;
              // key = label,bar,pole,pb,filter,target,...,fill_us — label + cell name (6 fields) + fill_us (field 11)
              std::vector<std::string> v; size_t s = 0; for (int i = 0; i < 12; ++i) { size_t e = ln.find(',', s); v.push_back(ln.substr(s, e - s)); if (e == std::string::npos) break; s = e + 1; }
              if (v.size() >= 12) seen.insert(v[0] + "|" + v[1] + v[2] + v[3] + v[4] + v[5] + "|" + v[11]); } }
        f = std::fopen(p.c_str(), "a");
        if (!f) { std::fprintf(stderr, "cannot open %s\n", p.c_str()); std::exit(1); }
        if (fresh) std::fprintf(f, "label,bar,pole,pullback,filter,target,sess,dir,date,reg_min,fill_et,fill_us,entry,stop,target_px,kind,exit,pts\n");
    }
    void trade(const tickflag::Cell& c, char kind, double xr) {
        const std::string nm = cell_name(c);
        std::string key = label + "|"; for (char ch : nm) if (ch != ',') key += ch; key += "|" + std::to_string(c.fillUs);
        if (!seen.insert(key).second) return;
        const int64_t et = tickflag::et_sec(c.fillUs / 1'000'000); char ts[32]; const int hh = (int)(et % 86400 / 3600), mm = (int)(et % 3600 / 60);
        int y, mo, d; tickflag::civil(et / 86400, y, mo, d); std::snprintf(ts, sizeof ts, "%04d-%02d-%02d %02d:%02d", y, mo, d, hh, mm);
        std::fprintf(f, "%s,%s,%d,%d,%d,%d,%s,%lld,%.2f,%.2f,%.2f,%c,%.2f,%.2f\n", label.c_str(), nm.c_str(), c.sess, c.dir, c.regDate, c.regMin, ts,
                     (long long)c.fillUs, c.er, c.stop, c.tgt, kind, xr, c.dir * (xr - c.er));
        std::fflush(f); written++;
    }
};
void write_status(const std::string& dir, const std::string& mode, int64_t last_us, long ticks, long trades, int open_pos) {
    const std::string tmp = dir + "/status.json.tmp";
    if (FILE* s = std::fopen(tmp.c_str(), "w")) {
        std::fprintf(s, "{\"mode\":\"%s\",\"updated\":%lld,\"last_tick_us\":%lld,\"ticks\":%ld,\"trades_written\":%ld,\"open_positions\":%d}\n",
                     mode.c_str(), (long long)std::time(nullptr), (long long)last_us, ticks, trades, open_pos);
        std::fclose(s);
        std::filesystem::rename(tmp, dir + "/status.json");
    }
}
// stream ticks (ts_us, price, size) in [from_us, to_us) ordered by time; returns the last ts seen
int64_t pump(PGconn* pg, tickflag::Engine& E, int64_t from_us, int64_t to_us, long& n, bool& ok) {
    char sql[512]; std::snprintf(sql, sizeof sql,
        "select (extract(epoch from ts_event)*1000000)::bigint, price, size from ticks where symbol='NQ' and ts_event >= to_timestamp(%lld/1e6) "
        "and ts_event < to_timestamp(%lld/1e6) order by ts_event, seq", (long long)from_us, (long long)to_us);
    PGresult* r = PQexec(pg, sql); ok = PQresultStatus(r) == PGRES_TUPLES_OK; int64_t last = from_us;
    if (!ok) { std::fprintf(stderr, "[tick_flag_paper] query failed: %s", PQerrorMessage(pg)); PQclear(r); return from_us; }
    const int rows = PQntuples(r);
    for (int i = 0; i < rows; ++i) { const int64_t ts = std::atoll(PQgetvalue(r, i, 0)); const double p = std::atof(PQgetvalue(r, i, 1)), sz = std::atof(PQgetvalue(r, i, 2));
        if (!(p > 0) || !(sz > 0)) continue;
        E.on_print(ts, p, sz, NAN, NAN); last = ts; n++;
    }
    PQclear(r); return last;
}
}   // namespace

int main(int argc, char** argv) {
    std::string mode, from, to, dir = "data/tick_flags"; double scale = 1.25;
    for (int i = 1; i < argc; ++i) { const std::string a = argv[i];
        if (a == "--replay" && i + 2 < argc) { mode = "replay"; from = argv[++i]; to = argv[++i]; }
        else if (a == "--live") mode = "live";
        else if (a == "--out" && i + 1 < argc) dir = argv[++i];
        else if (a == "--tick-scale" && i + 1 < argc) scale = std::atof(argv[++i]);
        else { mode.clear(); break; } }
    if (mode.empty() || !(scale > 0)) { std::fprintf(stderr, "usage: tick_flag_paper --replay YYYY-MM-DD YYYY-MM-DD | --live  [--out DIR] [--tick-scale X]\n"); return 2; }
    std::vector<int> ns; for (int n : NS) ns.push_back((int)std::lround(n * scale));
    tickflag::Engine E(ns, SECS); Out out; out.dir = dir; out.label = mode; out.open();
    E.on_exit = [&](const tickflag::Cell& c, char k, double x) { out.trade(c, k, x); };
    PGconn* pg = nullptr;
    auto connect = [&]() { for (int wait = 5;; wait = std::min(wait * 2, 60)) { pg = PQconnectdb(conninfo().c_str());
        if (PQstatus(pg) == CONNECTION_OK) return;
        std::fprintf(stderr, "[tick_flag_paper] postgres not ready (%s) — retry in %ds\n", PQerrorMessage(pg), wait);
        PQfinish(pg); pg = nullptr; std::this_thread::sleep_for(std::chrono::seconds(wait)); } };
    connect(); long n = 0; bool ok = true;
    if (mode == "replay") {
        int64_t a = et_midnight_us(from) - 6LL * 3600 * 1'000'000, b = et_midnight_us(to) + 24LL * 3600 * 1'000'000;   // from 18:00 ET the evening before
        if (a < 0 || b <= a) { std::fprintf(stderr, "bad dates\n"); return 2; }
        for (int64_t t = a; t < b; t += HOUR_US) { pump(pg, E, t, std::min<int64_t>(b, t + HOUR_US), n, ok); if (!ok) return 1; }
        int open_pos = 0; for (auto& c : E.C) open_pos += c.st == 2;
        write_status(dir, mode, b, n, out.written, open_pos);
        std::printf("[tick_flag_paper] replay %s → %s: %ld ticks, %ld trades written to %s/trades.csv\n", from.c_str(), to.c_str(), n, out.written, dir.c_str());
        PQfinish(pg); return 0;
    }
    // live: warm up from 18:00 ET of the session that contains now (or today's 18:00 if after it), then poll
    const int64_t now_us = (int64_t)std::time(nullptr) * 1'000'000; const int64_t et_now = tickflag::et_sec(now_us / 1'000'000);
    int64_t start_us = now_us - ((et_now % 86400) - 18 * 3600) * 1'000'000LL; if (start_us > now_us) start_us -= 86400LL * 1'000'000;
    int64_t last = start_us; std::fprintf(stderr, "[tick_flag_paper] live — warm-up from %lld\n", (long long)start_us);
    for (;;) {
        const int64_t upto = (int64_t)std::time(nullptr) * 1'000'000 - 2'000'000;   // 2 s settle: the collector writes in batches
        if (upto > last) {
            int64_t t = last; while (t < upto) { const int64_t e = std::min<int64_t>(upto, t + HOUR_US); pump(pg, E, t, e, n, ok); if (!ok) break; t = e; }
            if (!ok) { PQfinish(pg); connect(); continue; }
            last = upto;
        }
        int open_pos = 0; for (auto& c : E.C) open_pos += c.st == 2;
        write_status(dir, mode, last, n, out.written, open_pos);
        std::this_thread::sleep_for(std::chrono::seconds(1));
    }
}
