#!/usr/bin/env python3
"""hole_recheck.py — research/preregistered/2026-11-10_hole_recheck.md. Research only; data/edge_lab/cache is never modified.
Fills the 2026-03-20 → 09-18 hole of the NQ / ES 1m caches in COPIES (Databento NQ.c.0 / ES.c.0 ohlcv-1m) and re-runs the 2025-26
leg of arm F, the weak-day long, the cascade and the launch sim on the filled bars."""
import io, json, os, re, subprocess, sys
import numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
DB = '/media/theone/381C48C51C48803C/databento_20261110'
FILLED = f'{DB}/cache_filled'; WORK = f'{FILLED}/work'
OUTTXT = f'{R}/research/programs/out/hole_recheck.txt'
H0, H1 = 20260320, 20260918
L = [__doc__.strip().splitlines()[0], '']
def say(s=''): L.append(s); print(s, flush=True)

# ── 1. filled copies ──────────────────────────────────────────────────────────────────────────────────────────────────────
def load_hole(sym):
    d = f'{DB}/{sym.lower()}_1m_hole'; f = [x for x in os.listdir(d) if x.endswith('.csv.zst')][0]
    raw = subprocess.run(['zstd', '-dc', f'{d}/{f}'], capture_output=True, check=True).stdout
    h = pd.read_csv(io.BytesIO(raw), usecols=['ts_event', 'open', 'high', 'low', 'close', 'volume'])
    ts = pd.to_datetime(h.ts_event, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
    h['t'] = (ts.astype('int64') // 10**9).astype('int64')
    return h.rename(columns={'open': 'o', 'high': 'h', 'low': 'l', 'close': 'c', 'volume': 'v'})[['t', 'o', 'h', 'l', 'c', 'v']]

def rth_sessions(df):
    m = (df.t % 86400) // 60; x = df[(m >= 570) & (m < 960)]
    n = x.groupby(x.t // 86400).size(); return set(int(k) for k in n[n >= 350].index)

os.makedirs(f'{WORK}', exist_ok=True)
say('== 1. Filled cache copies (cache rows unchanged + new rows for minutes the cache lacks; buy_v = 0 on new rows — unknown)')
for sym in ('NQ', 'ES'):
    c = pd.read_csv(f'{R}/data/edge_lab/cache/{sym}.csv', header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'])
    h = load_hole(sym)
    ov = c.merge(h, on='t', suffixes=('', '_n'))
    eq = ((ov.o == ov.o_n) & (ov.h == ov.h_n) & (ov.l == ov.l_n) & (ov.c == ov.c_n))
    d_ov = pd.to_datetime(ov.t, unit='s').dt.strftime('%m-%d')
    per = ', '.join(f'{k}: {int(g.sum())}/{len(g)} equal' for k, g in eq.groupby(d_ov))
    mx = float(np.abs(ov.c - ov.c_n).max()) if len(ov) else float('nan')
    veq = float((ov.v == ov.v_n).mean()) if len(ov) else float('nan')
    new = h[~h.t.isin(set(c.t))].copy(); new['bv'] = 0
    # edge continuity: last cache close before the first new row vs that row's open; last new close vs the next cache open
    t0, t1 = new.t.min(), new.t.max()
    pb = c[c.t < t0].iloc[-1]; nb = c[c.t > t1].iloc[0]
    e0 = float(new.iloc[0].o - pb.c); e1 = float(nb.o - new[new.t == t1].iloc[0].c)
    m = pd.concat([c, new[['t', 'o', 'h', 'l', 'c', 'v', 'bv']]], ignore_index=True).sort_values('t', kind='stable')
    assert not m.t.duplicated().any()
    m['v'] = m.v.astype('int64'); m['bv'] = m.bv.astype('int64')
    m.to_csv(f'{FILLED}/{sym}.csv', header=False, index=False, float_format='%.10g')
    s_old, s_new = rth_sessions(c), rth_sessions(m)
    add = sorted(s_new - s_old)
    say(f'{sym}: cache {len(c):,} rows + {len(new):,} new = {len(m):,}; RTH sessions (≥ 350 bars) added {len(add)} '
        f'({pd.Timestamp(add[0], unit="D").date()} → {pd.Timestamp(add[-1], unit="D").date()})')
    say(f'   overlap {len(ov):,} minutes, OHLC equal on {int(eq.sum()):,} ({100 * eq.mean():.2f} %), max |close diff| {mx:.2f}, volume equal {100 * veq:.1f} % — {per}')
    say(f'   edges: first new open − last cache close before it = {e0:+.2f} (gap of {(t0 - pb.t) // 60} min); next cache open − last new close = {e1:+.2f} (gap of {(nb.t - t1) // 60} min)')
    hole_rth = m[(m.t >= pd.Timestamp('2026-03-20').value // 10**9) & (m.t < pd.Timestamp('2026-09-19').value // 10**9)]
    mm = (hole_rth.t % 86400) // 60; hr = hole_rth[(mm >= 570) & (mm < 960)]
    wd = hr.groupby(hr.t // 86400).size()
    thin = [str(pd.Timestamp(int(k), unit='D').date()) for k, n in wd.items() if n < 350]
    say(f'   hole weekdays with < 350 RTH bars (dropped by the day filter, as elsewhere in the cache): {", ".join(thin) if thin else "none"}')
say('   Convention: Databento NQ.c.0 / ES.c.0 = calendar roll, unadjusted — the same as the cache before 2026-03 (expiry week trades the expiring contract).')
say()

# ── 2. arm F on the filled cache ──────────────────────────────────────────────────────────────────────────────────────────
os.makedirs(f'{WORK}/out_filled', exist_ok=True); os.makedirs(f'{WORK}/out_unfilled', exist_ok=True)
newcsv = f'{WORK}/out_filled/flags_abkcfg_trades.csv'
r = subprocess.run([f'{R}/data/flags_forward/wick_flag_replay', f'{R}/config/abk_flags_config.json', FILLED, '20100101', '20261231'],
                   capture_output=True, text=True, cwd=R)
open(newcsv, 'w').write(r.stdout)
oldcsv = f'{R}/research/programs/out/flags_abkcfg_trades.csv'
subprocess.run(['cp', oldcsv, f'{WORK}/out_unfilled/flags_abkcfg_trades.csv'], check=True)
cols = ['d', 'why', 'side', 'tm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
def flags(p):
    t = pd.read_csv(p, header=None).iloc[:, :12]; t.columns = cols
    t['R'] = (t.pts - 0.25) / (t.entry - t.stop).abs(); t['usd1'] = t.pts * 20 - 5; return t
fo, fn = flags(oldcsv), flags(newcsv)
key = lambda t: set(zip(t.d, t.tm, t.side, t.entry.round(2), t.exit.round(2)))
out_hole_new = fn[(fn.d < H0) | (fn.d > H1)]
same = key(fo) & key(out_hole_new)
say('== 2. Arm F flags (wick_flag_replay, config/abk_flags_config.json)')
say(f'trade list check: unfilled list {len(fo)} trades; filled replay {len(fn)} ({len(out_hole_new)} outside the hole, {len(fn) - len(out_hole_new)} inside); '
    f'identical trades outside the hole {len(same)} — differing: {len(key(fo) - same)} old / {len(key(out_hole_new) - same)} new')
dif = sorted(set(d for d, *_ in (key(fo) ^ key(out_hole_new))))
if dif: say(f'   differing dates: {dif[:12]}{" …" if len(dif) > 12 else ""} (first sessions after the hole: the engine state / prior close now come from real bars)')
bars_f = pd.read_csv(f'{FILLED}/NQ.csv', header=None, usecols=[0], names=['t'])
sess_f = sorted(int(pd.Timestamp(k, unit='D').strftime('%Y%m%d')) for k in rth_sessions(bars_f))
sess_u = [d for d in sess_f if not (H0 <= d <= H1)]
def frow(lab, t, sess):
    n = len(t); yrs = len(sess) / 252
    if not n: return f'{lab:26s} no trades'
    tt = t.R.mean() / (t.R.std(ddof=1) / np.sqrt(n)) if n > 2 else float('nan')
    return (f'{lab:26s} sessions {len(sess):4d} | trades {n:4d} ({n / yrs:5.0f}/yr) | win {100 * (t.pts > 0).mean():4.1f} % | R/trade {t.R.mean():+.3f} (t {tt:+.2f}) | '
            f'$/trade 1 NQ {t.usd1.mean():+7.1f} | $/yr {t.usd1.sum() / yrs:+9.0f}')
say(frow('2025-26 unfilled', fo[fo.d >= 20250101], [d for d in sess_u if d >= 20250101]))
say(frow('2025-26 filled', fn[fn.d >= 20250101], [d for d in sess_f if d >= 20250101]))
hole_f = fn[(fn.d >= H0) & (fn.d <= H1)]
say(frow('hole 2026-03-20 → 09-18', hole_f, [d for d in sess_f if H0 <= d <= H1]))
say(frow('2020-26 filled', fn[fn.d >= 20200101], [d for d in sess_f if d >= 20200101]))
by = hole_f.groupby(hole_f.d // 100).agg(n=('R', 'size'), R=('R', 'sum'), usd=('usd1', 'sum'))
say('   hole by month (trades, total R, $ 1 NQ): ' + ' · '.join(f'{int(k)}: {int(r.n)}, {r.R:+.1f} R, {r.usd:+.0f}' for k, r in by.iterrows()))
say()

# ── 3. shadow copies of the sim chain (only the bar source / output dir / periods change) ─────────────────────────────────
def shadow(tag, cache_dir, add_hole):
    w = f'{WORK}/prog_{tag}'; os.makedirs(w, exist_ok=True); out = f'{WORK}/out_{tag}'
    for f in ('abk_monthly.py', 'abk_monthly_firms.py', 'abk_allfirms.py', 'launch_real_limits.py'):
        s = open(f'{R}/research/programs/{f}').read()
        n0 = s.count("f'{ROOT}/data/edge_lab/cache/NQ.csv'") + s.count("OUT = f'{ROOT}/research/programs/out'") + s.count(f"'{R}/research/programs/abk_")
        s = s.replace("f'{ROOT}/data/edge_lab/cache/NQ.csv'", f"'{cache_dir}/NQ.csv'")
        s = s.replace("OUT = f'{ROOT}/research/programs/out'", f"OUT = '{out}'")
        s = s.replace(f"'{R}/research/programs/abk_", f"'{w}/abk_")
        if f == 'abk_monthly_firms.py' and add_hole:
            a = "'2025-26': (20250101, 20261231)}"; assert a in s
            s = s.replace(a, f"'2025-26': (20250101, 20261231), 'hole': ({H0}, {H1})}}")
        assert n0 >= 1 or f == 'launch_real_limits.py', f
        open(f'{w}/{f}', 'w').write(s)
    dump = (f"import os, json\nexec(open('{w}/abk_monthly.py').read().split('FEE = 103.2')[0])\n"
            f"json.dump(dict(W={{int(k): float(v) for k, v in Wp.items()}}, K={{int(k): float(v) for k, v in Kp.items()}}, "
            f"ATR={{int(k): float(v) for k, v in ATR.items()}}, ANOW=float(ANOW), days=[int(d) for d in idx]), open('{out}/legs.json', 'w'))\n")
    open(f'{w}/legs_dump.py', 'w').write(dump)
    env = dict(os.environ, MODE='path', FLAGS_CSV='flags_abkcfg_trades.csv')
    subprocess.run([sys.executable, f'{w}/legs_dump.py'], env=env, check=True, capture_output=True)
    r = subprocess.run([sys.executable, f'{w}/launch_real_limits.py'], env=env, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f'{tag}: launch sim failed\n{r.stderr[-2000:]}')
    return json.load(open(f'{out}/legs.json')), open(f'{out}/launch_real_limits.txt').read()

legs_u, sim_u = shadow('unfilled', f'{R}/data/edge_lab/cache', False)
legs_f, sim_f = shadow('filled', FILLED, True)

say('== 3. Weak-day long and cascade (generators of abk_monthly.py; points unscaled, $ per 1 MNQ at $5)')
def lrow(lab, leg, legs, lo, hi):
    v = np.array([p for d, p in legs[leg].items() if lo <= int(d) <= hi]); ns = sum(1 for d in legs['days'] if lo <= d <= hi)
    if not len(v): return f'{lab:34s} no trades ({ns} sessions)'
    tt = v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 else float('nan')
    return (f'{lab:34s} sessions {ns:4d} | trades {len(v):3d} | win {100 * (v > 0).mean():4.1f} % | pts/trade {v.mean():+8.2f} (t {tt:+.2f}) | '
            f'$/trade {2 * v.mean() - 5:+7.1f} | total $ {(2 * v - 5).sum():+8.0f}')
for leg, nm in (('W', 'weak-day long'), ('K', 'cascade')):
    say(lrow(f'{nm}: 2025-26 unfilled', leg, legs_u, 20250101, 20261231))
    say(lrow(f'{nm}: 2025-26 filled', leg, legs_f, 20250101, 20261231))
    say(lrow(f'{nm}: hole 03-20 → 09-18', leg, legs_f, H0, H1))
post = [d for d in legs_f['days'] if d > H1][:15]
du = np.mean([legs_u['ATR'][str(d)] for d in post if str(d) in legs_u['ATR']]); df_ = np.mean([legs_f['ATR'][str(d)] for d in post if str(d) in legs_f['ATR']])
say(f'   ATR (14-day Wilder) over the first 15 sessions after the hole: unfilled {du:.0f} vs filled {df_:.0f} pts — the unfilled series carried the '
    f'March ATR across the hole and one true range spanning it; ATR today {legs_u["ANOW"]:.0f} → {legs_f["ANOW"]:.0f}')
kdiff = sorted(d for d in set(legs_u['K']) | set(legs_f['K']) if int(d) > H1 and legs_u['K'].get(d) != legs_f['K'].get(d))
say(f'   cascade trades after the hole that differ between the two bar sets: {len(kdiff)} ({", ".join(kdiff[:8])}{" …" if len(kdiff) > 8 else ""})')
say()

say('== 4. Launch sim (launch_real_limits.py logic: MODE=path, deployed per-leg flattens, ETF real rules)')
def rows(txt): return [x for x in txt.splitlines() if x.startswith(('row', 'lucid_flex_50k 3/1/3 variant 4', 'etf_eod_50k 2/1/2 variant 3', 'COMBO Lucid v4'))]
def cut(line, period):   # the text of one period's cell
    m = re.search(re.escape(period) + r':\s*(.*?)(?: \||$)', line); return m.group(1).strip() if m else '—'
say(f'{"account":34s} | {"2025-26 UNFILLED: %mo pay/yr blow/yr net$/yr gap":>50s} | {"2025-26 FILLED":>32s} | {"hole months only":>32s} | {"2020-26 FILLED":>32s}')
vals = {}
for lu, lf in zip(rows(sim_u)[1:], rows(sim_f)[1:]):
    name = lu[:44].strip()
    say(f'{name:34s} | {cut(lu, "2025-26"):>50s} | {cut(lf, "2025-26"):>32s} | {cut(lf, "hole"):>32s} | {cut(lf, "2020-26"):>32s}')
    vals[name] = (cut(lu, '2025-26'), cut(lf, '2025-26'))
say('   (hole column = a fresh evaluation started 2026-03-20, six months — descriptive)')
cu, cf = vals[[k for k in vals if k.startswith('COMBO')][0]]
pm_u = float(cu.split('%')[0]); pm_f = float(cf.split('%')[0]); net_f = float(cf.split()[3])
r_hole = float(hole_f.R.mean()) if len(hole_f) else float('nan')
ok1, ok2, ok3 = r_hole > 0, abs(pm_f - pm_u) <= 10, net_f > 0
say()
say(f'VERDICT (pre-registered): 1. arm F R/trade in the hole months > 0: {r_hole:+.3f} → {"yes" if ok1 else "NO"}; '
    f'2. combo 2025-26 months paid filled {pm_f:.0f} % vs unfilled {pm_u:.0f} % (within 10 pp): {"yes" if ok2 else "NO"}; '
    f'3. combo 2025-26 net filled {net_f:+.0f} $/yr > 0: {"yes" if ok3 else "NO"}  ⇒  {"HOLDS" if ok1 and ok2 and ok3 else "CHANGED"}')
# ── 5. descriptive: the hole months inside the account sims (same shadow run) ─────────────────────────────────────────────
snip = f"""
import numpy as np, pandas as pd
src = open('{WORK}/prog_filled/launch_real_limits.py').read().split("L = [DOC.strip()")[0]
exec(src)
pm = set()
for name, v in (('lucid_flex_50k', 2), ('etf_eod_50k', 3)):
    c = PICK[name]; s, ws = capped(c, LIM[name]); m = (s.index >= {H0}) & (s.index <= {H1}); x = s[m]
    pre = s[(s.index >= 20250101) & (s.index < {H0})]
    r = run_acct(name, v, 20250101, 20261231); hp = [(d, a) for d, a in r['pp'] if {H0} <= d <= {H1}]
    f = run_acct(name, v, {H0}, {H1})
    print(f"{{name}}: book in the hole months {{x.sum():+.0f}} $ over {{len(x)}} sessions (mean {{x.mean():+.0f}} $/day, sd {{x.std():.0f}}; 2025-01 → 2026-03 mean {{pre.mean():+.0f}} $/day) — "
          f"by month " + ', '.join(f"{{int(k)}}: {{v_:+.0f}}" for k, v_ in x.groupby(x.index // 100).sum().items()))
    print(f"   continuous 2025-26 account: {{len(hp)}} payout(s) in the hole months (${{sum(a for _, a in hp):.0f}}), months {{sorted(int(d // 100) for d, _ in hp)}}; "
          f"a FRESH evaluation started {H0}: {{f['blows']}} blown, {{len(f['pp'])}} payouts, fees ${{f['cost']:.0f}}")
    pm |= set(int(d // 100) for d, _ in r['pp'])
print(f"   combo: calendar months Apr-Aug 2026 with a payout {{sum(1 for m in range(202604, 202609) if m in pm)}} of 5")
"""
r5 = subprocess.run([sys.executable, '-c', snip], env=dict(os.environ, MODE='path', FLAGS_CSV='flags_abkcfg_trades.csv'), capture_output=True, text=True)
say(); say('== 5. The hole months inside the account sims (descriptive)')
for ln in (r5.stdout.strip().splitlines() if r5.returncode == 0 else ['section 5 failed: ' + r5.stderr[-300:]]): say(ln)
open(OUTTXT, 'w').write('\n'.join(L) + '\n')
