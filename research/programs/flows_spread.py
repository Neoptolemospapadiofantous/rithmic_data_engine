#!/usr/bin/env python3
"""flows_spread.py — research/preregistered/2026-11-10_flows_spread.md. Read-only.
T1 index-rebalance close (NOT TESTABLE on the NQ.c.0 / ES.c.0 caches: 0 RTH bars on quarterly expiry Fridays — checked and reported),
T2 VIX expiration Wednesday, T3 NQ vs ES intraday spread (mean reversion vs momentum)."""
import datetime as dt
import numpy as np, pandas as pd
from dateutil.easter import easter

R = '/home/theone/Desktop/rithmic_engine'
OUT = f'{R}/research/programs/out/flows_spread.txt'
rng = np.random.default_rng(11)
L = []
P = lambda *a: (L.append(' '.join(str(x) for x in a)), print(*a))


def sessions(sym):
    d = pd.read_csv(f'{R}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
    m = ((d.t % 86400) // 60).values
    d = d[(m >= 570) & (m <= 959)].copy()
    d['day'] = (d.t // 86400).values; d['k'] = ((d.t % 86400) // 60 - 570).values
    cnt = d.groupby('day').size(); ok = cnt[cnt >= 350].index
    d = d[d.day.isin(ok)]
    days = np.array(sorted(ok))
    idx = {x: i for i, x in enumerate(days)}
    O = np.full((len(days), 390), np.nan); H = O.copy(); Lo = O.copy(); C = O.copy()
    r = d.day.map(idx).values; k = d.k.values
    O[r, k] = d.o.values; H[r, k] = d.h.values; Lo[r, k] = d.l.values; C[r, k] = d.c.values
    C = pd.DataFrame(C).T.ffill().bfill().T.values          # within-session forward fill (missing minutes)
    O = np.where(np.isnan(O), C, O); H = np.where(np.isnan(H), C, H); Lo = np.where(np.isnan(Lo), C, Lo)
    dates = [dt.date(1970, 1, 1) + dt.timedelta(days=int(x)) for x in days]
    return dates, O, H, Lo, C


def tstat(x):
    x = np.asarray(x, float); return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else np.nan


DATA = {s: sessions(s) for s in ('NQ', 'ES')}
COST = {'NQ': 0.25, 'ES': 0.10}

# ── T1 ────────────────────────────────────────────────────────────────────────
P('== T1 index-rebalance close (third Friday of Mar/Jun/Sep/Dec)')
for s in ('NQ', 'ES'):
    dates = DATA[s][0]
    q = [d for d in dates if d.month in (3, 6, 9, 12) and d.weekday() == 4 and 15 <= d.day <= 21]
    P(f'  {s}: {len(q)} quarterly third Fridays with ≥ 350 RTH bars in the cache (of ~65 in 2010-26) → NOT TESTABLE.')
P('  The caches are Databento NQ.c.0 / ES.c.0 (calendar roll keeps the expiring contract to the Sunday after expiry; it stops at')
P('  09:30 on expiry Friday). Needs the next contract (NQ.c.1 / volume roll) for those days — the collector has only 2026-09-18.')
P('')


# ── T2 ────────────────────────────────────────────────────────────────────────
def third_friday(y, m):
    d = dt.date(y, m, 15)
    return d + dt.timedelta(days=(4 - d.weekday()) % 7)


def is_holiday(d):
    if d == easter(d.year) - dt.timedelta(days=2): return True            # Good Friday
    if d.year >= 2022 and d == dt.date(d.year, 6, 19): return True        # Juneteenth
    return False


def vix_days(dates):
    ds = set(dates); out = set()
    for y in range(2010, 2027):
        for m in range(1, 13):
            ny, nm = (y + (m == 12), 1 if m == 12 else m + 1)
            F = third_friday(ny, nm)
            if is_holiday(F): F -= dt.timedelta(days=1)
            W = F - dt.timedelta(days=30)
            for _ in range(5):
                if W in ds: out.add(W); break
                W -= dt.timedelta(days=1)
    return out


P('== T2 VIX expiration Wednesday (Wednesday 30 days before the next month\'s SPX third Friday; CBOE VIX contract specifications)')
P('  trade 10:00 → 11:30 with (a) CONTINUE = sign of 09:30→10:00, (b) REVERSE = against it; pts per trade net of cost; vs other Wednesdays')
for s in ('NQ', 'ES'):
    dates, O, H, Lo, C = DATA[s]
    vx = vix_days(dates)
    tr = np.maximum(H.max(1) - Lo.min(1), 0)
    atr = pd.Series(tr).rolling(14).mean().shift(1).values
    r30 = C[:, 29] - O[:, 0]; fwd = C[:, 119] - C[:, 29]; rng_ = (H[:, :120].max(1) - Lo[:, :120].min(1)) / atr
    wed = np.array([d.weekday() == 2 for d in dates]); isv = np.array([d in vx for d in dates])
    yrs = np.array([d.year for d in dates]); okk = ~np.isnan(atr) & (r30 != 0)
    P(f'  {s}: {isv.sum()} VIX-expiry sessions')
    for name, sg in (('CONTINUE', 1), ('REVERSE', -1)):
        pts = sg * np.sign(r30) * fwd - COST[s]
        row = []
        for lab, lo, hi in (('2010-17', 2010, 2017), ('2018-26', 2018, 2026), ('2010-26', 2010, 2026)):
            pm = okk & (yrs >= lo) & (yrs <= hi)
            a = pts[pm & isv]; b = pts[pm & wed & ~isv]
            row.append(f'{lab}: n {len(a):3d} {a.mean():+7.2f} pts t {tstat(a):+5.2f} | other Wed {b.mean():+6.2f} (n {len(b)})')
        P(f'    {name:8s} ' + ' || '.join(row))
    pm = okk
    P(f'    range 09:30-11:30 / ATR: VIX-expiry {np.nanmean(rng_[pm & isv]):.3f} vs other Wed {np.nanmean(rng_[pm & wed & ~isv]):.3f}')
P('')

# ── T3 ────────────────────────────────────────────────────────────────────────
P('== T3 NQ vs ES intraday spread: z = s / sd(same minute, prior 20 sessions); 1 NQ-equivalent (10 MNQ) vs β-dollar MES; cost both legs')
dn, On, Hn, Ln, Cn = DATA['NQ']; de, Oe, He, Le, Ce = DATA['ES']
common = sorted(set(dn) & set(de)); inn = {d: i for i, d in enumerate(dn)}; ine = {d: i for i, d in enumerate(de)}
ia = np.array([inn[d] for d in common]); ib = np.array([ine[d] for d in common])
NQ = Cn[ia]; ES = Ce[ib]; NQo = On[ia, 0]; ESo = Oe[ib, 0]
ln, le = np.log(NQ), np.log(ES)
rn = np.diff(ln, axis=1); re_ = np.diff(le, axis=1)
cov = (rn * re_).mean(1) - rn.mean(1) * re_.mean(1); var = (re_ ** 2).mean(1) - re_.mean(1) ** 2
Sxy = pd.Series(cov).rolling(20).mean().shift(1).values; Sxx = pd.Series(var).rolling(20).mean().shift(1).values
beta = Sxy / Sxx                                                     # known before the open
sp_own = (ln - np.log(NQo)[:, None]) - beta[:, None] * (le - np.log(ESo)[:, None])
sd = pd.DataFrame(sp_own).rolling(20).std().shift(1).values         # same minute, prior 20 sessions
z = sp_own / sd
yrs = np.array([d.year for d in common])
ok_day = ~np.isnan(beta) & ~np.isnan(sd[:, 200])


def sim(day, kin, side_mr, Z, mode, entry_fixed=None):
    """one session; returns list of $ P&L. mode +1 = mean reversion, −1 = momentum. entry_fixed = list of entry minutes (control)."""
    out = []; zz = z[day]; k = 15; free = 15; ents = list(entry_fixed) if entry_fixed is not None else None
    while k <= 330:
        if ents is not None:
            if not ents: break
            k = int(ents.pop(0))
            if k > 330: break
            if k < free or np.isnan(zz[k]) or zz[k] == 0: continue      # one position at a time
        else:
            if np.isnan(zz[k]) or abs(zz[k]) < Z: k += 1; continue
        zs = np.sign(zz[k]); q = -zs * mode                          # q = NQ leg side (+1 long NQ)
        nmes = max(1, int(round(beta[day] * NQ[day, k] * 20 / (ES[day, k] * 5))))
        seg = zz[k + 1:386]
        hit = np.where((np.sign(seg) != zs) | (np.abs(seg) >= 4))[0]
        x = k + 1 + hit[0] if len(hit) else 385
        x = min(x, 385)
        pnl = q * (NQ[day, x] - NQ[day, k]) * 20 - q * nmes * (ES[day, x] - ES[day, k]) * 5 - (10 * 0.5 + nmes * 0.5)
        out.append((pnl, k)); k = x + 1; free = x + 1
    return out


PER = (('2010-19', 2010, 2019), ('2020-26', 2020, 2026), ('2025-26', 2025, 2026))
for Z in (2.0, 2.5):
    for mode, name in ((1, 'MEAN-REV'), (-1, 'MOMENTUM')):
        res = {d: sim(d, None, None, Z, mode) for d in np.where(ok_day)[0]}
        row = []
        for lab, lo, hi in PER:
            ds = [d for d in res if lo <= yrs[d] <= hi]
            pn = np.array([p for d in ds for p, _ in res[d]])
            ctl = []
            for _ in range(200):
                cc = []
                for d in ds:
                    n = len(res[d])
                    if n: cc += [p for p, _ in sim(d, None, None, Z, mode, entry_fixed=sorted(rng.integers(15, 331, n)))]
                ctl.append(np.mean(cc) if cc else np.nan)
            q90 = np.nanpercentile(ctl, 90)
            row.append(f'{lab}: n {len(pn):5d} ${pn.mean():+7.2f}/tr t {tstat(pn):+5.2f} ctl90 ${q90:+6.2f}')
        P(f'  Z {Z} {name:9s} ' + ' || '.join(row))
P('')
P('PASS rules: see the pre-registration. T3 control = same count of entries per session at random 09:45-15:00 closes, same side rule + exits.')
open(OUT, 'w').write('\n'.join(L) + '\n')
