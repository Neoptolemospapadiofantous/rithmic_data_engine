#!/usr/bin/env python3
"""sess_flags_honest_fill.py — research/preregistered/2026-11-28_sess_flags_honest_fill.md. Read-only; one run."""
import os, sys, json, subprocess, tempfile, io
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BIN = f'{ROOT}/build-exp/wick_flag_replay_gapfill'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/cache_filled'
OUT = f'{ROOT}/research/programs/out/sess_flags_honest_fill.txt'
WIN = [('asia', 'Asia open 18:00'), ('china', 'China/HK 21:30'), ('london', 'London 03:00'), ('pre', 'NY pre-market 07:00'),
       ('0830', 'NY 08:30'), ('midday', 'NY midday'), ('last', 'NY last hour')]
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
MKT = {'nq': ('NQ.csv', 0.25, 20.0), 'es': ('ES.csv', 0.10, 50.0)}
tmp = tempfile.mkdtemp(prefix='sessflags_')
for m, (f, _, _) in MKT.items():
    os.makedirs(f'{tmp}/{m}'); os.symlink(f'{CACHE}/{f}', f'{tmp}/{m}/NQ.csv')   # the replay reads <dir>/NQ.csv

def run(job):
    w, m, gap = job
    c = json.load(open(f'{ROOT}/config/flags_sess_{w}_config.json'))
    env = dict(os.environ, TRAIL_R='0.5', TRAIL_ARM='0', TRAIL_NOTGT='1')
    if c['wf_sess_start'] != 930:
        env.update(SESS_START=str(c['wf_sess_start']), SESS_LEN=str(c['wf_sess_len'])); c['wf_sess_start'] = 930; c['wf_sess_len'] = 390
        c.update(win_start=930, win_end=1555, session_open_hour=9, session_open_min=30, eod_flatten_hour=15, eod_flatten_min=55)   # amendment 1
    if gap: env['GAP_FILL'] = '1'
    p = f'{tmp}/{w}_{m}_{gap}.json'; json.dump(c, open(p, 'w'))
    r = subprocess.run(['nice', '-n', '19', BIN, p, f'{tmp}/{m}', '20100701', '20261105'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)
    if os.environ.get('SMOKE') == '1': return job, len(r.stdout.splitlines())
    T = pd.read_csv(io.StringIO(r.stdout), header=None).iloc[:, :12]; T.columns = COLS
    T['risk'] = (T.entry - T.stop).abs(); T = T[T.risk > 0].copy()
    cost, pv = MKT[m][1], MKT[m][2]
    T['R'] = (T.pts - cost) / T.risk; T['usd1'] = T.pts * pv - 5.0; T['yr'] = T.date // 10000
    return job, T

def st(T, lo, hi):
    L = T[(T.yr >= lo) & (T.yr <= hi)]; n = len(L)
    if n < 3: return n, np.nan, np.nan
    return n, L.R.mean(), L.R.mean() / L.R.std() * np.sqrt(n)

def main():
    jobs = [(w, m, g) for w, _ in WIN for m in MKT for g in (0, 1)]
    with ThreadPoolExecutor(4) as ex: res = dict(ex.map(run, jobs))
    if os.environ.get('SMOKE') == '1':
        for j in jobs: print(j, res[j], 'trades')
        return
    o = []; P = o.append
    P('Session flag books, 0.5 R trail, both sides — replay fill as before vs honest fill (GAP_FILL=1). 2010-07-01 → 2026-11-05, hole-filled cache.')
    P('R = (pts − cost) / initial risk; cost NQ 0.25 pt, ES 0.10 pt. $ at 1 contract incl. $5.\n')
    cnt = {'PASS': 0, 'CANDIDATE': 0, 'FAIL': 0}; verd = {}
    for w, name in WIN:
        P(name)
        for g, lbl in ((0, 'as before  '), (1, 'honest fill')):
            N, E = res[(w, 'nq', g)], res[(w, 'es', g)]
            a, b, ea, eb = st(N, 2010, 2019), st(N, 2020, 2026), st(E, 2010, 2019), st(E, 2020, 2026)
            L = N[N.yr >= 2020]; yrs = L.groupby('yr').usd1.sum(); span = max(1e-9, (2026 + 310 / 365) - 2020)
            P(f'  {lbl}  NQ 2010-19 {a[1]:+.3f} R (t {a[2]:+.1f}, n {a[0]}) | 2020-26 {b[1]:+.3f} R (t {b[2]:+.1f}, n {b[0]}), '
              f'${L.usd1.mean():+.0f} a trade, ${L.usd1.sum() / span:+,.0f} a year, win {(L.pts > 0).mean():.0%}, years > 0 {(yrs > 0).sum()}/{len(yrs)}'
              f' | ES {ea[1]:+.3f} / {eb[1]:+.3f} R')
            if g:
                v = 'PASS' if (a[1] > 0 and b[1] > 0 and b[2] >= 3.0 and ea[1] > 0 and eb[1] > 0) else 'CANDIDATE' if (b[1] > 0 and b[2] >= 2.0) else 'FAIL'
                cnt[v] += 1; verd[w] = v
                A = res[(w, 'nq', 0)]; ch = np.nan
                if len(A) == len(N): ch = (np.abs(A.exit.values - N.exit.values) > 1e-9).mean()
                P(f'  → {v}' + (f' · {ch:.0%} of NQ exits filled worse than the replay booked, {(A.pts.sum() - N.pts.sum()):,.0f} pts over the history' if ch == ch
                               else f' · trade count changed {len(A)} → {len(N)}; points {A.pts.sum():,.0f} → {N.pts.sum():,.0f}'))
        P('')
    try:   # the dry books' own record (not part of the verdict)
        env = {k.strip(): v.strip().strip('\'"') for k, v in (l.split('=', 1) for l in open(f'{ROOT}/.env') if '=' in l and not l.startswith('#'))}
        q = ("select replace(replace(account_label,'flags_sess_',''),'_dry',''),count(*),count(*) filter (where pnl_usd>0),round(sum(pnl_points)::numeric,2),round(sum(pnl_usd)::numeric,0),"
             "min(trade_date),max(trade_date) from live_trades where account_label like 'flags_sess_%_dry' and exit_price is not null group by 1 order by 1")
        r = subprocess.run(['psql', '-X', '-Atq', '-F', ' | ', '-h', env.get('PG_HOST') or '127.0.0.1', '-U', env.get('PG_USER') or 'rithmic_user', '-d', env.get('PG_DB') or 'rithmic', '-c', q],
                           capture_output=True, text=True, env=dict(os.environ, PGPASSWORD=env.get('PG_PASSWORD', '')))
        P('Dry books, own fills (book | trades | wins | points | $ at 1 NQ | first | last):'); [P('  ' + l) for l in r.stdout.strip().splitlines()]
    except Exception as e: P(f'dry record not read: {e}')
    P('')
    P('per window: ' + ', '.join(f'{w} {verd[w]}' for w, _ in WIN))
    P(f'VERDICT: honest fill — PASS {cnt["PASS"]} of 7, CANDIDATE {cnt["CANDIDATE"]} of 7, FAIL {cnt["FAIL"]} of 7')
    open(OUT, 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))

if __name__ == '__main__':
    main()
