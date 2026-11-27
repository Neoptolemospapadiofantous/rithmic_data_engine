// mm_flowlab — Lighter counterparty toxicity and liquidation flow (2026-11-03, founder "do all … anything that would improve
// our strategy on multiple exchanges"; pre-registration research/preregistered/2026-11-03_mm_counterparty_liquidations.md,
// report research/mm_flowlab_2026-11-03.md). Research only: reads the Lighter archive, prints a text report. No registry,
// no orders, no keys, no writes outside --out.
//
//   mm_flowlab [--root DIR] [--threads N] [--out FILE]
//
// Every maker fill on Lighter carries both account ids. For each fill we compute the MAKER's markout at 1 / 10 / 60 s
// (mid at t+h vs the fill price, signed by the maker's side, bps — the same definition as mm_toxicity) and attribute it to
// the TAKER account. Section A ranks takers on earlier days and tests whether the ranking holds on later days (walk-forward)
// against random-list and shuffled-label controls, and whether "a listed taker just traded" is a causal pull signal.
// Section B finds liquidation bursts (liquidation_trades[]) and measures the mid move after them and the maker fills around
// them. In-sample only: the tool refuses any day at or after lighter's frozen holdout boundary and drops any event past it.
//
// Note: a liquidation is published in BOTH trades[] and liquidation_trades[] with the same trade_id; this tool counts each
// trade_id once (lighter_feed.hpp parse_trades counts it twice — reported, not changed here).
#include "dex/lighter_feed.hpp"
#include "zstd_daily.hpp"

#include <algorithm>
#include <cstdarg>
#include <ctime>
#include <iomanip>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <map>
#include <mutex>
#include <numeric>
#include <random>
#include <set>
#include <sstream>
#include <thread>
#include <unordered_map>
#include <unordered_set>

#ifndef MM_LAB_REPO
#define MM_LAB_REPO "."
#endif

namespace fs = std::filesystem;
using json = nlohmann::json;

