#!/usr/bin/env python3
"""level_to_level.py — research/preregistered/2026-11-08_level_to_level.md. Read-only.
Bounce / pullback at a key area (PD POC/VAH/VAL/high/low, overnight high/low in NY, session VWAP ±1/±2 SD), target the NEXT key area,
stop 0.10 ATR beyond the touched area. E1 limit at the level / E2 confirm close; F0 any / F1 with price-vs-VWAP. Env SESS=NY|LONDON|ASIA."""
import csv, math, os, statistics as st, sys
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
TICK = 0.25; NOW = 479.0; rng = np.random.default_rng(20261108)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
COSTS = {'NQ': (1.36, 0.5), 'ES': (0.5, 0.25)}
SESS = os.environ.get('SESS', 'NY')
KEY, LEN, FIRST, LAST, FLAT, START = {'NY': ('RTH', 390, 5, 300, 385, 570), 'LONDON': ('LONDON', 450, 0, 390, 449, 120),
                                      'ASIA': ('ASIA', 480, 0, 420, 479, 1080)}[SESS]
HVN = os.environ.get('HVN', '')
E_ONLY = os.environ.get('EONLY', '')
WIDE = HVN == 'wide'; TH = 0.50 if WIDE else 0.60
CELLS = [(e, f) for e in ((E_ONLY,) if E_ONLY else ('E1', 'E2')) for f in (('H1', 'H2') if HVN else ('F0', 'F1'))]

def prof_full(h, l, v, atr=None):
    ok = ~np.isnan(h) & (v > 0)
    h, l, v = h[ok], l[ok], v[ok]; t0 = int(round(l.min() / TICK)); n = int(round(h.max() / TICK)) - t0 + 1
    vol = np.zeros(n)
    for hh, ll, vv in zip(h, l, v):
        a, b = int(round(ll / TICK)) - t0, int(round(hh / TICK)) - t0; vol[a:b + 1] += vv / (b - a + 1)
    w = max(9, int(round(0.05 * atr / TICK)) | 1) if WIDE else 9
    sm = np.convolve(vol, np.ones(w) / w, mode='same'); return t0, sm / sm.max()

def strength(pf, x):
    t0, s = pf; idx = np.round(np.asarray(x, dtype=float) / TICK) - t0
    out = np.zeros(idx.shape); ok = ~np.isnan(idx) & (idx >= 0) & (idx < len(s))
    out[ok] = s[idx[ok].astype(int)]; return out

def hvn_peaks(pf, atr, poc):
    t0, s = pf; k = max(1, int(0.10 * atr / TICK)); pk = []
    for i in range(len(s)):
        if s[i] >= TH and s[i] == s[max(0, i - k):i + k + 1].max(): pk.append((s[i], (t0 + i) * TICK))
    pk.sort(reverse=True); keep = [poc]
    for _, x in pk:
        if all(abs(x - y) >= 0.10 * atr for y in keep): keep.append(x)
    return keep
SB = float(os.environ.get('SB', '0.10'))   # stop beyond the level, × ATR
NORE = os.environ.get('NORE') == '1'; HALF = os.environ.get('HALF') == '1'

def profile(h, l, v):
    ok = ~np.isnan(h) & (v > 0)
    if ok.sum() < 5: return None
    h, l, v = h[ok], l[ok], v[ok]; t0 = int(round(l.min() / TICK)); n = int(round(h.max() / TICK)) - t0 + 1
    vol = np.zeros(n)
    for hh, ll, vv in zip(h, l, v):
        a, b = int(round(ll / TICK)) - t0, int(round(hh / TICK)) - t0; vol[a:b + 1] += vv / (b - a + 1)
    poc = int(np.argmax(vol)); lo = hi = poc; tot = vol.sum(); acc = vol[poc]
    while acc < 0.7 * tot and (lo > 0 or hi < n - 1):
        up = vol[hi + 1] if hi < n - 1 else -1; dn = vol[lo - 1] if lo > 0 else -1
        if up >= dn: hi += 1; acc += up
        else: lo -= 1; acc += dn
    return (t0 + poc) * TICK, (t0 + lo) * TICK, (t0 + hi) * TICK

def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')
def hhmm(m): t = (START + m) % 1440; return f'{t // 60:02d}:{t % 60:02d}'

