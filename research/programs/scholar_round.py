#!/usr/bin/env python3
"""scholar_round.py — 2026-11-02, research/preregistered/2026-11-02_scholar_round.md. Read-only.
Tests S1-S9: gap sign, prior-day sign, RSI-5 dealer-gamma proxy, Amihud illiquidity, Nikkei residual, Tokyo-open hour,
overnight→day reversal base rate, gamma-gated close momentum. Objects: the gap retest / 10:00 pair walk-forward trades and the
NQ 1m cache day session.
usage: scholar_round.py RANK_REPORTS_DIR HISTDATA_DIR"""
import sys, glob, io, zipfile, csv, datetime as dt, collections, math, statistics as st, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; R_, H = sys.argv[1], sys.argv[2]
rng_ = np.random.default_rng(20261102)

# ---------- NQ day session ----------
try:
    import pandas as pd
    a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(dtype=float)
except ImportError:
    a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
rth = (mod >= 570) & (mod < 960)
D = {}          # ymd → dict(open, c10, c1530, c1555, c1600, hi, lo, vol)
idx = collections.defaultdict(list)
for i in np.nonzero(rth)[0]: idx[int(day[i])].append(i)
def px_at(ii, m, col):
    j = [k for k in ii if mod[k] == m]
    return a[j[0], col] if j else np.nan
for d, ii in idx.items():
    if len(ii) < 350: continue
    ii = np.array(ii); ms = mod[ii]
    o = a[ii[np.argmin(ms)], 1]
    def close_before(m):   # close of the last bar starting before minute m
        j = ii[ms < m]; return a[j[np.argmax(ms[ms < m])], 4] if len(j) else np.nan
    D[ymd(d)] = dict(day=d, open=o, c10=close_before(600), c1530=close_before(930), c1555=close_before(955), c1600=close_before(960),
                     hi=a[ii, 2].max(), lo=a[ii, 3].min(), vol=a[ii, 5].sum(), hh=[o] + [close_before(m) for m in range(600, 931, 30)])
SES = sorted(D)
ev = collections.defaultdict(list)
for i in np.nonzero((mod >= 1200) & (mod < 1260))[0]: ev[int(day[i])].append(i)
for k, s in enumerate(SES):
    x = D[s]; x['atr'] = st.mean(D[p]['hi'] - D[p]['lo'] for p in SES[max(0, k - 14):k]) if k >= 14 else np.nan
    x['prev'] = SES[k - 1] if k else None
    # prior evening 20:00 → 21:00 ET (calendar day before the session; Sunday evening for Monday)
    e = ev.get(x['day'] - 1, [])
    x['tok'] = (a[max(e, key=lambda i: mod[i]), 4] - a[min(e, key=lambda i: mod[i]), 1]) if len(e) >= 40 else np.nan
    closes = [D[p]['c1600'] for p in SES[max(0, k - 5):k]]
    if k >= 6:
        ch = np.diff([D[p]['c1600'] for p in SES[k - 6:k]]); g = ch[ch > 0].sum() / 5; l = -ch[ch < 0].sum() / 5
        x['rsi5'] = 100.0 if l == 0 else 100 - 100 / (1 + g / l)
    else: x['rsi5'] = np.nan
    if k >= 21:
        am = [abs(D[q]['c1600'] / D[SES[j - 1]]['c1600'] - 1) / max(D[q]['vol'], 1) for j, q in ((j, SES[j]) for j in range(k - 20, k))]
        x['amihud_hi'] = am[-1] > st.median(am[:-1])
    else: x['amihud_hi'] = None
    p = x['prev']
    x['gap'] = (x['open'] - D[p]['c1600']) / x['atr'] if p and x['atr'] else np.nan
    x['prevsign'] = np.sign(D[p]['c1600'] - D[p]['open']) if p else 0
    x['us_cc'] = (D[p]['c1600'] - D[SES[k - 2]]['c1600']) / x['atr'] if k >= 2 and x['atr'] else np.nan   # prior US close-to-close, ATR units
# VIX prior close
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    m, dd, y = r['DATE'].split('/'); VIX[int(f'{y}{m}{dd}')] = float(r['CLOSE'])
vk = sorted(VIX)
import bisect
def vix_prior(s):
    i = bisect.bisect_left(vk, s); return VIX[vk[i - 1]] if i else np.nan
