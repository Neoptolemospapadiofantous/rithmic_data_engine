#!/usr/bin/env python3
"""level_reach_model.py — research/preregistered/2026-11-10_level_reach_model.md (founder: "a model that would tell me
probabilistically where price should go — which level"). Read-only research.

Per decision (every 15 min 09:45-15:30 ET, bars before it only) the nearest 3 levels above / below; targets = touch within
30 / 60 min / by 15:55 and first-reach (nearest above vs nearest below). Baselines B0 (driftless Brownian barrier, 2010-19
Parkinson variance profile) and B1 (2010-19 empirical lookup); model M = HistGradientBoosting (+ logistic) trained on NQ
2010-19; tested NQ 2020-26, 2025-26, ES 2010-26. Controls: shuffled labels, stale context features, a deliberate leak."""
import sys, json, math, numpy as np, pandas as pd
from scipy.stats import norm
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from bias_features import load, ROOT
OUT = f'{ROOT}/research/programs/out'
KS = list(range(15, 361, 15))          # 09:45 … 15:30 (offset = minutes since 09:30)
EOD = 385                              # 15:55 bar
HZ = [('30m', 30), ('60m', 60), ('close', None)]
TYPES = ['PDH', 'PDL', 'PDC', 'ONH', 'ONL', 'OPEN', 'ORH', 'ORL', 'HOD', 'LOD', 'VWAP', 'VP1', 'VM1', 'VP2', 'VM2', 'RND']
EPS = 1e-4
rng = np.random.default_rng(7)

def vix_prior(dates):
    V = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); V['d'] = pd.to_datetime(V.DATE, format='%m/%d/%Y').dt.strftime('%Y%m%d').astype(int)
    vd = V.d.values; vc = V.CLOSE.values; i = np.searchsorted(vd, dates, 'left') - 1
    return np.where(i >= 0, vc[np.maximum(i, 0)], np.nan)

def var_profile(S, train):
    M = S['M']; A = S['atr'][:, None]
    pv = (M['h'] - M['l']) ** 2 / (4 * math.log(2)) / A ** 2
    return np.nanmean(pv[train], 0)

