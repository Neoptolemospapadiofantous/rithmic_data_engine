#!/usr/bin/env python3
"""tradeiq_three_tools.py — research/preregistered/2026-12-06_tradeiq_three_tools.md. Read-only research.
EMA 13/34 + daily EMA 50 gate, ATR trailing-line flip with volume >= 1.2x as the entry, 2 ATR stop, exit on the line flipping back.
NQ / ES / BTCUSDT / ETHUSDT from Postgres bars_1m, 15m / 1h / 4h. → out/tradeiq_three_tools.txt"""
import calendar, datetime as dt, os, sys
import numpy as np, pandas as pd, psycopg2

ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/tradeiq_three_tools.txt'
CACHE = os.environ.get('TIQ_CACHE', '/tmp/claude-1000/s/388297444479/scratchpad/tiq')
MARKETS = {'NQ': ('fut', 0.25), 'ES': ('fut', 0.10), 'BTCUSDT': ('cry', 10e-4), 'ETHUSDT': ('cry', 10e-4)}
TFS = {'15m': 1, '1h': 4, '4h': 16}          # in 15-minute bars
WARM, NDRAW, POOL = 60, 500, 20000
rng = np.random.default_rng(20261206)


def env():
    e = {}
    for ln in open(f'{ROOT}/.env'):
        if '=' in ln and not ln.lstrip().startswith('#'):
            k, v = ln.rstrip('\n').split('=', 1); e[k.strip()] = v.strip().strip('"').strip("'")
    return e


def load15(sym):
    os.makedirs(CACHE, exist_ok=True)
    f = f'{CACHE}/{sym}_15m.pkl'
    if os.path.exists(f):
        return pd.read_pickle(f)
    e = env()
    con = psycopg2.connect(host=e.get('PG_HOST', 'localhost'), user=e.get('PG_USER', 'rithmic_user'), dbname=e.get('PG_DB', 'rithmic'),
                           password=e.get('PG_PASSWORD', ''))
    con.set_session(readonly=True)
    q = """select floor(extract(epoch from minute)/900)::bigint*900 t, (array_agg(open order by minute))[1], max(high), min(low),
                  (array_agg(close order by minute desc))[1], sum(volume)
           from bars_1m where symbol=%s group by 1 order by 1"""
    d = pd.read_sql(q, con, params=(sym,)); con.close()
    d.columns = ['t', 'o', 'h', 'l', 'c', 'v']
    d.to_pickle(f)
    return d


def roll_epochs():
    out = []
    for y in range(2010, 2027):
        for m in (3, 6, 9, 12):
            fr = [d for d in calendar.Calendar().itermonthdates(y, m) if d.month == m and d.weekday() == 4][2]
            out.append(pd.Timestamp(dt.datetime(fr.year, fr.month, fr.day, 9, 30), tz='America/New_York').timestamp())
    return np.array(out)


def build(d15, kind, k):
    """Resample 15m bars to k x 15m, anchored on the trading day; return bars + previous-day gate."""
    ts = pd.to_datetime(d15.t, unit='s', utc=True)
    if kind == 'fut':
        loc = ts.dt.tz_convert('America/New_York') + pd.Timedelta(hours=6)     # day runs 18:00 -> 17:00 ET
    else:
        loc = ts
    day = loc.dt.normalize().dt.tz_localize(None)
    slot = ((loc.dt.hour * 60 + loc.dt.minute) // (15 * k)).astype(int)
    g = d15.assign(day=day.values, slot=slot.values).groupby(['day', 'slot'], sort=True)
    b = g.agg(t=('t', 'first'), o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), v=('v', 'sum')).reset_index()
    dd = d15.assign(day=day.values).groupby('day', sort=True).agg(c=('c', 'last'))
    dd['ema'] = dd.c.ewm(span=50, adjust=False).mean()
    dd['n'] = np.arange(len(dd))
    up = ((dd.c > dd.ema) & (dd.n >= 50)).shift(1, fill_value=False)
    dn = ((dd.c < dd.ema) & (dd.n >= 50)).shift(1, fill_value=False)
    b['dup'] = b.day.map(up).values.astype(bool); b['ddn'] = b.day.map(dn).values.astype(bool)
    return b


