#!/usr/bin/env python3
"""calm_ema_flags.py — research/preregistered/2026-12-08_calm_ema_flags.md. Read-only research.
Do arm F flags do better when the last W minutes were calm and on the flag's side of the 20-bar EMA? → out/calm_ema_flags.txt"""
import calendar, numpy as np, pandas as pd
from scipy import stats
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/calm_ema_flags.txt'; WIN, Q = 250, 0.25; LN = []
def say(s=''): print(s, flush=True); LN.append(s)

F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['R'] = (F.pts - 0.5 - 0.25 * (F.reason == 'stop')) / (F.entry - F.stop).abs()
F['sg'] = np.where(F.entry > F.stop, 1, -1)                       # long: stop below the entry
B = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 2, 3, 4], names=['ep', 'h', 'l', 'c']).sort_values('ep')
ep = B.ep.values; c = B.c.values; rng = (B.h - B.l).values; ema = B.c.ewm(span=20, adjust=False).mean().values
def epoch(d, hhmm, back=0):
    return calendar.timegm((d // 10000, d // 100 % 100, d % 100, int(hhmm[:2]), int(hhmm[3:]), 0)) - 86400 * back

def measures(t, sg, W):
    j = np.searchsorted(ep, t)                                   # bars [j-W, j) started before the entry minute
    if j - W - 121 < 0 or ep[j - W] < t - 60 * (W + 15) or ep[j - 1] < t - 180: return None
    cc = c[j - W:j]; path = np.abs(np.diff(cc)).sum(); r = rng[j - W:j].mean()
    if path <= 0 or r <= 0: return None
    straight = sg * (cc[-1] - cc[0]) / path; side = float((sg * (cc - ema[j - W:j]) > 0).mean()); hug = np.abs(cc - ema[j - W:j]).mean() / r
    rule = float(straight > 0.5 and side >= 0.85 and r <= rng[j - W - 120:j - W].mean())
    return straight, side, hug, rule

def build(W):
    rows = []
    for t in F.itertuples():
        m = measures(epoch(t.date, t.hhmm), t.sg, W)
        if m is None: continue
        tw = None
        for back in range(1, 6):
            tw = measures(epoch(t.date, t.hhmm, back), t.sg, W)
            if tw is not None: break
        if tw is None: tw = (np.nan,) * 4
        rows.append((t.date, t.R, 0 if t.date < 20200101 else 1) + m + tw)
    return pd.DataFrame(rows, columns=['date', 'R', 'per', 'STRAIGHT', 'SIDE', 'HUG', 'RULE', 'STRAIGHT_tw', 'SIDE_tw', 'HUG_tw', 'RULE_tw'])

READS = [('STRAIGHT', 'hi'), ('SIDE', 'hi'), ('HUG', 'lo'), ('RULE', 'rule')]
def classify(D, col, kind):
    d = D.dropna(subset=[col]); v = d[col].values
    if kind == 'rule': return d.assign(calm=v)
    w = np.full(len(v), np.nan)
    for i in range(WIN, len(v)):
        p = v[i - WIN:i]; w[i] = float(v[i] > np.quantile(p, 1 - Q)) if kind == 'hi' else float(v[i] < np.quantile(p, Q))
    return d.assign(calm=w).dropna(subset=['calm'])
def diff(d):
    a, b = d[d.calm == 1].R, d[d.calm == 0].R
    if len(a) < 3 or len(b) < 3: return np.nan, 1.0, len(a), len(b), np.nan, np.nan, 0.0
    tt = stats.ttest_ind(a, b, equal_var=False); p = tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2
    return a.mean() - b.mean(), p, len(a), len(b), a.mean(), b.mean(), a.sum()

def run(W):
    D = build(W); out = []
    say(f'\n# W = {W} minutes — {len(D)} flags classified; all flags: 2010-19 {D[D.per==0].R.mean():+.3f} R, 2020-26 {D[D.per==1].R.mean():+.3f} R; '
        f'medians STRAIGHT {D.STRAIGHT.median():+.2f} SIDE {D.SIDE.median():.2f} HUG {D.HUG.median():.2f}; RULE true {100*D.RULE.mean():.0f} %')
    for col, kind in READS:
        d = classify(D, col, kind); tw = classify(D, col + '_tw', kind)
        out.append(dict(W=W, col=col, per=[diff(d[d.per == k]) for k in (0, 1)], pool=diff(d), tw=diff(tw), need=60 if kind == 'rule' else 100))
    return out

say('# Flags taken while price is calm and following the EMA — research/preregistered/2026-12-08_calm_ema_flags.md')
say(f'{len(F)} flags {int(F.date.min())} → {int(F.date.max())}; bars {len(B):,}')
res = run(30)
go = any(all(p[0] > 0 for p in r['per']) and r['pool'][1] < 0.10 for r in res)
if go: say('\nSome W = 30 read is positive in both periods with pooled p < 0.10 → the smaller windows are run.'); res += run(15) + run(10)
else: say('\nNo W = 30 read is positive in both periods with pooled p < 0.10 → the smaller windows (15, 10) are NOT run, as registered.')
order = sorted(range(len(res)), key=lambda i: res[i]['pool'][1])
for rank, i in enumerate(order): res[i]['holm'] = res[i]['pool'][1] <= 0.05 / (len(res) - rank)
npass = 0; say()
for r in res:
    per, pool, tw = r['per'], r['pool'], r['tw']
    ch = [all(p[2] >= r['need'] and p[3] >= r['need'] for p in per), all(p[0] > 0 and p[1] < 0.05 for p in per) and r['holm'], pool[0] > tw[0], all(p[6] > 0 for p in per)]
    ok = all(bool(x) for x in ch); npass += ok
    say(f'## W {r["W"]} · {r["col"]} — {"PASS" if ok else "FAIL"} [{"".join("Y" if x else "n" for x in ch)}]')
    for k, p in zip(('2010-19', '2020-26'), per):
        say(f'  {k}: CALM {p[4]:+.3f} R (n {p[2]}, total {p[6]:+.1f} R)  REST {p[5]:+.3f} R (n {p[3]})  difference {p[0]:+.3f}, p {p[1]:.3f}')
    say(f'  pooled difference {pool[0]:+.3f} R (p {pool[1]:.3f}); twin from the previous session {tw[0]:+.3f} R (p {tw[1]:.3f})')
say('\nChecks: [enough flags | better in both periods + Holm | beats the previous-session twin | CALM total R positive in both periods]')
say(f'VERDICT: {"PASS" if npass else "FAIL"} {npass} of {len(res)} — flags while price is calm and on the flag\'s side of the EMA')
open(OUT, 'w').write('\n'.join(LN) + '\n')
