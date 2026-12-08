#!/usr/bin/env python3
"""pass_rate_range.py — research/preregistered/2026-12-07_pass_rate_range.md. Read-only research.
How wide is the evaluation's pass rate (block bootstrap of the calendar), is the day filter's gain larger than that noise, how many
failed evaluations in a row are ordinary, fee dollars per pass, and the pass rate if 2 NQ costs $5 a contract.
Shared code of eval_from_962.py unchanged. → out/pass_rate_range.txt (+ out/pass_rate_range/base.csv, the list)"""
import os, json, time, subprocess, calendar, datetime as dt, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__))
src3 = open(f'{PR}/eval_from_962.py').read()
src3 = src3[:src3.index("say('THE EVALUATION FROM $962")]
assert src3.count('eval_from_962.txt') >= 2
exec(src3.replace('eval_from_962.txt', 'pass_rate_range.txt'))
L.clear(); OUT = f'{PR}/out/pass_rate_range.txt'; OD = f'{PR}/out/pass_rate_range'; os.makedirs(OD, exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(PR)); BIN = f'{ROOT}/build-exp/wick_flag_replay_gate'
SKIPS = ('research/programs/inputs_earnings/megacap_earnings_edgar.txt,config/skip_days/cpi.txt,config/skip_days/fomc.txt,config/skip_days/opex_week.txt')
def done(v): say(); say(v); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit

def ev_seq(seq, i0, FL, v, bal0, floor0, hmax=None):
    """ev3 of eval_from_962.py over ANY run of sessions `seq` (real dates, repeats allowed) → (1 / 0 / None, sessions used)"""
    bal = bal0; floor = floor0; cap = v.get('cap', 40.0); days = v.get('days'); end = len(seq) if hmax is None else min(len(seq), i0 + hmax)
    for k in range(i0, end):
        d = seq[k]; day = 0.0
        if days is None or d in days:
            for i in FL.byday.get(d, ())[:2]:
                r = FL.rows[i]; p = FL.P[i]
                if cap is not None and r.risk > cap: continue
                usd = 40.0
                if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
                else:
                    need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP; lim = min(r.ft, need)
                    f, why = one(FL, i, None, lim, liq, need)
                    pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and f <= liq + 1e-9 and liq > r.fs
                day += pnl
                if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1
                if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
        bal += day
        if bal <= floor: return 0, k - i0 + 1
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None

say('HOW SURE IS THE PASS RATE, AND WHEN IS THE LIVE RECORD BROKEN (Lucid Pro 50K evaluation; NY flags, 20 MNQ = $40 a point; 1-minute paths)')
CFG = json.load(open(f'{ROOT}/config/abk_flags_config.json')); CFG.update({'wf_to': 90, 'wf_skip_news': SKIPS})
json.dump(CFG, open(f'{OD}/base.json', 'w'), indent=1)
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
RULES = {'LIVE (small-gap days)': dict(days=SMALL), 'EVERY DAY (no gap-size filter)': dict(days=None)}
STATES = {'FRESH': (0.0, -ROOM), 'NOW': (BAL0, FLOOR0)}
# check: this loop on the real calendar = eval_from_962.py's loop
a_ = [ev3(s, BL, dict(days=SMALL))[:2] for s in STARTS]; b_ = [ev_seq(ALLS, AIDX[s], BL, dict(days=SMALL), BAL0, FLOOR0) for s in STARTS]
say(f"check, this program's loop against eval_from_962.py's loop: {'identical' if a_ == b_ else 'DIFFERENT'}")
if a_ != b_: done("VERDICT: INVALID — the evaluation loop of this program differs from eval_from_962.py; nothing is judged")

I0 = AIDX[STARTS[0]]; N = len(STARTS); REAL = ALLS[I0:]                      # real run of sessions; starts = its first N
def rate(seq, n, v, st): return sum(1 for i in range(n) if ev_seq(seq, i, BL, v, st[0], st[1], H)[0] == 1) / n
def table(): return {(rn, sn): rate(REAL, N, v, st) for rn, v in RULES.items() for sn, st in STATES.items()}
REALR = table()

say(); say('1. THE RANGE — circular block bootstrap of the calendar (blocks of 20 sessions), pass = within 40 sessions')
POOL = ALLS[I0:I0 + N]; rng = np.random.default_rng(20261207)
def synth():
    seq = []
    while len(seq) < N + H:
        j = int(rng.integers(0, N)); seq += [POOL[(j + q) % N] for q in range(20)]
    return seq[:N + H]