def vwap_min(a):
    tp = np.nan_to_num((a['h'] + a['l'] + a['c']) / 3); v = np.nan_to_num(a['v'])
    cv = np.cumsum(v); cpv = np.cumsum(tp * v); cp2 = np.cumsum(tp * tp * v)
    vw = np.full(LEN, np.nan); sd = np.full(LEN, np.nan)
    with np.errstate(invalid='ignore', divide='ignore'):
        m = cpv / cv; s = np.sqrt(np.maximum(0, cp2 / cv - m * m))
    vw[1:] = m[:-1]; sd[1:] = s[:-1]; vw[:15] = np.nan; sd[:15] = np.nan   # value at the previous close, from minute 15
    return vw, sd

def levels(stat, vw, sd, s_static, s_band):
    names, rows = [], []
    for n, x in stat: names.append(n); rows.append(np.full(LEN, x + s_static))
    for n, k in (('vwap', 0), ('vwap+1', 1), ('vwap-1', -1), ('vwap+2', 2), ('vwap-2', -2)):
        names.append(n); rows.append(vw + k * sd + s_band * sd)
    return names, np.array(rows)

def touches(a, Lv, atr):
    h, l, c = a['h'], a['l'], a['c']; ev = []
    hp = np.concatenate([np.full(15, np.nan), h]); lp = np.concatenate([np.full(15, np.nan), l])
    with np.errstate(invalid='ignore'):
        hmax = np.nanmax(swv(hp, 15)[:LEN], axis=1); lmin = np.nanmin(swv(lp, 15)[:LEN], axis=1)
    pc = np.concatenate([[np.nan], c[:-1]])
    with np.errstate(invalid='ignore'):
        for li, L in enumerate(Lv):
            sup = (l <= L - TICK) & (pc > L) & (hmax >= L + 0.10 * atr)
            res = (h >= L + TICK) & (pc < L) & (lmin <= L - 0.10 * atr)
            for m in np.nonzero(sup)[0]: ev.append((int(m), li, 1))
            for m in np.nonzero(res)[0]: ev.append((int(m), li, -1))
    return sorted(ev)

def nearest(Lv, li, m, px, d, atr):
    col = Lv[:, m]; best = None; bi = None
    for j, x in enumerate(col):
        if j == li or np.isnan(x): continue
        dist = (x - px) * d
        if dist >= 0.05 * atr and (best is None or dist < best): best, bi = dist, j
    return (None, None) if best is None else (px + d * best, bi)

def run_cell(a, ev, Lv, names, atr, vw, cell, cost):
    o, h, l, c = a['o'], a['h'], a['l'], a['c']; out = []; busy = -1; dead = set()
    for m, li, d in ev:
        if len(out) >= 3: break
        if m <= busy or m < max(FIRST, 15) or m > LAST: continue
        if NORE and li in dead: continue
        L = Lv[li, m]
        if np.isnan(L): continue
        if cell[1] == 'F1':
            ref = vw[m - 14] if m >= 29 else np.nan
            if np.isnan(ref) or (c[m - 15] - ref) * d <= 0: continue
        stop = L - d * SB * atr
        if cell[0] == 'E1':
            px = L; e = m
            if (l[m] <= stop) if d == 1 else (h[m] >= stop):
                tgt, ti = nearest(Lv, li, m, px, d, atr)
                if tgt is None or (tgt - px) * d < SB * atr: continue
                net = -SB * atr - cost[0] - cost[1]; out.append((m, d, names[li], names[ti], px, stop, tgt, m, stop, 'stop', net, net / (SB * atr)))
                busy = m; continue
            tgt, ti = nearest(Lv, li, m, px, d, atr)
            if tgt is None or (tgt - px) * d < SB * atr: continue
            k0 = m + 1
        else:
            k = None
            for j in range(m, min(m + 6, FLAT)):
                if np.isnan(c[j]): continue
                if (l[j] <= stop) if d == 1 else (h[j] >= stop): break
                if (c[j] - L) * d > 0: k = j; break
            if k is None or k + 1 >= FLAT or np.isnan(o[k + 1]): continue
            px = o[k + 1]; e = k + 1
            if (px - stop) * d <= 0: continue
            tgt, ti = nearest(Lv, li, e, px, d, atr)
            if tgt is None or (tgt - px) * d < (px - stop) * d: continue
            k0 = e
        sd_ = abs(px - stop); ex = None; why = None; k = k0; half = px + d * 0.5 * (tgt - px) if HALF else None; got = False; st_ = stop
        for k in range(k0, FLAT + 1):
            if np.isnan(h[k]): continue
            if (l[k] <= st_) if d == 1 else (h[k] >= st_): ex, why = st_, ('stop' if not got else 'be stop'); break
            if HALF and not got and ((h[k] >= half) if d == 1 else (l[k] <= half)): got = True; st_ = px
            if (h[k] >= tgt) if d == 1 else (l[k] <= tgt): ex, why = tgt, 'target'; break
        if ex is None:
            k = FLAT
            while k > k0 and np.isnan(c[k]): k -= 1
            ex, why = c[k], 'session end'
        busy = k
        if why == 'stop': dead.add(li)
        if HALF and got:
            net = 0.5 * (half - px) * d + 0.5 * (ex - px) * d - cost[0] - (0.5 * cost[1] if why == 'be stop' else 0)
        else:
            net = (ex - px) * d - cost[0] - (cost[1] if why in ('stop', 'be stop') else 0)
        out.append((e, d, names[li], names[ti], px, stop, tgt, k, ex, why, net, net / sd_))
    return out

