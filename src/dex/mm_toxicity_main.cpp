// mm_toxicity — the fill-toxicity study for the DEX market maker (2026-11-03, founder "start all three", idea 1;
// pre-registration research/preregistered/2026-11-03_mm_fill_toxicity.md). Research only: reads archives, writes a CSV
// and a JSON report. No registry, no orders, no keys.
//
//   mm_toxicity dump VENUE --from TIME --to TIME --markets A,B,... --size USD --file OUT.csv [--threads N]
//        Runs the venue's frozen setting under mm_lab's standard execution (the same simulator, fill model, latency and
//        rate limit as `mm_lab fills`) and writes ONE ROW PER RESTING FILL: the causal feature frame at the decision
//        time (fill time − the venue's cancel latency, the last moment a pull could still have removed the order),
//        signed by the fill's side, plus our own inventory / time since our previous fill as of that decision time, and
//        the side-signed 1 / 10 / 60 s markouts. Never past the venue's frozen holdout boundary.
//   mm_toxicity model IN.csv --out REPORT.json [--folds wf|coin|both]
//        Walk-forward by day and unseen-coin splits of a boosted-tree model (research/meta.hpp gbm_fit) predicting the
//        10 s markout; pull rule "predicted < 0"; controls: random pull at the same rate (200 seeds) and shuffled
//        labels (20 seeds). Also a ridge cross-check and the per-feature gains (for step 2's threshold rule).
#include "dex/mm_lab.hpp"
#include "research/meta.hpp"

#include <cstdio>
#include <random>

using namespace mmlab;

#ifndef MM_LAB_REPO
#define MM_LAB_REPO "."
#endif

