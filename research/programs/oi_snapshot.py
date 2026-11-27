#!/usr/bin/env python3
"""oi_snapshot.py — 2026-11-03, founder: "get all open interest from as many exchanges". PUBLIC endpoints only, read-only.
One snapshot of BTC / ETH perpetual open interest (+ funding where served) from every venue → appends one row per venue × coin to
data/oi/live/<YYYY-MM-DD>.csv (UTC). Bitget, Deribit and Hyperliquid serve no OI history, so their history exists only from the day
this runs. Run it once a minute (cron / user timer — the founder installs schedules); `--loop N` runs N snapshots 60 s apart.
Columns: ts_utc, venue, coin, oi_coins, oi_usd, funding (per the venue's funding interval), mark."""
import csv, json, os, sys, time, datetime as dt, urllib.request
OUT = '/home/theone/Desktop/rithmic_engine/data/oi/live'
UA = {'User-Agent': 'rithmic-engine-research/1.0', 'Content-Type': 'application/json'}
def get(url, body=None):
    try:
        req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=UA)
        with urllib.request.urlopen(req, timeout=10) as r: return json.loads(r.read())
    except Exception:
        return None
def f(x):
    try: return float(x)
    except Exception: return None
def snap():
    rows = []
    for coin in ('BTC', 'ETH'):
        # Binance USDT-M
        oi = get(f'https://fapi.binance.com/fapi/v1/openInterest?symbol={coin}USDT'); pr = get(f'https://fapi.binance.com/fapi/v1/premiumIndex?symbol={coin}USDT')
        if oi and pr: rows.append(('binance', coin, f(oi.get('openInterest')), None, f(pr.get('lastFundingRate')), f(pr.get('markPrice'))))
        # Bybit linear
        t = get(f'https://api.bybit.com/v5/market/tickers?category=linear&symbol={coin}USDT')
        if t and t.get('result', {}).get('list'):
            x = t['result']['list'][0]; rows.append(('bybit', coin, f(x.get('openInterest')), f(x.get('openInterestValue')), f(x.get('fundingRate')), f(x.get('markPrice'))))
        # OKX swap
        o = get(f'https://www.okx.com/api/v5/public/open-interest?instType=SWAP&instId={coin}-USDT-SWAP')
        fr = get(f'https://www.okx.com/api/v5/public/funding-rate?instId={coin}-USDT-SWAP')
        if o and o.get('data'):
            x = o['data'][0]; rows.append(('okx', coin, f(x.get('oiCcy')), f(x.get('oiUsd')), f(fr['data'][0].get('fundingRate')) if fr and fr.get('data') else None, None))
        # Bitget USDT futures
        b = get(f'https://api.bitget.com/api/v2/mix/market/open-interest?symbol={coin}USDT&productType=usdt-futures')
        bf = get(f'https://api.bitget.com/api/v2/mix/market/current-fund-rate?symbol={coin}USDT&productType=usdt-futures')
        if b and b.get('data', {}).get('openInterestList'):
            rows.append(('bitget', coin, f(b['data']['openInterestList'][0].get('size')), None,
                         f(bf['data'][0].get('fundingRate')) if bf and bf.get('data') else None, None))
        # Deribit perpetual (OI in USD contracts)
        d = get(f'https://www.deribit.com/api/v2/public/get_book_summary_by_instrument?instrument_name={coin}-PERPETUAL')
        if d and d.get('result'):
            x = d['result'][0]; m = f(x.get('mark_price'))
            rows.append(('deribit', coin, (f(x.get('open_interest')) / m) if m else None, f(x.get('open_interest')), f(x.get('current_funding')), m))
    # Hyperliquid (all coins in one call)
    h = get('https://api.hyperliquid.xyz/info', {'type': 'metaAndAssetCtxs'})
    if h and len(h) == 2:
        for meta, ctx in zip(h[0]['universe'], h[1]):
            if meta['name'] in ('BTC', 'ETH'):
                m = f(ctx.get('markPx')); oi = f(ctx.get('openInterest'))
                rows.append(('hyperliquid', meta['name'], oi, oi * m if oi and m else None, f(ctx.get('funding')), m))
    now = dt.datetime.now(dt.timezone.utc); os.makedirs(OUT, exist_ok=True)
    path = f'{OUT}/{now.date().isoformat()}.csv'; fresh = not os.path.exists(path)
    with open(path, 'a', newline='') as fh:
        w = csv.writer(fh)
        if fresh: w.writerow(['ts_utc', 'venue', 'coin', 'oi_coins', 'oi_usd', 'funding', 'mark'])
        for r in rows: w.writerow([now.isoformat(timespec='seconds'), *r])
    return rows
if __name__ == '__main__':
    n = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == '--loop' else 1
    for k in range(n):
        rows = snap()
        if k == 0: print('\n'.join(f'{v:12} {c} oi_coins {o}' for v, c, o, *_ in rows))
        if k < n - 1: time.sleep(60)