def run(sym, writer):
    D = G.load(sym); ATR = G.atr_series(D)
    full = sorted(d for (d, s) in D if s == 'RTH' and D[(d, 'RTH')]['n_real'] >= 350 and not np.isnan(D[(d, 'RTH')]['o'][0]))
    PROF = {}; res = {}
    for d in sorted(ATR):
        if d < 20100701: continue
        i = np.searchsorted(full, d)
        if i < 1: continue
        p = full[i - 1]
        if p not in PROF: PROF[p] = profile(D[(p, 'RTH')]['h'], D[(p, 'RTH')]['l'], D[(p, 'RTH')]['v'])
        P = PROF[p]; a = D.get((d, KEY))
        if P is None or a is None or a['n_real'] < 0.6 * LEN: continue
        poc, val, vah = P; atr = ATR[d]
        stat = [('pd_poc', poc), ('pd_vah', vah), ('pd_val', val), ('pdh', np.nanmax(D[(p, 'RTH')]['h'])), ('pdl', np.nanmin(D[(p, 'RTH')]['l']))]
        if SESS == 'NY':
            hs = [np.nanmax(D[(d, s)]['h']) for s in ('ASIA', 'LONDON') if D.get((d, s)) is not None and D[(d, s)]['n_real'] > 0]
            ls = [np.nanmin(D[(d, s)]['l']) for s in ('ASIA', 'LONDON') if D.get((d, s)) is not None and D[(d, s)]['n_real'] > 0]
            if hs: stat += [('onh', max(hs)), ('onl', min(ls))]
        vw, sd = vwap_min(a)
        if HVN:
            pf = prof_full(D[(p, 'RTH')]['h'], D[(p, 'RTH')]['l'], D[(p, 'RTH')]['v'], atr)
            names1, L1 = levels(stat, vw, sd, 0.0, 0.0); L1 = np.where(strength(pf, L1) >= TH, L1, np.nan)
            isband = np.array([n.startswith('vwap') for n in names1])
            pk = hvn_peaks(pf, atr, poc); names2 = [f'hvn{i}' for i in range(len(pk))]; L2 = np.array([np.full(LEN, x) for x in pk])
        for var, ss, sb in (('real', 0.0, 0.0), ('up', 0.25 * atr, 0.5), ('dn', -0.25 * atr, -0.5)):
            if HVN:
                sets = {'H1': (names1, L1 + np.where(isband[:, None], sb * sd[None, :], ss)), 'H2': (names2, L2 + ss)}
                evs = {g: touches(a, sets[g][1], atr) for g in sets}
            else:
                names, Lv = levels(stat, vw, sd, ss, sb); ev = touches(a, Lv, atr)
            for cell in CELLS:
                if HVN: names, Lv = sets[cell[1]]; ev = evs[cell[1]]
                tr = run_cell(a, ev, Lv, names, atr, vw, cell, COSTS[sym])
                res.setdefault((cell, var), []).append((d, atr, tr))
                if writer and var == 'real':
                    for e, dd, ln, tn, px, stop, tgt, k, ex, why, net, R in tr:
                        writer.writerow([d, SESS, f'{cell[0]}{cell[1]}', 'LONG' if dd == 1 else 'SHORT', ln, tn, hhmm(e), f'{px:.2f}', f'{stop:.2f}',
                                         f'{tgt:.2f}', hhmm(k), f'{ex:.2f}', why, f'{net:.2f}', f'{R:.3f}', f'{atr:.1f}'])
    return res