namespace {

// signed = multiplied by the fill's side (+1 = our bid filled) so "positive" means "the state favours this fill"
const std::vector<std::pair<std::string, bool>> kFeat = {
    {"book_imbalance", true}, {"book_imbalance5", true}, {"spread_ticks", false}, {"spread_bps", false},
    {"trade_flow_imbalance@1000", true}, {"trade_flow_imbalance@5000", true}, {"trade_flow_imbalance@10000", true},
    {"trades_per_min@10000", false}, {"trades_per_min@60000", false},
    {"realized_vol_bps@10000", false}, {"realized_vol_bps@60000", false},
    {"mid_move_bps@1000", true}, {"mid_move_bps@5000", true}, {"mid_move_bps@30000", true},
    {"hl_basis_bps", true}, {"cross_venue_lead_bps@500", true}, {"cross_venue_lead_bps@1000", true},
    {"ext_basis_bps", true}, {"ext_lead_bps@500", true}, {"ext_lead_bps@1000", true},
    {"bn_basis_bps", true}, {"bn_lead_bps@500", true}, {"bn_lead_bps@1000", true},
    {"time_of_day_utc", false},
};

std::vector<std::string> split_csv(const std::string& s, char sep = ',') {
    std::vector<std::string> v; std::string cur;
    for (char c : s) { if (c == sep) { v.push_back(cur); cur.clear(); } else cur += c; }
    v.push_back(cur);
    return v;
}

int dump(const std::string& venue, int64_t w0, int64_t w1, const std::vector<std::string>& markets, double size_usd,
         const fs::path& out, int threads) {
    Env env;
    env.excluded_days = load_excluded_days(fs::path(MM_LAB_REPO) / "data/mm_lab/excluded_days.json");
    const json b = read_boundaries(fs::path(MM_LAB_REPO) / "data/mm_lab/holdout_boundaries.json");
    if (!b.contains(venue) || w1 > b[venue].value("boundary_ms", int64_t{0})) {
        std::fprintf(stderr, "mm_toxicity: --to must not pass %s's frozen holdout boundary\n", venue.c_str());
        return 2;
    }
    const auto V = venue_of(venue, env);
    if (!V) { std::fprintf(stderr, "unknown venue\n"); return 2; }
    const json pf = load_params_file(*V);
    json spec = {{"id", "baseline"}, {"venue", venue}, {"markets", markets}};
    if (size_usd > 0) spec["size_usd"] = size_usd;
    std::string err;
    auto I = parse_idea(spec, env, err);
    if (!I) { std::fprintf(stderr, "%s\n", err.c_str()); return 2; }
    I->keep_fills = true;
    const auto files = venue_days(*V);
    std::vector<Variant> vars(1);
    vars[0].idea = *I; vars[0].label = "baseline";
    vars[0].coins = idea_coins(*I, *V, pf, env, files, w0, w1);
    std::fprintf(stderr, "simulating %zu coins …\n", vars[0].coins.size());
    run_variants(vars, *V, pf, env, w0, w1, threads);
    std::set<std::string> want;
    for (const auto& [k, s] : kFeat) want.insert(k);
    const int64_t lag = V->cancel_ms;
    std::ofstream o(out);
    o << "t,day,coin,side,usd,mk1,mk10,mk60";
    for (const auto& [k, s] : kFeat) o << "," << k;
    o << ",inv_usd_signed,secs_since_fill\n";
    o.precision(6);
    size_t n = 0, segs_done = 0;
    for (const auto& g : vars[0].segs) {
        if (g.fill_rows.empty()) continue;
        const hl::DayFile* df = nullptr;
        for (const auto& f : files) if (f.coin == g.coin && f.day == g.day) df = &f;
        if (!df) continue;
        DayData d;
        { auto ev = hl::load_day(*df); d = compact(ev, 20, w0, w1); }
        if (d.ev.empty()) continue;
        d.coin = g.coin; d.day = g.day;
        std::vector<HlMid> hm, xm, bm;
        std::error_code ec;
        if (V->cross) if (const fs::path p = env.root / "hyperliquid" / g.coin / (g.day + ".jsonl.zst"); fs::exists(p, ec)) hm = hl_mids_from(hl::load_archive(p));
        if (V->ext) if (const fs::path p = env.root / "extended" / g.coin / (g.day + ".jsonl.zst"); fs::exists(p, ec)) xm = hl_mids_from(hl::load_archive(p));
        bm = binance_mids(env, g.coin, g.day, V->bn);
        const auto p0 = idea_params(*I, *V, pf, g.coin);
        if (!p0) continue;
        const Frame F = compute_frame(d, hm.empty() ? nullptr : &hm, want, *p0, xm.empty() ? nullptr : &xm, bm.empty() ? nullptr : &bm);
        std::vector<std::pair<int64_t, double>> mids;
        hl::Book bk;
        for (const auto& e : d.ev) if (e.is_book) { book_of(d, e, bk); if (bk.valid()) mids.push_back({e.t, bk.mid()}); }
        auto mid_at = [&](int64_t t) {
            auto it = std::upper_bound(mids.begin(), mids.end(), t, [](int64_t v, const auto& m) { return v < m.first; });
            return it == mids.begin() ? NaN : std::prev(it)->second;
        };
        const int64_t last_t = d.ev.back().t;
        std::vector<int> colx;
        for (const auto& [k, s] : kFeat) colx.push_back(F.col(k));
        const auto& R = g.fill_rows;    // (t, px, qty, side), in time order
        for (size_t fi = 0; fi < R.size(); ++fi) {
            const int64_t tf = static_cast<int64_t>(R[fi][0]);
            if (tf + 60'000 > last_t) continue;           // no markout past the day's data
            const int64_t dec = tf - lag;
            auto it = std::upper_bound(d.ev.begin(), d.ev.end(), dec, [](int64_t v, const CE& e) { return v < e.t; });
            if (it == d.ev.begin()) continue;
            const size_t idx = static_cast<size_t>(std::prev(it) - d.ev.begin());
            const int side = static_cast<int>(R[fi][3]);
            const double px = R[fi][1];
            auto mk = [&](int64_t h) { const double m = mid_at(tf + h); return std::isfinite(m) ? side * (m - px) / px * 1e4 : NaN; };
            const double m10 = mk(10'000);
            if (!std::isfinite(m10)) continue;
            // our own state at the decision time, from our earlier resting fills only
            double inv = 0; int64_t prev_t = -1;
            for (size_t k = 0; k < fi; ++k) {
                if (static_cast<int64_t>(R[k][0]) > dec) break;
                inv += R[k][3] * R[k][2];
                prev_t = static_cast<int64_t>(R[k][0]);
            }
            const double mid_dec = mid_at(dec);
            o << tf << "," << g.day << "," << g.coin << "," << side << "," << px * R[fi][2] << "," << mk(1'000) << "," << m10 << "," << mk(60'000);
            for (size_t k = 0; k < kFeat.size(); ++k) {
                double x = colx[k] >= 0 ? F.cols[colx[k]][idx] : NaN;
                if (kFeat[k].second && std::isfinite(x)) x *= side;
                o << ",";
                if (std::isfinite(x)) o << x;
            }
            o << "," << (std::isfinite(mid_dec) ? inv * mid_dec * side : NaN) << "," << (prev_t >= 0 ? (dec - prev_t) / 1000.0 : NaN) << "\n";
            ++n;
        }
        ++segs_done;
    }
    std::fprintf(stderr, "%zu fills from %zu coin-days → %s\n", n, segs_done, out.c_str());
    return 0;
}

// ── model ───────────────────────────────────────────────────────────────────────────────────────────────────────
struct Data {
    std::vector<std::string> names;
    std::vector<std::vector<float>> X;
    std::vector<double> y, usd;
    std::vector<std::string> day, coin;
};
Data read_csv(const fs::path& p) {
    Data D;
    std::ifstream in(p);
    std::string line;
    std::getline(in, line);
    const auto h = split_csv(line);
    for (size_t i = 8; i < h.size(); ++i) D.names.push_back(h[i]);
    while (std::getline(in, line)) {
        const auto v = split_csv(line);
        if (v.size() != h.size()) continue;
        D.day.push_back(v[1]); D.coin.push_back(v[2]);
        D.usd.push_back(std::atof(v[4].c_str())); D.y.push_back(std::atof(v[6].c_str()));
        std::vector<float> x;
        for (size_t i = 8; i < v.size(); ++i) x.push_back(v[i].empty() || v[i] == "nan" ? std::numeric_limits<float>::quiet_NaN() : std::strtof(v[i].c_str(), nullptr));
        D.X.push_back(std::move(x));
    }
    return D;
}

double auc(const std::vector<double>& score, const std::vector<int>& pos) {   // P(score_pos > score_neg)
    std::vector<size_t> o(score.size()); std::iota(o.begin(), o.end(), 0);
    std::sort(o.begin(), o.end(), [&](size_t a, size_t b) { return score[a] < score[b]; });
    double rank_sum = 0, np = 0, nn = 0;
    for (size_t i = 0; i < o.size();) {
        size_t j = i; while (j < o.size() && score[o[j]] == score[o[i]]) ++j;
        const double r = (i + j + 1) / 2.0;   // average 1-based rank
        for (size_t k = i; k < j; ++k) if (pos[o[k]]) rank_sum += r;
        i = j;
    }
    for (int p : pos) (p ? np : nn) += 1;
    return np && nn ? (rank_sum - np * (np + 1) / 2) / (np * nn) : 0.5;
}

struct Fold { std::string name; std::vector<int> tr, te; };

std::vector<double> clipped(std::vector<double> y) {
    std::vector<double> s = y; std::sort(s.begin(), s.end());
    const double lo = s[s.size() / 100], hi = s[s.size() - 1 - s.size() / 100];
    for (auto& v : y) v = std::clamp(v, lo, hi);
    return y;
}

json run_split(const Data& D, const std::string& split_name, const std::vector<Fold>& folds, std::vector<double>& gain_acc) {
    std::vector<double> pred_all, ridge_all, y_all, usd_all;
    std::vector<int> pull_all, pull_ridge;
    std::vector<std::vector<int>> pull_shuf(20);
    json fj = json::array();
    std::mt19937_64 rng(20261103);
    for (const auto& f : folds) {
        std::vector<std::vector<float>> Xtr; std::vector<double> ytr;
        for (int i : f.tr) { Xtr.push_back(D.X[i]); ytr.push_back(D.y[i]); }
        const auto yc = clipped(ytr);
        const lab::Gbm g = lab::gbm_fit(Xtr, yc);
        const lab::Ridge rd = lab::ridge_fit(Xtr, yc, 1.0 / Xtr.size());
        for (size_t k = 0; k < g.gain.size(); ++k) gain_acc[k] += g.gain[k];
        int pulled = 0;
        for (int i : f.te) {
            const double p = g.predict(D.X[i]), pr = rd.predict(D.X[i]);
            pred_all.push_back(p); ridge_all.push_back(pr); y_all.push_back(D.y[i]); usd_all.push_back(D.usd[i]);
            pull_all.push_back(p < 0); pull_ridge.push_back(pr < 0); pulled += p < 0;
        }
        for (int s = 0; s < 20; ++s) {
            std::vector<double> ys = yc; std::shuffle(ys.begin(), ys.end(), rng);
            const lab::Gbm gs = lab::gbm_fit(Xtr, ys);
            for (int i : f.te) pull_shuf[s].push_back(gs.predict(D.X[i]) < 0);
        }
        fj.push_back({{"fold", f.name}, {"train", f.tr.size()}, {"test", f.te.size()}, {"pull_rate", f.te.empty() ? 0.0 : (double)pulled / f.te.size()}});
        std::fprintf(stderr, "  %s %s: train %zu test %zu pull %.3f\n", split_name.c_str(), f.name.c_str(), f.tr.size(), f.te.size(),
                     f.te.empty() ? 0.0 : (double)pulled / f.te.size());
    }
    const size_t n = y_all.size();
    auto money = [&](const std::vector<int>& pull) {   // ($ at 10 s of kept fills, bps/fill of kept, kept share)
        double s = 0, u = 0, k = 0;
        for (size_t i = 0; i < n; ++i) if (!pull[i]) { s += usd_all[i] * y_all[i]; u += usd_all[i]; k += 1; }
        return std::array<double, 3>{s / 1e4, u > 0 ? s / u : 0, k / n};
    };
    const std::vector<int> none(n, 0);
    const auto base = money(none), mod = money(pull_all), rid = money(pull_ridge);
    std::vector<int> toxic(n); std::vector<double> neg(n), negr(n);
    for (size_t i = 0; i < n; ++i) { toxic[i] = y_all[i] < 0; neg[i] = -pred_all[i]; negr[i] = -ridge_all[i]; }
    const double pull_rate = 1 - mod[2];
    // random pull at the model's pull rate (same count), 200 seeds
    std::vector<double> rg;
    const size_t npull = static_cast<size_t>(std::llround(pull_rate * n));
    std::vector<int> idx(n); std::iota(idx.begin(), idx.end(), 0);
    for (int s = 0; s < 200; ++s) {
        std::shuffle(idx.begin(), idx.end(), rng);
        std::vector<int> pl(n, 0); for (size_t k = 0; k < npull; ++k) pl[idx[k]] = 1;
        rg.push_back(money(pl)[0] - base[0]);
    }
    std::sort(rg.begin(), rg.end());
    std::vector<double> sg; double sg_rate = 0;
    for (auto& ps : pull_shuf) { const auto m = money(ps); sg.push_back(m[0] - base[0]); sg_rate += (1 - m[2]) / pull_shuf.size(); }
    const double gain = mod[0] - base[0];
    const double a = auc(neg, toxic);
    const double rand95 = rg[static_cast<size_t>(0.95 * (rg.size() - 1))];
    const double shuf_max = *std::max_element(sg.begin(), sg.end());
    // diagnostics: markout by prediction decile
    std::vector<size_t> o(n); std::iota(o.begin(), o.end(), 0);
    std::sort(o.begin(), o.end(), [&](size_t x, size_t z) { return pred_all[x] < pred_all[z]; });
    json dec = json::array();
    for (int q = 0; q < 10; ++q) {
        double s = 0, u = 0, p = 0; size_t c = 0;
        for (size_t k = q * n / 10; k < (q + 1) * n / 10; ++k) { s += usd_all[o[k]] * y_all[o[k]]; u += usd_all[o[k]]; p += pred_all[o[k]]; ++c; }
        dec.push_back({{"decile", q + 1}, {"mean_pred_bps", c ? p / c : 0}, {"mk10_bps", u > 0 ? s / u : 0}, {"fills", c}});
    }
    const bool pass = a >= 0.55 && gain > rand95 && gain > shuf_max && mod[1] > base[1] + 0.5;
    return {{"split", split_name}, {"folds", fj}, {"test_fills", n},
            {"auc_gbm", a}, {"auc_ridge", auc(negr, toxic)},
            {"baseline", {{"usd_10s", base[0]}, {"bps_per_fill", base[1]}}},
            {"model", {{"usd_10s", mod[0]}, {"bps_per_fill_kept", mod[1]}, {"pull_rate", pull_rate}, {"gain_usd", gain}}},
            {"ridge", {{"usd_10s", rid[0]}, {"bps_per_fill_kept", rid[1]}, {"pull_rate", 1 - rid[2]}, {"gain_usd", rid[0] - base[0]}}},
            {"random_pull_gain_usd", {{"mean", std::accumulate(rg.begin(), rg.end(), 0.0) / rg.size()}, {"p95", rand95}}},
            {"shuffled_gain_usd", {{"mean", std::accumulate(sg.begin(), sg.end(), 0.0) / sg.size()}, {"max", shuf_max}, {"pull_rate", sg_rate}}},
            {"deciles_by_prediction", dec},
            {"checks", {{"auc_ge_0_55", a >= 0.55}, {"beats_random_p95", gain > rand95}, {"beats_shuffled_max", gain > shuf_max},
                        {"kept_bps_beats_base_by_0_5", mod[1] > base[1] + 0.5}}},
            {"pass", pass}};
}

int model(const fs::path& in, const fs::path& out) {
    const Data D = read_csv(in);
    const size_t n = D.y.size();
    if (n < 1000) { std::fprintf(stderr, "only %zu rows\n", n); return 2; }
    std::set<std::string> days(D.day.begin(), D.day.end()), coins(D.coin.begin(), D.coin.end());
    std::vector<std::string> dv(days.begin(), days.end()), cv(coins.begin(), coins.end());
    std::vector<Fold> wf;
    for (size_t k = 1; k < dv.size(); ++k) {
        Fold f; f.name = "test " + dv[k];
        for (size_t i = 0; i < n; ++i) { if (D.day[i] < dv[k]) f.tr.push_back(i); else if (D.day[i] == dv[k]) f.te.push_back(i); }
        wf.push_back(f);
    }
    std::set<std::string> A, B;
    for (size_t k = 0; k < cv.size(); ++k) (k % 2 ? B : A).insert(cv[k]);
    std::vector<Fold> cs(2);
    cs[0].name = "train A test B"; cs[1].name = "train B test A";
    for (size_t i = 0; i < n; ++i) {
        if (A.count(D.coin[i])) { cs[0].tr.push_back(i); cs[1].te.push_back(i); }
        else { cs[1].tr.push_back(i); cs[0].te.push_back(i); }
    }
    std::vector<double> gain(D.names.size(), 0);
    double mk = 0, u = 0, tox = 0;
    for (size_t i = 0; i < n; ++i) { mk += D.usd[i] * D.y[i]; u += D.usd[i]; tox += D.y[i] < 0; }
    json r = {{"input", in.string()}, {"fills", n}, {"days", dv}, {"coins", cv}, {"coins_A", A}, {"coins_B", B},
              {"mean_mk10_bps", mk / u}, {"toxic_share", tox / n}, {"features", D.names}};
    r["walk_forward"] = run_split(D, "walk_forward", wf, gain);
    r["unseen_coins"] = run_split(D, "unseen_coins", cs, gain);
    json gj = json::array();
    std::vector<size_t> o(gain.size()); std::iota(o.begin(), o.end(), 0);
    std::sort(o.begin(), o.end(), [&](size_t a, size_t b) { return gain[a] > gain[b]; });
    double gt = std::accumulate(gain.begin(), gain.end(), 0.0);
    for (size_t k : o) gj.push_back({{"feature", D.names[k]}, {"gain_share", gt > 0 ? gain[k] / gt : 0}});
    r["gbm_gain_share"] = gj;
    r["verdict"] = r["walk_forward"]["pass"].get<bool>() && r["unseen_coins"]["pass"].get<bool>() ? "PASS" : "FAIL";
    std::ofstream(out) << r.dump(1) << "\n";
    std::printf("%s\n", r.dump(1).c_str());
    return 0;
}

}  // namespace

int main(int argc, char** argv) {
    if (argc < 3) { std::fprintf(stderr, "usage: mm_toxicity dump VENUE --from T --to T --markets A,B --size USD --file OUT.csv [--threads N]\n"
                                         "       mm_toxicity model IN.csv --out REPORT.json\n"); return 2; }
    const std::string cmd = argv[1], arg = argv[2];
    int64_t w0 = -1, w1 = -1; double size = 0; int threads = 3;
    std::vector<std::string> markets; fs::path file, out;
    for (int i = 3; i < argc; ++i) {
        const std::string a = argv[i];
        auto val = [&]() -> std::string { return i + 1 < argc ? argv[++i] : ""; };
        if (a == "--from") w0 = parse_time(val());
        else if (a == "--to") w1 = parse_time(val());
        else if (a == "--markets") markets = split_csv(val());
        else if (a == "--size") size = std::atof(val().c_str());
        else if (a == "--file") file = val();
        else if (a == "--out") out = val();
        else if (a == "--threads") threads = std::max(1, std::min(8, std::atoi(val().c_str())));
        else { std::fprintf(stderr, "unknown %s\n", a.c_str()); return 2; }
    }
    try {
        if (cmd == "dump") {
            if (w0 < 0 || w1 <= w0 || file.empty() || markets.empty()) { std::fprintf(stderr, "dump needs --from --to --markets --file\n"); return 2; }
            return dump(arg, w0, w1, markets, size, file, threads);
        }
        if (cmd == "model") { if (out.empty()) { std::fprintf(stderr, "model needs --out\n"); return 2; } return model(arg, out); }
    } catch (const std::exception& e) { std::fprintf(stderr, "mm_toxicity: %s\n", e.what()); return 2; }
    return 2;
}
