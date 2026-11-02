#pragma once
// take_skip.hpp — the take / skip model of research/README.md ("meta"), evaluated live (2026-11-01).
//
// The research fits boosted depth-2 regression trees (src/research/meta.hpp Gbm) on an idea's walk-forward trades: features
// known at the signal → predicted net result in R; take when > 0. `edge_lab meta SPEC --features <live set> --export FILE`
// writes the fit on every trade as this text file:
//
//   takeskip v1 <idea> trades <n> verdict <PASS|FAIL…>
//   features move gap on_rng …                      (the order the trees index)
//   base <b> shrink <s>
//   tree f0 t0 f1a t1a f1b t1b leaf0 leaf1 leaf2 leaf3   (one per boosting round; f = −1 → that split is absent)
//
// predict() is Gbm::predict verbatim: NaN sorts below every threshold (key = −1e30). A model file that fails to load leaves
// ok() false and the caller trades as if there were no model (fail-open, logged once at construction).
#include <cmath>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

struct TakeSkipModel {
    struct Tree { int f0 = -1; float t0 = 0; int f1[2] = {-1, -1}; float t1[2] = {0, 0}; double leaf[4] = {0, 0, 0, 0}; };
    std::vector<std::string> features;
    std::string idea, verdict;
    double base = 0.0, shrink = 0.05;
    std::vector<Tree> trees;
    std::string error;

    bool ok() const { return error.empty() && !features.empty(); }

    bool load(const std::string& path) {
        *this = TakeSkipModel{};
        std::ifstream in(path);
        if (!in) { error = "cannot open " + path; return false; }
        std::string line; int ln = 0;
        while (std::getline(in, line)) {
            ++ln;
            std::istringstream is(line); std::string tag; is >> tag;
            if (tag.empty()) continue;
            if (tag == "takeskip") {
                std::string v; is >> v; if (v != "v1") { error = "unsupported version " + v; return false; }
                std::string w; while (is >> w) { if (w == "trades") { is >> w; } else if (w == "verdict") { is >> verdict; } else idea = w; }
            } else if (tag == "features") {
                std::string f; while (is >> f) features.push_back(f);
            } else if (tag == "base") {
                std::string w; is >> base >> w >> shrink;
            } else if (tag == "tree") {
                Tree t;
                if (!(is >> t.f0 >> t.t0 >> t.f1[0] >> t.t1[0] >> t.f1[1] >> t.t1[1] >> t.leaf[0] >> t.leaf[1] >> t.leaf[2] >> t.leaf[3])) {
                    error = "bad tree line " + std::to_string(ln); return false;
                }
                const int F = (int)features.size();
                if (t.f0 >= F || t.f1[0] >= F || t.f1[1] >= F) { error = "tree line " + std::to_string(ln) + " indexes a feature the header does not list"; return false; }
                trees.push_back(t);
            } else { error = "unknown line " + std::to_string(ln) + ": " + tag; return false; }
        }
        if (features.empty()) error = "no features line";
        return ok();
    }

    static float key(float x) { return std::isnan(x) ? -1e30f : x; }
    // x in the file's feature order; NaN = unknown (sorts low, exactly as in training)
    double predict(const std::vector<float>& x) const {
        double p = base;
        for (const Tree& t : trees) {
            if (t.f0 < 0) { p += shrink * t.leaf[0]; continue; }
            const int side = key(x[t.f0]) <= t.t0 ? 0 : 1;
            int leaf = side * 2;
            if (t.f1[side] >= 0 && key(x[t.f1[side]]) > t.t1[side]) leaf += 1;
            p += shrink * t.leaf[leaf];
        }
        return p;
    }
};
