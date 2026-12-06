#!/usr/bin/env python3
"""tradeiq_eth_forward.py — research/preregistered/2026-12-06_tradeiq_eth_forward.md. Read-only forward record.
The frozen TradeIQ trend rule on ETHUSDT 15m; trades signalled from 2026-12-07 → data/tradeiq_forward/{trades.csv,report.md}."""
import os, sys, datetime as dt
import numpy as np, pandas as pd, psycopg2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tradeiq_three_tools import env, build, wilder, trail_dir, run_trade, ROOT, WARM

OD = f'{ROOT}/data/tradeiq_forward'; SYM, COST = 'ETHUSDT', 10e-4
T0 = dt.datetime(2025, 6, 1, tzinfo=dt.timezone.utc).timestamp(); FWD = dt.datetime(2026, 12, 7, tzinfo=dt.timezone.utc).timestamp()
NEED, NDRAW = 100, 500

e = env()
con = psycopg2.connect(host=e.get('PG_HOST', 'localhost'), user=e.get('PG_USER', 'rithmic_user'), dbname=e.get('PG_DB', 'rithmic'), password=e.get('PG_PASSWORD', ''))
con.set_session(readonly=True); cur = con.cursor()
cur.execute("""select floor(extract(epoch from minute)/900)::bigint*900 t, (array_agg(open order by minute))[1], max(high), min(low),
                      (array_agg(close order by minute desc))[1], sum(volume)
               from bars_1m where symbol=%s and minute >= to_timestamp(%s) group by 1 order by 1""", (SYM, T0))
d15 = pd.DataFrame(cur.fetchall(), columns=['t', 'o', 'h', 'l', 'c', 'v']).astype(float); con.close()
now = dt.datetime.now(dt.timezone.utc).timestamp(); d15 = d15[d15.t + 900 <= now].reset_index(drop=True)      # completed candles only
b = build(d15, 'cry', 1)
t, o, h, l, c, v = (b[x].values.astype(float) for x in 'tohlcv'); n = len(c)
pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
atr10, atr14 = wilder(tr, 10), wilder(tr, 14)
e13 = pd.Series(c).ewm(span=13, adjust=False).mean().values; e34 = pd.Series(c).ewm(span=34, adjust=False).mean().values
vavg = pd.Series(v).rolling(20).mean().shift(1).values; d = trail_dir(h, l, c, atr10, 3.0)
brk = np.zeros(n, bool); brk[1:] = np.diff(t) > 4 * 86400
ok = np.arange(n) >= WARM
gl = (e13 > e34) & b.dup.values; gs = (e13 < e34) & b.ddn.values
fu = np.r_[False, (d[1:] == 1) & (d[:-1] == -1)]; fd = np.r_[False, (d[1:] == -1) & (d[:-1] == 1)]; volok = v >= 1.2 * vavg
sl, ss = fu & volok & gl, fd & volok & gs
rows = []; i = 0; open_sig = None
while i < n - 1:
    side = 1 if sl[i] else (-1 if ss[i] else 0)
    if side and ok[i]:
        r = run_trade(i, side, o, h, l, d, atr14, brk, COST)
        if r:
            rows.append((t[i], side, o[i + 1], 2 * atr14[i], t[r[1]], r[0])); i = r[1]; continue
        open_sig = (t[i], side, o[i + 1] if i + 1 < n else np.nan, 2 * atr14[i]); break      # still open at the end of the data
    i += 1
T = pd.DataFrame(rows, columns=['sig_t', 'side', 'entry', 'risk', 'exit_t', 'R'])
F = T[T.sig_t >= FWD].copy()
if len(F) >= NEED: F = F.iloc[:NEED]            # judged once, on the first 100 forward trades
iso = lambda x: dt.datetime.fromtimestamp(x, dt.timezone.utc).strftime('%Y-%m-%d %H:%M')
os.makedirs(OD, exist_ok=True)
out = F.assign(signal_utc=F.sig_t.map(iso), exit_utc=F.exit_t.map(iso), side=F.side.map({1: 'long', -1: 'short'}))[['signal_utc', 'side', 'entry', 'risk', 'exit_utc', 'R']]
out.round(4).to_csv(f'{OD}/trades.csv', index=False)
m = len(F); mean = F.R.mean() if m else float('nan'); tstat = mean / (F.R.std(ddof=1) / np.sqrt(m)) if m > 2 else float('nan')
L = [f'# TradeIQ trend rule, ETHUSDT 15m — forward record from 2026-12-07 (updated {iso(now)} UTC)', '',
     f'Closed forward trades: {m} of the {NEED} needed. Mean {mean:+.3f} R, t {tstat:+.2f}, win {100 * (F.R > 0).mean() if m else 0:.0f} %, total {F.R.sum() if m else 0:+.1f} R.',
     f'Backtest it must live up to: +0.281 R a trade, 27 % winners (2020-01 → 2026-12, 1,091 trades).',
     f'Open now: {"none" if not open_sig else ("long" if open_sig[1] == 1 else "short") + " from " + iso(open_sig[0]) + " UTC, entry " + format(open_sig[2], ".2f")}.', '']
if m >= NEED:
    rng = np.random.default_rng(20261207); pool = []
    for side, mk in ((1, gl & (d == 1) & ok & (t >= FWD)), (-1, gs & (d == -1) & ok & (t >= FWD))):
        for j in np.flatnonzero(mk):
            r = run_trade(j, side, o, h, l, d, atr14, brk, COST)
            if r: pool.append(r[0])
    p95 = float(np.percentile([rng.choice(pool, m).mean() for _ in range(NDRAW)], 95))
    okv = mean > 0 and tstat >= 2 and mean > p95
    L.append(f'VERDICT: {"PASS" if okv else "FAIL"} — {m} forward trades, mean {mean:+.3f} R, t {tstat:+.2f}, random-entry 95th percentile {p95:+.3f} R. Judged once; do not re-judge on later runs.')
else:
    L.append('VERDICT: RUNNING — nothing is concluded before 100 closed forward trades.')
open(f'{OD}/report.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
print(f'(walk since 2025-06-01: {len(T)} trades, mean {T.R.mean():+.3f} R — not part of the record)')
