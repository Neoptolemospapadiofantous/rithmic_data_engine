#!/usr/bin/env python3
"""weakness_vix_overnight.py — research/preregistered/2026-11-23_weakness_vix_overnight.md. Read-only. → out/weakness_vix_overnight.txt"""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
PN = ['2010-19', '2020-24', '2025-26']; P = lambda d: 0 if d < 20200101 else 1 if d < 20250101 else 2
L = []
def say(s=''): L.append(s); print(s, flush=True)
V = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); V.columns = [c.strip().upper() for c in V.columns]
V['d'] = pd.to_datetime(V.DATE).dt.strftime('%Y%m%d').astype(int); V = V.sort_values('d').reset_index(drop=True); vc = V.CLOSE.astype(float)
V['g18'] = vc >= 18; V['g20'] = vc >= 20; V['rise'] = vc / vc.shift(5) - 1 > 0.10
V['top'] = vc >= vc.rolling(252).quantile(2 / 3); V['gate'] = V.g18 | V.rise | V.top; VX = V.set_index('d')

def third_fridays():
    out = set()
    for y in range(2010, 2028):
        for m in (3, 6, 9, 12):
            f = [x for x in pd.date_range(f'{y}-{m:02d}-01', periods=28) if x.weekday() == 4][2]; out.add(int(f.strftime('%Y%m%d')))
    return out
TF = third_fridays()

