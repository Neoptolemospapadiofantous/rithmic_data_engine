#!/usr/bin/env python3
"""flag_turn_after_fail.py — research/preregistered/2026-11-25_flag_turn_after_fail.md. Read-only research. → out/flag_turn_after_fail.txt
After both gap-side flags of the deployed rule stop out, the first flag AGAINST the gap (T1 to 11:30, T2 to 13:30, T3 to 15:00), vs
C1 the same on other days and C2 a third gap-side flag. SMOKE=1: trigger counts only (nothing written)."""
import calendar, io, json, os, subprocess, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; PO = f'{ROOT}/research/programs/out'; W = f'{PO}/flag_turn_after_fail'; OUT = f'{PO}/flag_turn_after_fail.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'; BIN = f'{ROOT}/build-exp/wick_flag_replay_gate'
SMOKE = os.environ.get('SMOKE') == '1'; L = []; os.makedirs(W, exist_ok=True)
def say(s=''): L.append(s); print(s, flush=True)
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
def replay(cfg, gate=None):
    env = dict(os.environ); env.pop('GATE_FILE', None)
    if gate: env['GATE_FILE'] = gate
    r = subprocess.run(['nice', '-n', '19', BIN, cfg, C, '20100701', '20261231'], capture_output=True, text=True, env=env, check=True)
    F = pd.read_csv(io.StringIO(r.stdout), header=None).iloc[:, :12]; F.columns = COLS
    F['dir'] = np.where(F.side == 'LONG', 1, -1); F['m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int)
    F['R'] = (F.pts - 0.25) / (F.entry - F.stop).abs(); return F
def cfg(name, **kw):
    j = json.load(open(f'{ROOT}/config/abk_flags_config.json')); hit = set()
    def walk(o):
        if isinstance(o, dict):
            for k in list(o):
                if k in kw: o[k] = kw[k]; hit.add(k)
                else: walk(o[k])
        elif isinstance(o, list):
            for x in o: walk(x)
    walk(j); assert hit == set(kw), f'config keys not found: {set(kw) - hit}'
    p = f'{W}/{name}.json'; json.dump(j, open(p, 'w'), indent=1); return p

B = pd.read_csv(f'{C}/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
T = B.t.values.astype(np.int64); O = B.o.values; H = B.h.values; Lo = B.l.values; Cl = B.c.values
def ep(d, minute): return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + 60 * minute
D = replay(f'{ROOT}/config/abk_flags_config.json')                                 # the deployed rule
gates = {}; gapdir = {}
for d, g in D.groupby('date'):
    gapdir[int(d)] = int(g.dir.iloc[0])
    if len(g) != 2 or not (g.reason == 'stop').all(): continue
    r = g.iloc[1]; i = int(np.searchsorted(T, ep(int(d), int(r.m)))); j = i
    while j < len(T) and T[j] < ep(int(d), 960) and not (H[j] >= r.stop if r.dir < 0 else Lo[j] <= r.stop): j += 1
    if j >= len(T) or T[j] >= ep(int(d), 960): continue
    gates[int(d)] = (int((T[j] % 86400) // 60), int(r.dir))
gm = np.array([v[0] for v in gates.values()]); yrs = D.date.max() // 10000 - D.date.min() // 10000 + 1
say(__doc__.strip().splitlines()[0])
say(f'deployed rule: {len(D)} trades on {D.date.nunique()} days; trigger days (2 trades, both stopped): {len(gates)} = {len(gates) / yrs:.0f} a year, {100 * len(gates) / D.date.nunique():.0f} % of flag days')
say('trigger minute: ' + ' · '.join(f'{q} % {int(np.percentile(gm, q)) // 60:02d}:{int(np.percentile(gm, q)) % 60:02d}' for q in (10, 25, 50, 75, 90)))
# days without the trigger: every RTH day with a prior RTH close and a gap; gap side from the bars
dk = pd.to_datetime(T // 86400, unit='D'); KEY = (dk.year * 10000 + dk.month * 100 + dk.day).values; MOD = (T % 86400) // 60
rth = (MOD >= 570) & (MOD < 960) & (dk.weekday.values < 5); g = pd.DataFrame({'d': KEY[rth], 'o': O[rth], 'c': Cl[rth]}).groupby('d')
dd = pd.DataFrame({'open': g.o.first(), 'close': g.c.last(), 'n': g.size()}); dd = dd[dd.n >= 350]; dd['gap'] = np.sign(dd.open - dd.close.shift(1))
rng = np.random.default_rng(20261125)
def write_gate(name, rows):
    p = f'{W}/{name}.csv'; open(p, 'w').write(''.join(f'{d},{m},{s}\n' for d, m, s in rows)); return p
G_T = write_gate('gate_T', [(d, m, -s) for d, (m, s) in gates.items()])              # against the gap
G_C2 = write_gate('gate_C2', [(d, m, s) for d, (m, s) in gates.items()])             # third try on the gap side
G_C1 = write_gate('gate_C1', [(int(d), int(rng.choice(gm)), int(-s)) for d, s in dd.gap.items() if int(d) not in gates and s != 0 and np.isfinite(s)])
if SMOKE: print(f'gate files: T/C2 {len(gates)} days · C1 {sum(1 for _ in open(G_C1))} days'); raise SystemExit
base = dict(wf_gap=False, wf_from=0, max_daily_trades=1)
RUNS = {'T1 against gap, to 11:30': (cfg('T1', wf_to=120, **base), G_T), 'T2 against gap, to 13:30': (cfg('T2', wf_to=240, **base), G_T),
        'T3 against gap, to 15:00': (cfg('T3', wf_to=330, **base), G_T), 'C1 other days, to 13:30': (cfg('C1', wf_to=240, **base), G_C1),
        'C2 gap side again, to 13:30': (cfg('C2', wf_to=240, **base), G_C2)}
RES = {k: replay(c, gt) for k, (c, gt) in RUNS.items()}
for k, F in RES.items(): F.to_csv(f'{W}/{k[:2]}_trades.csv', index=False)
def st(x):
    n = len(x); m = x.mean() if n else np.nan; t = m / x.std(ddof=1) * np.sqrt(n) if n > 2 and x.std(ddof=1) > 0 else np.nan; return n, m, t
def per(F): return F.R[F.date <= 20191231], F.R[F.date >= 20200101], F.R[F.date >= 20241106]
say(); say('net R per trade ($5 a contract)        | 2010-19  n   R     t   | 2020-26  n   R     t   | L2  n   R    | all  n  win%  total R')
for k, F in RES.items():
    a, b, c = per(F); (n1, m1, t1), (n2, m2, t2), (n3, m3, _) = st(a), st(b), st(c)
    say(f'{k:<38} | {n1:>4} {m1:+.3f} {t1:+.2f} | {n2:>4} {m2:+.3f} {t2:+.2f} | {n3:>3} {m3:+.3f} | {len(F):>4} {100 * (F.pts > 0.25).mean():3.0f}% {F.R.sum():+.0f}')
from math import erf, sqrt
def p1s(t): return 0.5 * (1 - erf(t / sqrt(2))) if np.isfinite(t) else 1.0
ps = sorted(((p1s(st(per(RES[k])[0])[2]), k) for k in RES if k[0] == 'T')); holm = {}; run = 0.0
for rank, (p, k) in enumerate(ps): run = max(run, min(1.0, (3 - rank) * p)); holm[k] = run
T2 = RES['T2 against gap, to 13:30']; C1 = RES['C1 other days, to 13:30']; C2 = RES['C2 gap side again, to 13:30']
a, b, c = per(T2); (n1, m1, t1), (n2, m2, t2), (n3, m3, _) = st(a), st(b), st(c)
se = sqrt(T2.R.var(ddof=1) / len(T2) + C1.R.var(ddof=1) / len(C1)); tw = (T2.R.mean() - C1.R.mean()) / se; pw = p1s(tw)
chk = [('1 enough trades (≥ 100 / ≥ 80)', n1 >= 100 and n2 >= 80), (f'2 P1 > 0 with t ≥ 2 (t {t1:+.2f}, Holm p {holm["T2 against gap, to 13:30"]:.3f}), P2 > 0 with t ≥ 1 (t {t2:+.2f}), L2 ≥ 0 ({m3:+.3f})',
        m1 > 0 and t1 >= 2 and holm['T2 against gap, to 13:30'] <= 0.05 and m2 > 0 and t2 >= 1 and m3 >= 0),
       (f'3 above C1 other days ({T2.R.mean():+.3f} vs {C1.R.mean():+.3f}, Welch p {pw:.3f})', T2.R.mean() > C1.R.mean() and pw <= 0.05),
       (f'4 above C2 gap side again ({T2.R.mean():+.3f} vs {C2.R.mean():+.3f})', T2.R.mean() > C2.R.mean())]
say(); say('checks on T2 (primary):')
for nm, ok in chk: say(f'  {"ok  " if ok else "FAIL"} {nm}')
say(); say('Holm p (P1, one-sided) — ' + ' · '.join(f'{k[:2]} {v:.3f}' for k, v in holm.items()))
# the day with and without the extra trade
loss = D[D.date.isin(list(gates))].groupby('date').R.sum(); ex = T2.set_index('date').R.reindex(loss.index).fillna(0.0)
say(f'trigger days: the two losses {loss.mean():+.2f} R a day; with the T2 trade added {(loss + ex).mean():+.2f} R a day; T2 traded on {100 * (ex != 0).mean():.0f} % of them; '
    f'days turned positive by it {100 * ((loss + ex) > 0).mean():.0f} %')
say(f'T2 entry time: ' + ' · '.join(f'{q} % {int(np.percentile(T2.m, q)) // 60:02d}:{int(np.percentile(T2.m, q)) % 60:02d}' for q in (10, 50, 90)))
ok = all(o for _, o in chk)
say(); say(f'VERDICT: {"PASS" if ok else "FAIL"} — first flag against the gap after both gap-side flags stopped (to 13:30): '
           f'{m1:+.3f} R (t {t1:+.2f}) 2010-19, {m2:+.3f} R (t {t2:+.2f}) 2020-26, {len(T2)} trades; other days {C1.R.mean():+.3f} R, gap side again {C2.R.mean():+.3f} R')
open(OUT, 'w').write('\n'.join(L) + '\n')
