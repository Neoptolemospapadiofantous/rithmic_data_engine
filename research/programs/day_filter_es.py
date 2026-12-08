#!/usr/bin/env python3
"""day_filter_es.py — research/preregistered/2026-12-07_day_filter_es.md. Read-only research.
The live flag day filter (small opening gap AND not expiry week) on another market: the same flag rule on ES (the NQ early years were
judged on 2026-12-06, day_filter_oos.py: NOT CONFIRMED on the pass rate — not re-run; NQ is printed here in R for reference only).
Lists come from build-exp/wick_flag_replay_gate (config/abk_flags_config.json, wf_to 90, no expiry-week skip). R per flag, no account.
→ out/day_filter_es.txt (+ out/day_filter_es/*.csv, the two lists)"""
import os, json, subprocess, calendar, datetime as dt, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
OUT = f'{PR}/out/day_filter_es.txt'; OD = f'{PR}/out/day_filter_es'; os.makedirs(OD, exist_ok=True)
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'; BIN = f'{ROOT}/build-exp/wick_flag_replay_gate'
SKIP = 'research/programs/inputs_earnings/megacap_earnings_edgar.txt,config/skip_days/cpi.txt,config/skip_days/fomc.txt'
COSTS = {'NQ': (0.25, 0.25, 0.25), 'ES': (0.10, 0.25, 0.25)}   # cost, slip, one more slip on a stop exit (points)
CUT = 20211126; A0 = 20110901
L = []
def say(s=''): print(s, flush=True); L.append(s)
def done(v): say(); say(v); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit

