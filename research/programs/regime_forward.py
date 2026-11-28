#!/usr/bin/env python3
"""regime_forward.py — research/preregistered/2026-11-28_regime_forward.md. Read-only on trading; writes data/regime_forward/ only.
Forward record of the morning regime (VIX, VIX9D, VIX3M at the prior close; dealer gamma NET from NQ options known at 09:00 ET) for every
session from 2026-11-06 (the day after the frozen trade lists end), joined with the refreshed trade lists in a report.
  regime_forward.py record   — append every completed session not yet recorded (timer regime-forward, Tue-Sat 01:00 ET)
  regime_forward.py report   — data/regime_forward/report.md: flags / hold / cascade / weak-day long, kept vs rest per regime"""
import os, sys, json, glob, io, subprocess, calendar, datetime as dtm, numpy as np, pandas as pd
from scipy.special import ndtr
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTD = f'{ROOT}/data/regime_forward'; REC = f'{OUTD}/regime.csv'; NETH = f'{OUTD}/net_history.csv'; REP = f'{OUTD}/report.md'
DB = '/media/theone/381C48C51C48803C/databento_20261110'; LIVE = f'{DB}/edge_lab_live'; OPT = f'{DB}/opt_daily'
FORWARD_FROM = 20261106
os.makedirs(OUTD, exist_ok=True)

def sessions():
    """completed RTH sessions (≥ 350 bars) with the prior RTH close, from the refreshed cache"""
    B = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
    t = pd.to_datetime(B.t, unit='s'); B['d'] = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute
    B = B[(B.m >= 570) & (B.m <= 959) & (t.dt.weekday < 5)]; g = B.groupby('d')
    S = pd.DataFrame({"n": g.size(), "c": g.c.last()}); S = S[S.n >= 200]; S['pc'] = S.c.shift(1); return S   # half days (early close) included

# ---------- dealer gamma NET (the measure of research/programs/dealer_gamma_trades.py, unchanged) ----------
def third_friday(y, m):
    c = calendar.monthcalendar(y, m); return dtm.date(y, m, [w[4] for w in c if w[4]][2])
def front_code(day):
    y, m = day.year, day.month
    while True:
        if m in (3, 6, 9, 12) and third_friday(y, m) >= day: return 'NQ' + {3: 'H', 6: 'M', 9: 'U', 12: 'Z'}[m] + str(y % 10)
        m += 1
        if m > 12: m = 1; y += 1
def b76(F, K, T, s, call):
    v = s * np.sqrt(T); d1 = np.log(F / K) / v + v / 2; d2 = d1 - v
    return np.where(call, F * ndtr(d1) - K * ndtr(d2), K * ndtr(-d2) - F * ndtr(-d1))
def implied(F, K, T, price, call):
    lo = np.full(len(K), 0.01); hi = np.full(len(K), 3.0)
    ok = (price >= np.where(call, np.maximum(F - K, 0), np.maximum(K - F, 0)) + 0.25) & (b76(F, K, T, lo, call) <= price) & (b76(F, K, T, hi, call) >= price)
    for _ in range(50):
        mid = (lo + hi) / 2; up = b76(F, K, T, mid, call) < price; lo = np.where(up, mid, lo); hi = np.where(up, hi, mid)
    return np.where(ok, (lo + hi) / 2, np.nan)
def net_of_day(Kd, x, F):
    x = x[(x.und == front_code(Kd.date())) & (x.exp > Kd + pd.Timedelta(hours=9.5))]
    if len(x) < 20 or not (F > 0): return np.nan
    call = (x.cls.values == 'C'); K_ = x.strike.values.astype(float); oi = x.oi.values.astype(float)
    T = np.maximum((x.exp - (Kd + pd.Timedelta(hours=9))).dt.total_seconds().values / 86400, 0.5) / 365
    iv = implied(F, K_, T, x.settle.values.astype(float), call); gd = ~np.isnan(iv)
    if gd.sum() < 20: return np.nan
    v = iv[gd] * np.sqrt(T[gd]); d1 = np.log(F / K_[gd]) / v + v / 2; gam = np.exp(-d1 ** 2 / 2) / np.sqrt(2 * np.pi) / (F * v) * oi[gd]
    cg, pg = gam[call[gd]].sum(), gam[~call[gd]].sum(); return (cg - pg) / (cg + pg) if cg + pg > 0 else np.nan