namespace {

constexpr int64_t kLatencyMs = 445;      // Lighter cancel latency (mm_lab Venue "lighter" cancel_ms)
constexpr double NaN = std::numeric_limits<double>::quiet_NaN();
const std::vector<std::string> kDays = {"2026-10-26", "2026-10-27", "2026-10-28", "2026-10-29"};
const std::vector<std::string> kPrimary = {"AVAX", "OP", "CRV", "BNB", "ETHFI", "AAVE", "DOT", "XLM", "UNI", "ONDO"};
const std::vector<std::string> kSecondaryExtra = {"2Z", "APEX", "ASTER", "AZTEC", "BERA", "CC", "EIGEN", "FIL", "GMX", "POL", "PYTH", "SEI", "TRUMP", "WIF"};
const std::vector<int64_t> kBurstH = {1000, 5000, 10000, 30000, 60000, 300000};
constexpr int kSeeds = 200, kMatchSeeds = 50;

struct Tr {
    int64_t t = 0;           // receive ms
    double px = 0, usd = 0;
    int64_t taker = 0, maker = 0;
    int s = 0;               // maker side: +1 maker bought (maker was the bid)
    bool liq = false;
    double m1 = NaN, m10 = NaN, m60 = NaN;
};

struct Burst {
    int coin = 0, day = 0;
    int64_t t0 = 0, td = 0;
    int d = 0;
    double usd = 0; int n = 0;
    double impact = NaN;
    std::vector<double> M;          // per kBurstH
    std::vector<double> ctrl;       // size-matched control mean per kBurstH (NaN if none)
    std::vector<std::vector<double>> null;  // [seed][h] random time/sign
};

struct CoinDay {
    int coin = 0, day = 0;
    std::vector<Tr> tr;
    std::vector<Burst> bursts;
    int64_t liq_both = 0, liq_only_list = 0, dup_ids = 0, gaps = 0;
    int64_t first_r = 0, last_r = 0;
};

struct Mids {
    std::vector<int64_t> t; std::vector<double> v;
    double at(int64_t q) const {
        auto it = std::upper_bound(t.begin(), t.end(), q);
        if (it == t.begin()) return NaN;
        return v[size_t(it - t.begin()) - 1];
    }
};

int64_t day_start_ms(const std::string& d) {
    std::tm tm{}; std::istringstream ss(d); ss >> std::get_time(&tm, "%Y-%m-%d");
    return int64_t(timegm(&tm)) * 1000;
}

double signed_move(const Mids& m, int64_t a, int64_t b, int d) {
    const double x = m.at(a), y = m.at(b);
    if (!(x > 0) || !(y > 0)) return NaN;
    return d * (y - x) / x * 1e4;
}

CoinDay load(const fs::path& root, const std::string& coin, int ci, int di, int64_t boundary_ms) {
    CoinDay cd; cd.coin = ci; cd.day = di;
    const fs::path f = root / coin / (kDays[di] + ".jsonl.zst");
    ZstdLines in(f);
    if (!in.ok()) { std::fprintf(stderr, "missing %s\n", f.c_str()); return cd; }
    lighter::Book book;
    Mids mid;
    std::unordered_set<int64_t> seen;
    std::string line;
    while (in.next(line)) {
        json j = json::parse(line, nullptr, false);
        if (j.is_discarded() || !j.is_object() || !j.contains("m")) continue;
        const int64_t r = j.value("r", int64_t{0}) / 1000;
        if (r >= boundary_ms) continue;   // sealed holdout
        if (!cd.first_r) cd.first_r = r;
        cd.last_r = std::max(cd.last_r, r);
        const json& m = j["m"];
        if (lighter::market_of(m, "order_book") >= 0) {
            const auto a = book.apply(m);
            if (a == lighter::Book::Apply::Gap) { ++cd.gaps; mid.t.push_back(r); mid.v.push_back(NaN); continue; }
            if ((a == lighter::Book::Apply::Snapshot || a == lighter::Book::Apply::Delta)) {
                double v = NaN;
                if (book.valid()) { auto b = book.top(1); v = (b.bids[0].px + b.asks[0].px) / 2; }
                if (mid.v.empty() || !(mid.v.back() == v)) { mid.t.push_back(r); mid.v.push_back(v); }
            }
            continue;
        }
        if (lighter::market_of(m, "trade") < 0 || m.value("type", "") != "update/trade") continue;
        std::unordered_set<int64_t> liq_ids, trade_ids;
        if (m.contains("liquidation_trades") && m["liquidation_trades"].is_array())
            for (const auto& t : m["liquidation_trades"]) liq_ids.insert(t.value("trade_id", int64_t{-1}));
        for (const char* key : {"trades", "liquidation_trades"}) {
            if (!m.contains(key) || !m[key].is_array()) continue;
            const bool from_liq = std::string(key) == "liquidation_trades";
            for (const auto& t : m[key]) {
                const std::string type = t.value("type", "trade");
                if (type != "trade" && type != "liquidation") continue;
                const int64_t id = t.value("trade_id", int64_t{-1});
                if (!from_liq) trade_ids.insert(id);
                else if (trade_ids.count(id)) ++cd.liq_both; else ++cd.liq_only_list;
                if (!seen.insert(id).second) { ++cd.dup_ids; continue; }
                Tr x;
                x.t = r;
                x.px = hl::num(t["price"]);
                x.usd = hl::num(t["usd_amount"]);
                const bool maker_ask = t.value("is_maker_ask", false);
                x.maker = maker_ask ? t.value("ask_account_id", int64_t{0}) : t.value("bid_account_id", int64_t{0});
                x.taker = maker_ask ? t.value("bid_account_id", int64_t{0}) : t.value("ask_account_id", int64_t{0});
                x.s = maker_ask ? -1 : +1;
                x.liq = type == "liquidation" || liq_ids.count(id);
                if (x.px > 0 && x.usd > 0) cd.tr.push_back(x);
            }
        }
    }
    std::stable_sort(cd.tr.begin(), cd.tr.end(), [](const Tr& a, const Tr& b) { return a.t < b.t; });
    auto mk = [&](const Tr& x, int64_t h) {
        if (x.t + h > cd.last_r) return NaN;
        const double y = mid.at(x.t + h);
        if (!(y > 0)) return NaN;
        return x.s * (y - x.px) / x.px * 1e4;
    };
    for (auto& x : cd.tr) { x.m1 = mk(x, 1000); x.m10 = mk(x, 10000); x.m60 = mk(x, 60000); }

    // ── liquidation bursts ──
    std::mt19937_64 rng(0x5eed0000ULL + uint64_t(ci) * 131 + uint64_t(di));
    int64_t burst_end = -1;
    for (size_t i = 0; i < cd.tr.size(); ++i) {
        if (!cd.tr[i].liq || cd.tr[i].t <= burst_end) continue;
        Burst b; b.coin = ci; b.day = di; b.t0 = cd.tr[i].t;
        double flow = 0; int64_t last = cd.tr[i].t; size_t k = i;
        for (; k < cd.tr.size(); ++k) {
            if (!cd.tr[k].liq) continue;
            if (cd.tr[k].t - last > 2000) break;
            last = cd.tr[k].t; b.usd += cd.tr[k].usd; ++b.n; flow += -cd.tr[k].s * cd.tr[k].usd;
        }
        b.d = flow >= 0 ? 1 : -1;
        b.td = b.t0 + kLatencyMs;
        b.impact = signed_move(mid, b.t0 - 1, b.td, b.d);
        for (int64_t h : kBurstH) b.M.push_back(b.td + h > cd.last_r ? NaN : signed_move(mid, b.td, b.td + h, b.d));
        // bc1: size-matched ordinary taker trades
        std::vector<size_t> cand;
        for (size_t q = 0; q < cd.tr.size(); ++q)
            if (!cd.tr[q].liq && cd.tr[q].usd >= 0.5 * b.usd && cd.tr[q].usd <= 2 * b.usd) cand.push_back(q);
        if (cand.empty()) {
            size_t best = SIZE_MAX; double bd = 1e300;
            for (size_t q = 0; q < cd.tr.size(); ++q)
                if (!cd.tr[q].liq && std::fabs(std::log(cd.tr[q].usd / b.usd)) < bd) { bd = std::fabs(std::log(cd.tr[q].usd / b.usd)); best = q; }
            if (best != SIZE_MAX) cand.push_back(best);
        }
        for (size_t hi = 0; hi < kBurstH.size(); ++hi) {
            double s = 0; int n = 0;
            for (int sd = 0; sd < kMatchSeeds && !cand.empty(); ++sd) {
                const Tr& c = cd.tr[cand[rng() % cand.size()]];
                const int64_t td = c.t + kLatencyMs;
                if (td + kBurstH[hi] > cd.last_r) continue;
                const double v = signed_move(mid, td, td + kBurstH[hi], -c.s);
                if (!std::isnan(v)) { s += v; ++n; }
            }
            b.ctrl.push_back(n ? s / n : NaN);
        }
        // bc2: random times, random sign
        b.null.assign(kSeeds, std::vector<double>(kBurstH.size(), NaN));
        for (int sd = 0; sd < kSeeds; ++sd) {
            const int64_t span = cd.last_r - cd.first_r;
            if (span <= 0) break;
            const int64_t tt = cd.first_r + int64_t(rng() % uint64_t(span));
            const int sg = (rng() & 1) ? 1 : -1;
            for (size_t hi = 0; hi < kBurstH.size(); ++hi)
                b.null[sd][hi] = tt + kBurstH[hi] > cd.last_r ? NaN : signed_move(mid, tt, tt + kBurstH[hi], sg);
        }
        cd.bursts.push_back(std::move(b));
        burst_end = last;
    }
    return cd;
}

// ── stats helpers ──
double pct(std::vector<double> v, double p) {
    v.erase(std::remove_if(v.begin(), v.end(), [](double x) { return std::isnan(x); }), v.end());
    if (v.empty()) return NaN;
    std::sort(v.begin(), v.end());
    const double pos = p * (v.size() - 1); const size_t lo = size_t(pos);
    return lo + 1 < v.size() ? v[lo] + (pos - lo) * (v[lo + 1] - v[lo]) : v[lo];
}
struct MT { double mean = NaN, t = NaN; int n = 0; };
MT mean_t(const std::vector<double>& v) {
    double s = 0, ss = 0; int n = 0;
    for (double x : v) if (!std::isnan(x)) { s += x; ss += x * x; ++n; }
    MT r; r.n = n;
    if (n == 0) return r;
    r.mean = s / n;
    if (n > 1) { const double var = (ss - s * s / n) / (n - 1); r.t = var > 0 ? r.mean / std::sqrt(var / n) : NaN; }
    return r;
}
struct WM { double usd = 0, pnl = 0; int n = 0; double bps() const { return usd > 0 ? pnl / usd * 1e4 : NaN; } void add(const Tr& x) { if (std::isnan(x.m10)) return; usd += x.usd; pnl += x.usd * x.m10 / 1e4; ++n; } };

std::string fmt(const char* f, ...) __attribute__((format(printf, 1, 2)));
std::string fmt(const char* f, ...) {
    char buf[1024]; va_list ap; va_start(ap, f); std::vsnprintf(buf, sizeof buf, f, ap); va_end(ap); return buf;
}

struct Out { std::string s; void operator()(const std::string& x) { s += x; s += '\n'; std::fputs((x + "\n").c_str(), stdout); std::fflush(stdout); } };

struct Lab {
    std::vector<std::string> coins;          // all loaded
    std::vector<std::vector<CoinDay>> cd;    // [coin][day]
    Out out;