for s in SES: D[s]['vix'] = vix_prior(s)

# ---------- Nikkei (HistData JPXJPY, NY local clock) ----------
def load(ins):
    days = collections.defaultdict(dict)
    for f in sorted(glob.glob(f'{H}/{ins}_*.zip')):
        with zipfile.ZipFile(f) as z:
            for nm in z.namelist():
                if not nm.endswith('.csv'): continue
                for ln in io.TextIOWrapper(z.open(nm)):
                    q = ln.strip().split(';')
                    if len(q) < 5: continue
                    tt = dt.datetime.strptime(q[0], '%Y%m%d %H%M%S')
                    days[int(tt.strftime('%Y%m%d'))][tt.hour * 60 + tt.minute] = (float(q[1]), float(q[2]), float(q[3]), float(q[4]))
    return days
NKd = load('jpxjpy'); NK = {}; nd = sorted(NKd)
for i, d in enumerate(nd[:-1]):
    d2 = nd[i + 1]
    if (dt.datetime.strptime(str(d2), '%Y%m%d') - dt.datetime.strptime(str(d), '%Y%m%d')).days > 3: continue
    e = {m: b for m, b in NKd[d].items() if m >= 1200}; mo = {m: b for m, b in NKd[d2].items() if m <= 130}
    if len(e) < 150 or len(mo) < 60: continue
    o = e[min(e)][0]; c = mo[max(mo)][3]; allb = list(e.values()) + list(mo.values())
    NK[d2] = (o, c, max(b[1] for b in allb) - min(b[2] for b in allb))
nk_dates = sorted(NK); NKf = {}
for i, d in enumerate(nk_dates):
    if i < 14: continue
    atr = st.mean(NK[x][2] for x in nk_dates[i - 14:i]); NKf[d] = (NK[d][1] - NK[d][0]) / atr if atr > 0 else np.nan
# residual: NKf[d] = β · us_cc[d] + ε, β from the prior 250 Nikkei dates (no intercept)
NKres = {}
nk2 = [d for d in nk_dates if d in NKf and d in D and not np.isnan(D[d]['us_cc'])]
for i, d in enumerate(nk2):
    if i < 250: continue
    w = nk2[i - 250:i]; x = np.array([D[q]['us_cc'] for q in w]); y = np.array([NKf[q] for q in w])
    beta = float(x @ y / (x @ x)) if x @ x > 0 else 0.0
    NKres[d] = (NKf[d] - beta * D[d]['us_cc'], beta)

# ---------- helpers ----------
def tstat(v):
    v = np.asarray(v, float); v = v[~np.isnan(v)]
    return v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 and v.std(ddof=1) > 0 else float('nan')
