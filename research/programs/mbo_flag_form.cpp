// mbo_flag_form.cpp (2026-11-07) — research/preregistered/2026-11-07_flag_lob_formation.md. Read-only.
// For each arm-D wick-flag trade in one MBO month: rebuild the front-month NQ book from Databento MBO and record features of the
// POLE and the FLAG consolidation windows (both fully before the entry minute — no look-ahead). Definitions in the pre-reg; longs
// mirrored for shorts. The book / prints of the day's dominant instrument (by cumulative prints) are used, as in mbo_flag_break.cpp.
// usage: mbo_flag_form TRADES_FILE MONTH(YYYY-MM) MBO_FILE...   TRADES_FILE: date,dir,pole_start_us,pole_end_us,entry_us,trigger,month
// out: date,dir,entry_us,ok,pole_delta,pole_eff,pole_exh,pole_pull,flag_delta,flag_absorb,flag_cancel,flag_imb_drift,flag_touch,flag_speed
// Build: g++ -O2 -std=c++20 -Isrc -Isrc/history research/programs/mbo_flag_form.cpp -o <bin> -lzstd
#include "dbn.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

struct Book {   // the MboBook rules (src/history/mbo_feed.hpp), as in mbo_flag_break.cpp
    struct Order { int64_t price; uint32_t size; char side; bool filled; };
    std::unordered_map<uint64_t, Order> orders;
    std::map<int64_t, uint64_t> bids, asks;
    bool synced = false;
    uint64_t& lv(char s, int64_t p) { return s == 'B' ? bids[p] : asks[p]; }
    void dec(char s, int64_t p, uint64_t q) { auto& m = s == 'B' ? bids : asks; auto it = m.find(p); if (it == m.end()) return;
        it->second -= std::min(it->second, q); if (it->second == 0) m.erase(it); }
    template <class F> void apply(const dbn::MboMsg& m, F&& on_dec) {
        switch (m.action) {
        case 'R': orders.clear(); bids.clear(); asks.clear(); synced = true; break;
        case 'A': add(m.order_id, m.price, m.size, m.side); break;
        case 'C': { auto it = orders.find(m.order_id); if (it == orders.end()) break; Order& o = it->second;
                    const uint32_t k = std::min(m.size, o.size); dec(o.side, o.price, k); on_dec(o.side, o.price, k, o.filled);
                    o.size -= k; if (o.size == 0) orders.erase(it); break; }
        case 'M': { auto it = orders.find(m.order_id);
                    if (it == orders.end()) { add(m.order_id, m.price, m.size, m.side); break; }
                    Order& o = it->second;
                    if (o.price != m.price || o.side != m.side) { dec(o.side, o.price, o.size); on_dec(o.side, o.price, o.size, false);
                        const bool f = o.filled; orders.erase(it); if (m.size > 0) { add(m.order_id, m.price, m.size, m.side); orders[m.order_id].filled = f; } }
                    else { if (m.size < o.size) { dec(o.side, o.price, o.size - m.size); on_dec(o.side, o.price, o.size - m.size, o.filled); }
                           else lv(o.side, o.price) += m.size - o.size;
                           o.size = m.size; if (o.size == 0) orders.erase(it); }
                    break; }
        case 'F': { auto it = orders.find(m.order_id); if (it != orders.end()) it->second.filled = true; break; }
        default: break; }
    }
    void add(uint64_t id, int64_t p, uint32_t sz, char s) {
        if ((s != 'B' && s != 'A') || sz == 0 || p == dbn::kUndefPrice) return;
        auto it = orders.find(id); if (it != orders.end()) { dec(it->second.side, it->second.price, it->second.size); orders.erase(it); }
        orders[id] = Order{p, sz, s, false}; lv(s, p) += sz;
    }
    uint64_t at(char s, int64_t p) const { const auto& m = s == 'B' ? bids : asks; auto it = m.find(p); return it == m.end() ? 0 : it->second; }
    int64_t bb() const { return bids.empty() ? 0 : bids.rbegin()->first; }
    int64_t ba() const { return asks.empty() ? 0 : asks.begin()->first; }
    uint64_t within(char s, int64_t lo, int64_t hi) const { const auto& m = s == 'B' ? bids : asks; uint64_t q = 0;
        for (auto it = m.lower_bound(lo); it != m.end() && it->first <= hi; ++it) q += it->second; return q; }
};