def build(S, step, vprof, stale=0):
    """Rows for every (day, decision k): level rows (nearest 3 above / below) + first-reach rows. stale = minutes the context
    features lag (control only; level geometry stays current)."""
    M = S['M']; o, h, l, c, v = M['o'], M['h'], M['l'], M['c'], M['v']; n = len(S['dates']); A = S['atr']
    tp = (h + l + c) / 3; cv = np.maximum(np.cumsum(v, 1), 1e-9)
    vw = S['vwap']; sd = np.sqrt(np.maximum(np.cumsum(v * tp * tp, 1) / cv - vw ** 2, 0))
    orh = h[:, :15].max(1); orl = l[:, :15].min(1); vix = vix_prior(S['dates']); dow = pd.to_datetime(S['dates'].astype(str)).dayofweek.values
    cumv = np.r_[0, np.cumsum(vprof)]
    LV, FR = [], []
    for k in KS:
        P = c[:, k - 1]; ks = max(k - stale, 1)          # never index 0 - 1 = -1 (today's close)
        Pc = c[:, ks - 1]
        L = np.stack([S['pdh'], S['pdl'], S['prevc'], S['onh'], S['onl'], o[:, 0], orh, orl, S['hmax'][:, k - 1], S['lmin'][:, k - 1],
                      vw[:, k - 1], vw[:, k - 1] + sd[:, k - 1], vw[:, k - 1] - sd[:, k - 1], vw[:, k - 1] + 2 * sd[:, k - 1], vw[:, k - 1] - 2 * sd[:, k - 1]], 1)
        up1 = np.floor(P / step) * step + step; dn1 = np.ceil(P / step) * step - step
        R = np.stack([up1, up1 + step, up1 + 2 * step, dn1, dn1 - step, dn1 - 2 * step], 1)
        L = np.concatenate([L, R], 1); T = np.r_[np.arange(15), np.full(6, 15)]
        L = np.round(L * 4) / 4
        d = (L - P[:, None]) / A[:, None]
        ok = np.isfinite(d) & (np.abs(d) > 0.05)
        for j in range(1, L.shape[1]):                                   # duplicates: keep the first (priority) column
            ok[:, j] &= ~(np.isclose(L[:, :j], L[:, j:j + 1]) & ok[:, :j]).any(1)
        da = np.where(ok & (d > 0), d, np.inf); db = np.where(ok & (d < 0), -d, np.inf)
        ia = np.argsort(da, 1)[:, :3]; ib = np.argsort(db, 1)[:, :3]
        ch = np.maximum.accumulate(h[:, k:EOD + 1], 1); cl_ = np.minimum.accumulate(l[:, k:EOD + 1], 1); W = EOD + 1 - k
        # context features (stale for the control)
        hk = S['hmax'][:, ks - 1]; lk = S['lmin'][:, ks - 1]
        ctx = dict(mv_open=(Pc - o[:, 0]) / A, gap=(o[:, 0] - S['prevc']) / A, vwap_d=(Pc - vw[:, ks - 1]) / A, rng=(hk - lk) / A,
                   vix=vix, dow=dow.astype(float), k=np.full(n, float(k)))
        leak = (c[:, min(k + 14, EOD)] - P) / A
        rows = np.arange(n)
        for side, idx, dd in ((1, ia, da), (-1, ib, db)):
            for r in range(3):
                j = idx[:, r]; dist = dd[rows, j]; good = np.isfinite(dist) & np.isfinite(A) & (A > 0)
                Lv = L[rows, j]
                hb = h[:, :ks]; lb = l[:, :ks]
                prior = ((lb <= Lv[:, None]) & (hb >= Lv[:, None])).sum(1)
                lab = {}
                for hn, H in HZ:
                    e = W - 1 if H is None else min(H, W) - 1
                    lab['y_' + hn] = (ch[:, e] >= Lv) if side > 0 else (cl_[:, e] <= Lv)
                    lab['sv_' + hn] = cumv[k + e + 1] - cumv[k]
                    lab['T_' + hn] = float(e + 1)
                D = dict(day=rows, date=S["dates"], side=np.full(n, side), rank=np.full(n, r), d=side * dist, ad=dist,
                         typ=T[j], prior=np.log1p(np.minimum(prior, 30)), leak=side * leak, **ctx, **lab)
                LV.append(pd.DataFrame({kk: (vv[good] if np.ndim(vv) else vv) for kk, vv in D.items()}))
        # first-reach: nearest above vs nearest below
        ja, jb = ia[:, 0], ib[:, 0]; a = da[rows, ja]; b = db[rows, jb]; LA = L[rows, ja]; LB = L[rows, jb]
        good = np.isfinite(a) & np.isfinite(b) & np.isfinite(A)
        hitA = ch >= LA[:, None]; hitB = cl_ <= LB[:, None]
        tA = np.where(hitA.any(1), hitA.argmax(1), 10 ** 6); tB = np.where(hitB.any(1), hitB.argmax(1), 10 ** 6)
        neither = (tA == 10 ** 6) & (tB == 10 ** 6); amb = (tA == tB) & ~neither
        D = dict(day=rows, date=S["dates"], a=a, b=b, ta=T[ja], tb=T[jb], y=(tA < tB).astype(int), neither=neither, amb=amb,
                 sv=np.full(n, cumv[EOD + 1] - cumv[k]), **ctx)
        FR.append(pd.DataFrame({kk: (vv[good] if np.ndim(vv) else vv) for kk, vv in D.items()}))
    LV = pd.concat(LV, ignore_index=True); FR = pd.concat(FR, ignore_index=True)
    LV['year'] = LV.date // 10000; FR['year'] = FR.date // 10000
    return LV, FR

