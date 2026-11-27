#!/usr/bin/env python3
"""prop_pipeline.py — ONE implementation of the Lucid Pro 50K account for research programs (2026-11-27; founder: "do all of them").
On 2026-11-27 the same account logic was re-typed in eight test programs. New tests import this instead:

    from prop_pipeline import LUCID_PRO_50K, lists, flag_days, book_days, run_pipeline, summarize, events

The rules are the ones PROVED in research/lean/prop_rules/PropRules.lean; `events()` is the day-level chain that
research/lean/prop_rules/compare.py checks against the Lean oracle and src/paper/payout_sim.hpp (run research/lean/prop_rules/check.sh
after touching this file). `run_pipeline()` adds what the tests need on top: an evaluation traded trade by trade at a size (it passes the
moment the closed balance reaches the target and a daily loss limit ends its day), a funded book, fees, a money limit, a horizon.
Money is in dollars from the starting balance. Not modelled: intraday open loss, the live review after a 5th payout on ANY account."""
import datetime as dt, os, statistics as S
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
FILLED = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
LUCID_PRO_50K = dict(name='Lucid Pro 50K', room=2000.0, lock=100.0, target=3000.0, buffer=2100.0, min_pay=500.0, min_profit=500.0, cons=0.40,
                     cap1=2000.0, capn=2500.0, split=0.9, dll=1200.0, max_payouts=5, fee=103.2)
D = lambda x: dt.date(int(x) // 10000, int(x) // 100 % 100, int(x) % 100)

LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'      # scripts/trade_lists_refresh.sh: the same lists to the last session
def lists(live=False):
    """live=False: the FROZEN lists the 2026-11 tests name (end 2026-11-05) — use these to reproduce a registered result.
    live=True: the refreshed lists (trade_lists_refresh.sh; see LIVE/MANIFEST.txt for their end date) — use these for anything new.
    The trade lists the 2026-11 tests use: {'flags': DataFrame(date, pts gross, stop_exit), 'hold' | 'cascade' | 'weak' | 'gapretest' | 'es_hold' | 'es_gapretest': DataFrame(date, pts gross)} + point values and costs."""
    F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv' if live else f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]
    F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    def wf(p): T = pd.read_csv(p); return pd.DataFrame({'date': T.date.astype(int), 'pts': T.gross_pts})
    R = f'{LIVE}/reports' if live else f'{FILLED}/out_filled/reports'; H = f'{LIVE}/reports' if live else f'{PO}/hold_edge_lab/reports'; HE = f'{LIVE}/reports' if live else f'{PO}/hold_es_edge_lab/reports'
    return {'flags': pd.DataFrame({'date': F.date.astype(int), 'pts': F.pts, 'stop_exit': F.reason == 'stop'}),
            'hold': wf(f'{H}/hold_m1_1000.wf_trades.csv'), 'cascade': wf(f'{R}/so_cascade__full.wf_trades.csv'),
            'weak': wf(f'{R}/weak_day_long__full.wf_trades.csv'), 'gapretest': wf(f'{R}/gap_or_retest__full.wf_trades.csv'),
            'es_hold': wf(f'{HE}/hold_es.wf_trades.csv'), 'es_gapretest': wf(f'{R}/es_gap_or_retest__full.wf_trades.csv')}
LEG = {'flags': (2.0, 0.25), 'hold': (2.0, 0.25), 'cascade': (2.0, 0.25), 'weak': (2.0, 0.25), 'gapretest': (2.0, 0.25), 'es_hold': (5.0, 0.10), 'es_gapretest': (5.0, 0.10)}   # $ per point per micro, cost in points ($5 a contract)

def net_pts(L, leg, slip=1):
    """Net points per trade: the $5 cost, plus `slip` ticks on the entry and on a stop exit (flags: the exit only when it was a stop; other legs: both, every trade)."""
    t = L[leg]; cost = LEG[leg][1]
    return t.pts - cost - 0.25 * slip - 0.25 * slip * t.stop_exit if leg == 'flags' else t.pts - cost - 0.50 * slip
def flag_days(L, slip=1):
    """{date: [net points of each flag, in order]} — the evaluation's input."""
    out = {}
    for d, x in zip(L['flags'].date, net_pts(L, 'flags', slip)): out.setdefault(int(d), []).append(float(x))
    return out
def book_days(L, sizes, slip=1):
    """{date: closed $ of the day} for a funded book {leg: micros}."""
    tot = pd.Series(dtype=float)
    for leg, w in sizes.items(): tot = tot.add((net_pts(L, leg, slip) * LEG[leg][0] * w).groupby(L[leg].date).sum(), fill_value=0)
    return {int(d): float(u) for d, u in tot.items()}

def events(days_usd, plan=LUCID_PRO_50K, min_profit=None):
    """Day-level chain (evaluation → funded → …) over a list of daily closed $: [(index, 'evalFail'|'evalPass'|'breach'|'payout', amount)], total paid.
    Exactly the state machine of PropRules.lean (no daily loss limit, no fee, no payout count limit) — the function compare.py checks."""
    mp = plan['min_profit'] if min_profit is None else min_profit
    ev = []; st = 'eval'; bal = 0.0; floor = -plan['room']; cyc = 0.0; best = 0.0; npay = 0; paid = 0.0
    for i, u in enumerate(days_usd):
        bal += u
        if st == 'eval':
            if bal <= floor: ev.append((i, 'evalFail', 0.0)); bal = 0.0; floor = -plan['room']; continue
            if bal >= plan['target']: ev.append((i, 'evalPass', 0.0)); st = 'fund'; bal = 0.0; floor = -plan['room']; cyc = 0.0; best = 0.0; npay = 0; continue
            floor = max(floor, min(bal - plan['room'], plan['lock']))
        else:
            if bal <= floor: ev.append((i, 'breach', 0.0)); st = 'eval'; bal = 0.0; floor = -plan['room']; continue
            floor = max(floor, min(bal - plan['room'], plan['lock'])); cyc += u; best = max(best, u)
            amt = min(plan['cap1'] if npay == 0 else plan['capn'], bal - plan['buffer'])
            if bal > plan['buffer'] and cyc >= mp and best <= plan['cons'] * cyc and amt >= plan['min_pay']:
                bal -= amt; paid += amt; npay += 1; cyc = 0.0; best = 0.0; ev.append((i, 'payout', amt))
    return ev, paid

def run_pipeline(start, sessions, index, eval_trades, eval_usd_per_pt, book, plan=LUCID_PRO_50K, fee=None, budget=None, months=12, stop_at_first=False):
    """One start. sessions = sorted trading dates, index = {date: position}. eval_trades {date: [pts…]} traded at eval_usd_per_pt $ a point;
    book {date: $} once funded. One account at a time, rebought the next session; budget = the most that may be out of pocket (None = no limit).
    → dict(first months to first cash | None, net, fees, cash, evals, payouts)."""
    fee = plan['fee'] if fee is None else fee; i = index[start]; end = D(start) + dt.timedelta(days=round(365 * months / 12))
    stage = None; bal = floor = 0.0; cyc = []; npay = 0; spent = cash = 0.0; nev = 0; pays = 0; first = None
    while i < len(sessions) and D(sessions[i]) <= end:
        d = sessions[i]; i += 1
        if stage is None:
            if budget is not None and spent - cash + fee > budget + 1e-9: break
            stage = 'eval'; bal = 0.0; floor = -plan['room']; spent += fee; nev += 1
        if stage == 'eval':
            day = 0.0; hit = False
            for p in eval_trades.get(d, ()):
                day += p * eval_usd_per_pt
                if plan['dll'] and day <= -plan['dll']: day = -plan['dll']; break
                if bal + day >= plan['target']: hit = True; break
            bal += day
            if hit: stage = 'fund'; bal = 0.0; floor = -plan['room']; cyc = []; npay = 0; continue
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - plan['room'], plan['lock']))
        else:
            u = book.get(d, 0.0); u = max(u, -plan['dll']) if plan['dll'] else u
            bal += u; cyc.append(u)
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - plan['room'], plan['lock'])); prof = sum(cyc)
            if bal > plan['buffer'] and prof >= plan['min_profit'] and max(max(cyc), 0.0) <= plan['cons'] * prof:
                amt = min(plan['cap1'] if npay == 0 else plan['capn'], bal - plan['buffer'])
                if amt >= plan['min_pay']:
                    bal -= amt; npay += 1; pays += 1; cyc = []; cash += plan['split'] * amt
                    if first is None: first = (D(d) - D(start)).days / 30.4
                    if stop_at_first: break
                    if plan['max_payouts'] and npay >= plan['max_payouts']: stage = None
    return dict(first=first, net=cash - spent, fees=spent, cash=cash, evals=nev, payouts=pays)

