#!/usr/bin/env python3
"""book_lead.py — research/preregistered/2026-11-10_book_lead.md. Read-only.
Part 1: book imbalance / aggressor share before the arm F 1m flag entry (MBO era). Part 2: ES → NQ lead at 5/15/30 seconds."""
import os, subprocess, io, numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
PG = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/039d825f-4de9-426e-a02d-3302dad006b3/scratchpad/pg.sh'
OUT = f'{R}/research/programs/out/book_lead.txt'
rng = np.random.default_rng(11)
L = [__doc__.strip().splitlines()[0], '']

def q(sql):
    r = subprocess.run([PG, '-F', ',', '-c', sql], capture_output=True, text=True, check=True)
    return r.stdout

# ── Part 1 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
t = pd.read_csv(f'{R}/research/programs/out/flags_abkcfg_trades.csv', header=None,
                names=['d', 'setup', 'side', 'tm', 'entry', 'stop', 'target', 'units', 'exit', 'pts', 'usd', 'reason'])
t = t[(t.d >= 20230301) & (t.d <= 20260319)].copy()
t['ts'] = pd.to_datetime(t.d.astype(str) + ' ' + t.tm)
t['sg'] = np.where(t.side == 'LONG', 1, -1)
t['risk'] = (t.entry - t.stop).abs()
t['R'] = (t.pts - 0.25) / t.risk
book = pd.read_csv(io.StringIO(q("""SELECT to_char(minute AT TIME ZONE 'America/New_York','YYYY-MM-DD HH24:MI'), avg_imbalance
  FROM book_1m WHERE symbol='NQ' AND minute >= '2023-03-01' AND minute < '2026-03-21'
  AND (minute AT TIME ZONE 'America/New_York')::time BETWEEN '09:20' AND '11:40'""")), header=None, names=['m', 'imb'])
book['m'] = pd.to_datetime(book.m); book = book.set_index('m').imb
bars = pd.read_csv(io.StringIO(q("""SELECT to_char(minute AT TIME ZONE 'America/New_York','YYYY-MM-DD HH24:MI'), buy_volume, volume
  FROM bars_1m WHERE symbol='NQ' AND minute >= '2023-03-01' AND minute < '2026-03-21'
  AND (minute AT TIME ZONE 'America/New_York')::time BETWEEN '09:20' AND '11:40'""")), header=None, names=['m', 'bv', 'v'])
bars['m'] = pd.to_datetime(bars.m); bars = bars.set_index('m')
one = pd.Timedelta(minutes=1)
def imb_at(ts): return book.get(ts, np.nan)
t['IMB'] = [s * (imb_at(ts - one) - 0.5) for ts, s in zip(t.ts, t.sg)]
t['IMB6'] = [s * (imb_at(ts - 6 * one) - 0.5) for ts, s in zip(t.ts, t.sg)]
t['dIMB'] = t.IMB - t.IMB6
def agg(ts, s):
    w = bars.loc[ts - 5 * one: ts - one]
    if len(w) < 3 or w.v.sum() <= 0 or w.bv.sum() <= 0: return np.nan
    b = w.bv.sum() / w.v.sum(); return b if s > 0 else 1 - b
t['AGG'] = [agg(ts, s) for ts, s in zip(t.ts, t.sg)]
disc = t[t.d <= 20241231]; judge = t[t.d >= 20250101]
yrs = {'disc': (pd.Timestamp('2024-12-31') - pd.Timestamp('2023-03-01')).days / 365.25,
       'judge': (pd.Timestamp('2026-03-19') - pd.Timestamp('2025-01-01')).days / 365.25}
L.append(f'== Part 1: arm F 1m flags, MBO era — {len(t)} trades ({len(disc)} discovery 2023-03..2024-12, {len(judge)} judge 2025-01..2026-03)')
L.append(f'feature coverage: IMB {t.IMB.notna().mean():.0%}, AGG {t.AGG.notna().mean():.0%}')
L.append(f'all trades: discovery {disc.R.mean():+.3f} R/trade, judge {judge.R.mean():+.3f} R/trade')
verdicts = {}
for name, hyp in (('IMB', 'below'), ('AGG', 'below'), ('dIMB', None)):
    cut = disc[name].median()
    L.append(f'\n-- {name}: split at the discovery median {cut:+.4f}' + (f' — hypothesis: {hyp} is better' if hyp else ' — descriptive only'))
    res = {}
    for per, d in (('disc', disc), ('judge', judge)):
        d = d[d[name].notna()]
        lo, hi = d[d[name] < cut], d[d[name] >= cut]
        diff = lo.R.mean() - hi.R.mean()
        allR = d.R.values; nlo = len(lo)
        perm = np.array([(lambda p: allR[p[:nlo]].mean() - allR[p[nlo:]].mean())(rng.permutation(len(allR))) for _ in range(5000)])
        p = (perm >= diff).mean()
        usd_all = ((d.pts - 0.25) * 20).sum() / yrs[per]; usd_lo = ((lo.pts - 0.25) * 20).sum() / yrs[per]
        res[per] = (diff, p, usd_all, usd_lo)
        L.append(f'  {per:5s}: below n {len(lo):4d} {lo.R.mean():+.3f} R | above n {len(hi):4d} {hi.R.mean():+.3f} R | below−above {diff:+.3f} R'
                 f' (one-sided p {p:.3f}) | $/yr per NQ: all {usd_all:+,.0f}, below-half only {usd_lo:+,.0f}')
    if hyp:
        dj, pj, ua, ul = res['judge']; dd = res['disc'][0]
        ok = dj >= 0.15 and pj < 0.05 and dd > 0 and ul >= ua
        verdicts[name] = ok
        L.append(f'  VERDICT {name} ({"fade the stack" if name == "IMB" else "low aggressor share"}): {"PASS" if ok else "FAIL"}'
                 f' — judge diff {dj:+.3f} R (needs ≥ +0.15, p {pj:.3f} < 0.05), discovery sign {"+" if dd > 0 else "−"}, $/yr below-half {ul:+,.0f} vs all {ua:+,.0f}')

