#!/usr/bin/env python3
"""session_stories.py — DESCRIPTION, not a test (no rule, no P&L). Founder 2026-11-11: "I want a story for each session".
For every NQ session in the hole-filled 1m cache (ET wall-clock epochs): Asia 18:00-02:00, London 02:00-09:30, NY 09:30-16:00
→ the context we can SEE (gap, prior-day / overnight levels, VIX, scheduled news, mega-cap earnings) and the shape (drive, highs /
lows and when, which levels were taken, gap fill, VWAP crossings, day type). "Why" = observable context only, never a cause.
→ out/session_stories.csv (every day, all fields) + out/session_stories.txt (the story of every 2025-26 session + type counts)."""
import csv, numpy as np, pandas as pd
from collections import Counter, defaultdict
from datetime import datetime
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/session_stories'


def hm(m): return f'{int(m) // 60:02d}:{int(m) % 60:02d}'


def load():
    df = pd.read_csv(f'{C}/NQ.csv', header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'])
    t = df.t.values.astype(np.int64); mod = (t % 86400) // 60
    dk = pd.to_datetime(t // 86400, unit='D'); key = (dk.year * 10000 + dk.month * 100 + dk.day).values
    return mod, key, *(df[k].values.astype(float) for k in 'ohlcv')


def calendars():
    ev = defaultdict(list)
    for r in csv.reader(open(f'{C}/releases.csv')): ev[int(r[0])].append(r[1].upper())
    for r in open(f'{C}/fomc.txt'):
        r = r.strip()
        if r: ev[int(r.replace('-', ''))].append('FOMC')
    ern = defaultdict(list)
    for r in csv.DictReader(open(f'{ROOT}/research/programs/inputs_earnings/megacap_earnings_edgar.csv')):
        if r['session_affected'].isdigit(): ern[int(r['session_affected'])].append(r['ticker'])
    vix = {}
    for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
        try: vix[int(datetime.strptime(r[0], '%m/%d/%Y').strftime('%Y%m%d'))] = float(r[4])
        except (ValueError, IndexError): pass
    return ev, ern, vix


def seg_stats(o, h, l, c, mm):
    if not len(o): return None
    hi, lo = h.max(), l.min(); ih, il = int(h.argmax()), int(l.argmin())
    return dict(o=o[0], c=c[-1], hi=hi, lo=lo, t_hi=mm[ih], t_lo=mm[il], net=c[-1] - o[0], rng=hi - lo)


def day_type(n, first60, rng, net, close_loc, eff):
    """fixed labels: TREND (|net| ≥ 0.6 range, closes in the outer 20 %), REVERSAL (first hour one way ≥ 0.25 range, closes the other
    side of the open), RANGE (|net| < 0.25 range), else DRIFT."""
    if rng <= 0: return 'FLAT'
    up = net > 0
    if abs(net) >= 0.6 * rng and ((up and close_loc >= 0.8) or (not up and close_loc <= 0.2)):
        return 'TREND UP' if up else 'TREND DOWN'
    if abs(first60) >= 0.25 * rng and np.sign(first60) != np.sign(net) and net != 0:
        return 'REVERSAL UP' if up else 'REVERSAL DOWN'
    if abs(net) < 0.25 * rng: return 'RANGE'
    return 'DRIFT UP' if up else 'DRIFT DOWN'


def main():
    mod, key, O, H, L, Cc, V = load(); ev, ern, vix = calendars()
    rth = np.flatnonzero((mod >= 570) & (mod < 960))
    b = np.flatnonzero(np.diff(key[rth])) + 1; st = np.r_[0, b]; en = np.r_[b, len(rth)]
    sess = [(rth[s], rth[e - 1]) for s, e in zip(st, en) if e - s >= 200 and mod[rth[s]] == 570]
    rows = []; rngs = []; prev = None
    for a, z in sess:
        day = int(key[a]); ii = np.arange(a, z + 1); mm = mod[ii]
        nyo, nyh, nyl, nyc, nyv = O[ii], H[ii], L[ii], Cc[ii], V[ii]
        atr = float(np.mean(rngs[-14:])) if len(rngs) >= 14 else None
        rngs.append(nyh.max() - nyl.min())
        if prev is None or atr is None: prev = dict(a=a, z=z, hi=nyh.max(), lo=nyl.min(), c=nyc[-1], day=day); continue
        # overnight = bars after the prior session's 16:00 close, from 18:00, up to 09:29
        on = np.arange(prev['z'] + 1, a); tm = mod[on]; on = on[(tm >= 1080) | (tm < 570)]
        tm = mod[on]; asia = on[(tm >= 1080) | (tm < 120)]; ldn = on[(tm >= 120) & (tm < 570)]
        A = seg_stats(O[asia], H[asia], L[asia], Cc[asia], mod[asia]) if len(asia) else None
        Lx = seg_stats(O[ldn], H[ldn], L[ldn], Cc[ldn], mod[ldn]) if len(ldn) else None
        onh = H[on].max() if len(on) else np.nan; onl = L[on].min() if len(on) else np.nan
        pdh, pdl, pc = prev['hi'], prev['lo'], prev['c']
        op = nyo[0]; gap = (op - pc) / atr
        loc = ('above yesterday\'s high' if op > pdh else 'below yesterday\'s low' if op < pdl else 'inside yesterday\'s range')
        N = seg_stats(nyo, nyh, nyl, nyc, mm); rng = N['rng']; net = N['net']
        k30 = np.flatnonzero(mm == 599); k60 = np.flatnonzero(mm == 629)
        d30 = nyc[k30[0]] - op if len(k30) else 0.0; d60 = nyc[k60[0]] - op if len(k60) else 0.0
        close_loc = (nyc[-1] - N['lo']) / rng if rng > 0 else 0.5
        eff = abs(net) / max(np.abs(np.diff(nyc)).sum(), 1e-9)
        dt = day_type(len(ii), d60, rng, net, close_loc, eff)
        tp = (nyh + nyl + nyc) / 3; vw = np.cumsum(tp * nyv) / np.maximum(np.cumsum(nyv), 1e-9)
        side = np.sign(nyc - vw); xs = int((np.diff(side[side != 0]) != 0).sum())
        # levels: first time each was traded through in RTH
        lv = {'yesterday\'s high': pdh, 'yesterday\'s low': pdl, 'overnight high': onh, 'overnight low': onl, 'yesterday\'s close': pc}
        took = []
        for nm, p in lv.items():
            if np.isnan(p): continue
            if (op < p and nyh.max() >= p) or (op > p and nyl.min() <= p):
                j = int(np.flatnonzero(nyh >= p)[0]) if op < p else int(np.flatnonzero(nyl <= p)[0])
                took.append((mm[j], nm))
        took.sort()
        # the hour that carried the biggest move
        hrs = [(h0, nyc[min(np.searchsorted(mm, h0 + 59, 'right') - 1, len(mm) - 1)] - nyo[np.searchsorted(mm, h0)])
               for h0 in range(570, 960, 60) if (mm >= h0).any()]
        bh = max(hrs, key=lambda x: abs(x[1])) if hrs else (570, 0)
        news = ev.get(day, []); earn = ern.get(day, []); vx = vix.get(prev['day'])
        dow = datetime.strptime(str(day), '%Y%m%d').strftime('%a')
        r = dict(day=day, dow=dow, atr=round(atr, 1), vix_prev=vx, news='+'.join(news), earnings='+'.join(earn),
                 gap_atr=round(gap, 2), open_loc=loc,
                 asia_net=round(A['net'] / atr, 2) if A else None, asia_rng=round(A['rng'] / atr, 2) if A else None,
                 ldn_net=round(Lx['net'] / atr, 2) if Lx else None, ldn_rng=round(Lx['rng'] / atr, 2) if Lx else None,
                 ldn_broke=('both' if Lx and A and Lx['hi'] > A['hi'] and Lx['lo'] < A['lo'] else 'asia high' if Lx and A and Lx['hi'] > A['hi']
                            else 'asia low' if Lx and A and Lx['lo'] < A['lo'] else 'neither') if Lx and A else None,
                 ny_type=dt, ny_net=round(net / atr, 2), ny_rng=round(rng / atr, 2), first30=round(d30 / atr, 2), first60=round(d60 / atr, 2),
                 t_hod=hm(N['t_hi']), t_lod=hm(N['t_lo']), close_loc=round(close_loc, 2), vwap_cross=xs,
                 gap_filled=any(nm == "yesterday's close" for _, nm in took),
                 levels=' → '.join(f'{nm} {hm(t)}' for t, nm in took), big_hour=f'{hm(bh[0])}-{hm(bh[0] + 60)} {bh[1] / atr:+.2f}')
        rows.append(r)
        prev = dict(a=a, z=z, hi=nyh.max(), lo=nyl.min(), c=nyc[-1], day=day)
    with open(f'{OUT}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    L = []
    L.append('SESSION STORIES — description only (no rule, no P&L). Sizes in ATR (the last 14 NY ranges). "Context" is what was visible,')
    L.append('not a proven cause. Day types: TREND (|net| ≥ 0.6 range, closes in the outer 20 %), REVERSAL (first hour ≥ 0.25 range one way,')
    L.append('closes the other side of the open), RANGE (|net| < 0.25 range), DRIFT (the rest).')
    L.append('')
    L.append('== NY day types per period (share of sessions)')
    for lab, a, z in (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)):
        rr = [r for r in rows if a <= r['day'] <= z]; cnt = Counter(r['ny_type'] for r in rr)
        L.append(f'{lab} ({len(rr)} days): ' + ' · '.join(f'{k} {100 * v / len(rr):.0f}%' for k, v in sorted(cnt.items(), key=lambda x: -x[1])))
    L.append('')
    L.append('== Every 2025-26 session')
    for r in rows:
        if r['day'] < 20250101: continue
        ctx = []
        if r['news']: ctx.append(r['news'] + ' day')
        if r['earnings']: ctx.append('earnings ' + r['earnings'])
        if r['vix_prev']: ctx.append(f"VIX {r['vix_prev']:.1f}")
        L.append(f"{r['day']} {r['dow']} · {r['ny_type']} · {', '.join(ctx) or 'no scheduled news'}")
        if r['asia_net'] is not None:
            L.append(f"  Night: Asia {r['asia_net']:+.2f} (range {r['asia_rng']:.2f}), London {r['ldn_net']:+.2f} (range {r['ldn_rng']:.2f}, "
                     f"took {r['ldn_broke']} of Asia).")
        L.append(f"  Open: gap {r['gap_atr']:+.2f} ATR, opened {r['open_loc']}. First 30 min {r['first30']:+.2f}, first hour {r['first60']:+.2f}.")
        L.append(f"  Day: net {r['ny_net']:+.2f} on a {r['ny_rng']:.2f} range; high {r['t_hod']}, low {r['t_lod']}; closed at {100 * r['close_loc']:.0f}% "
                 f"of the range; {r['vwap_cross']} VWAP crossings; biggest hour {r['big_hour']}; gap {'filled' if r['gap_filled'] else 'not filled'}.")
        L.append(f"  Levels taken: {r['levels'] or 'none'}.")
    open(f'{OUT}.txt', 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L[:12])); print(f'... {len(rows)} days → {OUT}.csv / .txt')


if __name__ == '__main__':
    main()
