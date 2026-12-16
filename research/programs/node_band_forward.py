#!/usr/bin/env python3
"""node_band_forward.py — research/preregistered/2026-12-16_node_band_forward.md. Forward record, read-only.
A: fade of yesterday's high-volume node (NY morning). B: short at the London VWAP + 2.5 SD band after absorption and a confirmation candle.
Same functions as vp_nodes_scalp_ticks.py and band_absorption_night.py (their source is executed here). Ticks: Postgres `ticks` (NQ).
→ data/node_band_forward/{hvn.csv,london.csv,done.json,report.md}; --backfill → …/backfill/ (side look, not counted). Never changes a bot."""
import datetime as dt, io, json, math, os, subprocess, sys
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
BACK = '--backfill' in sys.argv
HVN_START, LDN_START, JUDGE = 20261216, 20261217, dt.date(2027, 12, 16)
OD = f'{ROOT}/data/node_band_forward' + ('/backfill' if BACK else ''); os.makedirs(OD, exist_ok=True)
env = dict(os.environ)
for ln in open(f'{ROOT}/.env'):
    if '=' in ln and not ln.lstrip().startswith('#'):
        k, v = ln.strip().split('=', 1); env.setdefault(k, v.strip('"').strip("'"))
env['PGPASSWORD'] = env.get('PG_PASSWORD', '')
def ticks(a, b):
    """NQ trades in [a, b) New York time → ET wall-clock epoch seconds, price, size, aggressor buy (1/0)"""
    sql = ("set default_transaction_read_only=on; copy (select extract(epoch from (ts_event at time zone 'America/New_York')), price, size, is_buy::int "
           f"from ticks where symbol='NQ' and ts_event >= timestamptz '{a} America/New_York' and ts_event < timestamptz '{b} America/New_York' "
           "and is_buy is not null order by ts_event, seq) to stdout with csv")
    r = subprocess.run(['psql', '-X', '-q', '-h', env.get('PG_HOST', 'localhost'), '-p', env.get('PG_PORT', '5432'), '-U', env.get('PG_USER', 'rithmic_user'),
                        '-d', env.get('PG_DB', 'rithmic'), '-v', 'ON_ERROR_STOP=1', '-c', sql], capture_output=True, text=True, env=env)
    if r.returncode: sys.exit(r.stderr)
    if not r.stdout: return (np.zeros(0),) * 4
    z = pd.read_csv(io.StringIO(r.stdout), header=None).to_numpy(float); return z[:, 0], z[:, 1], z[:, 2], z[:, 3]
def load(name, marker, swaps=()):
    src = open(f'{PR}/{name}').read(); i = src.index(marker); src = src[:i]
    for a, b in swaps:
        assert a in src, f'{name}: expected text not found: {a}'; src = src.replace(a, b)
    ns = {'__file__': f'{PR}/{name}', '__name__': 'backtest'}; exec(compile(src, name, 'exec'), ns); return ns
def iso(d): return f'{d // 10000}-{d // 100 % 100:02d}-{d % 100:02d}'
def ymd(x): return x.year * 10000 + x.month * 100 + x.day
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
def welch(a, b):
    if len(a) < 2 or len(b) < 2: return float('nan')
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); return 0.5 * math.erfc((a.mean() - b.mean()) / se / math.sqrt(2)) if se > 0 else float('nan')
DJ = f'{OD}/done.json'; done = json.load(open(DJ)) if os.path.exists(DJ) else dict(hvn=[], london=[], skipped=[])
def rows(path, head):
    if not os.path.exists(path): open(path, 'w').write(head + '\n')
    return open(path, 'a')

# ---- A: high-volume-node fade ---------------------------------------------------------------------------------------------------------
V = load('vp_nodes_scalp_ticks.py', 'import zoneinfo', [("if s['d'] < 20230301 or s['d'] > 20260331: continue", "if s['d'] < 20260901: continue")])
f = rows(f'{OD}/hvn.csv', 'date,level,target,stop,pts')
for d in sorted(V['BYDAY']):
    if d in done['hvn'] or (d >= HVN_START if BACK else d < HVN_START): continue
    s = V['BYDAY'][d]; et, px, _, _ = ticks(f'{iso(d)} 09:30:00', f'{iso(d)} 11:39:30')
    if len(px) < 1000 or abs(px[0] - s['open']) > 0.5 * s['atr']: done['skipped'].append(f'hvn {d}: {len(px)} ticks or first print off the bar open'); done['hvn'].append(d); continue
    for k in V['RES']: V['RES'][k].clear()
    V['day_run'](s, px, (et % 86400).astype(np.int64))
    for nm in ('HVN', 'PLACEBO'):
        for br in V['BR']:
            for _, pts in V['RES'][(nm, False, br)]: f.write(f'{d},{nm},{br[0]},{br[1]},{pts:.2f}\n')
    done['hvn'].append(d)
f.close()

