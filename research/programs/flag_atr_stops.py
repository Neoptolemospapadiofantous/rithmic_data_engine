#!/usr/bin/env python3
"""flag_atr_stops.py — research/preregistered/2026-12-14_flag_atr_stops.md. Read-only on the repo's data; builds its own replay binary."""
import json, os, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(R)
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache'
INP = 'research/programs/inputs_20261214'
T = tempfile.mkdtemp(prefix='flag_atr_stops_')
BIN = os.path.join(T, 'replay')
subprocess.run(['g++', '-O2', '-std=c++20', '-Isrc/execution', '-Isrc', 'research/programs/wick_flag_replay.cpp', '-o', BIN], check=True, stderr=subprocess.DEVNULL)
cfg = json.load(open('config/lucidpro_eval_flags_config.json'))
cfg.update(dry_run=True, wf_pass_usd=0, wf_max_stop_pts=40.0, qty=1, qty_max=1, daily_loss_limit=-1e9, daily_loss_flatten=-1e9,
           wf_gap_max_file=os.path.join(R, INP, 'gap_limit_full.csv'),
           wf_skip_news='research/programs/inputs_earnings/megacap_earnings_edgar.txt,config/skip_days/cpi.txt,config/skip_days/fomc.txt,config/skip_days/opex_week.txt')
cfg.pop('wf_ahead_file', None); cfg.pop('_today_note', None)
CJ = os.path.join(T, 'cfg.json'); json.dump(cfg, open(CJ, 'w'))
V = [('base  wick stop (live)', {}),
     ('A1    1.10 x 1-min avg bar', {'STOP_BARX': '1.10'}), ('A2    1.15 x 1-min avg bar', {'STOP_BARX': '1.15'}),
     ('B1    wick stop +10 %', {'STOP_WIDE': '0.10'}), ('B2    wick stop +15 %', {'STOP_WIDE': '0.15'}),
     ('C1    0.10 x day ATR14', {'STOP_DATR': '0.10', 'STOP_ATR_CSV': os.path.join(INP, 'nq_atr14.csv')}),
     ('C2    0.15 x day ATR14', {'STOP_DATR': '0.15', 'STOP_ATR_CSV': os.path.join(INP, 'nq_atr14.csv')})]
P = [('P1 2011-18', 20110701, 20181231), ('P2 2019-24', 20190101, 20241231), ('P3 2025-26', 20250101, 20261211)]
def run(env):
    e = dict(os.environ); e.update(env)
    o = subprocess.run(['nice', '-n', '19', BIN, CJ, CACHE, '20110701', '20261211'], env=e, capture_output=True, text=True)
    rows = []
    for ln in o.stdout.splitlines():
        f = ln.split(',')
        if len(f) < 12 or not f[0].isdigit(): continue
        ent, stop, pts = float(f[4]), float(f[5]), float(f[9])
        rows.append((int(f[0]), abs(ent - stop), pts - 0.25, f[11]))
    return rows
def stat(rows):
    n = len(rows)
    if not n: return None
    net = sum(r[2] for r in rows); risk = sum(r[1] for r in rows)
    w = sum(r[2] for r in rows if r[2] > 0); l = -sum(r[2] for r in rows if r[2] <= 0)
    eq = pk = dd = 0.0
    for r in rows:
        eq += r[2]; pk = max(pk, eq); dd = max(dd, pk - eq)
    return dict(n=n, net=net, per=net / n, rr=net / risk, win=100 * sum(r[2] > 0 for r in rows) / n, pf=w / l if l else 9.99, stop=risk / n, dd=dd,
                stopped=100 * sum(r[3] == 'stop' for r in rows) / n)
out = ['ATR-based stops on the live 1-minute flag rule — research/preregistered/2026-12-14_flag_atr_stops.md',
       'net points after 0.25 pt cost, 1 contract; rr = net points per point risked; dd = largest drawdown in points', '']
res = {}
for nm, env in V:
    rows = run(env); res[nm] = {p[0]: stat([r for r in rows if p[1] <= r[0] <= p[2]]) for p in P}
    out.append(nm)
    for p in P:
        s = res[nm][p[0]]
        out.append(f"   {p[0]}  n {s['n']:4d}  net {s['net']:+9.1f}  per trade {s['per']:+6.2f}  rr {s['rr']:+.3f}  win {s['win']:4.1f}%  stopped {s['stopped']:4.1f}%  PF {s['pf']:.2f}  avg stop {s['stop']:5.1f}  dd {s['dd']:7.1f}")
out.append('')
b = res[V[0][0]]; npass = 0
for nm, _ in V[1:]:
    ok = all(res[nm][p[0]]['net'] > b[p[0]]['net'] and res[nm][p[0]]['rr'] >= b[p[0]]['rr'] for p in P)
    npass += ok
    out.append(f"{nm:28s} net vs base " + ' / '.join(f"{res[nm][p[0]]['net'] - b[p[0]]['net']:+.0f}" for p in P) + '   rr vs base ' +
               ' / '.join(f"{res[nm][p[0]]['rr'] - b[p[0]]['rr']:+.3f}" for p in P) + ('   PASS' if ok else '   FAIL'))
out.append(''); out.append(f"VERDICT: {'PASS' if npass else 'FAIL'} — {npass} of 6 stop variants beat the wick stop on net points and on points per point risked in all three periods")
open('research/programs/out/flag_atr_stops.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