    std::vector<int> idx_of(const std::vector<std::string>& set) const {
        std::vector<int> v;
        for (const auto& c : set) for (int i = 0; i < int(coins.size()); ++i) if (coins[i] == c) v.push_back(i);
        return v;
    }

    // ── A1 + A2 ──
    void describe(const std::vector<int>& cs, const std::string& tag) {
        out("\n### A1/A2 — fills, markouts and concentration (" + tag + ", all 4 in-sample days)\n");
        out("| coin | trades | $ vol | takers | makers | top maker $ share | m1 bps | m10 bps | m60 bps | liq trades | top1 tox share | top10 | top50 | top10 $vol share |");
        out("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|");
        std::unordered_map<int64_t, double> pooled_tox, pooled_vol;
        double pooled_usd = 0;
        auto row = [&](const std::string& name, std::vector<const Tr*> tr) {
            std::unordered_map<int64_t, double> tox, vol, mvol;
            double usd = 0, p1 = 0, u1 = 0, p10 = 0, u10 = 0, p60 = 0, u60 = 0; int liq = 0;
            for (auto* x : tr) {
                usd += x->usd; vol[x->taker] += x->usd; mvol[x->maker] += x->usd; liq += x->liq;
                if (!std::isnan(x->m1)) { p1 += x->usd * x->m1; u1 += x->usd; }
                if (!std::isnan(x->m10)) { p10 += x->usd * x->m10; u10 += x->usd; tox[x->taker] -= x->usd * x->m10 / 1e4; }
                if (!std::isnan(x->m60)) { p60 += x->usd * x->m60; u60 += x->usd; }
            }
            std::vector<std::pair<double, int64_t>> v; double pos = 0;
            for (auto& [a, t] : tox) { v.push_back({t, a}); if (t > 0) pos += t; }
            std::sort(v.rbegin(), v.rend());
            auto share = [&](size_t k) { double s = 0; for (size_t i = 0; i < std::min(k, v.size()); ++i) s += std::max(0.0, v[i].first); return pos > 0 ? s / pos : NaN; };
            double v10 = 0; for (size_t i = 0; i < std::min<size_t>(10, v.size()); ++i) v10 += vol[v[i].second];
            double topm = 0; for (auto& [a, u] : mvol) topm = std::max(topm, u);
            out(fmt("| %s | %zu | %.0f | %zu | %zu | %.2f | %.2f | %.2f | %.2f | %d | %.2f | %.2f | %.2f | %.2f |", name.c_str(), tr.size(), usd, vol.size(), mvol.size(),
                    usd > 0 ? topm / usd : NaN, u1 > 0 ? p1 / u1 : NaN, u10 > 0 ? p10 / u10 : NaN, u60 > 0 ? p60 / u60 : NaN, liq, share(1), share(10), share(50), usd > 0 ? v10 / usd : NaN));
            return tox;
        };
        std::vector<const Tr*> all;
        for (int c : cs) {
            std::vector<const Tr*> tr;
            for (auto& d : cd[c]) for (auto& x : d.tr) { tr.push_back(&x); all.push_back(&x); }
            row(coins[c], tr);
        }
        row("POOLED", all);
        (void)pooled_tox; (void)pooled_vol; (void)pooled_usd;
    }

