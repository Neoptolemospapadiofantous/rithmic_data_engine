// fp_export.cpp — 5-minute footprints + RTH volume profiles from the Databento MBO files (2026-10-31,
// research/preregistered/2026-10-31_video_robbins_orderflow.md). Read-only on bot/data/raw/mbo.
//
// usage: fp_export OUTPREFIX MBOFILE…   (one month file per run; rows of a bar split across two files are merged later)
// writes OUTPREFIX.bars.csv    date,hhmm,o,h,l,c,vol,buy          every 5-min bar (ET, bar start), all hours
//        OUTPREFIX.levels.csv  date,hhmm,price,buy,sell           per 0.25 level, bars starting 09:30 … 11:25 ET
//        OUTPREFIX.profile.csv date,price,vol                     RTH (09:30–16:00) volume per level (value area in python)
// "buy" = aggressor buy volume (MBO trade side 'B'), "sell" = aggressor sell volume.
#include "history/mbo_feed.hpp"
#include <cstdio>
#include <ctime>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>

static long et_offset_cached(int64_t utc_s) {            // ET − UTC in seconds, cached per hour
  static std::unordered_map<int64_t, long> c; const int64_t h = utc_s / 3600;
  auto it = c.find(h); if (it != c.end()) return it->second;
  time_t t = (time_t)utc_s; struct tm lt; localtime_r(&t, &lt); return c[h] = lt.tm_gmtoff;
}

int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "usage: fp_export OUTPREFIX MBOFILE...\n"); return 2; }
  setenv("TZ", "America/New_York", 1); tzset();
  std::string pre = argv[1]; std::vector<std::string> files(argv + 2, argv + argc);
  FILE* fb = fopen((pre + ".bars.csv").c_str(), "w"); FILE* fl = fopen((pre + ".levels.csv").c_str(), "w");
  FILE* fp = fopen((pre + ".profile.csv").c_str(), "w");
  if (!fb || !fl || !fp) { fprintf(stderr, "cannot write %s.*\n", pre.c_str()); return 1; }
  hist::MboFeed feed(files, 0, INT64_MAX);
  std::vector<hist::Tick> ticks; std::deque<hist::Quote> quotes;
  int64_t cur = INT64_MIN; int cdate = 0, chhmm = 0; double o = 0, h = 0, l = 0, c = 0; int64_t vol = 0, buy = 0;
  std::map<int64_t, std::pair<int64_t, int64_t>> lv;     // price in ticks → (buy, sell)
  int pdate = 0; std::map<int64_t, int64_t> prof;        // RTH profile of the current date
  auto flush_bar = [&]() {
    if (cur == INT64_MIN) return;
    fprintf(fb, "%d,%04d,%.2f,%.2f,%.2f,%.2f,%lld,%lld\n", cdate, chhmm, o, h, l, c, (long long)vol, (long long)buy);
    if (chhmm >= 930 && chhmm <= 1125)
      for (auto& [p, bs] : lv) fprintf(fl, "%d,%04d,%.2f,%lld,%lld\n", cdate, chhmm, p * 0.25, (long long)bs.first, (long long)bs.second);
    lv.clear(); vol = buy = 0;
  };
  auto flush_prof = [&]() {
    for (auto& [p, v] : prof) fprintf(fp, "%d,%.2f,%lld\n", pdate, p * 0.25, (long long)v);
    prof.clear();
  };
  while (feed.next_batch(ticks, quotes, 200000)) {
    for (auto& t : ticks) {
      const int64_t us = t.ts_us, s = us / 1000000; const int64_t et = s + et_offset_cached(s);
      const int64_t key = et / 300;
      if (key != cur) {
        flush_bar(); cur = key;
        const int64_t days = et / 86400; const int sod = (int)(et % 86400);
        time_t dt = (time_t)(days * 86400); struct tm g; gmtime_r(&dt, &g);
        cdate = (g.tm_year + 1900) * 10000 + (g.tm_mon + 1) * 100 + g.tm_mday;
        const int bs = sod / 300 * 300; chhmm = bs / 3600 * 100 + bs % 3600 / 60;
        o = h = l = t.price;
      }
      c = t.price; if (t.price > h) h = t.price; if (t.price < l) l = t.price;
      vol += t.size; if (t.is_buy) buy += t.size;
      const int64_t pk = (int64_t)llround(t.price * 4);
      if (chhmm >= 930 && chhmm <= 1125) { auto& e = lv[pk]; (t.is_buy ? e.first : e.second) += t.size; }
      if (chhmm >= 930 && chhmm < 1600) { if (cdate != pdate) { flush_prof(); pdate = cdate; } prof[pk] += t.size; }
    }
    ticks.clear(); quotes.clear();
  }
  flush_bar(); flush_prof();
  fclose(fb); fclose(fl); fclose(fp);
  fprintf(stderr, "%s: %s\n", pre.c_str(), feed.summary().c_str());
  return 0;
}
