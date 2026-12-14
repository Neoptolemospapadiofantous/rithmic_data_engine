#!/usr/bin/env python3
"""flag_three_leads.py — research/preregistered/2026-12-14_flag_three_leads.md. Read-only research. → out/flag_three_leads.txt
Credit widening, the 10:00 signal on the flag's side and a clear path past the overnight value-area low: pairs, all three, and the count."""
import bisect, contextlib, csv, io, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/flag_three_leads.txt'
def head(name, cut):
    src = open(f'{ROOT}/research/programs/{name}').read().split(cut)[0]; ns = {'__file__': f'{ROOT}/research/programs/{name}'}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, name, 'exec'), ns)
    return ns
def fred_baa():
    live = f'{ROOT}/data/regime/fred_live/BAA10Y.csv'; frozen = f'{ROOT}/data/regime/fred_20261126/BAA10Y.csv'; ds, vs = [], []
    for r in csv.reader(open(live if os.path.exists(live) else frozen)):
        try: v = float(r[1])
        except (ValueError, IndexError): continue
        ds.append(int(r[0].replace('-', ''))); vs.append(v)
    return ds, vs
def chg20(s, day):
    ds, vs = s; i = bisect.bisect_left(ds, day) - 1
    if i - 20 < 0: return None
    last = ds[i]; gap = (int(str(day)[:4]) - int(str(last)[:4])) * 372 + (int(str(day)[4:6]) - int(str(last)[4:6])) * 31 + int(str(day)[6:]) - int(str(last)[6:])
    if gap > 10: return None                 # no observation in the 10 days before the session → unknown
    return vs[i] - vs[i - 20]
def skipset(p): return {int(x[:10].replace('-', '')) for x in open(f'{ROOT}/{p}') if x[:1].isdigit()}
def build():
    """Every flag of the base with its tags: dict(d, time, side, R, A, B, C, score). A may be None (credit unknown)."""
    VP = head('vp_node_touches.py', 'def touch('); EP = VP['EP']; nodes = VP['nodes']; S = VP['S']
    ONVAL = {}
    for j, s in enumerate(S):
        if 'lv' not in s: continue
        o0 = int(np.searchsorted(EP, EP[s['i0']] - 55800)); on = nodes(o0, s['i0'], max(0.25, 0.02 * s['atr']), S[j - 1]['close'])
        ONVAL[s['d']] = (on['VAL'] if on else None, s['atr'])
    last_sess = S[-1]['d']; BAA = fred_baa()
    M10 = {int(r['date']): int(r['dir']) for r in csv.DictReader(open(f'{LIVE}/reports/hold_m1_1000.wf_trades.csv'))}
    SKIP = skipset('config/skip_days/fomc.txt') | skipset('config/skip_days/opex_week.txt'); T = []
    for ln in open(f'{LIVE}/flags_abkcfg_trades.csv'):
        c = ln.strip().split(',')
        if len(c) < 12 or not c[0].isdigit(): continue
        y = int(c[0]); m = int(c[3][:2]) * 60 + int(c[3][3:]); e, st = float(c[4]), float(c[5]); sd = abs(e - st)
        if y < 20110701 or m >= 660 or sd > 40 or sd <= 0 or y in SKIP or y not in ONVAL or y > last_sess: continue
        sg = 1 if c[2] == 'LONG' else -1; val, atr = ONVAL[y]; b = chg20(BAA, y)
        A = None if b is None else b > 0
        B = m >= 600 and M10.get(y) == sg
        C = not (val is not None and -0.15 <= sg * (e - val) / atr < 0)
        T.append(dict(d=y, time=c[3], side=c[2], R=(float(c[9]) - 0.25) / sd, A=A, B=B, C=C, score=int(bool(A)) + int(B) + int(C)))
    return T
if __name__ == '__main__':
    LN = []
    def say(s=''): LN.append(s); print(s, flush=True)
    T = [t for t in build() if t['d'] <= 20261211]
    R = np.array([t['R'] for t in T]); Y = np.array([t['d'] for t in T]); PP = ((20110101, 20181231), (20190101, 20241231), (20250101, 20261231))
    PM = [(Y >= a) & (Y <= b) for a, b in PP]; POOL = PM[0] | PM[1]; rng = np.random.default_rng(20261214)
    A = np.array([bool(t['A']) for t in T]); B = np.array([t['B'] for t in T]); C = np.array([t['C'] for t in T]); SC = np.array([t['score'] for t in T])
    def row(name, K, judged):
        o = [(int((pm & K).sum()), float(R[pm & K].mean()) if (pm & K).any() else float('nan'), float(R[pm & ~K].mean()) if (pm & ~K).any() else float('nan')) for pm in PM]
        n = int((POOL & K).sum()); base = R[POOL]; obs = R[POOL & K].sum()
        p = float(np.mean([base[rng.choice(len(base), n, replace=False)].sum() >= obs for _ in range(5000)])) if 0 < n < len(base) else float('nan')
        ok = judged and o[0][0] >= 30 and o[1][0] >= 30 and o[2][0] >= 8 and all(x[1] > x[2] for x in o) and p <= 0.01
        say(f'{name:34s} | ' + ' | '.join(f'{x[0]:5d} {x[1]:+.3f} {x[2]:+.3f}' for x in o) + f' | {p:.4f} | ' + (('PASS' if ok else 'FAIL') if judged else 'reference'))
        return ok
    say(__doc__.strip().splitlines()[0])
    say(f'flags: {len(T)} · credit unknown on {sum(t["A"] is None for t in T)} · A on {A.mean():.0%} · B on {B.mean():.1%} · C on {C.mean():.0%}'); say()
    say('cell                               | P1 kept n  keptR  restR | P2 kept n  keptR  restR | P3 kept n  keptR  restR | P1+P2 p | verdict')
    for nm, K in (('A credit wider', A), ('B 10:00 signal, flag side', B), ('C clear of the overnight VA low', C)): row(nm, K, False)
    npass = sum([row('A & B', A & B, True), row('A & C', A & C, True), row('B & C', B & C, True), row('A & B & C', A & B & C, True), row('SCORE >= 2', SC >= 2, True)])
    say(); say('by SCORE (number of leads on)      | P1 n  meanR | P2 n  meanR | P3 n  meanR')
    for k in range(4): say(f'score {k}                            | ' + ' | '.join(f'{int((pm & (SC == k)).sum()):5d} {R[pm & (SC == k)].mean() if (pm & (SC == k)).any() else float("nan"):+.3f}' for pm in PM))
    say(); say('Leads chosen in hindsight; the forward record (flag_leads_forward.py, from 2026-12-14) is what counts.')
    say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 5 cells pass')
    open(OUT, 'w').write('\n'.join(LN) + '\n')