    // ── A3 + A4 ──
    struct FoldRes { double S = 0; std::vector<double> c1, c2; WM listed, rest; double saved = 0, saved_rate_num = 0, saved_rate_den = 0;
                     std::vector<double> c1save, c3save; WM flag, unflag; double saved10 = 0, rate10num = 0; std::vector<double> c1save10; WM flag10, unflag10; };

    static std::vector<int64_t> top_list(const std::unordered_map<int64_t, std::pair<int, double>>& st, int N, std::vector<int64_t>* elig) {
        std::vector<std::pair<double, int64_t>> v;
        for (auto& [a, p] : st) if (p.first >= 10) { v.push_back({p.second, a}); if (elig) elig->push_back(a); }
        std::sort(v.rbegin(), v.rend());
        if (elig) std::sort(elig->begin(), elig->end());
        std::vector<int64_t> l;
        for (size_t i = 0; i < v.size() && int(l.size()) < N; ++i) l.push_back(v[i].second);
        std::sort(l.begin(), l.end());
        return l;
    }

    static double saved_flag(const std::vector<Tr>& te, const std::vector<int64_t>& list, int64_t W, double* rate_num, WM* fl, WM* un) {
        std::vector<int64_t> lt;
        for (auto& x : te) if (std::binary_search(list.begin(), list.end(), x.taker)) lt.push_back(x.t);
        double saved = 0;
        for (auto& x : te) {
            if (std::isnan(x.m10)) continue;
            auto it = std::upper_bound(lt.begin(), lt.end(), x.t - kLatencyMs);
            const bool f = it != lt.begin() && *(it - 1) >= x.t - W;
            if (f) { saved -= x.usd * x.m10 / 1e4; if (rate_num) *rate_num += x.usd; if (fl) fl->add(x); }
            else if (un) un->add(x);
        }
        return saved;
    }

