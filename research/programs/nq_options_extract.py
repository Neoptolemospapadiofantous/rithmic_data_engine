#!/usr/bin/env python3
"""nq_options_extract.py — one pass over the NQ.OPT statistics (preregistered/2026-11-10_nq_options_oi.md). Read-only on the downloads.
Per session key K (= the session whose 09:00 ET cut the record precedes: received 09:00 ET of the previous calendar day … 08:59:59 of K
maps to K) and option: the LAST open-interest record and the LAST settlement record. Joined with the month's definitions.
Output: <DB>/opt_daily/<yyyymm>.csv.zst  (K, symbol, cls, strike, exp, und, oi, settle, oi_age_h)."""
import subprocess, glob, os, re, sys, io, numpy as np, pandas as pd
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUTD = f'{DB}/opt_daily'; os.makedirs(OUTD, exist_ok=True)

def month_of(path): return re.search(r'mdp3-(\d{6})\d\d-', os.path.basename(path)).group(1)

def load_defs(ym):
    fs = [f for f in glob.glob(f'{DB}/nq_opt_defs/*.definition.csv.zst') if month_of(f) == ym]
    if not fs: return None
    raw = subprocess.run(['zstd', '-dc', fs[0]], capture_output=True, check=True).stdout
    d = pd.read_csv(io.BytesIO(raw), usecols=['ts_recv', 'raw_symbol', 'instrument_class', 'strike_price', 'expiration', 'underlying'], dtype={'underlying': str})
    d = d[d.instrument_class.isin(['C', 'P'])].sort_values('ts_recv').drop_duplicates('raw_symbol', keep='last')
    return d.rename(columns={'raw_symbol': 'symbol', 'instrument_class': 'cls', 'strike_price': 'strike', 'expiration': 'exp', 'underlying': 'und'})[['symbol', 'cls', 'strike', 'exp', 'und']]

files = sorted(glob.glob(f'{DB}/nq_opt_stats/*.statistics.csv.zst'))
print(f'{len(files)} statistics files', flush=True)
prev_defs = None
for f in files:
    ym = month_of(f); out = f'{OUTD}/{ym}.csv.zst'
    defs = load_defs(ym)
    if os.path.exists(out): prev_defs = defs; continue
    head = subprocess.run(f"zstd -dc '{f}' | head -1", shell=True, capture_output=True, text=True).stdout.strip().split(',')
    ix = {k: head.index(k) + 1 for k in ('ts_recv', 'price', 'quantity', 'stat_type', 'symbol')}
    awk = (f"zstd -dc '{f}' | awk -F, 'NR>1 && (${ix['stat_type']}==9 || ${ix['stat_type']}==3) "
           f"{{print ${ix['ts_recv']} \",\" ${ix['stat_type']} \",\" ${ix['price']} \",\" ${ix['quantity']} \",\" ${ix['symbol']}}}'")
    p = subprocess.Popen(awk, shell=True, stdout=subprocess.PIPE)
    d = pd.read_csv(p.stdout, header=None, names=['ts', 'st', 'price', 'qty', 'symbol'], dtype={'symbol': str}); p.wait()
    if len(d) == 0: print(ym, 'no rows'); prev_defs = defs; continue
    t = pd.to_datetime(d.ts, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
    d['K'] = (t + pd.Timedelta(hours=15)).dt.normalize(); d['t'] = t
    d = d.sort_values('t')
    oi = d[d.st == 9].drop_duplicates(['K', 'symbol'], keep='last')[['K', 'symbol', 'qty', 't']].rename(columns={'qty': 'oi'})
    se = d[d.st == 3].drop_duplicates(['K', 'symbol'], keep='last')[['K', 'symbol', 'price']].rename(columns={'price': 'settle'})
    m = oi.merge(se, on=['K', 'symbol'], how='outer')
    m['oi_age_h'] = ((m.K + pd.Timedelta(hours=9)) - m.t).dt.total_seconds() / 3600
    dd = defs if defs is not None else prev_defs
    if prev_defs is not None and defs is not None:
        dd = pd.concat([defs, prev_defs[~prev_defs.symbol.isin(defs.symbol)]])
    m = m.merge(dd, on='symbol', how='inner')
    m[['K', 'symbol', 'cls', 'strike', 'exp', 'und', 'oi', 'settle', 'oi_age_h']].to_csv(out + '.tmp', index=False, compression={'method': 'zstd', 'level': 6})
    os.replace(out + '.tmp', out)
    print(f'{ym}: {len(d):,} stat rows → {len(m):,} day-option rows ({m.K.nunique()} keys, {m.symbol.nunique()} options)', flush=True)
    prev_defs = defs
print('done')
