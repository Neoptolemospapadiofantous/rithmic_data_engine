// cpp_oracle.cpp — the project's C++ account simulator (src/paper/payout_sim.hpp, plan lucid_pro_50k) chained evaluation → funded →
// (breach → evaluation …) over daily results, printing the same event lines as the Lean oracle (Main.lean) for compare.py.
// stdin: cents per day. One trade per day (pnl = the day, worst = min(pnl, 0)), so the breach test is on the closed day.
// Build: g++ -O2 -std=c++20 -I../../../src/paper cpp_oracle.cpp -o <bin>
#include "payout_sim.hpp"
#include <cstdio>
#include <iostream>
int main() {
    std::vector<std::vector<payout::Trade>> days; long long c;
    while (std::cin >> c) { double u = c / 100.0; days.push_back({payout::Trade{u, std::min(u, 0.0), std::max(u, 0.0)}}); }
    std::vector<const std::vector<payout::Trade>*> dt; for (auto& d : days) dt.push_back(&d);
    const payout::Plan* p = nullptr; for (auto& q : payout::plans()) if (q.name == "lucid_pro_50k") p = &q;
    if (!p) return 2;
    const int n = (int)dt.size(); int i = 0; double paid = 0;
    while (i < n) {
        auto e = payout::run_eval(*p, dt, i, n - i);
        if (e.failed) { std::printf("%d evalFail\n", i + e.days - 1); i += e.days; continue; }
        if (!e.passed) break;
        std::printf("%d evalPass\n", i + e.days - 1); i += e.days;
        auto r = payout::run_account(*p, dt, i, n - i);
        for (int d : r.pay_days) std::printf("%d payout\n", i + d - 1);
        paid += r.paid_sum / p->cash_split;
        if (r.breach) std::printf("%d breach\n", i + r.days - 1);
        i += r.days; if (!r.breach) break;
    }
    std::printf("END paid %lld\n", (long long)std::llround(paid * 100.0));
}
