#!/usr/bin/env python3
"""duka_download.py — 2026-10-31: free Dukascopy 1-minute BID candles (one .bi5 per instrument-day) for
research/preregistered/2026-10-31_gap_retest_untouched_markets.md. Resumable (existing files are skipped; a 404 is recorded as an
empty .none file). Polite: one request at a time, backs off on 503/429.
usage: duka_download.py OUTDIR FROM(YYYY-MM-DD) TO INSTRUMENT…"""
import sys, os, time, datetime as dt, urllib.request, urllib.error
out, d0, d1, ins = sys.argv[1], dt.date.fromisoformat(sys.argv[2]), dt.date.fromisoformat(sys.argv[3]), sys.argv[4:]
UA = {'User-Agent': 'Mozilla/5.0'}
def get(url):
    wait = 5
    for _ in range(12):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(wait); wait = min(wait * 2, 300)
        except Exception:
            time.sleep(wait); wait = min(wait * 2, 300)
    raise RuntimeError('gave up ' + url)
for i in ins:
    os.makedirs(f'{out}/{i}', exist_ok=True); n = 0
    d = d0
    while d <= d1:
        if d.weekday() < 5:
            f = f'{out}/{i}/{d:%Y%m%d}'
            if not (os.path.exists(f + '.bi5') or os.path.exists(f + '.none')):
                b = get(f'https://datafeed.dukascopy.com/datafeed/{i}/{d.year}/{d.month-1:02d}/{d.day:02d}/BID_candles_min_1.bi5')
                if b is None or len(b) == 0: open(f + '.none', 'w').close()
                else: open(f + '.tmp', 'wb').write(b); os.replace(f + '.tmp', f + '.bi5')
                n += 1; time.sleep(0.4)
                if n % 250 == 0: print(i, d, n, flush=True)
        d += dt.timedelta(days=1)
    print('done', i, flush=True)