def welch(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or len(y) < 3: return float('nan')
    return (x.mean() - y.mean()) / math.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
def cell(v):
    v = np.asarray(v, float); return f'n{len(v):4d} {v.mean():+.3f}R {100 * (v > 0).mean():3.0f}%' if len(v) else 'n   0      —'
def load_trades(name):
    return [(int(r['date']), int(r['dir']), float(r['net_pts']) / float(r['stop_pts'])) for r in csv.DictReader(open(f'{R_}/{name}.wf_trades.csv')) if int(r['date']) >= 20110101]
TR = {k: load_trades(k) for k in ('gap_retest', 'pdm_mom', 'pdm_gap')}
FIT = lambda d: d <= 20241231
def split(trades, f, labels):
    """f(date, dir) → label or None (skip). Prints cells per label and period + Welch t between the first two labels (fit)."""
    out = {}
    for per, sel in (('2011-24', FIT), ('2025-26', lambda d: d > 20241231)):
        cells = {L: [r for d, di, r in trades if sel(d) and f(d, di) == L] for L in labels}
        out[per] = cells
        print(f'    {per}: ' + '   '.join(f'{L:>9} {cell(v)}' for L, v in cells.items()))
    a_, b_ = out['2011-24'][labels[0]], out['2011-24'][labels[1]]
    print(f'    Welch t ({labels[0]} − {labels[1]}, 2011-24) = {welch(a_, b_):+.2f}')

print(f'sessions {SES[0]} → {SES[-1]} ({len(SES)}); Nikkei dates {len(NKf)} (residual {len(NKres)}); trades gap retest {len(TR["gap_retest"])}, 10:00 mom {len(TR["pdm_mom"])}, 10:00 gap {len(TR["pdm_gap"])}')

print('\nS1 — gap sign (gap retest: long = up-gap day, short = down-gap day)')
split(TR['gap_retest'], lambda d, di: 'long' if di > 0 else 'short', ['long', 'short'])

print('\nS2 — prior-day sign × gap (gap retest): rebound = gap against the prior RTH day, news = gap with it')
def s2(d, di):
    x = D.get(d)
    if not x or x['prevsign'] == 0: return None
    return 'news' if x['prevsign'] == di else 'rebound'
for k in ('gap_retest', 'pdm_gap'):
    print(f'  {k}:'); split(TR[k], s2, ['news', 'rebound'])

print('\nS3 — dealer-gamma proxy: RSI-5 of RTH closes at the prior close (< 50 = recent declines = presumed short gamma)')
def s3(d, di):
    x = D.get(d)
    if not x or np.isnan(x['rsi5']): return None
    return 'rsi<50' if x['rsi5'] < 50 else 'rsi>=50'
for k in TR:
    print(f'  {k}:'); split(TR[k], s3, ['rsi<50', 'rsi>=50'])

print('\nS4 — illiquidity: prior-day Amihud (|RTH return| / RTH volume) above its trailing 20-day median')
def s4(d, di):
    x = D.get(d)
    if not x or x['amihud_hi'] is None: return None
    return 'illiq' if x['amihud_hi'] else 'liquid'
for k in TR:
    print(f'  {k}:'); split(TR[k], s4, ['illiq', 'liquid'])

print('\nS5 — Nikkei residual vs raw (gap retest; |x| < 0.3 ATR = flat; residual = Nikkei session − β·prior US close-to-close, β rolling 250 d)')
def gate(val, di, thr=0.3):
    if val is None or np.isnan(val): return None
    if abs(val) < thr: return 'flat'
    return 'agree' if np.sign(val) == di else 'disagree'
print('  raw (same days as the residual is defined):')
split([(d, di, r) for d, di, r in TR['gap_retest'] if d in NKres], lambda d, di: gate(NKf.get(d), di), ['agree', 'disagree', 'flat'])
print('  residual, |res| ≥ 0.3:')
split([(d, di, r) for d, di, r in TR['gap_retest'] if d in NKres], lambda d, di: gate(NKres[d][0], di), ['agree', 'disagree', 'flat'])
print('  residual, any size:')
split([(d, di, r) for d, di, r in TR['gap_retest'] if d in NKres], lambda d, di: gate(NKres[d][0], di, 0.0), ['agree', 'disagree', 'flat'])
betas = [NKres[d][1] for d in NKres]; print(f'    β (Nikkei on prior US close-to-close, ATR units): median {st.median(betas):.2f}, range {min(betas):.2f}..{max(betas):.2f}')
print('  raw Nikkei agree, split by whether the US day before was with (echo) or against the Nikkei sign:')
def s5c(d, di):
    v = NKf.get(d); x = D.get(d)
    if v is None or np.isnan(v) or abs(v) < 0.3 or np.sign(v) != di or not x or np.isnan(x['us_cc']): return None
    return 'echo' if np.sign(x['us_cc']) == np.sign(v) else 'own'
split(TR['gap_retest'], s5c, ['echo', 'own'])

print('\nS6 — Tokyo-open hour: NQ 20:00→21:00 ET of the prior evening (|move| < 0.1 ATR = flat), same days as the Nikkei raw gate')
def s6(d, di):
    x = D.get(d)
    if not x or np.isnan(x['tok']) or not x['atr']: return None
    return gate(x['tok'] / x['atr'], di, 0.1)
both = [(d, di, r) for d, di, r in TR['gap_retest'] if d in NKf and d in D and not np.isnan(D[d]['tok'])]
print('  Tokyo hour:'); split(both, s6, ['agree', 'disagree', 'flat'])
print('  Nikkei raw on the same days:'); split(both, lambda d, di: gate(NKf.get(d), di), ['agree', 'disagree', 'flat'])
print('  Tokyo-hour agree AND Nikkei agree vs Nikkei agree alone:')
def s6b(d, di):
    n = gate(NKf.get(d), di); tk = s6(d, di)
    if n != 'agree': return None
    return 'both' if tk == 'agree' else 'nk_only'
split(both, s6b, ['both', 'nk_only'])

def eras(vals, label):
    """vals: list of (ymd, pts). Prints 2010-18 / 2019-24 / 2025-26 means and t over 2010-24."""
    E = {'2010-18': [p for d, p in vals if d <= 20181231], '2019-24': [p for d, p in vals if 20190101 <= d <= 20241231], '2025-26': [p for d, p in vals if d >= 20250101]}
    fit = [p for d, p in vals if d <= 20241231]
    print(f'  {label:44} ' + ' '.join(f'{k} n{len(v):4d} {st.mean(v) if v else float("nan"):+6.1f}' for k, v in E.items()) + f' | 2010-24 t {tstat(fit):+.2f}')
    return fit

print('\nS7 — overnight gap → day-session REVERSAL base rate (fade the gap, pts after 1-pt cost; gap in ATR units)')
for hold, col in (('→ 15:55', 'c1555'), ('→ 10:00', 'c10')):
    for lo, hi in ((0.1, 0.3), (0.3, 0.6), (0.6, 99)):
        for side, nm in ((1, 'up'), (-1, 'down')):
            vals = [(s, -side * (D[s][col] - D[s]['open']) - 1.0) for s in SES if not np.isnan(D[s]['gap']) and lo <= abs(D[s]['gap']) < hi and np.sign(D[s]['gap']) == side and not np.isnan(D[s][col])]
            eras(vals, f'fade {nm}-gap {lo}-{hi if hi < 99 else "∞"} ATR {hold}')

print('\nS8 — gamma-gated close momentum: side = sign(prior 16:00 close → 10:00), hold 15:30 → 15:55 (pts after 1-pt cost)')
def s8_vals(cond, long_only=False):
    out = []
    for s in SES:
        x = D[s]; p = x['prev']
        if not p or any(np.isnan(x[c]) for c in ('c10', 'c1530', 'c1555')): continue
        side = np.sign(x['c10'] - D[p]['c1600'])
        if side == 0 or (long_only and side < 0) or not cond(x): continue
        out.append((s, side * (x['c1555'] - x['c1530']) - 1.0))
    return out
def control(vals, draws=500):
    """random-direction twin: shuffle the side per day; share of draws whose mean is below the real mean (2010-24)."""
    fit = np.array([p for d, p in vals if d <= 20241231]); gross = fit + 1.0
    sims = [(gross * rng_.choice([-1, 1], len(gross)) - 1.0).mean() for _ in range(draws)]
    return 100.0 * np.mean([m < fit.mean() for m in sims])
conds = (('all days', lambda x: True), ('RSI5 < 50', lambda x: x['rsi5'] < 50), ('VIX ≥ 20', lambda x: x['vix'] >= 20),
         ('RSI5 < 50 and VIX ≥ 20', lambda x: x['rsi5'] < 50 and x['vix'] >= 20), ('|gap| ≥ 0.3 ATR', lambda x: abs(x['gap']) >= 0.3))
for nm, c in conds:
    v = s8_vals(c); eras(v, nm); print(f'      random-direction control (2010-24): {control(v):.0f} % of twins below the real mean')
print('\nS9 — S8 long side only (first-half-hour return positive)')
for nm, c in conds:
    v = s8_vals(c, True); eras(v, nm + ' (long only)'); print(f'      random-direction control (2010-24): {control(v):.0f} %')

print('\nS10 — VIX-spike next-day premium, day-session share only: VIX_t − EWMA(0.3) ≥ cutoff → long NEXT session 09:30→15:55 (pts after cost)')
mu = None; vprev = None; spike = {}   # ymd of the signal day → excess
for s_ in vk:
    v = VIX[s_]
    if mu is not None: spike[s_] = v - mu
    mu = v if mu is None else 0.3 * mu + 0.7 * v
def s10_vals(cut):
    out = []
    for k_, s_ in enumerate(SES):
        p = SES[k_ - 1] if k_ else None
        if not p: continue
        # signal day = the last VIX date strictly before the session (the prior trading day's close)
        i = bisect.bisect_left(vk, s_); sd = vk[i - 1] if i else None
        if sd is None or sd not in spike or spike[sd] < cut: continue
        x = D[s_]
        if np.isnan(x['c1555']): continue
        out.append((s_, (x['c1555'] - x['open']) - 1.0))
    return out
for cut in (2.0, 3.0, 4.0):
    v = s10_vals(cut); fit = eras(v, f'VIX spike ≥ {cut} → next-day long'); print(f'      random-direction control (2010-24): {control(v):.0f} %')
    # overlap with the known weak-day × VIX ≥ 20 family: weak = prior day IBS ≤ 0.3
    ov = [s_ for s_, _ in v if D[s_]['prev'] and (D[D[s_]['prev']]['hi'] - D[D[s_]['prev']]['lo']) > 0 and (D[D[s_]['prev']]['c1600'] - D[D[s_]['prev']]['lo']) / (D[D[s_]['prev']]['hi'] - D[D[s_]['prev']]['lo']) <= 0.3 and D[s_]['vix'] >= 20]
    print(f'      {len(ov)} of {len(v)} signal days are also weak-close × VIX ≥ 20 days')
    rest = [(s_, pp) for s_, pp in v if s_ not in set(ov)]; eras(rest, f'   … excluding those')

print('\nS11 — daily index reversal, day-session share: MAC(5) = 4r1+3r2+2r3+r4 of RTH-close returns; trade AGAINST its sign 09:30→15:55')
def s11_vals(side_filter=None, sizer=None):
    out = []
    for k_, s_ in enumerate(SES):
        if k_ < 6: continue
        cl = [D[q]['c1600'] for q in SES[k_ - 5:k_]]; r = np.diff(cl) / cl[:-1]   # r[3] = r1 (most recent)
        mac = 4 * r[3] + 3 * r[2] + 2 * r[1] + r[0]
        if mac == 0: continue
        side = -np.sign(mac)
        if side_filter and side != side_filter: continue
        if sizer and not sizer(mac): continue
        x = D[s_]
        if np.isnan(x['c1555']): continue
        out.append((s_, side * (x['c1555'] - x['open']) - 1.0))
    return out
for nm, sf, sz in (('both sides', None, None), ('long after down-weeks', 1, None), ('SHORT after up-weeks', -1, None),
                   ('both, |MAC| ≥ 2 % (strong weeks)', None, lambda m: abs(m) >= 0.02), ('SHORT, MAC ≥ 2 %', -1, lambda m: abs(m) >= 0.02)):
    v = s11_vals(sf, sz); eras(v, nm); print(f'      random-direction control (2010-24): {control(v):.0f} %')
print('  lag-1 only (Hu-Jin-Wang asymmetry): fade yesterday, split by yesterday\'s sign')
def s11b(sign_prev):
    out = []
    for k_, s_ in enumerate(SES):
        if k_ < 2: continue
        r1 = D[SES[k_ - 1]]['c1600'] / D[SES[k_ - 2]]['c1600'] - 1
        if np.sign(r1) != sign_prev: continue
        x = D[s_]
        if np.isnan(x['c1555']): continue
        out.append((s_, -sign_prev * (x['c1555'] - x['open']) - 1.0))
    return out
for sp, nm in ((-1, 'long after a DOWN day'), (1, 'short after an UP day')):
    v = s11b(sp); eras(v, nm); print(f'      random-direction control (2010-24): {control(v):.0f} %')

print('\nS12 — same-half-hour periodicity: sign of half-hour k one day ago (lag 1) / mean of 1-5 days ago (lag 1-5) → trade half-hour k today (pts after cost)')
HH = [s_ for s_ in SES if D[s_]['hh'] and not any(np.isnan(v) for v in D[s_]['hh'])]
for lag_nm, L in (('lag 1', 1), ('lag 1-5', 5)):
    print(f'  {lag_nm}:')
    for k in range(12):
        vals = []
        for i in range(L, len(HH)):
            s_ = HH[i]; past = [D[HH[i - j]]['hh'][k + 1] - D[HH[i - j]]['hh'][k] for j in range(1, L + 1)]
            side = np.sign(sum(past))
            if side == 0: continue
            vals.append((s_, side * (D[s_]['hh'][k + 1] - D[s_]['hh'][k]) - 1.0))
        eras(vals, f'half-hour {570 + 30 * k:04d}: {9 + (570 + 30 * k - 540) // 60:02d}:{(570 + 30 * k) % 60:02d} → +30')
