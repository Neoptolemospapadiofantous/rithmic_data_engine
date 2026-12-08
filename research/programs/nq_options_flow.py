#!/usr/bin/env python3
"""nq_options_flow.py — research/preregistered/2026-12-07_nq_options_flow.md. Read-only research.
Intraday NQ options flow (CME trades with the aggressor side, every NQ option product) as a gate on the live flag rule and as a
10:00 direction trade. Shared code of eval_from_962.py unchanged. → out/nq_options_flow.txt (+ out/nq_options_flow/flow_1m.csv, base.csv)"""
import os, re, glob, json, subprocess, calendar, datetime as dt, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__))
src3 = open(f'{PR}/eval_from_962.py').read()
src3 = src3[:src3.index("say('THE EVALUATION FROM $962")]
assert src3.count('eval_from_962.txt') >= 2
exec(src3.replace('eval_from_962.txt', 'nq_options_flow.txt'))
L.clear(); OUT = f'{PR}/out/nq_options_flow.txt'; OD = f'{PR}/out/nq_options_flow'; os.makedirs(OD, exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(PR)); BIN = f'{ROOT}/build-exp/wick_flag_replay_gate'
DB = '/media/theone/381C48C51C48803C/databento_20261110'; TR = f'{DB}/nq_opt_trades'; DEF = f'{DB}/nq_opt_defs_check'
SKIPS = 'research/programs/inputs_earnings/megacap_earnings_edgar.txt,config/skip_days/cpi.txt,config/skip_days/fomc.txt,config/skip_days/opex_week.txt'
P0 = 20220502                                             # first session with option trades in the purchase
def done(v): say(); say(v); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit

# ---- option terms from the CME symbol: ROOT + month letter + year digit, space, C/P + strike ----
SYM = re.compile(r'^(NQ|QNE|QN[1-4]|Q[1-5][A-D])([FGHJKMNQUVXZ])(\d) ([CP])(\d+)$'); MON = {c: i + 1 for i, c in enumerate('FGHJKMNQUVXZ')}
def nth_weekday(y, m, wd, n):
    ds = [d for d in calendar.Calendar().itermonthdates(y, m) if d.month == m and d.weekday() == wd]; return ds[n - 1] if n <= len(ds) else None
def expiry(root, y, m):
    """the product's expiry DAY by its name (checked below against one month of CME definitions)"""
    if root == 'NQ': return nth_weekday(y, m, 4, 3)                                   # third Friday
    if root == 'QNE':                                                                  # last business day of the month
        d = dt.date(y, m, calendar.monthrange(y, m)[1])
        while d.weekday() > 4: d -= dt.timedelta(days=1)
        return d
    if root.startswith('QN'): return nth_weekday(y, m, 4, int(root[2]))                # n-th Friday
    return nth_weekday(y, m, 'ABCD'.index(root[2]), int(root[1]))                      # Q<n><A-D>: n-th Monday … Thursday
def terms(sym, trade_year):
    mt = SYM.match(sym)
    if not mt: return None
    root, ml, yd, cp, _ = mt.groups(); y = trade_year // 10 * 10 + int(yd)
    if y < trade_year - 1: y += 10
    return root, expiry(root, y, MON[ml]), cp