def summarize(results):
    """A list of run_pipeline() dicts → the figures the tests print."""
    n = len(results); t = [r['first'] for r in results if r['first'] is not None]
    return dict(n=n, p3=sum(1 for x in t if x <= 3) / n, p6=sum(1 for x in t if x <= 6) / n, never=1 - len(t) / n, med=S.median(t) if t else float('nan'),
                net=sum(r['net'] for r in results) / n, neg=sum(1 for r in results if r['net'] < 0) / n, evals=sum(r['evals'] for r in results) / n, payouts=sum(r['payouts'] for r in results) / n)

if __name__ == '__main__':      # reproduces two published figures as a self-check
    L = lists(); fl = flag_days(L, 1); sess = sorted(d for d in set(L['flags'].date) | set(L['hold'].date) | set(L['cascade'].date) | set(L['weak'].date) if 20211126 <= d <= 20261105)
    idx = {d: i for i, d in enumerate(sess)}; starts = [d for d in sess if d <= 20251105]
    for lab, sz in (('all four at 1 MNQ each', {'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1}), ('the plan: 10:00 trade at 2 MNQ', {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1})):
        bk = book_days(L, sz, 1); s = summarize([run_pipeline(st, sess, idx, fl, 40.0, bk) for st in starts])
        print(f'{lab}: {s["n"]} starts · first cash ≤6 mo {100*s["p6"]:.0f}% · median {s["med"]:.1f} mo · evaluations {s["evals"]:.1f} · 12-month net ${s["net"]:+,.0f} · below zero {100*s["neg"]:.0f}%')