def update_net_history(S):
    """NET per session date from every opt_daily month not yet in net_history.csv (the last cached month is redone)"""
    H = pd.read_csv(NETH) if os.path.exists(NETH) else pd.DataFrame(columns=['d', 'net'])
    done = set(H.d.astype(int) // 100) if len(H) else set(); files = sorted(glob.glob(f'{OPT}/*.csv.zst'))
    last = max(done) if done else 0; rows = []
    for f in files:
        ym = int(os.path.basename(f)[:6])
        if ym < last: continue
        raw = subprocess.run(['zstd', '-dc', f], capture_output=True, check=True).stdout
        x = pd.read_csv(io.BytesIO(raw), dtype={'und': str}); x = x[(x.oi > 0) & (x.settle > 0) & (x.strike > 0)]
        x = x.drop_duplicates(['K', 'cls', 'strike', 'exp', 'und'], keep='last'); x['exp'] = pd.to_datetime(x.exp.str.slice(0, 19))
        for K, y in x.groupby('K'):
            d = int(K.replace('-', ''))
            if d in S.index: rows.append((d, net_of_day(pd.Timestamp(K), y, S.at[d, 'pc'])))
    if rows:
        N = pd.DataFrame(rows, columns=["d", "net"]); H = pd.concat([x for x in (H[H.d.astype(int) // 100 < last], N) if len(x)]).drop_duplicates('d', keep='last').sort_values('d')
        H.to_csv(NETH, index=False)
    return H.set_index(H.d.astype(int)).net.astype(float)

# ---------- VIX family at the prior close ----------
def cboe(name):
    v = pd.read_csv(f'{ROOT}/data/regime/{name}_History.csv'); return pd.Series(v.CLOSE.values, index=pd.to_datetime(v.DATE, format='%m/%d/%Y')).astype(float).sort_index()
def prior(series, day):
    i = series.index.searchsorted(day, side='left') - 1
    if i < 0 or (day - series.index[i]).days > 5: return np.nan, None
    return float(series.iloc[i]), series.index[i]
def roll_cut(values_before, q):
    w = np.asarray([v for v in values_before[-250:] if np.isfinite(v)]); return np.quantile(w, q) if len(w) >= 120 else np.nan

def record():
    S = sessions(); NET = update_net_history(S); vix, v9, v3 = cboe('VIX'), cboe('VIX9D'), cboe('VIX3M')
    R = pd.read_csv(REC) if os.path.exists(REC) else pd.DataFrame()
    have = set(R.day.astype(int)) if len(R) else set(); new = []
    days = list(S.index)
    for d in days:
        if d < FORWARD_FROM or d in have: continue
        D = pd.Timestamp(str(d)); vx, vd = prior(vix, D); n9, _ = prior(v9, D); n3, _ = prior(v3, D); vxp, _ = prior(vix, vd) if vd is not None else (np.nan, None)
        hist9 = [prior(v9, pd.Timestamp(str(x)))[0] for x in days if x < d][-250:]
        nh = [NET.get(x, np.nan) for x in days if x < d][-250:]; net = NET.get(d, np.nan)
        c9 = roll_cut(hist9, 2 / 3); cg = roll_cut(nh, 1 / 3)
        new.append(dict(day=d, recorded_at=dtm.datetime.now().isoformat(timespec='seconds'), backfill=int(d < 20261127),
                        vix_prev=vx, vix9d_prev=n9, vix3m_prev=n3, vix_chg=(vx / vxp - 1) if vxp == vxp and vxp else np.nan,
                        v9_top3=int(n9 > c9) if np.isfinite(n9) and np.isfinite(c9) else '', backward=int(vx > n3) if np.isfinite(vx) and np.isfinite(n3) else '',
                        vix_ge20=int(vx >= 20) if np.isfinite(vx) else '', vix_fell3=int(vx / vxp - 1 <= -0.03) if vxp == vxp and vxp else '',
                        gamma_net=net, short_gamma=int(net <= cg) if np.isfinite(net) and np.isfinite(cg) else ''))
    if new:
        R = pd.concat([R, pd.DataFrame(new)], ignore_index=True); R.to_csv(REC, index=False)
    print(f'regime_forward record: {len(new)} new session(s); {len(R)} recorded; gamma known for {int(pd.to_numeric(R.short_gamma, errors="coerce").notna().sum())}')

def report():
    R = pd.read_csv(REC); R = R.set_index(R.day.astype(int))
    NG = f'{OUTD}/nasdaq_gamma.csv'                                 # amendment 1: QQQ + NDX dealer gamma (nasdaq_gamma.py), absolute sign rule
    if os.path.exists(NG):
        N = pd.read_csv(NG, dtype={'session': str}); N = N.set_index(N.session.astype(int))[['short_gamma', 'gex_d35']].rename(columns={'short_gamma': 'nd_short_gamma'})
        R = R.join(N, how='left')
    else: R['nd_short_gamma'] = np.nan
    F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
    F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    def wf(n): T = pd.read_csv(f'{LIVE}/reports/{n}.wf_trades.csv'); T = T[T.date >= FORWARD_FROM]; return T
    LISTS = {'FLAGS': pd.DataFrame({'d': F.date.astype(int), 'R': (F.pts - 0.25) / (F.entry - F.stop).abs()})}
    for nm, f in (('HOLD', 'hold_m1_1000'), ('CASC', 'so_cascade__full')):
        T = wf(f); T = T[T.stop_pts > 0]; LISTS[nm] = pd.DataFrame({'d': T.date.astype(int), 'R': (T.gross_pts - 0.25) / T.stop_pts})
    T = wf('weak_day_long__full'); T = T[T.atr > 0]; LISTS['WEAK (ATR)'] = pd.DataFrame({'d': T.date.astype(int), 'R': (T.gross_pts - 0.25) / T.atr})
    REG = [('nd_short_gamma', 'N short gamma, QQQ + NDX options (35 days, < 0)'), ('short_gamma', 'G short dealer gamma (NQ futures options)'), ('v9_top3', 'V1 VIX9D in its top third'), ('backward', 'V2 VIX above VIX3M'),
           ('vix_fell3', 'V3 VIX fell ≥ 3 % the day before'), ('vix_ge20', 'V4 VIX ≥ 20')]
    out = [f'# Regime forward record — {dtm.date.today()}', '', f'Sessions recorded {len(R)} ({R.index.min()} → {R.index.max()}); backfilled before 2026-11-27: {int(R['backfill'].sum())}. '
           'Pre-registration: research/preregistered/2026-11-28_regime_forward.md (judged once, see there; until then this page is a count, not a result).', '']
    J = {'made': str(dtm.date.today()), 'sessions': len(R), 'first': int(R.index.min()), 'last': int(R.index.max()), 'lists': {}}   # report.json: the /flags regime card
    for nm, T in LISTS.items():
        X = T[T.d >= FORWARD_FROM].join(R, on='d'); J['lists'][nm] = {'n': len(X), 'r': round(float(X.R.mean()), 3) if len(X) else None, 'regimes': []}; out.append(f'## {nm}: {len(X)} forward trades, {X.R.mean():+.3f} R a trade' if len(X) else f'## {nm}: no forward trades yet')
        out.append('| regime | on: n, R | off: n, R | unknown |'); out.append('|---|---|---|---|')
        for col, lab in REG:
            v = pd.to_numeric(X[col], errors='coerce') if len(X) else pd.Series(dtype=float); on, off = X[v == 1], X[v == 0]
            f_ = lambda Y: f'{len(Y)}, {Y.R.mean():+.3f}' if len(Y) else '0, –'
            out.append(f'| {lab} | {f_(on)} | {f_(off)} | {int(v.isna().sum())} |')
            g_ = lambda Y: round(float(Y.R.mean()), 3) if len(Y) else None
            J['lists'][nm]['regimes'].append({'key': col, 'label': lab, 'on_n': len(on), 'on_r': g_(on), 'off_n': len(off), 'off_r': g_(off), 'unknown': int(v.isna().sum())})
        out.append('')
    open(REP, 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
    json.dump(J, open(f'{OUTD}/report.json', 'w'), indent=1)

if __name__ == '__main__':
    {'record': record, 'report': report}[sys.argv[1] if len(sys.argv) > 1 else 'record']()