    void persistence(const std::vector<int>& cs, int N, const std::string& tag, bool with_pull) {
        out(fmt("\n### A3%s — persistence walk-forward, per-coin lists N = %d (%s)\n", with_pull ? "/A4" : "", N, tag.c_str()));
        std::vector<double> Spool_c1(kSeeds, 0), Spool_c2(kSeeds, 0), Ssave_c1(kSeeds, 0), Ssave_c3(kSeeds, 0), Ssave10_c1(kSeeds, 0);
        double Spool = 0, savepool = 0, save10pool = 0, ratenum = 0, rate10num = 0, rateden = 0, totpnl = 0;
        WM L, R, F, U, F10, U10;
        int fold_beats = 0, fold_save_pos = 0;
        std::vector<std::string> rows;
        for (int di = 1; di < int(kDays.size()); ++di) {
            double S = 0, sv = 0, sv10 = 0; std::vector<double> c1(kSeeds, 0), c2(kSeeds, 0), s1(kSeeds, 0), s3(kSeeds, 0), s110(kSeeds, 0);
            double fold_tot = 0, fold_den = 0, fold_rn = 0;
            WM fl, fu;
            for (int c : cs) {
                std::unordered_map<int64_t, std::pair<int, double>> st;
                for (int d = 0; d < di; ++d) for (auto& x : cd[c][d].tr) { auto& p = st[x.taker]; ++p.first; if (!std::isnan(x.m10)) p.second -= x.usd * x.m10 / 1e4; }
                std::vector<int64_t> elig;
                auto list = top_list(st, N, &elig);
                const auto& te = cd[c][di].tr;
                auto Sof = [&](const std::vector<int64_t>& l, const std::vector<int64_t>* ids) {
                    double s = 0;
                    for (size_t i = 0; i < te.size(); ++i) {
                        if (std::isnan(te[i].m10)) continue;
                        const int64_t a = ids ? (*ids)[i] : te[i].taker;
                        if (std::binary_search(l.begin(), l.end(), a)) s -= te[i].usd * te[i].m10 / 1e4;
                    }
                    return s;
                };
                S += Sof(list, nullptr);
                for (auto& x : te) { if (std::binary_search(list.begin(), list.end(), x.taker)) L.add(x); else R.add(x); if (!std::isnan(x.m10)) { fold_den += x.usd; fold_tot += x.usd * x.m10 / 1e4; } }
                std::mt19937_64 rng(0xA3000000ULL + uint64_t(c) * 1009 + uint64_t(di) * 17 + uint64_t(N));
                std::vector<int64_t> ids(te.size());
                for (size_t i = 0; i < te.size(); ++i) ids[i] = te[i].taker;
                // valid-m10 index set for random pulls
                std::vector<size_t> valid; for (size_t i = 0; i < te.size(); ++i) if (!std::isnan(te[i].m10)) valid.push_back(i);
                double rn = 0;
                double svc = with_pull ? saved_flag(te, list, 2000, &rn, &fl, &fu) : 0;
                double rn10 = 0; WM f10, u10;
                double svc10 = with_pull ? saved_flag(te, list, 10000, &rn10, &f10, &u10) : 0;
                F10.usd += f10.usd; F10.pnl += f10.pnl; U10.usd += u10.usd; U10.pnl += u10.pnl;
                sv += svc; sv10 += svc10; fold_rn += rn; rate10num += rn10;
                // count of flagged valid trades for c3
                size_t nflag = 0;
                if (with_pull) {
                    std::vector<int64_t> lt; for (auto& x : te) if (std::binary_search(list.begin(), list.end(), x.taker)) lt.push_back(x.t);
                    for (auto& x : te) { if (std::isnan(x.m10)) continue; auto it = std::upper_bound(lt.begin(), lt.end(), x.t - kLatencyMs); if (it != lt.begin() && *(it - 1) >= x.t - 2000) ++nflag; }
                }
                for (int sd = 0; sd < kSeeds; ++sd) {
                    std::vector<int64_t> rl = elig;
                    std::shuffle(rl.begin(), rl.end(), rng);
                    if (int(rl.size()) > N) rl.resize(N);
                    std::sort(rl.begin(), rl.end());
                    c1[sd] += Sof(rl, nullptr);
                    std::vector<int64_t> perm = ids;
                    std::shuffle(perm.begin(), perm.end(), rng);
                    c2[sd] += Sof(list, &perm);
                    if (with_pull) {
                        s1[sd] += saved_flag(te, rl, 2000, nullptr, nullptr, nullptr);
                        s110[sd] += saved_flag(te, rl, 10000, nullptr, nullptr, nullptr);
                        std::vector<size_t> vv = valid; std::shuffle(vv.begin(), vv.end(), rng);
                        double s = 0; for (size_t q = 0; q < std::min(nflag, vv.size()); ++q) s -= te[vv[q]].usd * te[vv[q]].m10 / 1e4;
                        s3[sd] += s;
                    }
                }
            }
            const double p1 = pct(c1, 0.975), p2 = pct(c2, 0.975);
            const bool beat = S > p1 && S > p2;
            fold_beats += beat;
            rows.push_back(fmt("| %s | %.2f | %.2f | %.2f | %.2f | %s |", kDays[di].c_str(), S, pct(c1, 0.5), p1, p2, beat ? "yes" : "no"));
            Spool += S; for (int sd = 0; sd < kSeeds; ++sd) { Spool_c1[sd] += c1[sd]; Spool_c2[sd] += c2[sd]; Ssave_c1[sd] += s1[sd]; Ssave_c3[sd] += s3[sd]; Ssave10_c1[sd] += s110[sd]; }
            if (with_pull) {
                savepool += sv; save10pool += sv10; ratenum += fold_rn; rateden += fold_den; totpnl += fold_tot;
                fold_save_pos += sv > 0;
                F.usd += fl.usd; F.pnl += fl.pnl; U.usd += fu.usd; U.pnl += fu.pnl;
                rows.back() += fmt(" pull W2s: saved $%.2f (rate %.1f%%, c1 p97.5 %.2f, c3 p97.5 %.2f) |", sv, fold_den > 0 ? 100 * fold_rn / fold_den : NaN, pct(s1, 0.975), pct(s3, 0.975));
            }
        }
        out("| test day | S = listed takers' toxicity $ | random list median | random list p97.5 | shuffled labels p97.5 | beats both |" + std::string(with_pull ? " A4 |" : ""));
        out("|---|---|---|---|---|---|" + std::string(with_pull ? "---|" : ""));
        for (auto& r : rows) out(r);
        const double P1 = pct(Spool_c1, 0.975), P2 = pct(Spool_c2, 0.975);
        const bool a3 = Spool > P1 && Spool > P2 && fold_beats >= 2 && L.bps() <= R.bps() - 1.0;
        out(fmt("\nPooled S = $%.2f vs random-list p97.5 $%.2f (median %.2f), shuffled-label p97.5 $%.2f (median %.2f); folds beating both: %d/3.",
                Spool, P1, pct(Spool_c1, 0.5), P2, pct(Spool_c2, 0.5), fold_beats));
        out(fmt("Listed takers' $-weighted m10 = %.2f bps on $%.0f (%d fills) vs rest %.2f bps on $%.0f (%d fills).", L.bps(), L.usd, L.n, R.bps(), R.usd, R.n));
        out(fmt("**A3 (N=%d, %s): %s**", N, tag.c_str(), a3 ? "PASS" : "FAIL"));
        if (with_pull) {
            const double q1 = pct(Ssave_c1, 0.975), q3 = pct(Ssave_c3, 0.975);
            const bool a4 = savepool > q1 && savepool > q3 && F.bps() <= U.bps() - 1.0 && fold_save_pos >= 2;
            out(fmt("\nA4 pull (W = 2 s, L = %lld ms): saved $%.2f of total maker PnL $%.2f, pull rate %.1f%% of $; flagged m10 %.2f bps ($%.0f) vs unflagged %.2f bps ($%.0f); "
                    "random-list p97.5 $%.2f, random-pull p97.5 $%.2f; folds with saved > 0: %d/3.",
                    (long long)kLatencyMs, savepool, totpnl, rateden > 0 ? 100 * ratenum / rateden : NaN, F.bps(), F.usd, U.bps(), U.usd, q1, q3, fold_save_pos));
            out(fmt("A4 secondary (W = 10 s): saved $%.2f, pull rate %.1f%%, flagged m10 %.2f vs unflagged %.2f bps, random-list p97.5 $%.2f.",
                    save10pool, rateden > 0 ? 100 * rate10num / rateden : NaN, F10.bps(), U10.bps(), pct(Ssave10_c1, 0.975)));
            out(fmt("**A4 (N=%d, %s): %s**", N, tag.c_str(), a4 ? "PASS" : "FAIL"));
        }
    }