def clip(p): return np.clip(p, EPS, 1 - EPS)
def ll(y, p): p = clip(p); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def ece(y, p, nb=15):
    b = np.minimum((p * nb).astype(int), nb - 1); e = 0.0
    for i in range(nb):
        m = b == i
        if m.any(): e += m.mean() * abs(y[m].mean() - p[m].mean())
    return e

def boot(y, pb, pm, day, nb=1000):
    """relative log-loss improvement of pm over pb; day-block bootstrap 95 % CI."""
    lb, lm = ll(y, pb), ll(y, pm); u, inv = np.unique(day, return_inverse=True)
    sb = np.bincount(inv, lb); sm = np.bincount(inv, lm)
    W = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), size=nb)
    r = (W @ (sb - sm)) / (W @ sb)
    return (sb.sum() - sm.sum()) / sb.sum(), np.percentile(r, 2.5), np.percentile(r, 97.5)

DBINS = np.array([0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.75, 1, 1.5, 2, 3, np.inf])
def b0_touch(D, hn): return 2 * (1 - norm.cdf(D.ad.values / np.sqrt(np.maximum(D['sv_' + hn].values, 1e-12))))
class B1:
    def fit(self, D, hn):
        self.q = np.quantile(D['sv_' + hn], np.linspace(0, 1, 11)[1:-1]); di, si = self._idx(D, hn)
        y = D['y_' + hn].values.astype(float); self.t = np.full((len(DBINS), 10), np.nan)
        for a in range(len(DBINS)):
            for s in range(10):
                m = (di == a) & (si == s)
                if m.sum() >= 50: self.t[a, s] = y[m].mean()
        return self
    def _idx(self, D, hn): return np.searchsorted(DBINS, D.ad.values, 'right') - 1, np.searchsorted(self.q, D['sv_' + hn].values)
    def predict(self, D, hn):
        di, si = self._idx(D, hn); p = self.t[np.clip(di, 0, len(DBINS) - 1), si]; return np.where(np.isnan(p), b0_touch(D, hn), p)

def feats_level(D, hn, leak=False):
    z = D.ad.values / np.sqrt(np.maximum(D['sv_' + hn].values, 1e-12))
    X = pd.DataFrame(dict(d=D.d, ad=D.ad, z=z, T=D['T_' + hn], side=D.side, rank=D['rank'], mv_open=D.mv_open, gap=D.gap,
                          gapside=np.sign(D.gap) * D.side, vwap_d=D.vwap_d, rng=D.rng, prior=D.prior, vix=D.vix, dow=D.dow, k=D.k,
                          s_mv=D.side * D.mv_open, s_gap=D.side * D.gap, s_vw=D.side * D.vwap_d))
    for i, t in enumerate(TYPES): X['t_' + t] = (D.typ.values == i).astype(float)
    if leak: X['leak'] = D.leak
    return X
def feats_fr(D):
    X = pd.DataFrame(dict(a=D.a, b=D.b, ratio=D.b / (D.a + D.b), za=D.a / np.sqrt(D.sv), zb=D.b / np.sqrt(D.sv), mv_open=D.mv_open, gap=D.gap,
                          vwap_d=D.vwap_d, rng=D.rng, vix=D.vix, dow=D.dow, k=D.k))
    for i, t in enumerate(TYPES): X['ta_' + t] = (D.ta.values == i).astype(float); X['tb_' + t] = (D.tb.values == i).astype(float)
    return X
GROUPS = {'distance/time (d, ad, z, T, rank, k)': ['d', 'ad', 'z', 'T', 'rank', 'k'], 'level type': [f't_{t}' for t in TYPES],
          'side': ['side'], 'move since open': ['mv_open', 's_mv'], 'gap': ['gap', 'gapside', 's_gap'], 'VWAP distance': ['vwap_d', 's_vw'],
          'range so far': ['rng'], 'prior touches': ['prior'], 'VIX': ['vix'], 'day of week': ['dow']}