t0 = time.time(); first = synth(); r1 = {(rn, sn): rate(first, N, v, st) for rn, v in RULES.items() for sn, st in STATES.items()}; per = time.time() - t0
NB = int(max(100, min(200, 1200 // max(per, 0.01)))); BOOT = [r1]
for _ in range(NB - 1):
    q = synth(); BOOT.append({(rn, sn): rate(q, N, v, st) for rn, v in RULES.items() for sn, st in STATES.items()})
say(f'{NB} synthetic calendars of {N} starts each ({per:.1f} s a calendar)')
PCT = {}
for rn in RULES:
    for sn in STATES:
        x = np.array([b[(rn, sn)] for b in BOOT]) * 100; PCT[(rn, sn)] = np.percentile(x, [5, 50, 95])
        say(f"  {rn:<32} {sn:<5} real calendar {100*REALR[(rn, sn)]:4.0f} % · bootstrap 5th {PCT[(rn, sn)][0]:4.0f} % · median {PCT[(rn, sn)][1]:4.0f} % · 95th {PCT[(rn, sn)][2]:4.0f} %")

say(); say("2. JUDGED — is the day filter's gain (LIVE − EVERY DAY, same calendar) larger than the noise?")
WIN = []; ln, en = list(RULES)
for sn in STATES:
    dd = np.array([b[(ln, sn)] - b[(en, sn)] for b in BOOT]) * 100; p5, p50, p95 = np.percentile(dd, [5, 50, 95]); ok = p5 > 0
    if ok: WIN.append(sn)
    say(f"  {sn:<5} real calendar {100*(REALR[(ln, sn)] - REALR[(en, sn)]):+5.1f} points · bootstrap 5th {p5:+5.1f} · median {p50:+5.1f} · 95th {p95:+5.1f} · share of calendars with a gain {100*(dd > 0).mean():.0f} % → {'REAL' if ok else 'not distinguishable from noise'}")

say(); say('3. THE STOP RULE — failed evaluations in a row before the first pass (LIVE rule, real calendar, one evaluation after another)')
def chains(first_state):
    out = []
    for s in STARTS:
        pos = AIDX[s]; nf = 0; st = first_state; res = None
        while pos < len(ALLS):
            r, n = ev_seq(ALLS, pos, BL, RULES[ln], st[0], st[1])
            if r is None: res = ('open', nf + 1); break            # unfinished at the end of the data: counted as one more failure (pessimistic)
            if r == 1: res = ('pass', nf); break
            nf += 1; pos += n; st = STATES['FRESH']
        out.append(res or ('open', nf + 1))
    return out
for label, st in (('every evaluation FRESH', STATES['FRESH']), ('the first from NOW, then FRESH', STATES['NOW'])):
    ch = chains(st); f = np.array([c[1] for c in ch]); nopen = sum(c[0] == 'open' for c in ch)
    K = next(k for k in range(1, 200) if (f >= k).mean() < 0.05)
    say(f"  {label}: {len(ch)} chains ({nopen} unfinished, counted as one more failure) · failures before the first pass: " +
        ' · '.join(f"{k} → {100*(f == k).mean():.0f} %" for k in range(0, 6)) + f" · 6 or more → {100*(f >= 6).mean():.0f} % · mean {f.mean():.1f}")
    say(f"    K = {K}: {K} or more failed evaluations in a row happened in under 5 % of the rule's own history — at that point stop buying and re-examine")
tk = []
for d in sorted(BL.byday):
    if d < STARTS[0] or d not in SMALL: continue
    for i in BL.byday[d][:2]:
        r = BL.rows[i]
        if r.risk > 40.0: continue
        tk.append((r.pts - COST - STOPSLIP * (r.reason == 'stop')) < 0)
tk = np.array(tk, dtype=int); run_ = best = 0
for x in tk: run_ = run_ + 1 if x else 0; best = max(best, run_)
w10 = np.convolve(tk, np.ones(10, dtype=int), 'valid')
say(f"  taken flags since {STARTS[0]}: {len(tk)}, losing {100*tk.mean():.0f} % · longest run of losers {best} · losers in any 10 consecutive flags: median {np.median(w10):.0f}, 95th percentile {np.percentile(w10, 95):.0f}, most {w10.max()}")

say(); say('4. FEE DOLLARS PER PASSED EVALUATION, Lucid Pro 50K (fee ÷ pass rate; LIVE rule, FRESH start; fees as read on 2026-10-23)')
lo, mid, hi = PCT[(ln, 'FRESH')] / 100
for fee in (50.0, 103.20):
    say(f"  fee ${fee:.2f}: ${fee/max(hi,1e-9):.0f} at the 95th percentile ({100*hi:.0f} %) · ${fee/max(mid,1e-9):.0f} at the median ({100*mid:.0f} %) · ${fee/max(lo,1e-9):.0f} at the 5th ({100*lo:.0f} %)")

say(); say('5. IF 2 NQ COSTS $5 A CONTRACT — the same real-calendar pass rates with 0.50 point a trade instead of 1.16 (unmeasured: needs a live NQ fill)')
COST0 = COST; COST = 0.50; ALT = table(); COST = COST0
for k in REALR: say(f"  {k[0]:<32} {k[1]:<5} {100*REALR[k]:4.0f} % → {100*ALT[k]:4.0f} %")

done(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of 2 — the filter gain is larger than the noise from: ' + ', '.join(WIN) if WIN else 'FAIL 0 of 2 — the day filter gain is not distinguishable from calendar noise'} "
     f"(bar: the 5th percentile of the paired difference LIVE − EVERY DAY over {NB} block-bootstrap calendars is above 0)")