def build(sym, cost):
    B = pd.read_csv(f'{CACHE}/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
    t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B['wd'] = t.dt.weekday
    T = B.t.values; O = B.o.values; LO = B.l.values; C = B.c.values
    R = B[(B.m >= 570) & (B.m < 960) & (B.wd < 5)]; g = R.groupby('d')
    S = pd.DataFrame({'n': g.size(), 'o': g.o.first(), 'h': g.h.max(), 'l': g.l.min(), 'c': g.c.last(), 'i0': g.apply(lambda x: x.index[0])})
    S = S[S.n >= 180].reset_index(); S['rng'] = S.h - S.l; S['atr'] = S.rng.rolling(14).mean().shift(1)
    # exit bar: last bar at or before 15:55 of each session
    X = B[(B.m >= 570) & (B.m <= 955) & (B.wd < 5)].groupby('d').apply(lambda x: x.index[-1]); S['ix'] = S.d.map(X)
    # roll: first session after a quarterly third Friday
    dts = pd.to_datetime(S.d.astype(str)); prev = dts.shift(1)
    roll = np.array([any(int(x.strftime('%Y%m%d')) in TF for x in pd.date_range(a + pd.Timedelta(days=1), b)) if pd.notna(a) else False for a, b in zip(prev, dts)])
    roll |= S.d.isin(TF).values                       # the Friday itself, if the cache ever has it
    S['roll'] = roll; S['after'] = roll | np.r_[False, roll[:-1]]
    ch = S.c.diff().values.copy(); ch[roll] = 0.0; ch[0] = 0.0
    up = np.maximum(ch, 0); dn = np.maximum(-ch, 0); au = ad = 0.0; rsi = np.full(len(S), np.nan)
    for i in range(1, len(S)):
        au = (au + up[i]) / 2 if i > 1 else up[i]; ad = (ad + dn[i]) / 2 if i > 1 else dn[i]
        rsi[i] = 100.0 if ad == 0 and au > 0 else 50.0 if au == 0 and ad == 0 else 100 - 100 / (1 + au / ad) if ad > 0 else 100.0
    S['ibs'] = (S.c - S.l) / S.rng.where(S.rng > 0)
    a_ = S.ibs < 0.3; b_ = (rsi < 20) & ~S.after; c_ = (ch < 0) & (np.r_[0, ch[:-1]] < 0) & ~S.after; d_ = S.c <= S.o - S.atr
    S['weak'] = (a_ | b_ | c_ | d_) & S.atr.notna()
    for k in ('gate', 'g20'): S[k] = S.d.map(VX[k]).fillna(False).astype(bool)
    # entry bar: first bar with time ≥ 18:00 after the session's last day bar, within 19:00 the same evening or the Sunday reopen
    tm = B.m.values; rows = []
    for i in range(14, len(S) - 1):
        if S.roll.iloc[i + 1]: continue                                     # hold would contain the roll reopen
        j = int(S.i0.iloc[i]) + int(S.n.iloc[i]); nxt0 = int(S.i0.iloc[i + 1]); e = None
        while j < nxt0:
            if tm[j] >= 1080 or tm[j] < 570:                                 # evening bar (or already past midnight = no 18:00 hour)
                e = j if 1080 <= tm[j] < 1140 else None; break
            j += 1
        x = S.ix.iloc[i + 1]
        if e is None or pd.isna(x): continue
        x = int(x); en = O[e]; ex = C[x]; mae = en - LO[e:x + 1].min()
        dn0 = int(S.i0.iloc[i + 1]); day = C[x] - O[dn0]; dmae = O[dn0] - LO[dn0:x + 1].min()
        rows.append((int(S.d.iloc[i]), int(S.d.iloc[i + 1]), bool(S.weak.iloc[i]), bool(S.gate.iloc[i]), bool(S.g20.iloc[i]), en, ex - en - cost, mae, day - cost, dmae))
    return pd.DataFrame(rows, columns=['d', 'dx', 'weak', 'gate', 'g20', 'entry', 'pts', 'mae', 'day', 'dmae']), S

def stat(x):
    if len(x) == 0: return dict(n=0, m=np.nan, pf=np.nan)
    w = x[x > 0].sum(); l = -x[x < 0].sum(); return dict(n=len(x), m=x.mean(), pf=w / l if l > 0 else np.inf)
def line(name, T, col='pts', usd=2.0):
    T = T.assign(p=T.d.map(P), y=T.d // 10000); st = [stat(T[T.p == p][col].values) for p in range(3)]; yr = T.groupby('y')[col].sum() * usd
    yrs = (T.d.max() - T.d.min()) / 10000 if len(T) else 1
    say(f'   {name:38s} ' + ' | '.join(f'{s["m"]:+7.1f} pt PF {s["pf"]:4.2f} ({s["n"]:4d})' for s in st) +
        f'   all: {len(T)/max(yrs,1):4.0f}/yr ${T[col].mean()*usd:+6.0f}/MNQ PF {stat(T[col].values)["pf"]:.2f} years+ {(yr>0).sum()}/{len(yr)} worst yr ${yr.min():+,.0f}')
    return st

say(__doc__.strip().splitlines()[0])
N, SN = build('NQ', 0.25); E, _ = build('ES', 0.10)
say(f'NQ: {len(SN)} sessions {SN.d.min()} → {SN.d.max()} · {len(N)} holds with an 18:00 entry and a 15:55 exit · rolls skipped: {int(SN.roll.sum())} · VIX to {int(V.d.max())}')
say(f'periods {" | ".join(PN)} · points per trade after cost (0.25 pt NQ, 0.10 pt ES), profit factor, (trades)'); say()
say('1. NQ, hold 18:00 → 15:55 next session')
base = line('every session (drift baseline)', N)
prim = line('PRIMARY any weakness AND gate', N[N.weak & N.gate])
line('any weakness, no gate', N[N.weak]); line('any weakness AND VIX ≥ 20', N[N.weak & N.g20]); line('gate ON, NO weakness', N[~N.weak & N.gate])
line('no weakness, no gate', N[~N.weak & ~N.gate])
st25 = line('PRIMARY at 2.5 pt cost (stress)', N[N.weak & N.gate].assign(pts=lambda x: x.pts - 2.25))
say(); say('2. NQ day-only form (09:30 open → 15:55 of the next session)')
line('any weakness AND VIX ≥ 20', N[N.weak & N.g20], col='day'); line('every session', N, col='day')
say(); say('3. ES twin, hold 18:00 → 15:55 ($ column = per MES at $5/pt)')
line('every session', E, usd=5.0); es = line('any weakness AND gate', E[E.weak & E.gate], usd=5.0)
T = N[N.weak & N.gate].copy(); F = T[T.d >= 20261012]
say(); say(f'4. PRIMARY since 2026-10-12 (after the rule was written down): {len(F)} trades, total {F.pts.sum():+.1f} pt, mean {F.pts.mean() if len(F) else float("nan"):+.1f} pt, winners {int((F.pts>0).sum())}')
say(); say('5. PERSONAL ACCOUNT — primary rule on MNQ ($2/pt)')
u = T.pts.values * 2; eq = np.cumsum(u); peak = np.maximum.accumulate(np.r_[0, eq])[:-1]; open_low = np.r_[0, eq[:-1]] - T.mae.values * 2
say(f'   1 MNQ fixed: total ${eq[-1]:+,.0f} over {len(T)} trades · deepest drawdown from a peak (marked inside trades) ${(peak-open_low).max():,.0f} · '
    f'worst open loss inside one trade ${T.mae.max()*2:,.0f} ({int(T.loc[T.mae.idxmax(),"d"])}) · worst closed trade ${u.min():+,.0f} · median open loss ${np.median(T.mae)*2:,.0f}, p90 ${np.percentile(T.mae,90)*2:,.0f}')
def acct(X, Lv, start=25000.0):
    e = start; pk = start; dd = 0.0; wt = 0.0; yrs = {}; zero = 0
    for r in X.itertuples():
        n = int(Lv * e / (2 * r.entry))
        if n < 1: zero += 1; continue
        low = e - n * 2 * r.mae; dd = max(dd, (pk - low) / pk); g = n * 2 * r.pts; wt = min(wt, g / e); y = r.d // 10000; yrs.setdefault(y, [e, e]); e += g; yrs[y][1] = e; pk = max(pk, e)
        if e <= 0: return None
    span = max((pd.to_datetime(str(X.d.max())) - pd.to_datetime(str(X.d.min()))).days / 365.25, 0.5)
    wy = min((b / a - 1 for a, b in yrs.values()), default=0)
    return f'end ${e:>12,.0f}  growth {100*((e/start)**(1/span)-1):+5.1f} %/yr  deepest drawdown {100*dd:4.1f} %  worst trade {100*wt:+5.1f} %  worst year {100*wy:+5.1f} %' + (f'  ({zero} signals too small to trade)' if zero else '')
T['p'] = T.d.map(P)
for Lv in (0.5, 1.0, 2.0):
    say(f'   position = {Lv} × account, $25,000 start, compounding')
    for nm, X in [('2010 → 2026', T)] + [(PN[p], T[T.p == p]) for p in range(3)]:
        r = acct(X, Lv); say(f'      {nm:12s} {r if r else "ACCOUNT WIPED OUT"}')
say('   not modelled: broker overnight margin, taxes, fills worse than the 18:00 open; MNQ did not exist before 2019 (what-if)')
say()
c1 = all(s['m'] > 0 and s['pf'] >= 1.2 for s in prim); c2 = all(prim[p]['m'] > base[p]['m'] for p in range(3)); c3 = all(s['m'] > 0 for s in es)
say(f'PASS RULES: 1 net > 0 and PF ≥ 1.2 in each period: {"yes" if c1 else "NO"} · 2 above the every-session drift in each period: {"yes" if c2 else "NO"} · 3 ES twin net > 0 in each period: {"yes" if c3 else "NO"}')
say(f'VERDICT: {"PASS" if c1 and c2 and c3 else "FAIL"} — weakness × VIX overnight book, frozen October rule, hole-filled NQ/ES 2010-07 → {SN.d.max()}')
open(f'{ROOT}/research/programs/out/weakness_vix_overnight.txt', 'w').write('\n'.join(L) + '\n')
