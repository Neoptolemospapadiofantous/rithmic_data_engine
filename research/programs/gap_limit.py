#!/usr/bin/env python3
"""gap_limit.py — the per-session gap limit the flag engine reads (TrendConfig::wf_gap_max_file) and the expiry-week skip file.
research/preregistered/2026-12-06_eval_from_962.md 1a: flags only on small-gap days outside expiry week.

  gap_limit.py --source pg    [--out data/regime/gap_limit.csv]     live: Postgres bars_1m (run before the open, scripts/gap_limit_refresh.sh)
  gap_limit.py --source cache [--out FILE]                          research: the edge_lab_live NQ cache (for the replay check)
  gap_limit.py --opex [--out config/skip_days/opex_week.txt]        the expiry-week file (Monday → third Friday, every month 2010-2030)

A session = weekday NY session with ≥ 200 one-minute bars 09:30-15:59 ET (eval_abc.py). ATR14 = mean high − low of the 14 sessions
before; gapx = |09:30 open − prior session close| ÷ ATR14; limit(D) = median of the 250 gapx values before D × ATR14(D), in points.
One line per session "YYYY-MM-DD,limit", plus the same number for the next 5 weekdays after the last session in the data. Read-only."""
import argparse, calendar, datetime as dt, os, sys
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
ap = argparse.ArgumentParser(); ap.add_argument('--source', choices=['pg', 'cache']); ap.add_argument('--opex', action='store_true'); ap.add_argument('--out')
a = ap.parse_args()

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True); tmp = path + '.tmp'; open(tmp, 'w').write(text); os.replace(tmp, path)

if a.opex:
    out = a.out or f'{ROOT}/config/skip_days/opex_week.txt'
    L = ['# Monthly options expiry week: Monday to the third Friday. Written by research/programs/gap_limit.py --opex.',
         '# Read by TrendStrategy wf_skip_news (a line at 08:00 stands that session aside): research/preregistered/2026-12-06_eval_from_962.md 1a.']
    for y in range(2010, 2031):
        for m in range(1, 13):
            fr = [w[calendar.FRIDAY] for w in calendar.monthcalendar(y, m) if w[calendar.FRIDAY]][2]; f = dt.date(y, m, fr)
            L += [f'{f - dt.timedelta(days=k)} 08:00,opex_week' for k in (4, 3, 2, 1, 0)]
    write(out, '\n'.join(L) + '\n'); print(f'{out}: {len(L) - 2} days'); sys.exit(0)

if a.source == 'cache':
    X = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
    X['m'] = (X.t % 86400) // 60; X['dd'] = X.t // 86400; R = X[(X.m >= 570) & (X.m <= 959)]; g = R.groupby('dd')
    S = pd.DataFrame({'open': g.o.first(), 'high': g.h.max(), 'low': g.l.min(), 'close': g.c.last(), 'n': g.o.size()})
    S.index = [dt.date(1970, 1, 1) + dt.timedelta(days=int(x)) for x in S.index]
else:
    import psycopg2
    e = {}
    for ln in open(f'{ROOT}/.env'):
        if '=' in ln and not ln.lstrip().startswith('#'):
            k, v = ln.rstrip('\n').split('=', 1); e[k.strip()] = v.strip().strip('"').strip("'")
    con = psycopg2.connect(host=e.get('PG_HOST', 'localhost'), user=e.get('PG_USER', 'rithmic_user'), dbname=e.get('PG_DB', 'rithmic'), password=e.get('PG_PASSWORD', ''))
    con.set_session(readonly=True); cur = con.cursor()
    cur.execute("""select (minute at time zone 'America/New_York')::date d, (array_agg(open order by minute))[1], max(high), min(low),
                          (array_agg(close order by minute desc))[1], count(*)
                   from bars_1m where symbol='NQ' and minute >= now() - interval '1200 days'
                     and (minute at time zone 'America/New_York')::time >= '09:30' and (minute at time zone 'America/New_York')::time < '16:00'
                   group by 1 order by 1""")
    S = pd.DataFrame(cur.fetchall(), columns=['d', 'open', 'high', 'low', 'close', 'n']).set_index('d').astype(float); con.close()
S = S[[d.weekday() < 5 for d in S.index]]; S = S[S.n >= 200]
rng = (S.high - S.low)
atr = rng.rolling(14).mean().shift(1); gapx = (S.open - S.close.shift(1)).abs() / atr; med = gapx.rolling(250).median().shift(1)
lim = (med * atr).dropna()
nxt = S.index[-1] + dt.timedelta(days=1)
while nxt.weekday() >= 5: nxt += dt.timedelta(days=1)
nlim = float(gapx.iloc[-250:].median() * rng.iloc[-14:].mean()) if len(S) >= 265 and gapx.iloc[-250:].notna().all() else float('nan')
L = [f'# max opening gap in NQ points per session (250-session median of |gap| / ATR14, times the session\'s ATR14). gap_limit.py --source {a.source}.',
     '# Read by TrendStrategy wf_gap_max_file: flags only when |09:30 open - prior RTH close| is BELOW the number. No line = no flags.']
L += [f'{d},{v:.2f}' for d, v in lim.items()]
if nlim == nlim and nlim > 0:                       # the next 5 weekdays carry the same number: a missed refresh or a session the
    d = nxt                                         # data lacks (the 2026-12-04 outage) must not leave the bot without a line; the
    for _ in range(5):                              # next refresh rewrites them from the sessions it then has
        L.append(f'{d},{nlim:.2f}'); d += dt.timedelta(days=1)
        while d.weekday() >= 5: d += dt.timedelta(days=1)
out = a.out or f'{ROOT}/data/regime/gap_limit.csv'
write(out, '\n'.join(L) + '\n')
print(f'{out}: {len(lim)} sessions {lim.index[0]} → {lim.index[-1]}; next session {nxt}: {nlim:.2f} pts (last session in the data {S.index[-1]})')
if not (nlim == nlim and nlim > 0): sys.exit(3)
