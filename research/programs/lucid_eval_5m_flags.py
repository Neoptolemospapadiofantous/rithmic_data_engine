#!/usr/bin/env python3
"""lucid_eval_5m_flags.py — research/preregistered/2026-11-29_lucid_eval_5m_flags.md. Read-only research.
Lucid Pro 50K evaluation on 5-minute (or 1m+5m) flags instead of 1-minute; funded book = the 2026-11-29 plan. Account code of
pass_big_fund_small.py executed unchanged. → out/lucid_eval_5m_flags.txt"""
import os, json, subprocess, statistics as S, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR)); PO = f'{PR}/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
ODIR = f'{PO}/lucid_eval_5m_flags'; OUT = f'{PO}/lucid_eval_5m_flags.txt'
L = []
def say(s=''): print(s, flush=True); L.append(s)

# ---------- flag lists: the deployed config, wf_tfs only changed ----------
os.makedirs(ODIR, exist_ok=True)
base = json.load(open(f'{ROOT}/config/abk_flags_config.json'))
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
LISTS = {}
for name, tfs in (('1m', '1'), ('5m', '5'), ('1m+5m', '1,5')):
    cfg = dict(base); cfg['wf_tfs'] = tfs; p = f'{ODIR}/flags_{name.replace("+", "_")}_config.json'; json.dump(cfg, open(p, 'w'), indent=1)
    env = {k: v for k, v in os.environ.items() if k != 'GAP_FILL'}
    r = subprocess.run([f'{ROOT}/build-exp/wick_flag_replay_gapfill', p, f'{C}/cache', '20100701', '20261105'], capture_output=True, text=True, env=env)
    out = f'{ODIR}/flags_{name.replace("+", "_")}.csv'; open(out, 'w').write(r.stdout)
    F = pd.read_csv(out, header=None).iloc[:, :12]; F.columns = COLS; LISTS[name] = F
stored = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; stored.columns = COLS
parity = len(stored) == len(LISTS['1m']) and (stored.values == LISTS['1m'].values).all()

# ---------- the 2026-11-27 account code, unchanged ----------
src = open(f'{PR}/pass_big_fund_small.py').read().split('BOOKS = {')[0]
ns = {'__file__': f'{PR}/pass_big_fund_small.py'}
exec(compile(src, 'pass_big_fund_small.py[account code]', 'exec'), ns)
ns['OTH']['gap'] = ns['wf'](f'{C}/out_filled/reports/gap_or_retest__full.wf_trades.csv')
F1, OTH, flag_pts, oth_pts, pipeline = ns['F'], ns['OTH'], ns['flag_pts'], ns['oth_pts'], ns['pipeline']
def book_days(sz, slip):                     # funded book: the 1-minute flags (ns F) + every list in OTH
    tot = pd.Series(dtype=float)
    if 'flags' in sz: tot = tot.add((flag_pts(slip) * 2 * sz['flags']).groupby(F1.date.astype(int)).sum(), fill_value=0)
    for k in OTH:
        if k in sz: tot = tot.add((oth_pts(k, slip) * 2 * sz[k]).groupby(OTH[k].date).sum(), fill_value=0)
    return {int(d): float(u) for d, u in tot.items()}
def eval_days(F, slip):                      # the 2026-11-27 flag_days / flag_pts, on any list
    p = F.pts - 0.25 - 0.25 * slip - 0.25 * slip * (F.reason == 'stop'); out = {}
    for d, x in zip(F.date.astype(int), p): out.setdefault(d, []).append(float(x))
    return out
SESS = sorted(set().union(*[set(F.date.astype(int)) for F in LISTS.values()]) | set().union(*[set(o.date) for o in OTH.values()]))
SESS = [d for d in SESS if 20200101 <= d <= 20261105]; ns['SESS'] = SESS; ns['IDX'] = {d: i for i, d in enumerate(SESS)}
MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
UNSEEN = [d for d in SESS if 20200102 <= d <= 20211125]
FUND = {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1, 'gap': 1}
ALT = {'E1 1m flags at 2 NQ (plan)': ('1m', 2), 'E5 5m flags at 2 NQ': ('5m', 2), 'E5s 5m flags at 1 NQ': ('5m', 1), 'E15 1m+5m flags at 2 NQ': ('1m+5m', 2)}