# ---- B: London band short -------------------------------------------------------------------------------------------------------------
B = load('band_absorption_night.py', 'NY = zoneinfo')
B['WIN'] = {'LONDON': B['WIN']['LONDON']}; B['KS'] = (2.5,); B['TR'].clear(); B['TR'][('LONDON', 2.5)] = []
f = rows(f'{OD}/london.csv', 'date,side,agg,opp,r1,r2,risk_pts'); last = int(B['EP'].max()); E0 = dt.date(1970, 1, 1)
d0 = dt.date(2026, 9, 22) if BACK else dt.date(LDN_START // 10000, LDN_START // 100 % 100, LDN_START % 100); x = d0
while x <= dt.date.today():
    d = ymd(x); start = ((x - E0).days - 1) * 86400 + 64800; x += dt.timedelta(days=1)
    if d in done['london'] or (BACK and d >= LDN_START) or dt.date(d // 10000, d // 100 % 100, d % 100).weekday() >= 5: continue
    if last < start + B['NM'] * 60 - 60: continue                                   # the bars of this night are not in the cache yet
    p = dt.date(d // 10000, d // 100 % 100, d % 100) - dt.timedelta(days=1)
    et, px, sz, buy = ticks(f'{p} 18:00:00', f'{iso(d)} 09:26:00'); mi = ((et - start) // 60).astype(np.int64)
    if len(px) < 5000 or mi[0] > 30 or mi[-1] < 900: done['skipped'].append(f'london {d}: {len(px)} ticks, not a whole night'); done['london'].append(d); continue
    B['TR'][('LONDON', 2.5)].clear(); B['night_run'](d, start, mi, et.astype(np.int64), px, sz, buy.astype(np.int8))
    for _, side, agg, opp, r1, r2, risk in B['TR'][('LONDON', 2.5)]: f.write(f'{d},{int(side)},{agg:.0f},{opp:.0f},{r1:.4f},{r2:.4f},{risk:.2f}\n')
    done['london'].append(d)
f.close(); json.dump(done, open(DJ + '.new', 'w')); os.replace(DJ + '.new', DJ)

# ---- report ---------------------------------------------------------------------------------------------------------------------------
H = pd.read_csv(f'{OD}/hvn.csv'); Ld = pd.read_csv(f'{OD}/london.csv'); due = dt.date.today() >= JUDGE; L = []
def line(name, x, unit):
    x = np.asarray(x, float)
    return f'| {name} | {len(x)} | ' + (f'{x.mean():+.2f} {unit} | {100 * (x > 0).mean():.0f} % | {pf(x):.2f} |' if len(x) else '— | — | — |')
def verdict(k, r, need):
    k = np.asarray(k, float); r = np.asarray(r, float)
    if BACK: return 'side look, not judged'
    if not due: return f'open ({len(k)} trades; judged {JUDGE})'
    if len(k) < need: return f'not enough (under {need}): open one more year'
    p = welch(k, r); return f'{"PASS" if k.mean() > 0 and k.mean() > r.mean() and p < 0.10 else "CLOSED"} (p {p:.3f})'
L.append(f'# {"SIDE LOOK (not counted): sessions before the start dates" if BACK else "Forward record: HVN fade and London band short"} — written {dt.datetime.now():%Y-%m-%d %H:%M}')
L.append(f'sessions done: HVN {len(done["hvn"])} · London nights {len(done["london"])} · skipped {len(done["skipped"])}' + ('' if BACK else f' · counted from {HVN_START} (HVN) and {LDN_START} (London) · judged once on {JUDGE}')); L.append('')
L.append('## A. Fade of yesterday\'s high-volume node (points per trade after $5)'); L.append('| cell | trades | mean | win | PF |'); L.append('|---|---|---|---|---|')
for t, s in sorted({(int(a), int(b)) for a, b in zip(H.target, H['stop'])}) or [(15, 30)]:
    for nm in ('HVN', 'PLACEBO'):
        L.append(line(f'{nm} fade {t} / {s}' + (' (PRIMARY)' if (nm, t, s) == ('HVN', 15, 30) else ''), H.pts[(H.level == nm) & (H.target == t) & (H['stop'] == s)], 'pts'))
sel = lambda nm: H.pts[(H.level == nm) & (H.target == 15) & (H['stop'] == 30)]
L.append(''); L.append(f'Primary (HVN fade 15 / 30 against the random level): {verdict(sel("HVN"), sel("PLACEBO"), 15)}'); L.append('')
L.append('## B. London VWAP + 2.5 SD after a confirmation candle (R per trade after $5)'); L.append('| cell | trades | mean | win | PF |'); L.append('|---|---|---|---|---|')
sh = Ld.side == -1; a20 = (Ld['agg'] >= 2.0 * Ld['opp']) & (Ld['agg'] >= 20); a15 = (Ld['agg'] >= 1.5 * Ld['opp']) & (Ld['agg'] >= 20)
L.append(line('SHORT, absorbed ≥ 2.0, target 2 R (PRIMARY)', Ld.r2[sh & a20], 'R')); L.append(line('SHORT, other confirmed touches, 2 R (reference)', Ld.r2[sh & ~a20], 'R'))
L.append(line('SHORT, absorbed ≥ 1.5, target 1 R', Ld.r1[sh & a15], 'R')); L.append(line('SHORT, all confirmed touches, 1 R', Ld.r1[sh], 'R'))
L.append(line('LONG, absorbed ≥ 2.0, target 2 R (reference)', Ld.r2[~sh & a20], 'R'))
L.append(''); L.append(f'Primary (absorbed short against the other confirmed shorts): {verdict(Ld.r2[sh & a20], Ld.r2[sh & ~a20], 30)}')
if done['skipped']: L.append(''); L.append('Skipped: ' + '; '.join(done['skipped'][-8:]))
open(f'{OD}/report.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