def hgb(): return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.0, random_state=0)
class LR:
    def fit(self, X, y):
        self.med = X.median(); Z = X.fillna(self.med); self.sc = StandardScaler().fit(Z)
        self.m = LogisticRegression(C=1.0, max_iter=2000).fit(self.sc.transform(Z), y); return self
    def predict_proba(self, X): return self.m.predict_proba(self.sc.transform(X.fillna(self.med)))

def main():
    L = []
    def P(s=''): L.append(s); print(s, flush=True)
    NQ = load('NQ'); ES = load('ES')
    trN = (NQ['dates'] < 20200101) & np.isfinite(NQ['atr'])
    vprof = var_profile(NQ, trN)
    LVn, FRn = build(NQ, 100, vprof); LVe, FRe = build(ES, 25, vprof)
    P(__doc__.strip().splitlines()[0]); P(f'NQ level rows {len(LVn):,}, first-reach rows {len(FRn):,}; ES level rows {len(LVe):,}')
    sets = lambda D, E: {'NQ 2020-26': D[D.date >= 20200101], 'NQ 2025-26': D[D.date >= 20250101], 'ES 2010-26': E}
    trL = LVn[LVn.date < 20200101]; trF = FRn[(FRn.date < 20200101) & ~FRn.neither & ~FRn.amb]
    verdict = {}; models = {}
    P('\n== TOUCH: log-loss / Brier / ECE (HGB = M; LR alongside); rel = M log-loss gain vs the better baseline [95 % CI]')
    for hn, _ in HZ:
        b1 = B1().fit(trL, hn); Xtr = feats_level(trL, hn); ytr = trL['y_' + hn].values.astype(int)
        m = hgb().fit(Xtr, ytr); lr = LR().fit(Xtr, ytr); models[hn] = (m, b1)
        P(f'-- {hn}: train base rate {ytr.mean():.3f}')
        P(f'   {"set":11s} {"n":>8s} {"rate":>5s} | {"LL B0":>6s} {"LL B1":>6s} {"LL LR":>6s} {"LL M":>6s} | {"Br B0":>6s} {"Br B1":>6s} {"Br M":>6s} | {"ECE B0":>6s} {"ECE B1":>6s} {"ECE M":>6s} | rel vs best base')
        ok = True
        for sn, D in sets(LVn, LVe).items():
            y = D['y_' + hn].values.astype(int); p0 = clip(b0_touch(D, hn)); p1 = clip(b1.predict(D, hn)); X = feats_level(D, hn)
            pm = clip(m.predict_proba(X)[:, 1]); pl = clip(lr.predict_proba(X)[:, 1])
            l0, l1, lm, lL = ll(y, p0).mean(), ll(y, p1).mean(), ll(y, pm).mean(), ll(y, pl).mean()
            br = [((p - y) ** 2).mean() for p in (p0, p1, pm)]; ec = [ece(y, p) for p in (p0, p1, pm)]
            pb = p0 if l0 < l1 else p1; rel, lo, hi = boot(y, pb, pm, D.date.values)
            pas = lm < min(l0, l1) and br[2] < min(br[0], br[1]) and rel >= 0.01 and lo > 0 and ec[2] <= 0.02; ok &= pas
            P(f'   {sn:11s} {len(y):8,d} {y.mean():5.3f} | {l0:6.4f} {l1:6.4f} {lL:6.4f} {lm:6.4f} | {br[0]:6.4f} {br[1]:6.4f} {br[2]:6.4f} | {ec[0]:6.3f} {ec[1]:6.3f} {ec[2]:6.3f} | {100*rel:+5.2f}% [{100*lo:+.2f}, {100*hi:+.2f}] {"PASS" if pas else "fail"}')
        verdict['touch ' + hn] = ok
    # first-reach
    P('\n== FIRST-REACH (nearest level above vs nearest below, by 15:55)')
    Xf = feats_fr(trF); yf = trF.y.values; mf = hgb().fit(Xf, yf); lrf = LR().fit(Xf, yf)
    r0 = (trF.b / (trF.a + trF.b)).values; q = np.quantile(r0, np.linspace(0, 1, 11)[1:-1]); bi = np.searchsorted(q, r0)
    tab = np.array([yf[bi == i].mean() for i in range(10)])
    P(f'   train: neither {FRn[FRn.date < 20200101].neither.mean():.1%}, same-bar ambiguous {FRn[FRn.date < 20200101].amb.mean():.1%}, above-first {yf.mean():.3f}')
    P(f'   {"set":11s} {"n":>7s} | {"LL B0":>6s} {"LL B1":>6s} {"LL LR":>6s} {"LL M":>6s} | {"AUC B0":>6s} {"AUC M":>6s} {"AUC LR":>6s} | {"ECE M":>6s} | rel vs best base')
    ok = True
    for sn, D in sets(FRn, FRe).items():
        D = D[~D.neither & ~D.amb]; y = D.y.values; p0 = clip((D.b / (D.a + D.b)).values); p1 = clip(tab[np.searchsorted(q, p0)])
        X = feats_fr(D); pm = clip(mf.predict_proba(X)[:, 1]); pl = clip(lrf.predict_proba(X)[:, 1])
        l0, l1, lm, lL = ll(y, p0).mean(), ll(y, p1).mean(), ll(y, pm).mean(), ll(y, pl).mean()
        pb = p0 if l0 < l1 else p1; rel, lo, hi = boot(y, pb, pm, D.date.values); e = ece(y, pm)
        br = [((p - y) ** 2).mean() for p in (p0, p1, pm)]
        pas = lm < min(l0, l1) and br[2] < min(br[0], br[1]) and rel >= 0.01 and lo > 0 and e <= 0.02; ok &= pas
        P(f'   {sn:11s} {len(y):7,d} | {l0:6.4f} {l1:6.4f} {lL:6.4f} {lm:6.4f} | {roc_auc_score(y, p0):6.3f} {roc_auc_score(y, pm):6.3f} {roc_auc_score(y, pl):6.3f} | {e:6.3f} | {100*rel:+5.2f}% [{100*lo:+.2f}, {100*hi:+.2f}] {"PASS" if pas else "fail"}')
    verdict['first-reach'] = ok
    # permutation importance (60 m, NQ 2020-26)
    P('\n== Permutation importance, touch 60 min, NQ 2020-26 (log-loss increase when the group is shuffled; HGB)')
    m60, _ = models['60m']; D = LVn[LVn.date >= 20200101]; D = D.iloc[rng.choice(len(D), min(200000, len(D)), replace=False)]
    X = feats_level(D, '60m'); y = D['y_60m'].values.astype(int); base = ll(y, clip(m60.predict_proba(X)[:, 1])).mean()
    for g, cols in GROUPS.items():
        Xp = X.copy(); perm = rng.permutation(len(Xp))
        for cc in cols: Xp[cc] = Xp[cc].values[perm]
        P(f'   {g:40s} {ll(y, clip(m60.predict_proba(Xp)[:, 1])).mean() - base:+.5f}')
    # controls (60 m)
    P('\n== Controls, touch 60 min, NQ 2020-26 log-loss (lower = better)')
    Dt = LVn[LVn.date >= 20200101]; yt = Dt['y_60m'].values.astype(int); Xt = feats_level(Dt, '60m'); Xtr = feats_level(trL, '60m'); ytr = trL['y_60m'].values.astype(int)
    real = ll(yt, clip(m60.predict_proba(Xt)[:, 1])).mean()
    msh = hgb().fit(Xtr, rng.permutation(ytr)); sh = ll(yt, clip(msh.predict_proba(Xt)[:, 1])).mean()
    LVs, _ = build(NQ, 100, vprof, stale=15); trs = LVs[LVs.date < 20200101]; tes = LVs[LVs.date >= 20200101]
    mst = hgb().fit(feats_level(trs, '60m'), trs['y_60m'].values.astype(int)); st = ll(tes['y_60m'].values.astype(int), clip(mst.predict_proba(feats_level(tes, '60m'))[:, 1])).mean()
    mlk = hgb().fit(feats_level(trL, '60m', leak=True), ytr); lk = ll(yt, clip(mlk.predict_proba(feats_level(Dt, '60m', leak=True))[:, 1])).mean()
    b1 = models['60m'][1]; p1 = ll(yt, clip(b1.predict(Dt, '60m'))).mean()
    P(f'   real M {real:.4f} | B1 {p1:.4f} | shuffled labels {sh:.4f} (must be ≥ B1) | stale context 15 min {st:.4f} (≈ real) | deliberate leak {lk:.4f} (must be far lower)')
    # founder-hours map
    P('\n== Touch probability map, NQ 2020-26 — empirical vs B0. virtual = a price exactly d ATR away (both sides averaged); level = real levels at about that distance')
    for bn, (k0, k1) in {'founder AM 09:45-11:15': (15, 105), 'founder PM 15:00-15:30': (330, 360)}.items():
        P(f'-- {bn}'); P(f'   {"dist ATR":>8s} | ' + ' | '.join(f'{hn:>5s}: virt / level / B0 (n lvl)' for hn, _ in HZ))
        D = LVn[(LVn.date >= 20200101) & (LVn.k >= k0) & (LVn.k <= k1)]
        M_ = NQ['M']; cumv = np.r_[0, np.cumsum(vprof)]
        for dist, (a, b) in {0.1: (0.07, 0.13), 0.25: (0.2, 0.3), 0.5: (0.4, 0.6), 1.0: (0.85, 1.15), 1.5: (1.3, 1.7)}.items():
            cells = []
            for hn, H in HZ:
                vt, vb = [], []
                for k in range(k0, k1 + 1, 15):
                    dd = np.where(NQ['dates'] >= 20200101)[0]; dd = dd[np.isfinite(NQ['atr'][dd])]; W = EOD + 1 - k; e = W - 1 if H is None else min(H, W) - 1
                    Pk = M_['c'][dd, k - 1]; A = NQ['atr'][dd]
                    up = M_['h'][dd, k:k + e + 1].max(1); dn = M_['l'][dd, k:k + e + 1].min(1)
                    vt += [((up - Pk) >= dist * A).mean(), ((Pk - dn) >= dist * A).mean()]
                    vb.append(2 * (1 - norm.cdf(dist / math.sqrt(cumv[k + e + 1] - cumv[k]))))
                m = (D.ad >= a) & (D.ad <= b)
                cells.append(f'{np.mean(vt):5.2f} / {D.loc[m, "y_" + hn].mean():5.2f} / {np.mean(vb):5.2f} ({m.sum():6,d})')
            P(f'   {dist:8.2f} | ' + ' | '.join(cells))
    P('\n== VERDICT (pre-registered: HGB must beat B0 and B1 on log-loss and Brier by ≥ 1 % with CI > 0 and ECE ≤ 0.02 in NQ 2020-26, 2025-26 and ES)')
    for kk, vv in verdict.items(): P(f'   {kk:12s} {"PASS" if vv else "FAIL"}')
    open(f'{OUT}/level_reach_model.txt', 'w').write('\n'.join(L) + '\n')
    if any(verdict.values()):
        J = {'note': 'level_reach_model.py 2026-11-10; B0 variance profile per session minute (ATR² units) and B1 tables; HGB not serialised',
             'vprof': [float(x) for x in vprof], 'verdict': verdict}
        json.dump(J, open(f'{OUT}/level_reach_model.json', 'w'))

if __name__ == '__main__':
    main()
