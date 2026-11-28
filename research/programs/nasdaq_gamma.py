#!/usr/bin/env python3
"""nasdaq_gamma.py — research/preregistered/2026-11-28_regime_forward.md, amendment 1 (founder 2026-11-28: "try the nasdaq one").
Each morning before the open: the QQQ and NDX option chains from Nasdaq.com's public option-chain API (every expiry to +60 days, weeklies and
same-day included; open interest = the previous close's, quotes = the previous close's) → dealer gamma, the same convention as the NQ futures
measure (dealers long calls, short puts). Raw snapshots kept zstd-compressed on the second drive; one row per session in
data/regime_forward/nasdaq_gamma.csv. Fail-open: a failed download writes nothing and exits 1 (the timer log shows it).
  nasdaq_gamma.py fetch         — download, keep, compute, append (timer nasdaq-gamma, Mon-Fri 08:40 ET)
  nasdaq_gamma.py compute FILE… — recompute rows from kept snapshots (no download)"""
import os, sys, json, re, io, subprocess, datetime as dtm, numpy as np, pandas as pd
from scipy.special import ndtr
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = '/media/theone/381C48C51C48803C/regime_forward/nasdaq_chains'; CSV = f'{ROOT}/data/regime_forward/nasdaq_gamma.csv'
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/129.0 Safari/537.36'
SRC = {'QQQ': 'etf', 'NDX': 'index'}
def num(x):
    try: return float(str(x).replace(',', '').replace('$', ''))
    except (TypeError, ValueError): return np.nan
def bs(S, K, T, s, call):
    v = s * np.sqrt(T); d1 = np.log(S / K) / v + v / 2; d2 = d1 - v
    return np.where(call, S * ndtr(d1) - K * ndtr(d2), K * ndtr(-d2) - S * ndtr(-d1))
def implied(S, K, T, price, call):
    lo = np.full(len(K), 0.01); hi = np.full(len(K), 3.0); intr = np.where(call, np.maximum(S - K, 0), np.maximum(K - S, 0))
    ok = (price > intr + 1e-9) & (bs(S, K, T, lo, call) <= price) & (bs(S, K, T, hi, call) >= price)
    for _ in range(50):
        mid = (lo + hi) / 2; up = bs(S, K, T, mid, call) < price; lo = np.where(up, mid, lo); hi = np.where(up, hi, mid)
    return np.where(ok, (lo + hi) / 2, np.nan)
def chain(d):
    """→ DataFrame(sym, exp, K, call, oi, mid), spot, as-of date"""
    lt = d['data']['lastTrade']; spot = num(re.search(r'([\d,]+\.\d+)', lt).group(1)); asof = dtm.datetime.strptime(re.search(r'AS OF ([A-Z]{3} \d+, \d{4})', lt).group(1).title(), '%b %d, %Y').date()
    out = []
    for r in d['data']['table']['rows']:
        if not r.get('strike') or not r.get('drillDownURL'): continue
        m = re.search(r'/([a-z]+)-*(\d{6})[cp](\d{8})$', r['drillDownURL'])
        if not m: continue
        exp = dtm.datetime.strptime(m.group(2), '%y%m%d').date(); K = num(r['strike'])
        for side, call in (('c', True), ('p', False)):
            b, a, oi = num(r[f'{side}_Bid']), num(r[f'{side}_Ask']), num(r[f'{side}_Openinterest'])
            mid = (b + a) / 2 if np.isfinite(b) and np.isfinite(a) and a >= b > 0 else np.nan
            out.append((m.group(1), exp, K, call, oi if np.isfinite(oi) else 0.0, mid))
    return pd.DataFrame(out, columns=['sym', 'exp', 'K', 'call', 'oi', 'mid']), spot, asof
