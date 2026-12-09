#!/usr/bin/env python3
"""open_scalp_flag_filters.py — research/preregistered/2026-12-09_open_scalp_flag_filters.md. Read-only research.
The 09:30-10:00 long scalp gated by the flag bot's filters (gap side, small gap, news / expiry). → out/open_scalp_flag_filters.txt"""
import math, os, subprocess, sys, tempfile, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/open_scalp_flag_filters.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)
COST = 1.06; HOLD = 30
A = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['ep', 'o', 'h', 'l', 'c', 'v']).sort_values('ep').reset_index(drop=True)
ep = A.ep.values; mod = (ep % 86400) // 60; tday = (ep + 6 * 3600) // 86400; cal = ep // 86400
o, h, l, c, v = (A[k].values.astype(float) for k in ('o', 'h', 'l', 'c', 'v')); n = len(A)
pc = np.concatenate([[c[0]], c[:-1]]); tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
atr = pd.Series(tr).rolling(14).mean().values; ema = pd.Series(c).ewm(span=20, adjust=False).mean().values
d = np.abs(np.diff(c, prepend=c[0])); eff = np.abs(c - np.concatenate([np.full(10, np.nan), c[:-10]])) / pd.Series(d).rolling(10).sum().replace(0, np.nan).values
tp = (h + l + c) / 3; pv = pd.Series(tp * v).groupby(tday).cumsum().values; vv = pd.Series(v).groupby(tday).cumsum().values
vw = pv / np.where(vv > 0, vv, np.nan); sd = np.sqrt(pd.Series((tp - vw) ** 2 * v).groupby(tday).cumsum().values / np.where(vv > 0, vv, np.nan))
rvol = v / pd.Series(v).rolling(20).mean().replace(0, np.nan).values
with np.errstate(invalid='ignore', divide='ignore'):
    sig = (mod >= 570) & (mod < 600) & ((c - ema) / atr > 1) & (eff > 0.6) & ((c - vw) / sd > 1) & (rvol > 1.5) & np.isfinite(atr)
# the day's gap: 09:30 open − the prior regular session's last close (sessions with ≥ 200 bars, as gap_limit.py)
rth = (mod >= 570) & (mod < 960); g = A[rth].groupby(cal[rth]); SS = pd.DataFrame({'open': g.o.first(), 'close': g.c.last(), 'n': g.c.size()}); SS = SS[SS.n >= 200]
SS['gap'] = SS.open - SS.close.shift(1); iso = lambda dd: str(pd.Timestamp('1970-01-01') + pd.Timedelta(days=int(dd)))[:10]
tmp = tempfile.mkdtemp(); gl = f'{tmp}/gap_limit.csv'; subprocess.run([sys.executable, f'{ROOT}/research/programs/gap_limit.py', '--source', 'cache', '--out', gl], check=True, capture_output=True)
LIM = {}
for ln in open(gl):
    if ln[:2] == '20': a_, b_ = ln.strip().split(','); LIM[a_] = float(b_)
SKIP = set()
for f in ('research/programs/inputs_earnings/megacap_earnings_edgar.txt', 'config/skip_days/cpi.txt', 'config/skip_days/fomc.txt', 'config/skip_days/opex_week.txt'):
    for ln in open(f'{ROOT}/{f}'):
        if ln[:2] == '20': SKIP.add(ln[:10])
# one position at a time, entry at the next minute's open
rows = []; busy = -1
for i in np.flatnonzero(sig):
    if i + 1 >= n or i <= busy or cal[i + 1] != cal[i]: continue
    e = o[i + 1]; R = 1.5 * atr[i]; res = None; j = i + 1
    while j < n and j <= i + HOLD and cal[j] == cal[i]:
        if l[j] <= e - R: res = -R; break
        if h[j] >= e + R: res = R; break
        j += 1
    if res is None: j = min(j, n - 1) - (0 if (j < n and cal[j] == cal[i] and j <= i + HOLD) else 1); res = c[j] - e
    busy = j; dd = int(cal[i]); ds = iso(dd)
    if dd not in SS.index or not np.isfinite(SS.gap.get(dd, np.nan)): continue
    gap = SS.gap[dd]; rows.append((dd, ds, res - COST, (res - COST) / R, R, gap > 0, ds in LIM and abs(gap) < LIM[ds], ds not in SKIP, ds in LIM))
