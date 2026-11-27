#!/usr/bin/env python3
"""daily_book_win_days.py — research/preregistered/2026-11-11_daily_book_win_days.md. Read-only research.
Founder: "trade every day up to 100-500 a day. we need high win days". All research-ready NQ setups + the 10:00 momentum plan on ONE
account, one position at a time, stop for the day at +$T / −$L, 1 NQ at $5. → out/daily_book_win_days.txt"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V
ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/daily_book_win_days.txt'
LEGS = ['so_cascade', 'gap_or_retest', 'strong_open', 'gap_breakout', 'bdh_opt', 'flag5_trend', 'weak_day_long']
TS = [100, 200, 300, 500, None]; LS = [300, 600, 1000, None]
PER = {'2011-19': (20110101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
L = []
def say(s=''): L.append(s); print(s, flush=True)


def m10_trades(NQ):
    rows = []
    for d in NQ:
        s, _ = V.side(d)
        if not s: continue
        mm = d['mm']; k = np.flatnonzero(mm == 30)
        if len(k) == 0: continue
        k = int(k[0])
        o, h, l, c = (d['o'], d['h'], d['l'], d['c']) if s > 0 else (-d['o'], -d['l'], -d['h'], -d['c'])
        fill = o[k]; sp = fill - 30; tp = fill + 15.25
        end = np.flatnonzero(mm >= 384); end = int(end[0]) if len(end) else len(mm) - 1
        j = end; xp = c[end]
        for i in range(k, end + 1):
            if l[i] <= sp: j = i; xp = sp if i == k else min(sp, o[i]); break
            if h[i] >= tp: j = i; xp = tp; break
        day0 = int(pd.Timestamp(str(d['day'])).value // 10**9)
        rows.append(dict(date=d['day'], entry=day0 + (570 + k) * 60, exit=day0 + (570 + j) * 60, gross=xp - fill, leg='m10'))
    return rows


def main():
    NQ = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ')
    sessions = {p: sum(1 for d in NQ if lo <= d['day'] <= hi) for p, (lo, hi) in PER.items()}
    T = m10_trades(NQ)
    for leg in LEGS:
        a = pd.read_csv(f'{ROOT}/data/readiness/reports/{leg}__full.wf_trades.csv')
        T += [dict(date=int(r.date), entry=int(r.entry_epoch), exit=int(r.exit_epoch), gross=float(r.gross_pts), leg=leg) for r in a.itertuples()]
    df = pd.DataFrame(T); df = df[df.date >= 20110101].sort_values(['date', 'entry'])
    say(f'daily book: {len(df)} candidate trades from {df.leg.nunique()} legs, 2011-26; 1 NQ, $5 = 0.25 pt; one position at a time')
    say('legs: ' + ', '.join(f'{k} {v}' for k, v in df.leg.value_counts().items()))
    byday = {d: g.to_dict('records') for d, g in df.groupby('date')}

    def run(tcap, lcap):
        out = []; taken = {}
        for d, tr in byday.items():
            pnl = 0.0; busy = -1; n = 0
            for t in tr:
                if t['entry'] < busy: continue
                if tcap is not None and pnl >= tcap: break
                if lcap is not None and pnl <= -lcap: break
                pnl += (t['gross'] - 0.25) * 20; busy = t['exit']; n += 1; taken[t['leg']] = taken.get(t['leg'], 0) + 1
            out.append((d, pnl, n))
        return out, taken

    say('cell              | ' + ' | '.join(f'{p}: traded% win% $/day $/yr t worstday maxDD run' for p in PER) + ' | verdict')
    for tc in TS:
        for lc in LS:
            res, taken = run(tc, lc)
            line = []; ok = True
            for p, (lo, hi) in PER.items():
                v = np.array([x[1] for x in res if lo <= x[0] <= hi])
                n = len(v); yrs = sessions[p] / 252
                eq = np.cumsum(v); dd = float((np.maximum.accumulate(eq) - eq).max()) if n else 0
                run_ = mx = 0
                for x in v: run_ = run_ + 1 if x < 0 else 0; mx = max(mx, run_)
                t = v.mean() / (v.std(ddof=1) / np.sqrt(n)) if n > 2 else 0
                tr = 100 * n / sessions[p]; w = 100 * (v > 0).mean()
                line.append(f'{tr:3.0f}% {w:4.1f}% {v.mean():+6.0f} {v.sum() / yrs:+8,.0f} {t:+5.2f} {v.min():+6,.0f} {dd:7,.0f} {mx:2d}')
                if p == '2020-26': ok = ok and tr >= 70 and w >= 60 and v.mean() > 0 and t >= 2
                else: ok = ok and v.mean() > 0
            name = f"stop +{tc if tc else '—'} / −{lc if lc else '—'}"
            say(f'{name:17s} | ' + ' | '.join(line) + f' | {"PASS" if ok else "fail"}')
    _, taken = run(None, None)
    say('trades taken per leg (no caps, one at a time): ' + ', '.join(f'{k} {v}' for k, v in sorted(taken.items(), key=lambda x: -x[1])))
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