    // A4 descriptive: pooled cross-coin list + share-of-recent-volume bins
    void pull_descriptive(const std::vector<int>& cs, const std::string& tag) {
        out("\n### A4 descriptive — one cross-coin list (top 50 pooled), flag on any coin; and share-of-recent-taker-$ bins (" + tag + ")\n");
        WM F, U; double saved = 0;
        // bins: none in window, 0, (0,.25], (.25,.5], (.5,.75], (.75,1]
        std::vector<WM> bins(6);
        for (int di = 1; di < int(kDays.size()); ++di) {
            std::unordered_map<int64_t, std::pair<int, double>> st;
            for (int c : cs) for (int d = 0; d < di; ++d) for (auto& x : cd[c][d].tr) { auto& p = st[x.taker]; ++p.first; if (!std::isnan(x.m10)) p.second -= x.usd * x.m10 / 1e4; }
            auto list = top_list(st, 50, nullptr);
            std::vector<int64_t> lt;
            for (int c : cs) for (auto& x : cd[c][di].tr) if (std::binary_search(list.begin(), list.end(), x.taker)) lt.push_back(x.t);
            std::sort(lt.begin(), lt.end());
            for (int c : cs) {
                const auto& te = cd[c][di].tr;
                // prefix sums of all $ and listed $ over this coin's trades (per-coin list for the share)
                std::unordered_map<int64_t, std::pair<int, double>> sc;
                for (int d = 0; d < di; ++d) for (auto& x : cd[c][d].tr) { auto& p = sc[x.taker]; ++p.first; if (!std::isnan(x.m10)) p.second -= x.usd * x.m10 / 1e4; }
                auto cl = top_list(sc, 50, nullptr);
                std::vector<int64_t> tt(te.size()); std::vector<double> pa(te.size() + 1, 0), pl(te.size() + 1, 0);
                for (size_t i = 0; i < te.size(); ++i) { tt[i] = te[i].t; pa[i + 1] = pa[i] + te[i].usd; pl[i + 1] = pl[i] + (std::binary_search(cl.begin(), cl.end(), te[i].taker) ? te[i].usd : 0); }
                for (const auto& x : te) {
                    if (std::isnan(x.m10)) continue;
                    auto it = std::upper_bound(lt.begin(), lt.end(), x.t - kLatencyMs);
                    if (it != lt.begin() && *(it - 1) >= x.t - 2000) { F.add(x); saved -= x.usd * x.m10 / 1e4; } else U.add(x);
                    const size_t a = size_t(std::lower_bound(tt.begin(), tt.end(), x.t - 10000) - tt.begin());
                    const size_t b = size_t(std::upper_bound(tt.begin(), tt.end(), x.t - kLatencyMs) - tt.begin());
                    int bin = 0;
                    if (b > a) { const double sh = (pl[b] - pl[a]) / (pa[b] - pa[a]); bin = sh <= 0 ? 1 : sh <= .25 ? 2 : sh <= .5 ? 3 : sh <= .75 ? 4 : 5; }
                    bins[bin].add(x);
                }
            }
        }
        out(fmt("Cross-coin list, W = 2 s: saved $%.2f; flagged m10 %.2f bps on $%.0f vs unflagged %.2f bps on $%.0f (pull rate %.1f%%).",
                saved, F.bps(), F.usd, U.bps(), U.usd, 100 * F.usd / (F.usd + U.usd)));
        out("\n| listed share of taker $ in [t−10 s, t−445 ms] (per-coin list) | fills | $ | m10 bps |\n|---|---|---|---|");
        const char* names[] = {"no trades in window", "0", "(0, 0.25]", "(0.25, 0.5]", "(0.5, 0.75]", "(0.75, 1]"};
        for (int i = 0; i < 6; ++i) out(fmt("| %s | %d | %.0f | %.2f |", names[i], bins[i].n, bins[i].usd, bins[i].bps()));
    }

    // ── A5 ──
    void cross_market(const std::vector<int>& cs, const std::string& tag) {
        out("\n### A5 — the same toxic takers across coins (" + tag + ", per-coin top-50 over all 4 days)\n");
        std::vector<std::vector<int64_t>> lists, eligs;
        for (int c : cs) {
            std::unordered_map<int64_t, std::pair<int, double>> st;
            for (auto& d : cd[c]) for (auto& x : d.tr) { auto& p = st[x.taker]; ++p.first; if (!std::isnan(x.m10)) p.second -= x.usd * x.m10 / 1e4; }
            std::vector<int64_t> e; lists.push_back(top_list(st, 50, &e)); eligs.push_back(e);
        }
        auto count3 = [&](const std::vector<std::vector<int64_t>>& ls, int k) {
            std::unordered_map<int64_t, int> n; for (auto& l : ls) for (auto a : l) ++n[a];
            int r = 0; for (auto& [a, v] : n) r += v >= k; return r;
        };
        std::mt19937_64 rng(0xA5A5A5ULL);
        std::vector<double> null3;
        for (int sd = 0; sd < kSeeds; ++sd) {
            std::vector<std::vector<int64_t>> ls;
            for (auto e : eligs) { std::shuffle(e.begin(), e.end(), rng); if (e.size() > 50) e.resize(50); ls.push_back(e); }
            null3.push_back(count3(ls, 3));
        }
        const int obs = count3(lists, 3);
        // the accounts in most lists
        std::unordered_map<int64_t, int> n; for (auto& l : lists) for (auto a : l) ++n[a];
        std::vector<std::pair<int, int64_t>> v; for (auto& [a, k] : n) v.push_back({k, a});
        std::sort(v.rbegin(), v.rend());
        std::string top;
        for (size_t i = 0; i < std::min<size_t>(8, v.size()); ++i) top += fmt("%lld(%d) ", (long long)v[i].second, v[i].first);
        out(fmt("Accounts in ≥ 3 coins' top-50 lists: %d vs random lists median %.0f, p97.5 %.0f → %s. Most-listed (id(coins)): %s",
                obs, pct(null3, 0.5), pct(null3, 0.975), obs > pct(null3, 0.975) ? "cross-market toxic takers exist" : "no more overlap than chance", top.c_str()));
    }