T = pd.DataFrame(rows, columns=['day', 'ds', 'net', 'r', 'R', 'G', 'S', 'N', 'haslim']); T = T[T.haslim].reset_index(drop=True); T['late'] = T.ds >= '2020-01-01'
say('# The 09:30–10:00 long scalp with the flag bot\'s filters — research/preregistered/2026-12-09_open_scalp_flag_filters.md')
say(f'trades (one at a time, days with a gap limit): {len(T):,} on {T.day.nunique()} days, {T.ds.min()} → {T.ds.max()} · cost {COST} pts a trade')
say(f'share of trades passing each filter: gap side {100*T.G.mean():.0f}% · small gap {100*T.S.mean():.0f}% · no news / expiry {100*T.N.mean():.0f}% · all three {100*(T.G&T.S&T.N).mean():.0f}%')
def stat(X):
    if len(X) < 15: return None
    ds_ = X.groupby('day').r.sum(); t = ds_.mean() / (ds_.std(ddof=1) / math.sqrt(len(ds_))) if len(ds_) > 2 and ds_.std(ddof=1) > 0 else 0.0
    return len(X), X.r.mean(), t, X.net.mean(), 100 * (X.net > 0).mean(), X.day.nunique()
GATES = [('none (the setup as tested)', lambda X: X), ('G  gap side', lambda X: X[X.G]), ('S  small gap', lambda X: X[X.S]), ('N  no news / expiry', lambda X: X[X.N]),
         ('G + S', lambda X: X[X.G & X.S]), ('G + N', lambda X: X[X.G & X.N]), ('S + N', lambda X: X[X.S & X.N]), ('ALL  G + S + N (the bot\'s gate)', lambda X: X[X.G & X.S & X.N]),
         ('the days the bot\'s gate REJECTS', lambda X: X[~(X.G & X.S & X.N)])]
RES = {}
for late, lab in ((False, '2010-19'), (True, '2020-26')):
    say(f'\n## {lab}')
    for nm, f in GATES:
        r = stat(f(T[T.late == late])); RES[(late, nm)] = r
        say(f'  {nm:<34} ' + (f'n {r[0]:4d} on {r[5]:3d} days · {r[1]:+.3f} R a trade (t {r[2]:+.2f}) · {r[3]:+.2f} pts · win {r[4]:.0f}%' if r else 'too few trades'))
ALL = "ALL  G + S + N (the bot's gate)"; NONE = 'none (the setup as tested)'
ok = all(RES[(l_, ALL)] and RES[(l_, NONE)] and RES[(l_, ALL)][1] > 0 and RES[(l_, ALL)][2] >= 2.0 and RES[(l_, ALL)][1] > RES[(l_, NONE)][1] for l_ in (False, True))
# the tape-filled trades of 2023-03 → 2026-03 under the same gates (descriptive)
say('\n## Tape fills 2023-03 → 2026-03 under the same gates (net of the fee, points a trade) — descriptive')
D = T.drop_duplicates('day').set_index('day')[['G', 'S', 'N']]
for k, nm in (('M', 'market'), ('L', 'join the bid'), ('P', 'pullback limit')):
    p = f'{ROOT}/research/programs/out/open_scalp_limit_trades_{k}.csv'
    if not os.path.exists(p): continue
    X = pd.read_csv(p).join(D, on='day', how='inner'); a_ = X[X.G & X.S & X.N]; b_ = X[~(X.G & X.S & X.N)]
    se = lambda z: z.net.std(ddof=1) / math.sqrt(len(z)) if len(z) > 2 else float('nan')
    say(f'  {nm:<15} all {len(X)}: {X.net.mean():+.2f} · the bot\'s gate {len(a_)}: {a_.net.mean():+.2f} ± {se(a_):.2f} (win {100*(a_.net>0).mean():.0f}%) · rejected days {len(b_)}: {b_.net.mean():+.2f} ± {se(b_):.2f}')
say(f'\nVERDICT: {"PASS" if ok else "FAIL"} — the open scalp gated by the flag bot\'s filters (gap side + small gap + no news / expiry), both periods')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