say('INTRADAY NQ OPTIONS FLOW — CME trades with the aggressor side, every NQ option product; flags gate and 10:00 direction trade')
# check the expiry rule against one month of definitions (instrument facts, no outcomes)
dfs = sorted(glob.glob(f'{DEF}/*.csv.zst'))
if dfs:
    Dd = pd.concat([pd.read_csv(f, usecols=lambda c: c in ('raw_symbol', 'symbol', 'expiration', 'ts_event'), dtype=str) for f in dfs]).drop_duplicates()
    sc = 'raw_symbol' if 'raw_symbol' in Dd.columns else 'symbol'; Dd = Dd[Dd[sc].str.match(SYM.pattern, na=False)].drop_duplicates(sc)
    ex = pd.to_datetime(Dd.expiration, utc=True).dt.tz_convert('America/New_York').dt.date; ty = pd.to_datetime(Dd.ts_event, utc=True).dt.year
    okc = {}; bad = []
    for s_, e_, y_ in zip(Dd[sc], ex, ty):
        t_ = terms(s_, int(y_)); r_ = t_[0]; a = okc.setdefault(r_, [0, 0]); a[1] += 1
        if t_[1] == e_: a[0] += 1
        elif len(bad) < 6: bad.append(f'{s_}: rule {t_[1]} vs CME {e_}')
    tot = sum(a[1] for a in okc.values()); hit = sum(a[0] for a in okc.values())
    say(f"expiry rule against CME definitions ({len(dfs)} file(s), {tot} option symbols): {100*hit/max(1,tot):.1f} % the same day" + (' · misses: ' + '; '.join(bad) if bad else ''))
    say('  by product: ' + ' · '.join(f"{r} {a[0]}/{a[1]}" for r, a in sorted(okc.items())))
    if hit < 0.98 * tot: done('VERDICT: INVALID — the expiry rule does not match CME definitions on ≥ 98 % of symbols; nothing is judged')
else: say('expiry rule: NOT checked (no definitions file found)')

# ---- per-minute signed flow ----
NEXT = {d: ALLS[i + 1] if i + 1 < len(ALLS) else None for i, d in enumerate(ALLS)}
rows = []; n_all = n_sym = n_side = 0; prods = {}
files = sorted(glob.glob(f'{TR}/*.csv.zst'))
if not files: done(f'VERDICT: INVALID — no trade files in {TR}; nothing is judged')
for f in files:
    T = pd.read_csv(f, usecols=['ts_event', 'side', 'price', 'size', 'symbol'], dtype={'side': str, 'symbol': str})
    n_all += len(T); T = T[T.symbol.str.match(SYM.pattern, na=False)]; n_sym += len(T); T = T[T.side.isin(['A', 'B'])]; n_side += len(T)
    if T.empty: continue
    ts = pd.to_datetime(T.ts_event, utc=True).dt.tz_convert('America/New_York')
    T['d'] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(int); T['m'] = ts.dt.hour * 60 + ts.dt.minute; T['yr'] = ts.dt.year
    T = T[(T.m >= 570) & (T.m <= 959)]
    if T.empty: continue
    u = T[['symbol', 'yr']].drop_duplicates(); tm = {(s_, y_): terms(s_, int(y_)) for s_, y_ in zip(u.symbol, u.yr)}
    k = list(zip(T.symbol, T.yr)); T['root'] = [tm[x][0] for x in k]; T['exp'] = [int(tm[x][1].strftime('%Y%m%d')) if tm[x][1] else 0 for x in k]; T['cp'] = [tm[x][2] for x in k]
    for r_, c_ in T.root.value_counts().items(): prods[r_] = prods.get(r_, 0) + int(c_)
    sg = np.where((T.side == 'B') == (T.cp == 'C'), 1.0, -1.0); w = T['size'].astype(float) * T.price.astype(float) * 20.0
    T['w'] = w; T['sw'] = sg * w; T['near'] = (T.exp == T.d) | (T.exp == T.d.map(NEXT))
    for near, G in ((0, T), (1, T[T.near])):
        a = G.groupby(['d', 'm']).agg(sw=('sw', 'sum'), w=('w', 'sum'), n=('size', 'sum')).reset_index(); a['near'] = near; rows.append(a)
FM = pd.concat(rows); FM.to_csv(f'{OD}/flow_1m.csv', index=False)
say(f"trades read: {n_all:,} · option outrights {n_sym:,} ({100*n_sym/max(1,n_all):.1f} %; the rest are spreads and other symbols, left out) · with an aggressor side {n_side:,} ({100*(n_sym-n_side)/max(1,n_sym):.1f} % of outrights had none, left out) · the feed carries no block trades")
say('RTH trades by product: ' + ' · '.join(f"{r} {c:,}" for r, c in sorted(prods.items(), key=lambda x: -x[1])))
FLOW = {}                                                  # (near, day) → arrays over minutes 570..959: cumulative flow ratio, contracts
for (near, d), G in FM.groupby(['near', 'd']):
    sw = np.zeros(390); w = np.zeros(390); n = np.zeros(390); ix = G.m.values - 570; sw[ix] = G.sw.values; w[ix] = G.w.values; n[ix] = G.n.values
    cw = np.cumsum(w); FLOW[(int(near), int(d))] = (np.divide(np.cumsum(sw), cw, out=np.zeros(390), where=cw > 0), np.cumsum(n))