def gamma(df, spot, now):
    """dollar gamma per 1 % move (× 100 multiplier) by side, total and within 7 / 35 days; NET share as the NQ measure"""
    exp_t = pd.to_datetime(df.exp.astype(str)) + pd.Timedelta(hours=16)       # PM settlement; the few AM-settled NDX monthlies are off by 6.5 h
    T = np.maximum((exp_t - now).dt.total_seconds().values / 86400, 0.25) / 365
    x = df.assign(T=T, days=(exp_t - now).dt.total_seconds().values / 86400); x = x[(x.oi > 0) & (x.days > 0)]
    iv = implied(spot, x.K.values, x['T'].values, x.mid.values, x.call.values)
    x = x.assign(iv=iv); fill = x.groupby('exp').iv.transform('median'); x['iv'] = x.iv.fillna(fill)   # no usable quote → the expiry's median vol
    x = x[np.isfinite(x.iv)]
    v = x.iv.values * np.sqrt(x['T'].values); d1 = np.log(spot / x.K.values) / v + v / 2
    g = np.exp(-d1 ** 2 / 2) / np.sqrt(2 * np.pi) / (spot * v) * x.oi.values * 100 * spot * spot * 0.01
    res = {}
    for lab, m in (('all', np.ones(len(x), bool)), ('d35', x.days.values <= 35), ('d7', x.days.values <= 7)):
        c, p = g[m & x.call.values].sum(), g[m & ~x.call.values].sum()
        res[f'net_{lab}'] = (c - p) / (c + p) if c + p > 0 else np.nan; res[f'gex_{lab}'] = c - p
    res['n_opt'] = int(len(x)); return res
def next_session(asof):
    d = asof + dtm.timedelta(days=1)
    while d.weekday() >= 5: d += dtm.timedelta(days=1)
    return d                                       # holidays: the row is labelled with the next weekday; regime_forward joins on sessions only
def row_from(snaps, now):
    rec = {}; tot = {}
    for u, d in snaps.items():
        df, spot, asof = chain(d); g = gamma(df, spot, now)
        rec.update({f'{u.lower()}_{k}': v for k, v in g.items()}); rec[f'{u.lower()}_spot'] = spot; rec['asof'] = asof.isoformat()
        for k in ('all', 'd35', 'd7'): tot.setdefault(k, 0.0); tot[k] += g[f'gex_{k}']
    # combined: dollar gamma adds across QQQ and NDX (both per 1 % move); NET from the summed call / put dollar gamma
    for k in ('all', 'd35', 'd7'): rec[f'gex_{k}'] = tot[k]
    rec['session'] = next_session(dtm.date.fromisoformat(rec['asof'])).strftime('%Y%m%d'); rec['taken_at'] = now.isoformat(timespec='seconds')
    rec['short_gamma'] = int(rec['gex_d35'] < 0); return rec
def append(rec):
    R = pd.read_csv(CSV, dtype={'session': str}) if os.path.exists(CSV) else pd.DataFrame()
    if len(R) and rec['session'] in set(R.session): R = R[R.session != rec['session']]
    pd.concat([R, pd.DataFrame([rec])], ignore_index=True).sort_values('session').to_csv(CSV, index=False)
def fetch():
    os.makedirs(RAW, exist_ok=True); now = pd.Timestamp.now(tz='America/New_York').tz_localize(None)
    f, t = now.date(), now.date() + dtm.timedelta(days=60); snaps = {}
    for u, cls in SRC.items():
        url = f'https://api.nasdaq.com/api/quote/{u}/option-chain?assetclass={cls}&limit=10000&fromdate={f}&todate={t}&money=all&type=all'
        r = subprocess.run(['curl', '-sf', '-A', UA, '-H', 'Accept: application/json', '--max-time', '90', url], capture_output=True)
        try: d = json.loads(r.stdout); assert d['data']['table']['rows']
        except Exception: print(f'{now:%F %T} {u} download FAILED (curl rc {r.returncode})'); sys.exit(1)
        snaps[u] = d
        open(f'{RAW}/{now:%Y%m%d_%H%M}_{u}.json.zst', 'wb').write(subprocess.run(['zstd', '-q', '-19', '-c'], input=r.stdout, capture_output=True).stdout)
    rec = row_from(snaps, now); append(rec)
    print(f"{now:%F %T} session {rec['session']} (chains as of {rec['asof']}): gamma $ per 1 % — 35 days {rec['gex_d35'] / 1e9:+.2f} bn, all {rec['gex_all'] / 1e9:+.2f} bn · "
          f"QQQ NET {rec['qqq_net_d35']:+.2f} · NDX NET {rec['ndx_net_d35']:+.2f} · short gamma {rec['short_gamma']} · options {rec['qqq_n_opt']} + {rec['ndx_n_opt']}")
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'compute':
        by = {}
        for p in sys.argv[2:]: by.setdefault(os.path.basename(p)[:13], {})[os.path.basename(p).split('_')[2].split('.')[0]] = json.loads(subprocess.run(['zstd', '-dc', p], capture_output=True).stdout)
        for k, snaps in sorted(by.items()): rec = row_from(snaps, pd.Timestamp(dtm.datetime.strptime(k, '%Y%m%d_%H%M'))); append(rec); print(k, rec['session'], rec['gex_d35'])
    else: fetch()
