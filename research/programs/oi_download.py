#!/usr/bin/env python3
"""oi_download.py — 2026-11-03, founder: "get all open interest from as many exchanges". Read-only downloads of PUBLIC data.
Historical crypto-perp open interest (BTC, ETH) → data/oi/<exchange>/<SYM>.csv (append-safe, resumable, never deletes).
  binance: data.binance.vision daily `metrics` archive (5-min OI + long/short + taker ratios), from 2021-12
  bybit:   /v5/market/open-interest (5-min), paged back until the API returns nothing
  okx:     /api/v5/rubik/stat/contracts/open-interest-history (5-min), as far back as it serves (recent only)
Live snapshots for venues with no history API (Bitget, Deribit, Hyperliquid) are in oi_snapshot.py."""
import csv, io, json, os, sys, time, zipfile, datetime as dt, urllib.request
ROOT = '/home/theone/Desktop/rithmic_engine/data/oi'
UA = {'User-Agent': 'rithmic-engine-research/1.0'}
def get(url, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 * (k + 1))
        except Exception:
            time.sleep(2 * (k + 1))
    return None

def binance(sym):
    out = f'{ROOT}/binance/{sym}.csv'; os.makedirs(os.path.dirname(out), exist_ok=True)
    have = set()
    if os.path.exists(out):
        with open(out) as f: have = {row[0][:10] for row in csv.reader(f) if row and row[0][0].isdigit()}
    d = dt.date(2021, 12, 1); end = dt.date.today() - dt.timedelta(days=1); new = 0
    fresh = not os.path.exists(out)
    with open(out, 'a', newline='') as f:
        w = csv.writer(f)
        if fresh: w.writerow(['time_utc', 'oi_coins', 'oi_usd', 'toptrader_ls_count', 'toptrader_ls_sum', 'ls_count', 'taker_ls_vol'])
        while d <= end:
            if d.isoformat() not in have:
                b = get(f'https://data.binance.vision/data/futures/um/daily/metrics/{sym}/{sym}-metrics-{d.isoformat()}.zip')
                if b:
                    z = zipfile.ZipFile(io.BytesIO(b)); txt = z.read(z.namelist()[0]).decode()
                    for row in list(csv.reader(io.StringIO(txt)))[1:]:
                        if len(row) >= 8: w.writerow([row[0], row[2], row[3], row[4], row[5], row[6], row[7]])
                    new += 1
                time.sleep(0.15)
            d += dt.timedelta(days=1)
    print(f'binance {sym}: {new} new days → {out}', flush=True)

def funding(sym):
    """Binance USDⓈ-M funding-rate history (monthly archive) → data/oi/binance/<SYM>_funding.csv (calc_time ms, interval h, rate).
    Re-runnable: months already present are skipped; a body that is not a zip (e.g. a challenge page) stops the run."""
    out = f'{ROOT}/binance/{sym}_funding.csv'; os.makedirs(os.path.dirname(out), exist_ok=True)
    have = set()
    if os.path.exists(out):
        with open(out) as f:
            for row in csv.reader(f):
                if row and row[0].isdigit(): have.add(dt.datetime.utcfromtimestamp(int(row[0]) / 1000).strftime('%Y-%m'))
    fresh = not os.path.exists(out); y, m = 2020, 1; today = dt.date.today(); new = 0
    with open(out, 'a', newline='') as f:
        w = csv.writer(f)
        if fresh: w.writerow(['calc_time_ms', 'interval_h', 'rate'])
        while (y, m) < (today.year, today.month):
            ym = f'{y:04d}-{m:02d}'
            if ym not in have:
                b = get(f'https://data.binance.vision/data/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{ym}.zip')
                if b:
                    if not b.startswith(b'PK'):
                        print(f'funding {sym} {ym}: response is not a zip — stopping (no workaround)', flush=True); return
                    z = zipfile.ZipFile(io.BytesIO(b)); txt = z.read(z.namelist()[0]).decode()
                    for row in csv.reader(io.StringIO(txt)):
                        if len(row) >= 3 and row[0].isdigit(): w.writerow(row[:3])
                    new += 1
                time.sleep(0.3)
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    print(f'funding {sym}: {new} new months → {out}', flush=True)

def paged(name, sym, url_fn, parse):
    """page backwards from now until the API returns no rows; write ascending-agnostic rows, dedup on read."""
    out = f'{ROOT}/{name}/{sym}.csv'; os.makedirs(os.path.dirname(out), exist_ok=True)
    seen = set()
    if os.path.exists(out):
        with open(out) as f: seen = {row[0] for row in csv.reader(f) if row and row[0].isdigit()}
    end = int(time.time() * 1000); n = 0; fresh = not os.path.exists(out); empty = 0
    with open(out, 'a', newline='') as f:
        w = csv.writer(f)
        if fresh: w.writerow(['ts_ms', 'oi', 'oi_extra'])
        while True:
            b = get(url_fn(sym, end))
            rows = parse(b) if b else []
            if not rows:
                empty += 1
                if empty >= 2: break
                end -= 200 * 300000; continue
            empty = 0
            for ts, oi, ex in rows:
                if str(ts) not in seen: w.writerow([ts, oi, ex]); seen.add(str(ts)); n += 1
            mn = min(int(r[0]) for r in rows)
            if mn >= end: break
            end = mn - 1; time.sleep(0.25)
    print(f'{name} {sym}: {n} new rows → {out}', flush=True)

def bybit_url(sym, end): return f'https://api.bybit.com/v5/market/open-interest?category=linear&symbol={sym}&intervalTime=5min&limit=200&endTime={end}&startTime={end - 200 * 300000}'
def bybit_parse(b):
    j = json.loads(b); return [(int(x['timestamp']), x['openInterest'], '') for x in j.get('result', {}).get('list', [])]
def okx_url(sym, end): return f'https://www.okx.com/api/v5/rubik/stat/contracts/open-interest-history?instId={sym}&period=5m&end={end}&limit=100'
def okx_parse(b):
    j = json.loads(b); return [(int(x[0]), x[2], x[3]) for x in j.get('data', [])]   # oi in coins, extra = oi USD

if __name__ == '__main__':
    which = sys.argv[1:] or ['binance', 'bybit', 'okx']
    if 'binance' in which:
        for s in ('BTCUSDT', 'ETHUSDT'): binance(s)
    if 'funding' in which:
        for s in ('BTCUSDT', 'ETHUSDT'): funding(s)
    if 'bybit' in which:
        for s in ('BTCUSDT', 'ETHUSDT'): paged('bybit', s, bybit_url, bybit_parse)
    if 'okx' in which:
        for s in ('BTC-USDT-SWAP', 'ETH-USDT-SWAP'): paged('okx', s, okx_url, okx_parse)