def reading(near, d, m):
    """FLOW from 09:30 through minute m (inclusive); 0 = no reading"""
    x = FLOW.get((near, d))
    if x is None or m < 570: return 0
    i = min(m, 959) - 570; f, n = x[0][i], x[1][i]
    return 0 if abs(f) < 0.10 or n < 200 else (1 if f > 0 else -1)
ODAYS = sorted({d for (nr, d) in FLOW if nr == 0}); say(f"sessions with option trades: {len(ODAYS)} ({ODAYS[0]} → {ODAYS[-1]})")

# ---- the live rule's list and day sets ----
CFG = json.load(open(f'{ROOT}/config/abk_flags_config.json')); CFG.update({'wf_to': 90, 'wf_skip_news': SKIPS}); json.dump(CFG, open(f'{OD}/base.json', 'w'), indent=1)
with open(f'{OD}/base.csv', 'w') as fo:
    rc = subprocess.run(['nice', '-n', '19', BIN, f'{OD}/base.json', f'{LIVE}/cache', '20211001', str(ALLS[-1])], cwd=ROOT, stdout=fo, stderr=subprocess.DEVNULL).returncode
if rc != 0 or os.path.getsize(f'{OD}/base.csv') == 0: done(f'VERDICT: INVALID — the replay failed (exit {rc}); nothing is judged')
BL = FlagList(f'{OD}/base.csv'); say(f'list (the live rule): {BL.parity()}')
if not BL.valid: done('VERDICT: INVALID — the list fails its parity check; nothing is judged')
X = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c']); X = X[X.t >= 1598918400]
X['m'] = (X.t % 86400) // 60; X['dd'] = X.t // 86400; R = X[(X.m >= 570) & (X.m <= 959)]; g = R.groupby('dd')
SN = pd.DataFrame({'open': g.o.first(), 'high': g.h.max(), 'low': g.l.min(), 'close': g.c.last(), 'n': g.o.size()})
SN['d'] = [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in SN.index]
SN = SN[[dt.date(d // 10000, d // 100 % 100, d % 100).weekday() < 5 for d in SN.d]]; SN = SN[SN.n >= 200].set_index('d')
SN['gap'] = SN.open - SN.close.shift(1); SN['atr'] = (SN.high - SN.low).rolling(14).mean().shift(1)
SN['gapx'] = SN.gap.abs() / SN.atr; SN['gapx_med'] = SN.gapx.rolling(250).median().shift(1)
del X, R
SMALL = {int(d) for d in SN.index if SN.gapx[d] < SN.gapx_med[d]}

def ev_seq(seq, i0, FL, keep, hmax=H):
    """the live rule from a FRESH start over a run of sessions; keep = None (every flag) or the set of list rows the gate lets through
    (a flag the gate refuses is not entered and uses none of the day's two)"""
    bal = 0.0; floor = -ROOM
    for k in range(i0, min(len(seq), i0 + hmax)):
        d = seq[k]; day = 0.0; n = 0
        if d in SMALL:
            for i in FL.byday.get(d, ()):
                if n >= 2: break
                if keep is not None and i not in keep: continue
                r = FL.rows[i]; p = FL.P[i]; n += 1
                if r.risk > 40.0: continue
                usd = 40.0
                if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
                else:
                    need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP; lim = min(r.ft, need)
                    f, why = one(FL, i, None, lim, liq, need)
                    pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and f <= liq + 1e-9 and liq > r.fs
                day += pnl
                if bal + day >= TARGET - 1e-6: return 1
                if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
        bal += day
        if bal <= floor: return 0
        floor = max(floor, min(bal - ROOM, LOCK))
    return None
PS = [s for s in STARTS if s >= P0]; I0 = AIDX[PS[0]]; N = len(PS); REAL = ALLS[I0:]; POOL = ALLS[I0:I0 + N]
def rate(seq, keep): return sum(1 for i in range(N) if ev_seq(seq, i, BL, keep) == 1) / N
TAKEN = [i for d in sorted(BL.byday) if P0 <= d and d in SMALL for i in BL.byday[d] if BL.rows[i].risk <= 40.0]      # the live rule's flags (stop ≤ 40)
Rf = {i: (BL.rows[i].pts - COST - STOPSLIP * (BL.rows[i].reason == 'stop')) / max(BL.rows[i].risk, 0.25) for i in TAKEN}
GATE = {}
for nm, near in (('FALL', 0), ('F01', 1)):
    ag = {i for i in range(len(BL.rows)) if reading(near, BL.rows[i].date, BL.rows[i].m0 - 1) == BL.rows[i].s}
    GATE[nm] = ag
rng = np.random.default_rng(20261207)
def synth():
    seq = []
    while len(seq) < N + H:
        j = int(rng.integers(0, N)); seq += [POOL[(j + q) % N] for q in range(20)]
    return seq[:N + H]
CAL = [synth() for _ in range(200)]; base_b = np.array([rate(q, None) for q in CAL]); base_r = rate(REAL, None)
say(); say(f"FLAGS — evaluation from a FRESH start, {N} starts {PS[0]} → {PS[-1]}; the live rule passes {100*base_r:.0f} % within 40 sessions (bootstrap 5th–95th {100*np.percentile(base_b,5):.0f}–{100*np.percentile(base_b,95):.0f} %); its flags in the period: {len(TAKEN)}, net {np.mean(list(Rf.values())):+.3f} R")
WIN = []; mid = BL.rows[TAKEN[len(TAKEN) // 2]].date
for j, (nm, label) in enumerate((('FALL', '1 flags only with the flow, every expiry'), ('F01', '2 flags only with the flow, 0–1 day options'))):
    ag = GATE[nm]; tk = [i for i in TAKEN if i in ag]; ds = [i for i in TAKEN if reading(0 if nm == 'FALL' else 1, BL.rows[i].date, BL.rows[i].m0 - 1) == -BL.rows[i].s]
    if len(tk) < 30: say(f"{label}: only {len(tk)} flags pass the gate — not judged (counts as a fail)"); continue
    r_real = rate(REAL, ag); dd = (np.array([rate(q, ag) for q in CAL]) - base_b) * 100; p5, p50, p95 = np.percentile(dd, [5, 50, 95])
    mine = float(np.mean([Rf[i] for i in tk])); rnd = np.array([np.mean([Rf[i] for i in rng.choice(TAKEN, len(tk), replace=False)]) for _ in range(1000)]); r95 = float(np.percentile(rnd, 95))
    hv = []
    for lo_, hi_ in ((0, mid - 1), (mid, 99999999)):
        a = [Rf[i] for i in tk if lo_ <= BL.rows[i].date <= hi_]; b = [Rf[i] for i in TAKEN if lo_ <= BL.rows[i].date <= hi_]; hv.append((np.mean(a) if a else float('nan'), np.mean(b), len(a)))
    ca, cb, cc = p5 > 0, mine > r95, all(a > b for a, b, _ in hv); ok = ca and cb and cc
    if ok: WIN.append(label)
    say(f"{label}: {len(tk)} of {len(TAKEN)} flags with the flow ({len(ds)} against it, {len(TAKEN)-len(tk)-len(ds)} no reading)")
    say(f"   pass rate {100*r_real:.0f} % vs {100*base_r:.0f} % · paired bootstrap difference 5th {p5:+.1f} · median {p50:+.1f} · 95th {p95:+.1f} points → {'above 0' if ca else 'NOT above 0'}")
    say(f"   net R per flag: with the flow {mine:+.3f} · against it {np.mean([Rf[i] for i in ds]) if ds else float('nan'):+.3f} · random subsets of {len(tk)}: mean {rnd.mean():+.3f}, 95th percentile {r95:+.3f} ({100*(rnd < mine).mean():.0f}th percentile) → {'above' if cb else 'NOT above'}")
    say(f"   halves (split {mid}): " + ' · '.join(f"gate {a:+.3f} R on {k} vs all {b:+.3f}" for a, b, k in hv) + f" → {'holds in both' if cc else 'does NOT hold in both'} → {'RECOMMENDED' if ok else 'no'}")

say(); say('DIRECTION — one trade a day at the 10:00 close on the side of the flow 09:30–10:00, exit 15:55, 0.50 point cost and slip, no stop')
for nm, near, label in (('FALL', 0, '3 the flow side, every expiry'), ('F01', 1, '4 the flow side, 0–1 day options')):
    tr = []
    for d in ODAYS:
        a = DAYS.get(d)
        if a is None: continue
        e = a[a[:, 0] == 599]; x = a[a[:, 0] == 955]; o = a[a[:, 0] == 570]
        if not len(e) or not len(x) or not len(o): continue
        sd = reading(near, d, 599)
        if sd == 0: continue
        g_ = sd * (x[0][1] - e[0][4]); mv = np.sign(e[0][4] - o[0][1]); tr.append((d, g_ - 0.5, int(mv), sd))
    if len(tr) < 100: say(f"{label}: only {len(tr)} days with a reading — not judged (counts as a fail)"); continue
    p = np.array([t[1] for t in tr]); t_ = p.mean() / p.std(ddof=1) * np.sqrt(len(p)); h = len(p) // 2; h1, h2 = p[:h].mean(), p[h:].mean()
    dis = [t for t in tr if t[2] != 0 and t[2] != t[3]]; fl = np.mean([t[1] for t in dis]) if dis else float('nan'); mvp = np.mean([-(t[1] + 0.5) - 0.5 for t in dis]) if dis else float('nan')
    agr = [t[1] for t in tr if t[2] == t[3]]
    ok = p.mean() > 0 and t_ >= 3 and h1 > 0 and h2 > 0 and len(dis) >= 30 and fl > mvp
    if ok: WIN.append(label)
    say(f"{label}: {len(p)} days with a reading of {len(ODAYS)} · net {p.mean():+.2f} pts a trade, t {t_:+.2f}, {100*(p > 0).mean():.0f} % positive · halves {h1:+.2f} / {h2:+.2f}")
    say(f"   agrees with the 09:30→10:00 move on {len(agr)} days ({np.mean(agr) if agr else float('nan'):+.2f} pts) · disagrees on {len(dis)}: the flow side {fl:+.2f} pts vs the move's side {mvp:+.2f} pts → {'PASS' if ok else 'no'}")
yrs = sorted({d // 10000 for d in ODAYS})
say(); say('by year, net R of the live rule\'s flags with / against the every-expiry flow: ' + ' · '.join(
    f"{y}: {np.mean([Rf[i] for i in TAKEN if i in GATE['FALL'] and BL.rows[i].date // 10000 == y] or [float('nan')]):+.2f} / "
    f"{np.mean([Rf[i] for i in TAKEN if reading(0, BL.rows[i].date, BL.rows[i].m0 - 1) == -BL.rows[i].s and BL.rows[i].date // 10000 == y] or [float('nan')]):+.2f}" for y in yrs))
cm = [(reading(0, d, 599), np.sign(DAYS[d][DAYS[d][:, 0] == 599][0][4] - DAYS[d][0][1])) for d in ODAYS if d in DAYS and len(DAYS[d][DAYS[d][:, 0] == 599])]
cm = [(a, b) for a, b in cm if a != 0 and b != 0]
say(f"the every-expiry flow side at 10:00 equals the side of the move since the open on {100*np.mean([a == b for a, b in cm]):.0f} % of {len(cm)} days")
say('limits: one period of 4.5 years; the market-maker / customer split (the reel\'s top tool) is not in this data; forward use needs a live options feed.')
done(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of 4 — ' + '; '.join(WIN) if WIN else 'FAIL 0 of 4 — intraday NQ options flow adds nothing to the flags or to the 10:00 direction'}")