if __name__ == '__main__':
    f = open(f'/home/theone/Desktop/rithmic_engine/research/programs/out/level_to_level{("_hvnw" if WIDE else "_hvn") if HVN else ""}{os.environ.get("TAG","")}_trades_{SESS.lower()}.csv', 'w', newline='')
    W = csv.writer(f); W.writerow(['date', 'session', 'cell', 'side', 'level', 'target_level', 'entry_time', 'entry', 'stop', 'target',
                                   'exit_time', 'exit', 'reason', 'net_pts', 'R', 'atr'])
    out = {}
    for sym in ('NQ', 'ES'):
        res = run(sym, W if sym == 'NQ' else None); print(f'##### {sym} {SESS}', flush=True)
        for cell in CELLS:
            rows = res[(cell, 'real')]; T = [x for _, _, tr in rows for x in tr]; R = [x[11] for x in T]
            if len(R) < 3: print(f'  {cell}: n {len(R)}'); continue
            yrs = len({d // 10000 for d, _, _ in rows}); pf = sum(r for r in R if r > 0) / max(1e-9, -sum(r for r in R if r < 0))
            pts = [x[10] * NOW / atr for _, atr, tr in rows for x in tr]; win = [p for p in pts if p > 0]; los = [p for p in pts if p <= 0]
            era = [st.mean([x[11] for d, _, tr in rows if lo <= d <= hi for x in tr] or [float('nan')]) for _, lo, hi in ERAS]
            n26 = [x[11] for d, _, tr in rows if d >= 20190101 for x in tr]
            line = (f'  {sym} {SESS} {cell[0]}{cell[1]}: n {len(R)} ({len(R) / yrs:.0f}/yr) win {len(win) / len(pts):.0%} net R {st.mean(R):+.3f} '
                    f't {tstat(R):+.2f} PF {pf:.2f} | at today\'s size: {st.mean(pts):+.1f} pts/trade, avg win {st.mean(win) if win else 0:+.1f}, '
                    f'avg loss {st.mean(los) if los else 0:+.1f} | eras ' + ' / '.join(f'{e:+.3f}' for e in era))
            p = None
            if sym == 'NQ':
                per = lambda v: {d: sum(x[11] for x in tr) for d, _, tr in res[(cell, v)]}
                pr, pu, pdn = per('real'), per('up'), per('dn'); ds = sorted(pr)
                diff = np.array([pr[d] - 0.5 * (pu[d] + pdn[d]) for d in ds]); obs = diff.mean()
                nulls = np.array([(diff * rng.choice((-1, 1), len(diff))).mean() for _ in range(4000)]); p = float((nulls >= obs).mean())
                fR = [x[11] for v in ('up', 'dn') for _, _, tr in res[(cell, v)] for x in tr]
                lv = {}
                for x in T: lv[x[2]] = lv.get(x[2], []) + [x[11]]
                top = sorted(lv.items(), key=lambda kv: -len(kv[1]))
                line += (f'\n      fake levels net R {st.mean(fR):+.3f} (n {len(fR)}); real − fake per session {obs:+.4f} R, p {p:.4f}'
                         f'\n      by touched level: ' + ', '.join(f'{k} {len(v)} ({st.mean(v):+.2f}R, win {np.mean([r > 0 for r in v]):.0%})' for k, v in top))
            out[(sym, cell)] = (st.mean(R), tstat(R), pf, len(R) / yrs, era, p, st.mean(n26) if n26 else float('nan'))
            print(line, flush=True)
    print(f'\nVERDICT {SESS}')
    for cell in CELLS:
        if ('NQ', cell) not in out: continue
        m, t, pf, ny, era, p, _ = out[('NQ', cell)]; es = out[('ES', cell)][6]
        ok = all(e > 0 for e in era) and t >= 3 and pf >= 1.2 and ny >= 20 and p <= 0.0125 and es > 0
        print(f'  {cell[0]}{cell[1]}: {"PASS" if ok else "FAIL"} (eras {[round(e, 3) for e in era]}, t {t:.2f}, PF {pf:.2f}, {ny:.0f}/yr, '
              f'control p {p:.4f}, ES 2019-26 {es:+.3f})')
    f.close()
