#!/usr/bin/env python3
"""flag_on_level_all.py — research/preregistered/2026-11-25_flag_on_level_all.md. Read-only research. → out/flag_on_level_all.txt
flag_on_level.py's test (the level BEHIND the entry: ON-LEVEL / FIRST BREAK / RE-CROSSED, 11 reads, 5 checks) on the other flag lists:
ES arm F, the wick-flag engine both sides on NQ and ES, the /flags page's 3-5m flags. SMOKE=1: counts only (nothing written)."""
import calendar, os, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; PO = f'{ROOT}/research/programs/out'; OUT = f'{PO}/flag_on_level_all.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
SMOKE = os.environ.get('SMOKE') == '1'; L = []
def say(s=''): L.append(s); print(s, flush=True)
def ep(d, minute): return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + 60 * minute
FAMS = ['PD', 'PV', 'ON', 'PW', 'OR', 'VW', 'RN']; STRUCT = ['PD', 'PV', 'ON', 'PW']
SHIFTS = [0.0] + [s * k for k in (0.25, 0.5, 0.75, 1.0) for s in (1, -1)]      # × ATR14; index 0 = the real levels

class Mkt:
    def __init__(s, sym, cost, rnd):
        s.cost = cost; s.rnd = rnd
        B = pd.read_csv(f'{C}/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
        s.T = B.t.values.astype(np.int64); s.O = B.o.values; s.H = B.h.values; s.Lo = B.l.values; s.Cl = B.c.values; s.V = B.v.values.astype(float)
        mod = ((s.T % 86400) // 60).astype(int); dk = pd.to_datetime(s.T // 86400, unit='D'); key = (dk.year * 10000 + dk.month * 100 + dk.day).values
        m = (mod >= 570) & (mod < 960) & (dk.weekday.values < 5)
        g = pd.DataFrame({'d': key[m], 'h': s.H[m], 'l': s.Lo[m], 'c': s.Cl[m], 'mod': mod[m]}).groupby('d')
        D = pd.DataFrame({'n': g.size(), 'hi': g.h.max(), 'lo': g.l.min(), 'close': g.c.last(), 'm0': g['mod'].first()}); D = D[(D.n >= 350) & (D.m0 == 570)].copy()
        iso = pd.to_datetime(D.index.astype(str), format='%Y%m%d').isocalendar(); D['wk'] = iso.year.values * 100 + iso.week.values
        D['atr'] = (D.hi - D.lo).rolling(14).mean().shift(1)
        s.D = D; s.WK = D.groupby('wk').agg(hi=('hi', 'max'), lo=('lo', 'min')); s.WKS = list(s.WK.index); s.DL = list(D.index); s.POS = {d: i for i, d in enumerate(s.DL)}; s.DC = {}
    def profile(s, i, j):                                    # POC, VAH, VAL — same as level_skip_trail.py
        h, l, v = s.H[i:j], s.Lo[i:j], s.V[i:j]; lo, hi = l.min(), h.max()
        if hi <= lo or v.sum() <= 0: return np.nan, np.nan, np.nan
        bn = max(0.25, round(s.Cl[j - 1] * 0.00005 / 0.25) * 0.25); nb = int((hi - lo) / bn) + 1
        a0 = np.clip(((l - lo) / bn).astype(int), 0, nb - 1); b0 = np.clip(((h - lo) / bn).astype(int), 0, nb - 1)
        per = v / (b0 - a0 + 1); d = np.zeros(nb + 1); np.add.at(d, a0, per); np.subtract.at(d, b0 + 1, per); p = np.cumsum(d)[:nb]
        k = int(np.argmax(p)); li = hi_i = k; acc = p[k]; tot = p.sum()
        while acc < 0.70 * tot and (li > 0 or hi_i < nb - 1):
            dn = p[li - 1] if li > 0 else -1.0; up = p[hi_i + 1] if hi_i < nb - 1 else -1.0
            if up >= dn: hi_i += 1; acc += up
            else: li -= 1; acc += dn
        return lo + (k + 0.5) * bn, lo + (hi_i + 1) * bn, lo + li * bn
    def day_levels(s, d):
        if d in s.DC: return s.DC[d]
        out = None; D = s.D
        if d in s.POS and s.POS[d] > 0 and np.isfinite(D.atr.iloc[s.POS[d]]):
            i = s.POS[d]; p = s.DL[i - 1]; p0, p1 = np.searchsorted(s.T, ep(p, 570)), np.searchsorted(s.T, ep(p, 960)); poc, vah, val = s.profile(p0, p1)
            i0 = np.searchsorted(s.T, ep(d, 570)); n0 = np.searchsorted(s.T, ep(d, 570) - 930 * 60)
            on = [s.H[n0:i0].max(), s.Lo[n0:i0].min()] if i0 - n0 >= 200 else []
            wi = s.WKS.index(D.wk.iloc[i]); pw = [s.WK.hi.iloc[wi - 1], s.WK.lo.iloc[wi - 1]] if wi > 0 else []
            out = {'PD': [D.hi.iloc[i - 1], D.lo.iloc[i - 1], D.close.iloc[i - 1]], 'PV': [x for x in (poc, vah, val) if np.isfinite(x)], 'ON': on, 'PW': pw, 'i0': i0, 'atr': float(D.atr.iloc[i])}
        s.DC[d] = out; return out
    def classify(s, trades):
        """trades: iterable of (date, entry-bar epoch, dir, entry, R, pts) → DataFrame of classes, share of entries inside the bar, skipped"""
        rows = []; inside = 0; skipped = 0; T, O, H, Lo, Cl, V = s.T, s.O, s.H, s.Lo, s.Cl, s.V
        for d, e, dr, entry, R, pts in trades:
            dl = s.day_levels(d); i = int(np.searchsorted(T, e))
            if dl is None or not R > 0 or i >= len(T) or T[i] != e or i - dl['i0'] < 1 or e >= ep(d, 960): skipped += 1; continue
            inside += Lo[i] - 1e-9 <= entry <= H[i] + 1e-9; i0 = dl['i0']; fam = {k: list(dl[k]) for k in STRUCT}
            fam['OR'] = [O[i0]] + ([H[i0:i0 + 15].max(), Lo[i0:i0 + 15].min()] if i - i0 >= 15 else [])
            vv = np.maximum(V[i0:i], 1.0); fam['VW'] = [float(((H[i0:i] + Lo[i0:i] + Cl[i0:i]) / 3 * vv).sum() / vv.sum())]
            j = max(i - 30, i0); ext = (H[i0:j].max() if dr > 0 else Lo[i0:j].min()) if j > i0 else (-np.inf if dr > 0 else np.inf)
            rec = {'d': d, 'R': (pts - s.cost) / R, 'near': np.inf}
            for si, sh in enumerate(SHIFTS):
                off = sh * dl['atr']; sS = sB = False
                for k in FAMS:
                    if k == 'RN': b = np.floor((entry - off) / s.rnd) * s.rnd + off; lv = np.array([b - s.rnd, b, b + s.rnd, b + 2 * s.rnd])
                    else: lv = np.array(fam[k], dtype=float) + off
                    x = dr * (entry - lv) / R if len(lv) else np.array([])     # > 0: the level is behind the entry
                    S = (x >= 0) & (x <= 1.25); Bk = S & (dr * (lv - ext) >= 0) if len(lv) else S   # FIRST BREAK: not traded beyond before
                    rec[f'S_{k}_{si}'] = bool(S.any())
                    if k in STRUCT:
                        sS |= bool(S.any()); sB |= bool(Bk.any())
                        if si == 0 and (x >= 0).any(): rec['near'] = min(rec['near'], float(x[x >= 0].min()))
                rec[f'S_STRUCT_{si}'] = sS; rec[f'B_STRUCT_{si}'] = sB; rec[f'N_STRUCT_{si}'] = sS and not sB
                rec[f'S_ANY_{si}'] = any(rec[f'S_{k}_{si}'] for k in FAMS)
            rows.append(rec)
        return pd.DataFrame(rows), inside, skipped

def armf(path):
    F = pd.read_csv(path, header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    return [(int(r.date), ep(int(r.date), int(r.hhmm[:2]) * 60 + int(r.hhmm[3:])), 1 if r.side == 'LONG' else -1, r.entry, abs(r.entry - r.stop), r.pts) for r in F.itertuples()]
def engine(path):
    F = pd.read_csv(path); return [(int(r.date), int(r.entry_bar_ep), int(r.dir), r.entry_px, r.risk, r.pts) for r in F.itertuples()]
def page(path):
    F = pd.read_csv(path, usecols=range(20)); F = F[F.entry_min > 0]
    return [(int(r.date), ep(int(r.date), int(r.entry_min) - 360), int(r.side), r.entry, abs(r.entry - r.stop), r.pts) for r in F.itertuples()]

READS = [(f'{k} on-level', f'S_{k}') for k in FAMS] + [('STRUCT on-level', 'S_STRUCT'), ('STRUCT first break', 'B_STRUCT'), ('STRUCT re-crossed', 'N_STRUCT'), ('ANY on-level', 'S_ANY')]
LISTS = [('ES-F  arm F rule on ES (1m, gap side)', 'ES', armf, f'{PO}/flags_abkcfg_trades_ES.csv'),
         ('NQ-W  wick-flag engine, both sides, NQ', 'NQ', engine, f'{PO}/wick_flag_engine_trades.csv'),
         ('ES-W  wick-flag engine, both sides, ES', 'ES', engine, f'{PO}/wick_flag_engine_trades_ES.csv'),
         ('NQ-P  /flags page 3-5m flags, both sides, NQ', 'NQ', page, f'{ROOT}/research/programs/inputs_20261022/flagx_nq.csv')]
MK = {'NQ': Mkt('NQ', 0.25, 100.0), 'ES': Mkt('ES', 0.10, 25.0)}
say(__doc__.strip().splitlines()[0]); passes = {}; summary = []
for title, sym, loader, path in LISTS:
    tr = loader(path); X, inside, skipped = MK[sym].classify(tr); Rv = X.R.values
    P1 = (X.d <= 20191231).values; P2 = (X.d >= 20200101).values; L2 = (X.d >= 20241106).values
    say(); say(f'=== {title} — {len(X)} of {len(tr)} trades used ({skipped} without a prior day / ATR / RTH bar); entry inside the cache bar {100 * inside / max(len(X), 1):.1f} %')
    say(f'P1 2010-19 {P1.sum()} · P2 2020-26 {P2.sum()} · L2 {L2.sum()}')
    if SMOKE:
        for nm, c in READS: k = X[c + '_0'].values; print(f'  {nm:<18} P1 {int((k & P1).sum()):>5}  P2 {int((k & P2).sum()):>5}  L2 {int((k & L2).sum()):>4}')
        continue
    rng = np.random.default_rng(20261125)
    def mr(mask): return Rv[mask].mean() if mask.any() else np.nan
    def dropp(k, per):
        a = Rv[per]; n = int((k & per).sum())
        if n == 0 or n == len(a): return 1.0
        obs = Rv[k & per].mean(); return float((np.array([a[rng.choice(len(a), n, replace=False)].mean() for _ in range(5000)]) >= obs).mean())
    res = []
    for nm, c in READS:
        k = X[c + '_0'].values
        res.append(dict(nm=nm, k=k, p1=dropp(k, P1), p2=dropp(k, P2), sh=[Rv[X[f'{c}_{si}'].values].mean() if X[f'{c}_{si}'].any() else np.nan for si in range(1, 9)]))
    run = 0.0
    for rank, j in enumerate(np.argsort([r['p1'] for r in res])): run = max(run, min(1.0, (len(res) - rank) * res[j]['p1'])); res[j]['holm'] = run
    say(f'all trades: P1 {mr(P1):+.3f} R · P2 {mr(P2):+.3f} R · L2 {mr(L2):+.3f} R (net)')
    say('read                 | P1 kept n / R  vs rest R  p(Holm) | P2 kept n / R  vs rest R  p     | L2 kept n / R (all)  | real vs 8 shifted | verdict')
    won = []
    for r in res:
        k = r['k']; n1, n2 = int((k & P1).sum()), int((k & P2).sum()); real = mr(k); above = int(np.nansum(real > np.array(r['sh'])))
        ok = bool(n1 >= 80 and n2 >= 80 and mr(k & P1) > mr(~k & P1) and r['holm'] <= 0.05 and mr(k & P2) > mr(~k & P2) and r['p2'] <= 0.05 and mr(k & L2) >= mr(L2) and above >= 7)
        if ok: won.append(r['nm'])
        say(f"{r['nm']:<20} | {n1:>4} {mr(k & P1):+.3f}  {mr(~k & P1):+.3f}  {r['p1']:.3f} ({r['holm']:.2f}) | {n2:>4} {mr(k & P2):+.3f}  {mr(~k & P2):+.3f}  {r['p2']:.3f} | "
            f"{int((k & L2).sum()):>3} {mr(k & L2):+.3f} ({mr(L2):+.3f}) | {real:+.3f} > {above}/8 (shifted mean {np.nanmean(r['sh']):+.3f}) | {'PASS' if ok else 'FAIL'}")
    say('nearest STRUCT level behind the entry (n / R, P1 · P2): ' + ' | '.join(
        f'{lo_}-{hi_ if hi_ < 1e9 else "more"} R: {int((b & P1).sum())} {mr(b & P1):+.3f} · {int((b & P2).sum())} {mr(b & P2):+.3f}'
        for lo_, hi_ in ((0, 0.5), (0.5, 1.25), (1.25, 3), (3, 6), (6, 1e9)) for b in [((X.near >= lo_) & (X.near < hi_)).values]))
    passes[title[:4]] = won; summary.append(f'{title[:4]} {len(won)}/11')
    say(f'list verdict: {"PASS — " + ", ".join(won) if won else "FAIL — 0 of 11"}')
if SMOKE: raise SystemExit
nq = set(passes.get('NQ-W', [])) | set(passes.get('NQ-P', [])); es = set(passes.get('ES-F', [])) | set(passes.get('ES-W', [])); both = sorted(nq & es); tot = sum(len(v) for v in passes.values())
say(); say(f'VERDICT: {"PASS" if both else "FAIL"} — {tot} of 44 reads pass ({" · ".join(summary)}); reads passing on both NQ and ES: {", ".join(both) if both else "none"}')
open(OUT, 'w').write('\n'.join(L) + '\n')