# ── Part 2 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
days = [r for r in q("""SELECT DISTINCT (ts_event AT TIME ZONE 'America/New_York')::date FROM ticks
   WHERE symbol='ES' AND ts_event >= '2026-09-01' ORDER BY 1""").split() if r]
L.append(f'\n== Part 2: ES → NQ lead at seconds, collector ticks, RTH 09:30-15:59 ET — {len(days)} days with ES ticks')
secs = []
for d in days:
    txt = q(f"""SELECT symbol, extract(epoch FROM date_trunc('second', ts_event))::bigint s,
        (array_agg(price ORDER BY ts_event DESC, seq DESC))[1]
      FROM ticks WHERE symbol IN ('NQ','ES')
       AND ts_event >= ('{d} 09:30'::timestamp AT TIME ZONE 'America/New_York') AND ts_event < ('{d} 16:00'::timestamp AT TIME ZONE 'America/New_York')
      GROUP BY 1, 2""")
    if not txt.strip(): continue
    x = pd.read_csv(io.StringIO(txt), header=None, names=['sym', 's', 'p']).pivot(index='s', columns='sym', values='p')
    if 'NQ' not in x or 'ES' not in x: continue
    x = x.reindex(range(int(x.index.min()), int(x.index.max()) + 1)).ffill().dropna()
    x['day'] = d; secs.append(x)
S = pd.concat(secs) if secs else pd.DataFrame()
L.append(f'seconds with both prices: {len(S):,}')
cut_day = days[int(len(days) * 2 / 3)] if days else None
half_day = days[len(days) // 2] if days else None
p2 = False
for h in (5, 15, 30):
    rows = []
    for d, g in S.groupby('day'):
        g = g.iloc[::h]
        nq, es = g.NQ.values, g.ES.values
        if len(nq) < 4: continue
        rows.append(pd.DataFrame({'day': d, 'es_past': es[1:-1] - es[:-2], 'nq_past': nq[1:-1] - nq[:-2], 'nq_next': nq[2:] - nq[1:-1]}))
    D = pd.concat(rows)
    X = np.column_stack([np.ones(len(D)), D.es_past, D.nq_past]); y = D.nq_next.values
    b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b
    cov = np.linalg.inv(X.T @ X) * (e @ e) / (len(y) - 3); tb = b[1] / np.sqrt(cov[1, 1])
    tr = D.day < cut_day; te = ~tr
    bt, *_ = np.linalg.lstsq(X[tr], y[tr], rcond=None)
    r2 = 1 - ((y[te] - X[te] @ bt) ** 2).sum() / ((y[te] - y[te].mean()) ** 2).sum()
    L.append(f'\n-- h = {h}s: n {len(D):,} | β_ES {b[1]:+.4f} (t {tb:+.2f}) | β_NQown {b[2]:+.4f} | out-of-sample R² (last third) {r2:+.5f}')
    for k in (2, 4, 8):
        m = D.es_past.abs() >= k * 0.25
        pts = np.sign(D.es_past[m]) * D.nq_next[m] - 0.25
        h1 = pts[D.day[m] < half_day]; h2 = pts[D.day[m] >= half_day]
        L.append(f'   trade |ES move| ≥ {k} ticks: n {m.sum():,} | pts/trade after 0.25 cost: 1st half {h1.mean():+.3f} (n {len(h1)}), 2nd half {h2.mean():+.3f} (n {len(h2)})')
        if abs(tb) >= 4 and h1.mean() > 0 and h2.mean() > 0: p2 = True
L.append(f'\nVERDICT Part 2: {"PASS" if p2 else "FAIL"} (needs t ≥ 4 and a trade positive after cost in both halves)')
L.append(f'VERDICT Part 1: IMB {"PASS" if verdicts.get("IMB") else "FAIL"}, AGG {"PASS" if verdicts.get("AGG") else "FAIL"}')
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