    // ── B ──
    void liquidations(const std::vector<int>& cs, const std::string& tag) {
        out("\n### B1 — liquidations per coin (" + tag + ", 4 days)\n");
        out("| coin | liq trades/day | liq $/day | share of $ vol | median liq $ | p90 liq $ | max liq $ | bursts | bursts ≥ $500 |\n|---|---|---|---|---|---|---|---|---|");
        std::vector<const Burst*> B;
        for (int c : cs) {
            std::vector<double> sz; double lu = 0, all = 0; int nb = 0, nb5 = 0;
            for (auto& d : cd[c]) {
                for (auto& x : d.tr) { all += x.usd; if (x.liq) { lu += x.usd; sz.push_back(x.usd); } }
                for (auto& b : d.bursts) { ++nb; if (b.usd >= 500) { ++nb5; B.push_back(&b); } }
            }
            out(fmt("| %s | %.1f | %.0f | %.3f | %.0f | %.0f | %.0f | %d | %d |", coins[c].c_str(), sz.size() / 4.0, lu / 4, all > 0 ? lu / all : NaN, pct(sz, .5), pct(sz, .9), pct(sz, 1), nb, nb5));
        }
        out(fmt("\n### B2 — signed mid move after a liquidation burst ≥ $500 (%s, n = %zu bursts; + = continues in the liquidation's direction)\n", tag.c_str(), B.size()));
        {
            std::vector<double> imp; for (auto* b : B) imp.push_back(b->impact);
            auto mi = mean_t(imp);
            out(fmt("Impact t0−1 ms → t0+445 ms: mean %.2f bps (t %.2f, n %d).", mi.mean, mi.t, mi.n));
        }
        out("| h | mean M bps | t | n | size-matched ctrl bps | M − ctrl | t | random null p2.5 | p97.5 | days > 0 | verdict |\n|---|---|---|---|---|---|---|---|---|---|---|");
        std::string verdict10, verdict60;
        for (size_t hi = 0; hi < kBurstH.size(); ++hi) {
            std::vector<double> M, C, D;
            std::vector<std::vector<double>> byday(kDays.size());
            for (auto* b : B) { M.push_back(b->M[hi]); C.push_back(b->ctrl[hi]); D.push_back(b->M[hi] - b->ctrl[hi]); byday[b->day].push_back(b->M[hi]); }
            std::vector<double> nullm;
            for (int sd = 0; sd < kSeeds; ++sd) { std::vector<double> v; for (auto* b : B) v.push_back(b->null[sd][hi]); nullm.push_back(mean_t(v).mean); }
            auto m = mean_t(M), c = mean_t(C), dd = mean_t(D);
            int pos = 0, neg = 0; for (auto& v : byday) { auto x = mean_t(v); pos += x.mean > 0; neg += x.mean < 0; }
            std::string v = "FAIL";
            if (m.mean > 0 && m.t >= 3 && dd.mean >= 1 && dd.t >= 2 && pos >= 3) v = "CONTINUE";
            if (m.mean < 0 && m.t <= -3 && dd.mean <= -1 && dd.t <= -2 && neg >= 3) v = "REVERT";
            if (kBurstH[hi] == 10000) verdict10 = v;
            if (kBurstH[hi] == 60000) verdict60 = v;
            out(fmt("| %llds | %.2f | %.2f | %d | %.2f | %.2f | %.2f | %.2f | %.2f | %d/4 | %s |", (long long)kBurstH[hi] / 1000, m.mean, m.t, m.n, c.mean, dd.mean, dd.t, pct(nullm, .025), pct(nullm, .975), pos,
                    (kBurstH[hi] == 10000 || kBurstH[hi] == 60000) ? v.c_str() : "(descr.)"));
        }
        out(fmt("**B2 (%s): 10 s %s, 60 s %s**", tag.c_str(), verdict10.c_str(), verdict60.c_str()));

        for (int64_t W : {int64_t(10000), int64_t(60000)}) {
            std::vector<double> diffs; std::vector<double> saved(kDays.size(), 0), lost(kDays.size(), 0);
            WM ro, wf;
            for (int c : cs) for (int di = 0; di < int(kDays.size()); ++di) {
                const auto& d = cd[c][di];
                WM base; for (auto& x : d.tr) base.add(x);
                std::set<size_t> used_ro, used_wf;
                for (auto& b : d.bursts) {
                    if (b.usd < 500) continue;
                    WM bro;
                    for (size_t i = 0; i < d.tr.size(); ++i) {
                        const auto& x = d.tr[i];
                        if (x.t <= b.td || x.t > b.td + W || std::isnan(x.m10)) continue;
                        if (x.s == -b.d) { bro.add(x); if (used_ro.insert(i).second) { ro.add(x); saved[di] -= x.usd * x.m10 / 1e4; } }
                        else if (used_wf.insert(i).second) { wf.add(x); lost[di] += x.usd * x.m10 / 1e4; }
                    }
                    if (bro.n) diffs.push_back(bro.bps() - base.bps());
                }
            }
            auto dt = mean_t(diffs);
            int dpos = 0; for (double s : saved) dpos += s > 0;
            const bool pass = dt.mean <= -2 && dt.t <= -3 && dpos >= 3;
            out(fmt("\nB3 W = %llds: run-over-side fills m10 %.2f bps on $%.0f (%d fills); with-flow side %.2f bps on $%.0f; per-burst (run-over − day baseline) mean %.2f bps, t %.2f, n %d; "
                    "saved by not quoting the run-over side $%.2f (per day %.2f / %.2f / %.2f / %.2f), with-flow PnL $%.2f. %s",
                    (long long)W / 1000, ro.bps(), ro.usd, ro.n, wf.bps(), wf.usd, dt.mean, dt.t, dt.n,
                    saved[0] + saved[1] + saved[2] + saved[3], saved[0], saved[1], saved[2], saved[3], lost[0] + lost[1] + lost[2] + lost[3],
                    W == 10000 ? (pass ? "**B3 PASS**" : "**B3 FAIL**") : "(secondary)"));
        }
    }
};

}  // namespace