def wilder(tr, n):
    a = np.full(len(tr), np.nan); a[n - 1] = tr[:n].mean()
    for i in range(n, len(tr)):
        a[i] = (a[i - 1] * (n - 1) + tr[i]) / n
    return a


def trail_dir(h, l, c, atr, mult):
    n = len(c); d = np.zeros(n, dtype=np.int8); ub = np.nan; lb = np.nan; cur = 1
    for i in range(n):
        if np.isnan(atr[i]):
            continue
        mid = (h[i] + l[i]) / 2; u = mid + mult * atr[i]; lo = mid - mult * atr[i]
        if np.isnan(ub):
            ub, lb = u, lo
        else:
            ub = u if (u < ub or c[i - 1] > ub) else ub
            lb = lo if (lo > lb or c[i - 1] < lb) else lb
            if cur == 1 and c[i] < lb: cur = -1
            elif cur == -1 and c[i] > ub: cur = 1
        d[i] = cur
    return d


def run_trade(i, side, o, h, l, d, atr14, brk_after, cost_pts):
    """Signal at bar i (close), entry next open. Returns (R, exit index) or None when dropped."""
    n = len(o); j = i + 1
    if j >= n: return None
    risk = 2 * atr14[i]
    if not risk > 0: return None
    ent = o[j]; stop = ent - side * risk
    while j < n:
        if brk_after[j] and j > i + 1: return None             # a break inside the trade
        if side == 1 and l[j] <= stop:
            px = min(o[j], stop); break
        if side == -1 and h[j] >= stop:
            px = max(o[j], stop); break
        if d[j] == -side:
            if j + 1 >= n or brk_after[j + 1]: return None
            px = o[j + 1]; j += 1; break
        j += 1
    else:
        return None
    c = cost_pts if cost_pts >= 0.01 else cost_pts * ent        # bps for crypto
    return (side * (px - ent) - c) / risk, j


def cell(sym, tf, b, kind, cost, mult):
    t, o, h, l, c, v = (b[x].values.astype(float) for x in 'tohlcv')
    n = len(c)
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr10, atr14 = wilder(tr, 10), wilder(tr, 14)
    e13 = pd.Series(c).ewm(span=13, adjust=False).mean().values; e34 = pd.Series(c).ewm(span=34, adjust=False).mean().values
    vavg = pd.Series(v).rolling(20).mean().shift(1).values
    d = trail_dir(h, l, c, atr10, mult)
    brk = np.zeros(n, bool); brk[1:] = np.diff(t) > 4 * 86400
    if kind == 'fut':
        for r in roll_epochs():
            k = np.searchsorted(t, r)
            if 0 < k < n: brk[k] = True
    since = np.full(n, 10 ** 9); last = -10 ** 9
    for i in range(n):
        if brk[i] or i == 0: last = i
        since[i] = i - last
    ok = since >= WARM
    gl = (e13 > e34) & b.dup.values; gs = (e13 < e34) & b.ddn.values
    flip_up = np.r_[False, (d[1:] == 1) & (d[:-1] == -1)]; flip_dn = np.r_[False, (d[1:] == -1) & (d[:-1] == 1)]
    volok = v >= 1.2 * vavg
    year = pd.to_datetime(t, unit='s').year.values

    def walk(sig_l, sig_s):
        res = []; i = 0
        while i < n - 1:
            side = 1 if sig_l[i] else (-1 if sig_s[i] else 0)
            if side and ok[i]:
                r = run_trade(i, side, o, h, l, d, atr14, brk, cost)
                if r:
                    res.append((year[i], side, r[0])); i = r[1]; continue
            i += 1
        return pd.DataFrame(res, columns=['y', 's', 'R'])

    strong = walk(flip_up & volok & gl, flip_dn & volok & gs)
    plain = walk(flip_up, flip_dn)
    # twin pool: gate and trailing line already agree, any bar
    pool = []
    for side, m in ((1, gl & (d == 1) & ok), (-1, gs & (d == -1) & ok)):
        idx = np.flatnonzero(m)
        if len(idx) > POOL // 2: idx = rng.choice(idx, POOL // 2, replace=False)
        for i in idx:
            r = run_trade(i, side, o, h, l, d, atr14, brk, cost)
            if r: pool.append((year[i], side, r[0]))
    pool = pd.DataFrame(pool, columns=['y', 's', 'R'])
    return strong, plain, pool, 1 - (gl | gs)[ok].mean()


