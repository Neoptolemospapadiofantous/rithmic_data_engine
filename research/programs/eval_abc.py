#!/usr/bin/env python3
"""eval_abc.py — research/preregistered/2026-11-30_eval_abc.md. Read-only research.
Groups A (account), B (the flag rule), C (which days) of the 2026-11-30 list on the live evaluation's pass rate (Tradeify Growth 50K: NY
flags, ≤ 2 a day, 20 MNQ, skip stop > 30 pts, exit at the pass, day flatten −$1,100, $2,000 end-of-day trailing room). Method of
eval_pass_levers.py; B replays the engine with one knob changed (build-exp/wick_flag_replay_gate). → out/eval_abc.txt, out/eval_abc/"""
import calendar, datetime as dt, json, os, subprocess, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR)); OUT = f'{PR}/out/eval_abc.txt'; OD = f'{PR}/out/eval_abc'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'; BIN = f'{ROOT}/build-exp/wick_flag_replay_gate'
ROOM, LOCK, TARGET, DLL = 2000.0, 100.0, 3000.0, 1100.0
COST, STOPSLIP, PAD = 0.91 + 0.25, 0.25, 1.5
RNG = np.random.default_rng(20261130); NTWIN = 100
os.makedirs(OD, exist_ok=True)
L = []
def say(s=''): print(s, flush=True); L.append(s)
def ymd(d): return dt.date(d // 10000, d // 100 % 100, d % 100)

# ───────────────────────── bars and day features ─────────────────────────
def load(sym):
    X = pd.read_csv(f'{LIVE}/cache/{sym}.csv', header=None, usecols=range(6), names=['t', 'o', 'h', 'l', 'c', 'v'])
    X = X[X.t >= 1598918400].reset_index(drop=True)                      # 2020-09-01 (NY wall-clock epochs)
    X['m'] = (X.t % 86400) // 60; X['dd'] = X.t // 86400; return X
def sessions(X):
    """one row per weekday NY session: 09:30 open, RTH high/low/close, bars, overnight range (18:00 the evening before → 09:30), pre-market volume"""
    R = X[(X.m >= 570) & (X.m <= 959)]
    g = R.groupby('dd'); D = pd.DataFrame({'open': g.o.first(), 'high': g.h.max(), 'low': g.l.min(), 'close': g.c.last(), 'n': g.o.size()})
    t = X.t.values; hi = X.h.values; lo = X.l.values; v = X.v.values; on = []; pm = []
    for dd in D.index:
        t0 = dd * 86400 + 570 * 60; a = np.searchsorted(t, t0 - 55800); b = np.searchsorted(t, t0); c = np.searchsorted(t, t0 - 19800)
        on.append(hi[a:b].max() - lo[a:b].min() if b > a else np.nan); pm.append(v[c:b].sum() if b > c else np.nan)
    D['on'] = on; D['pm'] = pm
    D['d'] = [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in D.index]
    D = D[[ymd(x).weekday() < 5 for x in D.d]]; return D[D.n >= 200].set_index('d')
NQ = load('NQ'); SN = sessions(NQ)
B = NQ[(NQ.m >= 570) & (NQ.m <= 955)].copy()
B['d'] = [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in B.dd]
DAYS = {int(d): g[['m', 'o', 'h', 'l', 'c', 'v']].values for d, g in B.groupby('d') if d in SN.index and d >= 20211101}
del NQ, B
ES = load('ES'); SE = sessions(ES); del ES
ALLS = sorted(DAYS); AIDX = {d: i for i, d in enumerate(ALLS)}
SN['pc'] = SN.close.shift(1); SN['gap'] = SN.open - SN.pc; SN['atr'] = (SN.high - SN.low).rolling(14).mean().shift(1)
SN['gapx'] = SN.gap.abs() / SN.atr; SN['gapx_med'] = SN.gapx.rolling(250).median().shift(1)
SN['on67'] = SN.on.rolling(250).quantile(0.67).shift(1)
SN['eff1'] = ((SN.close - SN.open).abs() / (SN.high - SN.low)).shift(1)
SN['pmx'] = SN.pm / SN.pm.rolling(20).mean().shift(1)
SE['gap'] = SE.open - SE.close.shift(1); SN['esgap'] = SE.gap.reindex(SN.index)
def vix(name):
    V = pd.read_csv(f'{ROOT}/data/regime/{name}_History.csv'); V['d'] = pd.to_datetime(V.DATE, format='%m/%d/%Y').dt.strftime('%Y%m%d').astype(int)
    V = V.sort_values('d'); return V.d.values, V.CLOSE.values
def prior(vd, vc, d): i = np.searchsorted(vd, d) - 1; return vc[i] if i >= 0 else np.nan
vd, vc = vix('VIX'); v9d, v9c = vix('VIX9D')
SN['vix'] = [prior(vd, vc, d) for d in SN.index]; SN['vix9'] = [prior(v9d, v9c, d) for d in SN.index]
FOMC = {int(x.strip().replace('-', '')) for x in open(f'{LIVE}/cache/fomc.txt') if x.strip()}
REL = pd.read_csv(f'{LIVE}/cache/releases.csv', header=None, names=['d', 'k']); NFP = set(REL.d[REL.k == 'nfp'].astype(int))
def opex_week(d):
    x = ymd(d); fr = [w[calendar.FRIDAY] for w in calendar.monthcalendar(x.year, x.month) if w[calendar.FRIDAY]][2]
    f = dt.date(x.year, x.month, fr); return f - dt.timedelta(days=4) <= x <= f
MPOS = {}
for ym, g in pd.Series(ALLS).groupby(pd.Series(ALLS) // 100):
    g = list(g)
    for i, d in enumerate(g): MPOS[d] = (i, len(g) - 1 - i)

# ───────────────────────── flag lists ─────────────────────────
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
FEATC = ['tf', 'mm', 'pole_bars', 'flag_bars', 'pole_x_bar', 'pull', 'flag_range', 'wick', 'close_pos', 'pole_up', 'straight', 'vwap_dist', 'risk_x_bar']
def build_path(a, m0, s, E, close_entry):
    out = None
    for bar in a[np.searchsorted(a[:, 0], m0):]:
        m, o, h, l, c = bar[:5]; pp = [o, l, h, c] if c >= o else [o, h, l, c]
        if out is None:
            if m > m0 + 2: return None
            if close_entry:
                if m == m0: out = [0.0]
                continue
            for i in range(3):
                x, y = pp[i], pp[i + 1]
                if s * (y - x) >= 0 and min(x, y) - 1e-9 <= E <= max(x, y) + 1e-9:
                    out = [0.0] + [s * (q - E) for q in pp[i + 1:]]; break
            if out is None and s * (o - E) >= 0 and m == m0: out = [0.0] + [s * (q - E) for q in pp]
            continue
        if m >= 955: out.append(s * (o - E)); break
        out += [s * (q - E) for q in pp]
    return np.array(out) if out is not None and len(out) > 1 else None
def walk(P, stop, lim):
    if stop >= 0: return 0.0, 'stop'
    a = P[1:]; hs = np.flatnonzero(a <= stop); ht = np.flatnonzero(a >= lim)
    i_s = hs[0] if hs.size else 1 << 30; i_t = ht[0] if ht.size else 1 << 30
    if i_s == i_t: return float(P[-1]), 'eod'
    return (stop, 'stop') if i_s < i_t else (lim, 'target')
class FlagList:
    def __init__(self, path, close_entry=False, feat=False):
        raw = pd.read_csv(path, header=None); F = raw.iloc[:, :12].copy(); F.columns = COLS
        if feat:
            for j, c in enumerate(FEATC): F[c] = raw.iloc[:, 12 + j].values
        F['date'] = F.date.astype(int); F = F[F.date.isin(DAYS)].reset_index(drop=True)
        F['m0'] = F.hhmm.str.slice(0, 2).astype(int) * 60 + F.hhmm.str.slice(3, 5).astype(int); F['s'] = np.where(F.side == 'LONG', 1, -1)
        F['risk'] = (F.entry - F.stop).abs(); F['fs'] = F.s * (F.stop - F.entry); F['ft'] = F.s * (F.tgt - F.entry)
        self.F = F; self.rows = list(F.itertuples()); self.P = [build_path(DAYS[r.date], r.m0, r.s, r.entry, close_entry) for r in self.rows]
        pl = [walk(p, r.fs, r.ft) if p is not None else (np.nan, 'nopath') for p, r in zip(self.P, self.rows)]
        pf = np.array([x[0] for x in pl]); pr = np.array([x[1] for x in pl]); ok = pr != 'nopath'
        self.same = float((pr[ok] == F.reason.values[ok]).mean()) if ok.any() else 0.0
        self.dmean = float(abs((pf[ok] - F.pts.values[ok]).mean())) if ok.any() else 9.9
        self.found = float(ok.mean()); self.valid = self.same >= 0.95 and self.dmean <= 0.5
        self.byday = {}
        for i, r in enumerate(self.rows): self.byday.setdefault(r.date, []).append(i)
    def parity(self): return f'{len(self.rows)} flags · path found {100*self.found:.1f} % · same exit {100*self.same:.1f} % · mean difference {self.dmean:.2f} pt{"" if self.valid else " — INVALID"}'

def replay(name, over=None, env=None, cache=f'{LIVE}/cache'):
    cfg = json.load(open(f'{ROOT}/config/abk_flags_config.json')); cfg.update(over or {})
    cp = f'{OD}/{name}.json'; json.dump(cfg, open(cp, 'w')); out = f'{OD}/{name}.csv'
    e = dict(os.environ); e.update(env or {})
    with open(out, 'w') as fo: subprocess.run([BIN, cp, cache, '20211001', '20261127'], cwd=ROOT, env=e, stdout=fo, stderr=subprocess.DEVNULL, check=True)
    return out

# ───────────────────────── the evaluation ─────────────────────────
def evaluation(start, FL, pol):
    """→ (1 pass / 0 fail / None open, sessions used, index of the last session)"""
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    days = pol.get('days'); keep = pol.get('keep'); maxn = pol.get('maxn', 2); dll = pol.get('dll', DLL); leg = pol.get('leg')
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0; n = 0; halted = False
        if days is None or d in days:
            for i in FL.byday.get(d, ()):
                if n >= maxn: break
                if keep is not None and not keep[i]: continue
                n += 1; r = FL.rows[i]
                if r.risk > 30: continue
                q = 20
                if pol.get('up') and bal >= 1000: q = 30
                if pol.get('down') and bal < 0: q = 10
                if pol.get('qv') is not None: q = int(pol['qv'][i])
                usd = 2.0 * q; p = FL.P[i]
                if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
                else:
                    need = (TARGET - bal - day) / usd + PAD; liq = (-dll - day) / usd + COST + STOPSLIP; stop = max(r.fs, liq); isliq = liq > r.fs
                    if pol.get('split') and min(r.ft, need) > 37.5 and walk(p, stop, 37.5)[1] == 'target':
                        h = usd / 2; pa = (37.5 - COST) * h; f, why = walk(p, stop, min(r.ft, (TARGET - bal - day - pa) / h + PAD))
                        pnl = pa + (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * h
                    else:
                        f, why = walk(p, stop, min(r.ft, need)); pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd
                    liqd = why == 'stop' and isliq
                day += pnl
                if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1, k
                if day <= -dll + 1e-6 or liqd: day = min(day, -dll) if liqd else day; halted = True; break
                if pol.get('stopwin') and pnl > 0: break
        if leg is not None and not halted and d in leg:
            day += leg[d]
            if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1, k
        bal += day
        if bal <= floor: return 0, k - i0 + 1, k
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None, None
STARTS = [d for d in ALLS if 20211126 <= d <= 20260930]
PER = {'MAIN': (20211126, 20251031), 'RECENT': (20251103, 20260930)}
def run(FL, pol):
    R = {s: evaluation(s, FL, pol) for s in STARTS}
    def stat(lo, hi):
        x = [R[s] for s in STARTS if lo <= s <= hi and R[s][0] is not None]; ps = [a[1] for a in x if a[0] == 1]
        return (len(ps) / max(1, len(x)), S.median(ps) if ps else float('nan'), len(x))
    o = {k: stat(*v) for k, v in PER.items()}
    o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; o['R'] = R; return o
def main_rate(FL, pol):
    lo, hi = PER['MAIN']; x = [evaluation(s, FL, pol)[0] for s in STARTS if lo <= s <= hi]; x = [a for a in x if a is not None]
    return sum(x) / max(1, len(x))

say('EVALUATION PASS RATE — GROUPS A, B, C (Tradeify Growth 50K rules; NY flags with the pass exit; each flag replayed on 1-minute bars)')
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv'); say(f'live list: {LV.parity()}')
BASE = run(LV, {}); a0, b0 = BASE['MAIN'], BASE['RECENT']
say(f'LIVE: MAIN {100*a0[0]:.1f} % (median {a0[1]:.0f} sessions, {a0[2]} starts) · RECENT {100*b0[0]:.1f} % (median {b0[1]:.0f}, {b0[2]} starts) — last night 52 % / 48 %')
if not LV.valid or abs(100 * a0[0] - 52) > 1.5 or abs(100 * b0[0] - 48) > 1.5:
    say(); say('VERDICT: INVALID — the program does not reproduce the live rule of 2026-11-30 (52 % / 48 %); nothing is judged')
    open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
WIN = []; NJ = 0
def judge(name, FL, pol, twin=None, note=''):
    """twin: ('flags', keep array) | ('days', allowed set) | None"""
    global NJ
    if not FL.valid: say(f'{name:<34} | INVALID list ({FL.parity()})'); return
    NJ += 1; r = run(FL, pol); a, b = r['MAIN'], r['RECENT']; da, db = 100 * (a[0] - a0[0]), 100 * (b[0] - b0[0])
    yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027))
    c1 = da >= 5 and db >= 5; c2 = a[1] <= a0[1] + 5 and b[1] <= b0[1] + 5; c3 = yrs >= 4; c4 = True; tw = ''
    if twin is not None and c1:
        kind, obj = twin; lo, hi = PER['MAIN']; rates = []
        for _ in range(NTWIN):
            if kind == 'flags':
                k = np.array(obj, dtype=bool); idx = np.arange(len(k)); pick = np.zeros(len(k), dtype=bool); pick[RNG.choice(idx, int(k.sum()), replace=False)] = True
                rates.append(main_rate(FL, dict(pol, keep=pick)))
            else:
                fd = sorted(FL.byday); nkeep = sum(d in obj for d in fd); rates.append(main_rate(FL, dict(pol, days=set(RNG.choice(fd, nkeep, replace=False).tolist()))))
        pct = 100 * float(np.mean(np.array(rates) <= a[0])); c4 = pct >= 95; tw = f' · vs random {pct:.0f}th pct'
    ok = c1 and c2 and c3 and c4
    if ok: WIN.append(name)
    say(f"{name:<34} | {100*a[0]:4.0f}% {a[1]:5.1f} | {100*b[0]:4.0f}% {b[1]:5.1f} | {da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs{tw} | {'RECOMMENDED' if ok else 'no'}{(' · ' + note) if note else ''}")
HDR = 'variant                            | MAIN pass, median sessions | RECENT | vs LIVE (MAIN / RECENT) | years ≥ LIVE | rule'

# ───────────────────────── A ─────────────────────────
say(); say('A — ACCOUNT LEVEL');
def chain(s, kmax):
    for j in range(kmax):
        r, _, k = evaluation(s, LV, {})
        if r is None: return None
        if r == 1: return j + 1
        if k + 1 >= len(ALLS): return None
        s = ALLS[k + 1]
    return 0
for nm, (lo, hi) in PER.items():
    c = [chain(s, 3) for s in STARTS if lo <= s <= hi]; c = [x for x in c if x is not None]; n = len(c)
    second = [x for x in c if x != 1]; p2 = sum(x == 2 for x in second) / max(1, len(second))
    say(f"A1 attempts in sequence, {nm}: pass within 1 = {100*sum(x == 1 for x in c)/n:.0f} % · within 2 = {100*sum(x in (1, 2) for x in c)/n:.0f} % · within 3 = {100*sum(x in (1, 2, 3) for x in c)/n:.0f} % · the attempt right after a failure passes {100*p2:.0f} % ({n} starts)")
say('A2 flags + the 10:00 momentum trade: run 2026-11-29 — 53 → 56–58 %, near miss; not re-run')
say('A14 Lucid Pro 50K rules: same room, lock and target as modelled here — nothing to run'); say(); say(HDR)
def leg_map(fname, risk):
    T = pd.read_csv(f'{LIVE}/reports/{fname}.wf_trades.csv'); T = T[(T.stop_pts > 0) & T.date.isin(DAYS)]; m = {}
    for r in T.itertuples():
        q = int(min(40, max(1, round(risk / (r.stop_pts * 2.0))))); m[int(r.date)] = m.get(int(r.date), 0.0) + (r.gross_pts - 0.91 - 0.5) * 2.0 * q
    return m
for nm, fn in (('A3 + gap retest', 'gap_or_retest__full'), ('A4 + cascade', 'so_cascade__full')):
    for risk in (300, 600): judge(f'{nm} at ${risk} risk', LV, {'leg': leg_map(fn, risk)})
B6 = FlagList(replay('base6', {'max_daily_trades': 6, 'daily_loss_limit': -1e9, 'daily_loss_flatten': -1e9}, {'FEAT': '1'}), feat=True)
r6 = run(B6, {}); say(f"  (6-a-day replay, first two taken: MAIN {100*r6['MAIN'][0]:.0f} % · RECENT {100*r6['RECENT'][0]:.0f} % — should match LIVE; {B6.parity()})")
judge('A5 three flags a day', B6, {'maxn': 3}); judge('A6 one flag a day', LV, {'maxn': 1})
judge('A7 day flatten −$800', LV, {'dll': 800.0}); judge('A7 day flatten −$1,400', LV, {'dll': 1400.0})
judge('A8 stop after a winning flag', LV, {'stopwin': True}); judge('A9 30 MNQ once +$1,000', LV, {'up': True})
judge('A10 10 MNQ while below the start', LV, {'down': True}); judge('A11 half off at +37.5 pts', LV, {'split': True})
def mom(FLx): return np.array([r.s * (r.entry - SN.open.get(r.date, np.nan)) / SN.atr.get(r.date, np.nan) for r in FLx.rows])   # move since the 09:30 open, in ATR, trade direction
ML = mom(LV); judge('A15 20 MNQ strong momentum, else 10', LV, {'qv': np.where(ML >= 0.26, 20, 10)}, note=f'strong = {100*np.mean(ML >= 0.26):.0f} % of flags')
say()
def start_subsets(label, sub):
    for nm, (lo, hi) in PER.items():
        allr = [(s, BASE['R'][s][0]) for s in STARTS if lo <= s <= hi and BASE['R'][s][0] is not None]; res = np.array([x[1] for x in allr]); m = np.array([sub(x[0]) for x in allr])
        if m.sum() < 10: say(f'{label}, {nm}: {int(m.sum())} starts — too few'); continue
        p = res[m].mean(); tw = [res[RNG.choice(len(res), int(m.sum()), replace=False)].mean() for _ in range(1000)]
        say(f'{label}, {nm}: {100*p:.0f} % of {int(m.sum())} starts (all starts {100*res.mean():.0f} %; {100*np.mean(np.array(tw) <= p):.0f}th pct of random start sets)')
for wd, nmw in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri')): start_subsets(f'A12 start on {nmw}', lambda s, wd=wd: ymd(s).weekday() == wd)
DAYNET = {d: sum(LV.rows[i].pts - COST for i in ix if LV.rows[i].risk <= 30) for d, ix in LV.byday.items()}
start_subsets('A13 start after a losing flag day', lambda s: AIDX[s] > 0 and DAYNET.get(ALLS[AIDX[s] - 1], 0.0) < 0)
say('  (A12, A13: neighbouring starts share most of their flags, so the random-set percentile is generous; reported, not judged)')

# ───────────────────────── B ─────────────────────────
say(); say('B — THE FLAG RULE'); say(HDR)
for bi, (nm, over, env, ce) in enumerate((('B15 enter at the break bar close', {'wf_confirm': True}, None, True), ('B16 pole ≥ 4 bars', {'wf_pole_x': 4.0}, None, False),
                          ('B16 pole ≥ 5 bars', {'wf_pole_x': 5.0}, None, False), ('B17 pullback ≤ 0.38', {'wf_pull_hi': 0.38}, None, False),
                          ('B17 pullback ≥ 0.38', {'wf_pull_lo': 0.38}, None, False), ('B19 first pullback only', {'wf_first_pb': True}, None, False),
                          ('B23 stop past the flag', None, {'EXIT_STOP': 'flag'}, False), ('B24 target 75 pts every flag', None, {'EXIT_TGT': 'p75'}, False),
                          ('B26 2-minute chart', {'wf_tfs': '2'}, None, False), ('B26 3-minute chart', {'wf_tfs': '3'}, None, False))):
    try: X = FlagList(replay(f'{nm.split()[0].lower()}_{bi}', over, env), close_entry=ce)
    except Exception as ex: say(f'{nm:<34} | replay failed: {ex}'); continue
    judge(nm, X, {}, note=f'{len(X.rows)} flags')
F6 = B6.F
def vwap_ok(r):
    a = DAYS[r.date]; pv = np.cumsum((a[:, 2] + a[:, 3] + a[:, 4]) / 3 * a[:, 5]); vv = np.cumsum(a[:, 5]); m = a[:, 0]
    i1 = np.searchsorted(m, r.m0) - 1; i0 = np.searchsorted(m, max(570, r.m0 - 16))
    if i1 <= i0 or vv[i0] <= 0: return True
    return r.s * (pv[i1] / vv[i1] - pv[i0] / vv[i0]) > 0
def or_ok(r):
    a = DAYS[r.date]; o = a[a[:, 0] < 585]
    return r.m0 >= 585 and len(o) > 0 and (r.entry > o[:, 2].max() if r.s > 0 else r.entry < o[:, 3].min())
K = {'B18 flag ≤ 3 bars': (F6.flag_bars <= 3).values, 'B18 flag ≥ 5 bars': (F6.flag_bars >= 5).values,
     'B20 VWAP moving with the trade': np.array([vwap_ok(r) for r in B6.rows]), 'B21 entry beyond the 15-min range': np.array([or_ok(r) for r in B6.rows]),
     'B22 entry within 0.5 ATR of open': np.array([abs(r.entry - SN.open.get(r.date, np.nan)) <= 0.5 * SN.atr.get(r.date, np.nan) for r in B6.rows])}
def roc30(r):
    a = DAYS[r.date]; i = np.searchsorted(a[:, 0], r.m0 - 30) - 1; ref = a[i, 4] if i >= 0 else a[0, 1]
    return r.s * (r.entry - ref) / SN.atr.get(r.date, np.nan)
R6 = np.array([roc30(r) for r in B6.rows])
M6 = mom(B6); K['B29 both momentum reads strong'] = (M6 >= 0.26) & (R6 >= 0.20); K['B28 strong momentum only (≥ 0.26 ATR)'] = M6 >= 0.26; K['B28 skip weak momentum (≤ 0)'] = M6 > 0
for nm, k in K.items(): judge(nm, B6, {'keep': k}, twin=('flags', k), note=f'keeps {100*k.mean():.0f} % of flags')
say('B23 stop at the pole midpoint, B25 re-entry after a stop: not in the replay / the engine — not run')
try:
    ec = f'{OD}/es_cache'; os.makedirs(ec, exist_ok=True)
    if not os.path.exists(f'{ec}/NQ.csv'): os.symlink(f'{LIVE}/cache/ES.csv', f'{ec}/NQ.csv')
    E = pd.read_csv(replay('b27_es', None, None, cache=ec), header=None).iloc[:, :12]; E.columns = COLS; E['risk'] = (E.entry - E.stop).abs(); E = E[E.risk > 0]
    E['R'] = (E.pts - 0.10 - 0.25 - 0.25 * (E.reason == 'stop')) / E.risk
    say('B27 the same rule on ES (net R per flag, first two a day): ' + ' · '.join(f"{nm} {E.R[(E.date >= lo) & (E.date <= hi)].mean():+.2f} R on {int(((E.date >= lo) & (E.date <= hi)).sum())} flags" for nm, (lo, hi) in PER.items()))
    N = LV.F[LV.F.risk > 0]; NR = (N.pts - COST - 0.25 * (N.reason == 'stop')) / N.risk
    say('    NQ for comparison: ' + ' · '.join(f"{nm} {NR[(N.date >= lo) & (N.date <= hi)].mean():+.2f} R" for nm, (lo, hi) in PER.items()))
except Exception as ex: say(f'B27 ES: replay failed: {ex}')

# ───────────────────────── C ─────────────────────────
say(); say('C — WHICH DAYS (flags not traded on the other days)'); say(HDR)
FD = sorted(LV.byday); G = SN.reindex(FD)
def dayset(mask): return set(G.index[np.asarray(mask, dtype=bool)].tolist())
wd = np.array([ymd(d).weekday() for d in FD]); ow = np.array([opex_week(d) for d in FD]); edge = np.array([min(MPOS[d]) < 3 for d in FD])
C = [('C28 small gap (below median)', G.gapx < G.gapx_med), ('C28 large gap (above median)', G.gapx >= G.gapx_med),
     ('C29 overnight range top third', G.on >= G.on67), ('C29 overnight range not top third', G.on < G.on67),
     ('C30 VIX < 18', G.vix < 18), ('C30 VIX 18–25', (G.vix >= 18) & (G.vix <= 25)), ('C30 VIX > 25', G.vix > 25),
     ('C31 VIX9D above VIX', G.vix9 > G.vix), ('C31 VIX9D below VIX', G.vix9 <= G.vix),
     ('C32 after a trend day', G.eff1 >= 0.6), ('C32 after a range day', G.eff1 <= 0.3),
     ('C33 skip FOMC days', ~np.isin(FD, list(FOMC))), ('C33 skip NFP days', ~np.isin(FD, list(NFP))),
     ('C34 skip expiry week', ~ow), ('C34 only expiry week', ow)] + \
    [(f'C35 skip {n}', wd != i) for i, n in enumerate(('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'))] + \
    [('C36 skip month start / end', ~edge), ('C36 only month start / end', edge),
     ('C37 skip ES / NQ opposite gaps', ~((G.gap * G.esgap) < 0)), ('C38 pre-market volume > 1.2×', G.pmx > 1.2), ('C38 pre-market volume < 0.8×', G.pmx < 0.8)]
Y = pd.read_csv(f'{ROOT}/data/regime/fred_20261126/DGS10.csv'); Y['v'] = pd.to_numeric(Y.DGS10, errors='coerce'); Y = Y.dropna(subset=['v'])
yd = Y.observation_date.str.replace('-', '').astype(int).values; ych = np.r_[np.nan, np.diff(Y.v.values)]
def ychg(d): i = np.searchsorted(yd, d) - 1; return ych[i] if i >= 1 else np.nan
YC = np.array([ychg(d) for d in FD]); C += [('C39 10-year yield flat the day before', np.abs(YC) <= 0.05), ('C39 10-year yield moved the day before', np.abs(YC) > 0.05)]
for nm, mask in C:
    mask = np.asarray(pd.Series(np.asarray(mask)).fillna(False), dtype=bool); ds = dayset(mask)
    judge(nm, LV, {'days': ds}, twin=('days', ds), note=f'trades {100*mask.mean():.0f} % of flag days')

say(); say(f"VERDICT: {'PASS (' + '; '.join(WIN) + ')' if WIN else 'FAIL'} — {len(WIN)} of {NJ} judged variants beat the live evaluation rule on every check (≥ +5 points MAIN and RECENT, median sessions, 4 of 5 years, random selection)")
open(OUT, 'w').write('\n'.join(L) + '\n')