int main(int argc, char** argv) {
    fs::path root = "/media/theone/381C48C51C48803C/rithmic_dex/lighter", outf;
    int threads = 3;
    for (int i = 1; i < argc; ++i) {
        const std::string a = argv[i];
        if (a == "--root" && i + 1 < argc) root = argv[++i];
        else if (a == "--threads" && i + 1 < argc) threads = std::max(1, std::atoi(argv[++i]));
        else if (a == "--out" && i + 1 < argc) outf = argv[++i];
        else { std::fprintf(stderr, "usage: mm_flowlab [--root DIR] [--threads N] [--out FILE]\n"); return 2; }
    }
    // frozen holdout boundary: refuse any day at/after it
    std::ifstream bf(fs::path(MM_LAB_REPO) / "data/mm_lab/holdout_boundaries.json");
    const json bj = json::parse(bf, nullptr, false);
    if (bj.is_discarded() || !bj.contains("lighter")) { std::fprintf(stderr, "no lighter holdout boundary — refusing\n"); return 2; }
    const int64_t boundary = bj["lighter"].value("boundary_ms", int64_t{0});
    for (const auto& d : kDays) if (day_start_ms(d) + 86400000LL > boundary) { std::fprintf(stderr, "day %s reaches the sealed holdout — refusing\n", d.c_str()); return 2; }

    Lab lab;
    lab.coins = kPrimary; lab.coins.insert(lab.coins.end(), kSecondaryExtra.begin(), kSecondaryExtra.end());
    lab.cd.assign(lab.coins.size(), std::vector<CoinDay>(kDays.size()));
    std::atomic<size_t> next{0};
    const size_t total = lab.coins.size() * kDays.size();
    std::mutex mu;
    std::vector<std::thread> pool;
    for (int t = 0; t < threads; ++t) pool.emplace_back([&] {
        for (size_t k; (k = next++) < total;) {
            const int c = int(k / kDays.size()), d = int(k % kDays.size());
            auto r = load(root, lab.coins[c], c, d, boundary);
            std::lock_guard<std::mutex> g(mu);
            std::fprintf(stderr, "[%zu/%zu] %s %s trades %zu bursts %zu gaps %lld liq-in-both %lld liq-only-in-list %lld dup %lld\n", k + 1, total, lab.coins[c].c_str(), kDays[d].c_str(),
                         r.tr.size(), r.bursts.size(), (long long)r.gaps, (long long)r.liq_both, (long long)r.liq_only_list, (long long)r.dup_ids);
            lab.cd[c][d] = std::move(r);
        }
    });
    for (auto& t : pool) t.join();

    int64_t lb = 0, lo = 0;
    for (auto& v : lab.cd) for (auto& d : v) { lb += d.liq_both; lo += d.liq_only_list; }
    lab.out(fmt("# mm_flowlab — Lighter in-sample 2026-10-26..29 (holdout boundary %s untouched)", bj["lighter"].value("boundary", "").c_str()));
    lab.out(fmt("Liquidation entries also present in trades[] (deduped by trade_id): %lld; only in liquidation_trades[]: %lld.", (long long)lb, (long long)lo));

    const auto P = lab.idx_of(kPrimary);
    std::vector<std::string> all = kPrimary; all.insert(all.end(), kSecondaryExtra.begin(), kSecondaryExtra.end());
    const auto S = lab.idx_of(all);
    lab.out("\n## PRIMARY (10 coins)");
    lab.describe(P, "primary");
    lab.persistence(P, 50, "primary", true);
    lab.persistence(P, 10, "primary", false);
    lab.pull_descriptive(P, "primary");
    lab.cross_market(P, "primary");
    lab.liquidations(P, "primary");
    lab.out("\n## SECONDARY (all 24 in-sample coins; reported, not the verdict)");
    lab.describe(S, "all 24");
    lab.persistence(S, 50, "all 24", true);
    lab.cross_market(S, "all 24");
    lab.liquidations(S, "all 24");
    // Added AFTER the pre-registered run was read (A3 N = 10 passed, A4 was pre-registered at N = 50 only): the same pull test
    // on the N = 10 lists. Labelled exploratory — it can inform an mm_lab spec, it cannot be a verdict here.
    lab.out("\n## EXPLORATORY (post-hoc, added after reading the pre-registered results — NOT a verdict)");
    lab.persistence(P, 10, "primary, EXPLORATORY post-hoc", true);
    lab.persistence(S, 10, "all 24, EXPLORATORY post-hoc", true);
    if (!outf.empty()) { fs::create_directories(outf.parent_path()); std::ofstream(outf) << lab.out.s; }
    return 0;
}