def twin95(strong, pool):
    grp = {k: g.R.values for k, g in pool.groupby(['y', 's'])}
    need = strong.groupby(['y', 's']).size()
    means = []
    for _ in range(NDRAW):
        tot = 0.0; cnt = 0
        for k, m in need.items():
            if k in grp and len(grp[k]):
                tot += rng.choice(grp[k], m).sum(); cnt += m
        means.append(tot / cnt if cnt else np.nan)
    return np.nanpercentile(means, 95), np.nanmean(means)


def streak(r):
    best = cur = 0
    for x in r:
        cur = cur + 1 if x <= 0 else 0; best = max(best, cur)
    return best


def main():
    L = ['# TradeIQ "3 tools" trend system — research/preregistered/2026-12-06_tradeiq_three_tools.md', '',
         'Gate EMA 13/34 + previous day vs daily EMA 50; entry = ATR 10 x 3 trailing-line flip with volume >= 1.2 x 20-bar mean; stop 2 x ATR 14 (1 R);',
         'exit when the line flips back. Net of cost (NQ 0.25 pt, ES 0.10 pt, crypto 10 bps). R = net / (2 ATR).', '']
    npass = 0; rows = []; side_rows = []
    for sym, (kind, cost) in MARKETS.items():
        d15 = load15(sym)
        for tf, k in TFS.items():
            b = build(d15, kind, k)
            s, plain, pool, out_share = cell(sym, tf, b, kind, cost, 3.0)
            s2, _, _, _ = cell(sym, tf, b, kind, cost, 2.0)
            n = len(s); m = s.R.mean() if n else np.nan
            tstat = m / (s.R.std(ddof=1) / np.sqrt(n)) if n > 2 else np.nan
            yr = s.groupby('y').R.agg(['size', 'mean', 'sum']); yq = yr[yr['size'] >= 5]
            ypos = (yq['mean'] > 0).mean() if len(yq) else np.nan
            rec = s[s.y >= 2025].R; recm = rec.mean() if len(rec) else np.nan
            p95, pm = twin95(s, pool) if n else (np.nan, np.nan)
            checks = [n >= 100, m > 0 and tstat >= 3, ypos >= 0.70, recm > 0, m > p95]
            ok = all(bool(x) for x in checks); npass += ok
            rows.append(f'{sym:8s} {tf:>3s} | n {n:5d} | mean R {m:+.3f} t {tstat:+.2f} | win {100 * (s.R > 0).mean():4.1f} % | years + {100 * ypos:3.0f} % of {len(yq):2d} | '
                        f'2025-26 {recm:+.3f} (n {len(rec)}) | twin mean {pm:+.3f} p95 {p95:+.3f} | {"PASS" if ok else "FAIL"} '
                        f'[{"".join("Y" if x else "n" for x in checks)}]')
            side_rows.append(f'{sym:8s} {tf:>3s} | stay out {100 * out_share:4.1f} % of bars | best {s.R.max():+.1f} R | longest losing run {streak(s.R.values):2d} | '
                             f'total {s.R.sum():+.1f} R | long {s[s.s == 1].R.mean():+.3f} (n {(s.s == 1).sum()}) short {s[s.s == -1].R.mean():+.3f} (n {(s.s == -1).sum()}) | '
                             f'no gate, no volume: n {len(plain)} mean {plain.R.mean():+.3f} | line x2: n {len(s2)} mean {s2.R.mean():+.3f}')
            side_rows.append('             R by year: ' + ' '.join(f"{int(y)}:{r['sum']:+.0f}" for y, r in yr.iterrows()))
            print(rows[-1], flush=True)
    L += ['## Judged cells (checks in order: trades >= 100, mean R > 0 with t >= 3, 70 % of years positive, 2025-26 positive, beats twin p95)', ''] + rows
    L += ['', '## Printed, not judged', ''] + side_rows
    L += ['', f'VERDICT: {"PASS" if npass else "FAIL"} {npass} of 12 — TradeIQ gate + trailing-line flip + 2 ATR stop, NQ / ES / BTC / ETH on 15m / 1h / 4h']
    open(OUT, 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L[-len(side_rows) - 4:]))


if __name__ == '__main__':
    main()
