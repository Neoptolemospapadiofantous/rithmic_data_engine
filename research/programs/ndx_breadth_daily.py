#!/usr/bin/env python3
"""ndx_breadth_daily.py — research/preregistered/2026-11-04_ndx_breadth_daily.md. Read-only.
Daily breadth of the 101 current Nasdaq-100 members (survivorship-biased) as NQ direction signals and leg filters."""
import json, os, glob, bisect, math, numpy as np
import top_stocks_direction as T          # NQ prices, legs, periods, N1/N3 (prints its own run on import → silenced)
SD = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/ndx'
CAP = {s: float(c.replace(',', '') or 0) for s, c in json.load(open(f'{SD}/members_20261104.json'))}
P = {}
for f in glob.glob(f'{SD}/daily/*.json'):
    s = os.path.basename(f)[:-5].upper(); rows = json.load(open(f))['data']['tradesTable']['rows']; d = {}
    for r in rows:
        m, dd, y = r['date'].split('/'); g = lambda x: float(x.replace('$', '').replace(',', ''))
        try: d[int(y + m + dd)] = (g(r['open']), g(r['close']))
        except ValueError: pass
    if d: P[s] = d
LAST = {s: P[s][max(P[s])][1] for s in P}
DAYS = sorted(set().union(*[set(v) for v in P.values()]))
def sig(d):
    i = bisect.bisect_left(DAYS, d)
    if i < 2 or i >= len(DAYS) or DAYS[i] != d: return {}
    p, pp = DAYS[i - 1], DAYS[i - 2]; out = {}
    R = [(s, P[s][p][1] / P[s][pp][1] - 1, CAP.get(s, 0) * P[s][p][1] / LAST[s]) for s in P if p in P[s] and pp in P[s]]
    if len(R) < 50: return {}
    br = np.mean([r > 0 for _, r, _ in R]); w = sum(x for *_, x in R); cw = sum(r * x for _, r, x in R) / w; ew = np.mean([r for _, r, _ in R])
    out['D1 prior-day breadth'] = 1 if br >= .7 else (-1 if br <= .3 else 0)
    out['D2 narrow day, with breadth'] = -1 if (cw > 0 and br < .5) else (1 if (cw < 0 and br > .5) else 0)
    out['D3 participation ew-cw'] = 1 if ew - cw > .005 else (-1 if ew - cw < -.005 else 0)
    G = [P[s][d][0] / P[s][p][1] - 1 for s in P if d in P[s] and p in P[s]]
    ob = np.mean([g > 0 for g in G]) if len(G) >= 50 else .5
    out['D4 opening breadth'] = 1 if ob >= .7 else (-1 if ob <= .3 else 0)
    n3 = T.SIG.get(d, {}).get('N3 NQ opening gap', 0)
    out['D5 opening divergence'] = -1 if (n3 > 0 and ob < .5) else (1 if (n3 < 0 and ob > .5) else 0)
    for k in ('N1 NQ prior-day change', 'N3 NQ opening gap'): out[k] = T.SIG.get(d, {}).get(k, 0)
    return out
SIGS = {d: sig(d) for d in T.NQD if d >= 20161101}
KEYS = ['D1 prior-day breadth', 'D2 narrow day, with breadth', 'D3 participation ew-cw', 'D4 opening breadth', 'D5 opening divergence',
          'N1 NQ prior-day change', 'N3 NQ opening gap']
T.report(SIGS, KEYS)