def sessions(sym):
    X = pd.read_csv(f'{LIVE}/cache/{sym}.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
    X['m'] = (X.t % 86400) // 60; X['dd'] = X.t // 86400; R = X[(X.m >= 570) & (X.m <= 959)]; g = R.groupby('dd')
    SN = pd.DataFrame({'open': g.o.first(), 'high': g.h.max(), 'low': g.l.min(), 'close': g.c.last(), 'n': g.o.size()})
    SN['d'] = [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in SN.index]
    SN = SN[[dt.date(d // 10000, d // 100 % 100, d % 100).weekday() < 5 for d in SN.d]]; SN = SN[SN.n >= 200].set_index('d')
    SN['gap'] = SN.open - SN.close.shift(1); SN['atr'] = (SN.high - SN.low).rolling(14).mean().shift(1)
    SN['gapx'] = SN.gap.abs() / SN.atr; SN['gapx_med'] = SN.gapx.rolling(250).median().shift(1)
    return SN
def opex_week(d):
    x = dt.date(d // 10000, d // 100 % 100, d % 100); fr = [w[calendar.FRIDAY] for w in calendar.monthcalendar(x.year, x.month) if w[calendar.FRIDAY]][2]
    f = dt.date(x.year, x.month, fr); return f - dt.timedelta(days=4) <= x <= f
def make(sym, last):
    c = json.load(open(f'{ROOT}/config/abk_flags_config.json')); c.update({'wf_to': 90, 'wf_skip_news': SKIP})
    cf = f'{OD}/{sym}.json'; json.dump(c, open(cf, 'w'), indent=1); out = f'{OD}/{sym}.csv'; cdir = f'{LIVE}/cache'
    if sym != 'NQ':                                   # the replay reads CACHE_DIR/NQ.csv: give it a folder whose NQ.csv is the other market
        cdir = f'{OD}/cache_{sym}'; os.makedirs(cdir, exist_ok=True); ln = f'{cdir}/NQ.csv'
        if os.path.islink(ln): os.unlink(ln)
        os.symlink(f'{LIVE}/cache/{sym}.csv', ln)
    with open(out, 'w') as fo:
        rc = subprocess.run(['nice', '-n', '19', BIN, cf, cdir, '20100701', str(last)], cwd=ROOT, stdout=fo, stderr=subprocess.DEVNULL).returncode
    if rc != 0 or os.path.getsize(out) == 0: done(f'VERDICT: INVALID — the replay failed for {sym} (exit {rc}); nothing is judged')
    F = pd.read_csv(out, header=None).iloc[:, :12].copy()
    F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    co, sl, ss = COSTS[sym]; F['risk'] = (F.entry - F.stop).abs().clip(lower=0.25); st = (F.reason == 'stop').astype(float)
    F['R'] = (F.pts - co - sl - ss * st) / F.risk; F['G'] = F.pts / F.risk; F['date'] = F.date.astype(int)
    return F

def arm(name, F, SN, lo, hi, rng, judged=True):
    F = F[(F.date >= lo) & (F.date <= hi) & F.date.isin(SN.index[SN.gapx_med.notna()])]
    days = np.array(sorted(F.date.unique()));
    if len(days) < 100: say(f'{name}: only {len(days)} flag days — not judged'); return False
    small = {int(d) for d in days if SN.gapx[d] < SN.gapx_med[d]}; noex = {int(d) for d in days if not opex_week(int(d))}; filt = small & noex
    byday = {int(d): g.R.values for d, g in F.groupby('date')}
    def mean_on(ds):
        v = [byday[d] for d in ds]; return float(np.concatenate(v).mean()) if v else float('nan')
    def row(label, ds):
        ds = set(ds); S_ = F[F.date.isin(ds)]; O_ = F[~F.date.isin(ds)]
        return (f"  {label:<34} {100*len(ds)/len(days):4.0f} % of flag days · {len(S_):5d} flags · net {S_.R.mean():+.3f} R (gross {S_.G.mean():+.3f}, {100*(S_.pts > 0).mean():.0f} % positive)"
                f" · other days net {O_.R.mean():+.3f} R on {len(O_)}")
    say(); say(f"{name}: {lo} → {hi} · {len(days)} flag days · {len(F)} flags · all days net {F.R.mean():+.3f} R (gross {F.G.mean():+.3f})")
    say(row('FILTER small gap AND not expiry wk', filt)); say(row('  small gap only (not judged)', small)); say(row('  not expiry week only (not judged)', noex))
    rf = mean_on(filt); ra = float(F.R.mean())
    rnd = np.array([mean_on(rng.choice(days, len(filt), replace=False).tolist()) for _ in range(1000)]); p95 = float(np.percentile(rnd, 95))
    pct = float((rnd < rf).mean() * 100)
    mid = days[len(days) // 2]; halves = []
    for nm, dd in (('first half', [d for d in days if d < mid]), ('second half', [d for d in days if d >= mid])):
        fi = [d for d in dd if d in filt]; ot = [d for d in dd if d not in filt]; a, b = mean_on(fi), mean_on(ot); halves.append(a > b)
        say(f"  {nm} ({dd[0]} → {dd[-1]}): FILTER {a:+.3f} R on {len(fi)} days · other {b:+.3f} R on {len(ot)} days · {'above' if a > b else 'NOT above'}")
    c1, c2, c3 = rf > ra, rf > p95, all(halves)
    say(f"  random sets of {len(filt)} flag days: mean {rnd.mean():+.3f} R, 95th percentile {p95:+.3f} R; FILTER {rf:+.3f} R = {pct:.0f}th percentile")
    if judged: say(f"  rule: above all days {'yes' if c1 else 'NO'} · above the 95th percentile of random {'yes' if c2 else 'NO'} · above the other days in both halves {'yes' if c3 else 'NO'} → {'CONFIRMED' if c1 and c2 and c3 else 'not confirmed'}")
    else: say('  (reference only, not judged)')
    return c1 and c2 and c3

say('THE FLAG DAY FILTER (small opening gap AND not expiry week) ON ANOTHER MARKET, ES — net R per flag, no account')
SNQ = sessions('NQ'); SES = sessions('ES'); last = int(SNQ.index.max())
FNQ = make('NQ', last); FES = make('ES', last)
say(f"lists: NQ {len(FNQ)} flags {FNQ.date.min()} → {FNQ.date.max()} · ES {len(FES)} flags {FES.date.min()} → {FES.date.max()} (entries 09:30–11:00, skips: earnings, CPI, Fed days)")
if len(FNQ) < 1000 or len(FES) < 500: done('VERDICT: INVALID — a list is too short to judge; nothing is judged')
rng = np.random.default_rng(20261207); WIN = []
for nm, F, SN, lo, hi in (('A  ES, the years before the filter\'s data', FES, SES, A0, CUT - 1), ('B  ES, the filter\'s own years', FES, SES, CUT, last)):
    if arm(nm, F, SN, lo, hi, rng): WIN.append(nm.split()[0])
arm('REFERENCE  NQ, the years before (pass rate judged 2026-12-06: NOT CONFIRMED)', FNQ, SNQ, A0, CUT - 1, rng, judged=False)
arm('REFERENCE  NQ, the filter\'s own years', FNQ, SNQ, CUT, last, rng, judged=False)
say(); say('limit: the filter was chosen for the pass rate from a low-room start, not for R per flag; "not confirmed" here is not "proved useless".')
done(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of 2 — confirmed on arm ' + ', '.join(WIN) if WIN else 'FAIL 0 of 2 — the day filter is not confirmed on ES'} "
     f"(bar per arm: net R per flag on filter days above all days, above the 95th percentile of 1,000 random day sets, above the other days in both halves)")