static constexpr int64_t TICK = 250'000'000LL;   // 0.25 in DBN fixed-point (1e-9)
struct Tr { int date, dir; int64_t ps, pe, fe, trig; };   // pole [ps,pe), flag [pe,fe); fe = the entry minute's start
struct Print { int64_t ts; double px, q; bool buy; };
struct St {
    Tr t; int stage = 0;   // 0 waiting, 1 in pole, 2 in flag, 3 done
    std::vector<Print> pole, flag;
    std::map<int64_t, double> pole_add, pole_can;        // far side, during the pole
    std::map<int64_t, double> flag_add, flag_can;        // far side, during the flag
    std::map<int64_t, uint64_t> maxd;                    // max displayed size per price (both sides), during the flag
    double pole_pull = NAN, imb_start = NAN, imb_end = NAN;
    // out features
    double pole_delta = NAN, pole_eff = NAN, pole_exh = NAN, flag_delta = NAN, flag_absorb = NAN, flag_cancel = NAN,
           flag_imb_drift = NAN, flag_touch = NAN, flag_speed = NAN;
};
static double imb10(const Book& b, int dir) {
    if (!b.bb() || !b.ba()) return NAN;
    const int64_t mid2 = b.bb() + b.ba(), lo = (mid2 - 20 * TICK) / 2, hi = (mid2 + 20 * TICK) / 2;
    const char near = dir > 0 ? 'B' : 'A', far = dir > 0 ? 'A' : 'B';
    const double nq = (double)b.within(near, lo, hi), fq = (double)b.within(far, lo, hi);
    return (nq + fq) > 0 ? (nq - fq) / (nq + fq) : NAN;
}
int main(int argc, char** argv) {
    if (argc < 4) { std::fprintf(stderr, "usage: mbo_flag_form TRADES MONTH MBO_FILE...\n"); return 2; }
    const std::string month = argv[2]; std::vector<St> S;
    { std::ifstream f(argv[1]); std::string ln;
      while (std::getline(f, ln)) { std::stringstream ss(ln); std::string x[7]; for (auto& v : x) std::getline(ss, v, ',');
          if (x[6] != month) continue; St s; s.t = Tr{std::stoi(x[0]), std::stoi(x[1]), std::stoll(x[2]), std::stoll(x[3]), std::stoll(x[4]),
                                                      (int64_t)std::llround(std::stod(x[5]) * 4) * TICK}; S.push_back(s); } }
    if (S.empty()) return 0;
    std::unordered_map<uint32_t, Book> books;
    std::unordered_map<uint32_t, uint64_t> prints_seen; uint32_t dom = 0; uint64_t dom_n = 0;
    int64_t first_start = S.front().t.ps; for (const St& s : S) first_start = std::min(first_start, s.t.ps);
    auto pole_end = [&](St& st, const Book& b) {   // POLE_PULL: cancels − adds at the 3 best far-side levels
        const char far = st.t.dir > 0 ? 'A' : 'B'; const auto& m = far == 'A' ? b.asks : b.bids; double pulled = 0; int k = 0;
        if (far == 'A') for (auto it = m.begin(); it != m.end() && k < 3; ++it, ++k) pulled += st.pole_can[it->first] - st.pole_add[it->first];
        else for (auto it = m.rbegin(); it != m.rend() && k < 3; ++it, ++k) pulled += st.pole_can[it->first] - st.pole_add[it->first];
        st.pole_pull = pulled; st.imb_start = imb10(b, st.t.dir);
    };
    auto finalize = [&](St& st, const Book& b) {
        const int di = st.t.dir;
        auto stats = [di](const std::vector<Print>& v, double& delta, double& vol, double& with) {
            vol = 0; with = 0; for (const Print& p : v) { vol += p.q; if (di > 0 ? p.buy : !p.buy) with += p.q; }
            delta = vol > 0 ? with / vol : NAN; };
        double pv, pw, fv, fw; double psec = (st.t.pe - st.t.ps) / 1e6, fsec = (st.t.fe - st.t.pe) / 1e6;
        if (st.pole.size() >= 5) {
            stats(st.pole, st.pole_delta, pv, pw);
            st.pole_eff = pv > 0 ? std::fabs(st.pole.back().px - st.pole.front().px) / pv * 100 : NAN;
            double thr = 0.8 * pv, cum = 0, w80 = 0, v80 = 0, w20 = 0, v20 = 0;   // EXH: aggressor share, last 20 % of volume vs first 80 %
            for (const Print& p : st.pole) { const bool l20 = cum >= thr; cum += p.q; const bool w = di > 0 ? p.buy : !p.buy;
                if (l20) { v20 += p.q; if (w) w20 += p.q; } else { v80 += p.q; if (w) w80 += p.q; } }
            st.pole_exh = (v20 > 0 && v80 > 0) ? w20 / v20 - w80 / v80 : NAN;
        }
        if (st.flag.size() >= 3) {
            stats(st.flag, st.flag_delta, fv, fw);
            double ext = di > 0 ? 1e18 : -1e18; for (const Print& p : st.flag) ext = di > 0 ? std::min(ext, p.px) : std::max(ext, p.px);
            const double exq = di > 0 ? ext + 0.5 : ext - 0.5;   // within 2 ticks of the extreme
            double volx = 0; uint64_t mx = 0; int touch = 0;
            for (const Print& p : st.flag) if (di > 0 ? p.px <= exq : p.px >= exq) { volx += p.q; if (std::fabs(p.px - ext) <= 0.251) ++touch; }
            const char dside = di > 0 ? 'B' : 'A';   // the depth that absorbed the prints at the extreme
            for (int64_t p = (int64_t)std::llround((std::min(ext, exq)) * 4) * TICK; p <= (int64_t)std::llround(std::max(ext, exq) * 4) * TICK; p += TICK) {
                auto it = st.maxd.find(p); if (it != st.maxd.end()) mx += it->second; }
            st.flag_absorb = mx > 0 ? volx / (double)mx : NAN;
            st.flag_touch = touch / (fsec / 60.0);
            const char far = di > 0 ? 'A' : 'B'; double can = 0, add = 0, dep = 0;
            const int64_t elo = (int64_t)std::llround(std::min(ext, ext + di * 5 * 0.25) * 4) * TICK, ehi = (int64_t)std::llround(std::max(ext, ext + di * 5 * 0.25) * 4) * TICK;
            for (auto& [p, q] : st.flag_can) if (p >= elo && p <= ehi) can += q;
            for (auto& [p, q] : st.flag_add) if (p >= elo && p <= ehi) add += q;
            for (int64_t p = elo; p <= ehi; p += TICK) dep += (double)b.at(far, p);
            st.flag_cancel = (can + add + dep) > 0 ? can / (can + add + dep) : NAN;
            st.imb_end = imb10(b, di);
            if (!std::isnan(st.imb_start) && !std::isnan(st.imb_end)) st.flag_imb_drift = st.imb_end - st.imb_start;
            if (!st.pole.empty() && psec > 0 && fsec > 0) st.flag_speed = (st.flag.size() / fsec) / (st.pole.size() / psec);
        }
        st.stage = 3;
    };
    for (int fi = 3; fi < argc; ++fi) {
        dbn::Reader rd(argv[fi]); books.clear(); prints_seen.clear(); dom = 0; dom_n = 0;
        while (const dbn::RecordHeader* h = rd.next()) {
            const dbn::MboMsg* m = dbn::Reader::as_mbo(h); if (!m) continue;
            const int64_t ts = (int64_t)(m->hd.ts_event / 1000);
            Book& b = books[m->hd.instrument_id];
            if (m->action == 'T' && m->size > 0 && m->price != dbn::kUndefPrice) {
                const uint64_t n = ++prints_seen[m->hd.instrument_id];
                if (n > dom_n) { dom_n = n; dom = m->hd.instrument_id; }
                if (m->hd.instrument_id == dom && ts >= first_start) {
                    const double px = m->price / 1e9; Book& db = books[dom];
                    const bool buy = m->side == 'B' ? true : m->side == 'A' ? false : (db.ba() && m->price >= db.ba());
                    for (St& st : S) {
                        if (st.stage == 3 || ts < st.t.ps) continue;
                        if (ts >= st.t.fe) { if (st.stage == 2) finalize(st, db); else if (st.stage == 1) { pole_end(st, db); finalize(st, db); } else st.stage = 3; continue; }
                        if (ts >= st.t.pe && st.stage == 1) { pole_end(st, db); st.stage = 2; }
                        if (st.stage == 0) st.stage = 1;
                        (st.stage == 1 ? st.pole : st.flag).push_back(Print{ts, px, (double)m->size, buy});
                    }
                }
            }
            const bool is_dom = m->hd.instrument_id == dom || (dom == 0 && books.size() == 1);
            if (is_dom && m->action != 'T') {   // depth tracking on the dominant book, before the update
                const char far_of[2] = {'A', 'B'};
                for (St& st : S) {
                    if (st.stage == 0 || st.stage == 3 || ts < st.t.ps || ts >= st.t.fe) continue;
                    const char far = st.t.dir > 0 ? 'A' : 'B';
                    if (m->action == 'A' && m->side == far) (st.stage == 1 ? st.pole_add : st.flag_add)[m->price] += m->size;
                    if (st.stage == 2) {   // max displayed per price at the event's level (both sides)
                        for (char s : far_of) { const uint64_t q = b.at(s, m->price); uint64_t& mx = st.maxd[m->price]; if (q > mx) mx = q; }
                    }
                }
            }
            b.apply(*m, [&](char side, int64_t p, uint32_t q, bool filled) {
                if (filled || !is_dom) return;   // true cancels only
                for (St& st : S) { if (st.stage == 0 || st.stage == 3 || ts < st.t.ps || ts >= st.t.fe) continue;
                    if (side == (st.t.dir > 0 ? 'A' : 'B')) (st.stage == 1 ? st.pole_can : st.flag_can)[p] += q; } });
            if (is_dom && m->action != 'T') {   // and after the update (a cancel lowers the displayed size)
                for (St& st : S) {
                    if (st.stage != 2 || ts < st.t.pe || ts >= st.t.fe) continue;
                    const uint64_t qb = b.at('B', m->price), qa = b.at('A', m->price); uint64_t& mx = st.maxd[m->price];
                    if (qb > mx) mx = qb; if (qa > mx) mx = qa;
                }
            }
        }
    }
    for (St& st : S) {   // a trade whose flag ended before the file's last event may still be open (file boundary)
        if (st.stage != 3) { if (st.stage >= 1 && books.count(dom)) { if (st.stage == 1) pole_end(st, books[dom]); st.stage = 2; finalize(st, books[dom]); } }
        const bool ok = !std::isnan(st.flag_delta);
        std::printf("%d,%d,%lld,%d,%.4f,%.4f,%.4f,%.0f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n", st.t.date, st.t.dir, (long long)st.t.fe, (int)ok,
                    st.pole_delta, st.pole_eff, st.pole_exh, st.pole_pull, st.flag_delta, st.flag_absorb, st.flag_cancel,
                    st.flag_imb_drift, st.flag_touch, st.flag_speed);
    }
    return 0;
}