def run(starts, alt, slip, fee):
    lst, nq = ALT[alt]; fund = book_days(FUND, slip); ev = eval_days(LISTS[lst], slip)
    rr = [pipeline(s, ev, nq * 20.0, None, fund, fee) for s in starts]
    n = len(rr); net = [1800.0 * x[4] / 2000.0 - x[2] if x[0] else -x[2] for x in rr]; mo = [x[1] for x in rr if x[0]]
    return dict(p6=sum(1 for x in rr if x[0] and x[1] <= 6) / n, p12=sum(1 for x in rr if x[0]) / n, net=sum(net) / n,
                med=S.median(mo) if mo else float('nan'), ev=sum(x[3] for x in rr) / n)
def row(lab, x): return f'  {lab:<26} paid ≤6 mo {100*x["p6"]:3.0f}% · ≤12 mo {100*x["p12"]:3.0f}% · median months {x["med"]:4.1f} · evaluations {x["ev"]:.2f} · mean net ${x["net"]:+6.0f}'

say('LUCID PRO 50K — EVALUATION ON 5-MINUTE FLAGS? (funded = the 2026-11-29 plan: 1m flags 1 · cascade 1 · weak 1 · gap retest 1 · 10:00 hold 2 MNQ)')
say(f'1-minute list rebuilt = the stored list: {"yes (exact)" if parity else "NO — rebuilt list differs from out/flags_abkcfg_trades_filled.csv"}')
yrs = 16.35
for name, F in LISTS.items():
    net = F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop'); risk = (F.entry - F.stop).abs()
    w = F[(F.date >= MAIN[0]) & (F.date <= MAIN[-1])]
    say(f'  {name:<6} {len(F):5d} flags ({len(F)/yrs:5.1f} a year; {len(w)} in the main window) · win {100*(net > 0).mean():4.1f}% · net {net.mean():+6.2f} pts a flag · '
        f'mean stop {risk.mean():5.1f} pts (2 NQ ≈ ${risk.mean()*40:,.0f}; recent 2024-26 {risk[F.date >= 20240101].mean():5.1f} pts ≈ ${risk[F.date >= 20240101].mean()*40:,.0f})')
res = {}; b = None
for alt in ALT:
    say(); say(alt)
    m = {(s, f): run(MAIN, alt, s, f) for s in (0, 1, 2) for f in (50.0, 103.2)}
    for s in (0, 1, 2):
        for f in (50.0, 103.2): say(row(f'S{s} fee ${f:g}', m[(s, f)]))
    e1 = run(ERA1, alt, 1, 50.0); e2 = run(ERA2, alt, 1, 50.0)
    say(row('S1 $50 starts 2021-23', e1)); say(row('S1 $50 starts 2024-25', e2)); say(row('no verdict: unseen 2020-21', run(UNSEEN, alt, 1, 50.0)))
    cur = dict(main=m[(1, 50.0)], e1=e1, e2=e2, list=m[(1, 103.2)])
    if b is None: b = cur; continue
    c1 = cur['main']['p6'] - b['main']['p6'] >= 0.05
    c2 = all(cur[k]['p6'] - b[k]['p6'] >= -0.05 for k in ('e1', 'e2'))
    c3 = cur['main']['ev'] <= b['main']['ev'] + 0.3
    c4 = cur['main']['net'] > 0 and cur['list']['net'] > 0
    res[alt] = c1 and c2 and c3 and c4
    say(f'  checks vs E1: 1 paid ≤6 mo +≥5 pts ({100*(cur["main"]["p6"]-b["main"]["p6"]):+.0f}) {"ok" if c1 else "NO"} · 2 no era worse by >5 pts '
        f'({100*(cur["e1"]["p6"]-b["e1"]["p6"]):+.0f} / {100*(cur["e2"]["p6"]-b["e2"]["p6"]):+.0f}) {"ok" if c2 else "NO"} · 3 evaluations ≤ +0.3 '
        f'({cur["main"]["ev"]:.2f} vs {b["main"]["ev"]:.2f}) {"ok" if c3 else "NO"} · 4 net > 0 at both fees {"ok" if c4 else "NO"} → {"PASS" if res[alt] else "FAIL"}')
ok = [k for k, v in res.items() if v]
say(); say(f'VERDICT: {"PASS (" + ", ".join(ok) + ")" if ok else "FAIL"} — {len(ok)} of {len(res)} 5-minute evaluation alternatives beat 1-minute flags at 2 NQ on Lucid Pro 50K')
open(OUT, 'w').write('\n'.join(L) + '\n')
