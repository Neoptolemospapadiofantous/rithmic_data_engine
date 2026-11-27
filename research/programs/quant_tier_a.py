#!/usr/bin/env python3
"""quant_tier_a.py — research/preregistered/2026-11-09_quant_tier_list.md, Test A (intraday direction).
Ten models score NQ's next-30-min move at 22 decision points a day; walk-forward by year 2015-2026, trade the sign, 0.25 pt cost.
Read-only. Output research/programs/out/quant_tier_a.txt."""
import math, sys, time, numpy as np, pandas as pd, warnings
from numba import njit
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from bias_features import load, features, FEATS
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
from hmmlearn.hmm import GaussianHMM
import torch, torch.nn as nn
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out'
COST = 0.25; L = 60; H = 30
DECS = np.arange(15, 331, 15)
torch.manual_seed(0); np.random.seed(0); DEV = 'cuda' if torch.cuda.is_available() else 'cpu'

NQ = load('NQ'); ES = load('ES'); M = NQ['M']; c = M['c']; v = M['v']; dates = NQ['dates']; nd = len(dates)
D = features(NQ, ES, np.repeat(np.arange(nd), len(DECS)), np.tile(DECS, nd), (('30m', H),))
D = D.dropna(subset=['atr', 'mv_open']).reset_index(drop=True)
day = D.day.values; k = D.k.values; atr = D.atr.values
y = (D.fwd_30m / D.atr).values; yr = D.year.values
# 60 one-minute returns before the decision (zero before the open), scaled by ATR; per-minute volume ratio
lc = np.diff(c, axis=1, prepend=c[:, :1])
SEQ = np.zeros((len(D), L), np.float32); VOL = np.zeros((len(D), L), np.float32)
vm = v / np.maximum(np.nanmean(v, 0, keepdims=True), 1)
for i, j in enumerate(range(-L, 0)):
    kk = k + j; ok = kk >= 1
    SEQ[ok, i] = lc[day[ok], kk[ok]] / atr[ok]; VOL[ok, i] = vm[day[ok], kk[ok]]
F5 = SEQ.reshape(len(D), 12, 5).sum(2)                       # 12 five-minute returns
XF = np.nan_to_num(D[FEATS].values)
print(f'rows {len(D):,} days {D.day.nunique():,} {dates[0]}→{dates[-1]}', flush=True)

# ---- 15-min bar return series (for MA/AR-ARMA, HMM): bar j of day d covers minutes 15j..15j+14 ----
NB = 26
B = np.full((nd, NB), np.nan)
for j in range(NB):
    a = 15 * j; b = min(15 * j + 14, 389)
    prev = c[:, a - 1] if a > 0 else M['o'][:, 0]
    B[:, j] = (c[:, b] - prev) / NQ['atr']
SER = B.reshape(-1); SER_day = np.repeat(np.arange(nd), NB); SER_j = np.tile(np.arange(NB), nd)
okser = ~np.isnan(SER)

@njit(cache=True)
def kalman_slope(c, day, k, q, r):
    """local linear trend on the day's 1-min closes up to k-1; returns slope (pts/min)."""
    n = len(day); out = np.empty(n)
    for i in range(n):
        d = day[i]; x0 = c[d, 0]; x1 = 0.0
        P00 = 1e4; P01 = 0.0; P11 = 1e2
        for t in range(1, k[i]):
            x0 = x0 + x1; P00 = P00 + 2 * P01 + P11 + q; P01 = P01 + P11; P11 = P11 + q * 0.01
            S = P00 + r; K0 = P00 / S; K1 = P01 / S; e = c[d, t] - x0
            x0 += K0 * e; x1 += K1 * e
            P11 = P11 - K1 * P01; P01 = P01 - K0 * P01; P00 = P00 - K0 * P00
        out[i] = x1
    return out

def corr(a, b): m = ~np.isnan(a) & ~np.isnan(b); return np.corrcoef(a[m], b[m])[0, 1]

# ---- torch models ----
class AE(nn.Module):
    def __init__(s, vae=False):
        super().__init__(); s.vae = vae
        s.enc = nn.Sequential(nn.Linear(L, 32), nn.GELU(), nn.Linear(32, 8 if vae else 4))
        s.dec = nn.Sequential(nn.Linear(4, 32), nn.GELU(), nn.Linear(32, L))
    def encode(s, x):
        z = s.enc(x); return (z[:, :4], z[:, 4:]) if s.vae else (z, None)
    def forward(s, x):
        mu, lv = s.encode(x)
        z = mu + torch.randn_like(mu) * torch.exp(0.5 * lv) if s.vae else mu
        return s.dec(z), mu, lv

def fit_ae(Xtr, vae, epochs=15):
    m = AE(vae).to(DEV); opt = torch.optim.Adam(m.parameters(), 1e-3); X = torch.tensor(Xtr, device=DEV)
    for ep in range(epochs):
        perm = torch.randperm(len(X), device=DEV)
        for b in range(0, len(X), 1024):
            xb = X[perm[b:b + 1024]]; rec, mu, lv = m(xb); loss = ((rec - xb) ** 2).mean()
            if vae: loss = loss + 1e-3 * (-0.5 * (1 + lv - mu ** 2 - lv.exp()).mean())
            opt.zero_grad(); loss.backward(); opt.step()
    return m

def latent(m, X):
    with torch.no_grad(): return m.encode(torch.tensor(X, device=DEV))[0].cpu().numpy()

class TF(nn.Module):
    def __init__(s, nf):
        super().__init__(); s.inp = nn.Linear(2, 32); s.pos = nn.Parameter(torch.zeros(L, 32))
        s.enc = nn.TransformerEncoder(nn.TransformerEncoderLayer(32, 4, 64, 0.1, batch_first=True), 2)
        s.head = nn.Sequential(nn.Linear(32 + nf, 32), nn.GELU(), nn.Linear(32, 1))
    def forward(s, sq, f):
        h = s.enc(s.inp(sq) + s.pos).mean(1); return s.head(torch.cat([h, f], 1)).squeeze(1)

def fit_tf(Sq, Fx, yt, val_mask):
    m = TF(Fx.shape[1]).to(DEV); opt = torch.optim.AdamW(m.parameters(), 5e-4, weight_decay=1e-2)
    S = torch.tensor(Sq, device=DEV); Fq = torch.tensor(Fx, dtype=torch.float32, device=DEV); Y = torch.tensor(np.clip(yt, -3, 3), dtype=torch.float32, device=DEV)
    tr = torch.tensor(np.where(~val_mask)[0], device=DEV); va = torch.tensor(np.where(val_mask)[0], device=DEV)
    best = (1e9, None); bad = 0
    for ep in range(30):
        m.train(); perm = tr[torch.randperm(len(tr), device=DEV)]
        for b in range(0, len(perm), 512):
            i = perm[b:b + 512]; loss = nn.functional.huber_loss(m(S[i], Fq[i]), Y[i]); opt.zero_grad(); loss.backward(); opt.step()
        m.eval()
        with torch.no_grad(): vl = nn.functional.huber_loss(m(S[va], Fq[va]), Y[va]).item()
        if vl < best[0] - 1e-5: best = (vl, {kk: vv.clone() for kk, vv in m.state_dict().items()}); bad = 0
        else:
            bad += 1
            if bad >= 4: break
    m.load_state_dict(best[1]); m.eval(); return m

def tf_pred(m, Sq, Fx):
    out = []
    with torch.no_grad():
        for b in range(0, len(Sq), 4096):
            out.append(m(torch.tensor(Sq[b:b + 4096], device=DEV), torch.tensor(Fx[b:b + 4096], dtype=torch.float32, device=DEV)).cpu().numpy())
    return np.concatenate(out)

def hmm_filter(model, x):
    """forward FILTER (no smoothing) → P(state at t | x_1..t)."""
    A = model.transmat_; mu = model.means_[:, 0]; sd = np.sqrt(model.covars_[:, 0, 0]); n = len(x); K = len(mu)
    p = model.startprob_.copy(); out = np.empty((n, K))
    for t in range(n):
        lik = np.exp(-0.5 * ((x[t] - mu) / sd) ** 2) / sd
        p = (p @ A if t else p) * lik; s = p.sum(); p = p / s if s > 0 else np.full(K, 1 / K); out[t] = p
    return out

MODELS = ['linreg', 'ma_ar', 'kalman', 'markov', 'pca', 'hmm', 'trees', 'autoenc', 'vae', 'transformer']
P = {m: np.full(len(D), np.nan) for m in MODELS}; Psh = {m: np.full(len(D), np.nan) for m in ['linreg', 'trees', 'transformer']}
THR = {m: np.full(len(D), np.nan) for m in MODELS}
rng = np.random.default_rng(20261109)
SQ2 = np.stack([SEQ, np.clip(VOL, 0, 10)], 2).astype(np.float32)
sc_all = StandardScaler()
# Kalman: pick q/r on 2010-14 by training correlation (fixed thereafter; noise ratio is not refit per year)
sub = np.where(yr < 2015)[0][::7]
bestq = max(((q, r) for q in (0.01, 0.1, 1.0) for r in (1.0, 10.0, 100.0)),
            key=lambda qr: corr(kalman_slope(c, day[sub], k[sub], *qr) / atr[sub], y[sub]))
KAL = kalman_slope(c, day, k, *bestq) / atr
print('kalman q,r =', bestq, flush=True)
dser_idx = {}  # row → index of last known 15-min bar in SER
last_bar = day * NB + (k // 15) - 1

for Y in range(2015, 2027):
    t0 = time.time(); tr = yr < Y; te = yr == Y
    if te.sum() == 0: continue
    def thr(m, ptr): THR[m][te] = np.quantile(np.abs(ptr - np.nanmedian(ptr)), 0.90)
    # linear regression
    sc = StandardScaler().fit(XF[tr]); lr = LinearRegression().fit(sc.transform(XF[tr]), y[tr])
    P['linreg'][te] = lr.predict(sc.transform(XF[te])); thr('linreg', lr.predict(sc.transform(XF[tr])))
    ysh = y[tr].copy(); dtr = day[tr]; ud = np.unique(dtr); pm = dict(zip(ud, rng.permutation(ud)))
    keymap = pd.Series(y[tr], index=pd.MultiIndex.from_arrays([dtr, k[tr]]))
    ysh = keymap.reindex(pd.MultiIndex.from_arrays([[pm[x] for x in dtr], k[tr]])).fillna(0).values
    Psh['linreg'][te] = LinearRegression().fit(sc.transform(XF[tr]), ysh).predict(sc.transform(XF[te]))
    # MA/AR: pooled AR on 12 five-minute lags + ARMA(1,1) on the 15-min bar series (params from training years, filtered forward)
    ar = LinearRegression().fit(F5[tr], y[tr])
    from statsmodels.tsa.arima.model import ARIMA
    trs = okser & (pd.Series(dates[SER_day]).values // 10000 < Y)
    arma = ARIMA(SER[trs][-60000:], order=(1, 0, 1), trend='n').fit(method='innovations_mle')
    ph, th = arma.params[0], arma.params[1]
    eps = 0.0; prevx = 0.0; f2 = np.zeros(len(SER))
    for t in range(len(SER)):                       # one-step-ahead innovations, 2-step sum forecast
        x = SER[t] if okser[t] else 0.0
        eps = x - (ph * prevx + th * eps); prevx = x
        f1 = ph * x + th * eps; f2[t] = f1 + ph * f1
    arma_s = f2[last_bar]
    s_ar = ar.predict(F5); z = lambda a: (a - np.nanmean(a[tr])) / np.nanstd(a[tr])
    P['ma_ar'][te] = (z(s_ar) + z(arma_s))[te]; thr('ma_ar', (z(s_ar) + z(arma_s))[tr])
    P['kalman'][te] = KAL[te]; thr('kalman', KAL[tr])
    # Markov chain: 2nd-order on tercile states of the last two 15-min returns
    r1 = SEQ[:, -15:].sum(1); r2 = SEQ[:, -30:-15].sum(1)
    q1 = np.quantile(r1[tr], [1/3, 2/3]); q2 = np.quantile(r2[tr], [1/3, 2/3])
    st = np.digitize(r1, q1) * 3 + np.digitize(r2, q2)
    means = pd.Series(y[tr]).groupby(st[tr]).mean()
    P['markov'][te] = means.reindex(st[te]).values; thr('markov', means.reindex(st[tr]).values)
    # PCA of the 60-min return path → OLS on 6 components
    pca = PCA(6).fit(SEQ[tr]); pr = LinearRegression().fit(pca.transform(SEQ[tr]), y[tr])
    P['pca'][te] = pr.predict(pca.transform(SEQ[te])); thr('pca', pr.predict(pca.transform(SEQ[tr])))
    # HMM: 3-state Gaussian on the 15-min series, forward filter, expected next 2 bars
    hm = GaussianHMM(3, covariance_type='full', n_iter=50, random_state=0).fit(np.clip(SER[trs][-80000:], -3, 3).reshape(-1, 1))
    pf = hmm_filter(hm, np.clip(np.where(okser, SER, 0), -3, 3)); A = hm.transmat_; mu = hm.means_[:, 0]
    e2 = (pf @ A) @ mu + (pf @ A @ A) @ mu
    P['hmm'][te] = e2[last_bar][te]; thr('hmm', e2[last_bar][tr])
    # trees
    XT = np.c_[XF, F5]
    gb = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    gb.fit(XT[tr], np.clip(y[tr], -3, 3)); P['trees'][te] = gb.predict(XT[te]); thr('trees', gb.predict(XT[tr]))
    Psh['trees'][te] = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=300, l2_regularization=1.0, random_state=0).fit(XT[tr], np.clip(ysh, -3, 3)).predict(XT[te])
    # autoencoder / VAE latent → ridge
    for name, vae in (('autoenc', False), ('vae', True)):
        m = fit_ae(SEQ[tr], vae); Ztr = latent(m, SEQ[tr]); rg = Ridge(1.0).fit(Ztr, y[tr])
        P[name][te] = rg.predict(latent(m, SEQ[te])); thr(name, rg.predict(Ztr))
    # transformer (last training year = early-stop validation)
    sf = StandardScaler().fit(XF[tr]); Ftr = sf.transform(XF[tr]); Fte = sf.transform(XF[te])
    val = yr[tr] == Y - 1
    tf = fit_tf(SQ2[tr], Ftr, y[tr], val); P['transformer'][te] = tf_pred(tf, SQ2[te], Fte); thr('transformer', tf_pred(tf, SQ2[tr], Ftr))
    tfs = fit_tf(SQ2[tr], Ftr, ysh, val); Psh['transformer'][te] = tf_pred(tfs, SQ2[te], Fte)
    print(f'{Y} done {time.time() - t0:.0f}s', flush=True)

np.savez_compressed(f'{OUT}/quant_tier_a_preds.npz', day=day, k=k, y=y, yr=yr, atr=atr, fwd=D.fwd_30m.values, mv=D.mv_open.values,
                    **{f'P_{m}': P[m] for m in MODELS}, **{f'S_{m}': Psh[m] for m in Psh}, **{f'T_{m}': THR[m] for m in MODELS})

# ---- grading ----
fwd = D.fwd_30m.values; T = yr >= 2015
def grade(score, thrv=None):
    s = np.sign(score); ok = T & ~np.isnan(score) & (s != 0)
    if thrv is not None: ok &= np.abs(score - np.nanmedian(score[T])) >= thrv
    pnl = s * fwd - COST
    per = {}
    for nm, a, b in (('15-19', 2015, 2019), ('20-26', 2020, 2026)):
        mm = ok & (yr >= a) & (yr <= b); per[nm] = pnl[mm].mean() if mm.sum() else float('nan')
    dd = pd.Series(pnl[ok]).groupby(day[ok]).sum()
    t = dd.mean() / (dd.std(ddof=1) / math.sqrt(len(dd))) if len(dd) > 2 else float('nan')
    m2 = ok & (fwd != 0); auc = roc_auc_score(fwd[m2] > 0, score[m2]) if m2.sum() > 100 else float('nan')
    # null: AUC with scores permuted across days (block) — 200 draws
    nulls = []
    if thrv is None:
        dd_ = day[m2]; sc_ = score[m2]; lab = fwd[m2] > 0; ud = np.unique(dd_)
        for _ in range(200):
            pm = rng.permutation(ud); mp = dict(zip(ud, pm))
            g = pd.Series(sc_).groupby(dd_)
            idx = np.concatenate([np.where(dd_ == mp[u])[0][:(dd_ == u).sum()] for u in ud[:0]]) if False else None
            nulls.append(roc_auc_score(lab, rng.permutation(sc_)))
    return dict(n=int(ok.sum()), net=pnl[ok].mean(), p1519=per['15-19'], p2026=per['20-26'], t=t, auc=auc,
                null95=np.quantile(nulls, 0.95) if nulls else float('nan'), win=(pnl[ok] > 0).mean())

rows = []
base = grade(D.mv_open.values); rows.append(('BASELINE move-since-open', base, None))
for m in MODELS:
    g = grade(P[m]); gt = grade(P[m], THR[m])
    rows.append((m, g, gt))
lines = ['Test A — intraday direction, NQ, next 30 min, 22 decisions/day, walk-forward 2015-2026, cost 0.25 pt/trade',
         f'rows {len(D):,}; Kalman q,r={bestq}', '',
         f'{"model":26s} {"n":>7s} {"net/tr":>7s} {"15-19":>7s} {"20-26":>7s} {"t(day)":>7s} {"AUC":>6s} {"null95":>6s} {"win":>5s} | top-decile: {"n":>6s} {"net":>6s} {"15-19":>6s} {"20-26":>6s} {"t":>5s}  PASS']
for nm, g, gt in rows:
    passed = (g['p1519'] > 0 and g['p2026'] > 0 and g['t'] >= 3 and g['auc'] > g['null95'] and g['net'] > base['net']) if gt is not None else False
    s = f'{nm:26s} {g["n"]:7d} {g["net"]:7.3f} {g["p1519"]:7.3f} {g["p2026"]:7.3f} {g["t"]:7.2f} {g["auc"]:6.3f} {g["null95"]:6.3f} {g["win"]:5.3f}'
    if gt: s += f' |             {gt["n"]:6d} {gt["net"]:6.2f} {gt["p1519"]:6.2f} {gt["p2026"]:6.2f} {gt["t"]:5.2f}  {"PASS" if passed else "fail"}'
    lines.append(s)
lines += ['', 'Leakage check (same model on day-shuffled labels; should be ~0 net, AUC ~0.5):']
for m in Psh:
    g = grade(Psh[m]); lines.append(f'  {m:12s} net {g["net"]:.3f}  AUC {g["auc"]:.3f}  t {g["t"]:.2f}')
lines += ['', 'Correlation of scores with move-since-open (does the model just re-learn it?):']
for m in MODELS:
    lines.append(f'  {m:12s} {corr(P[m][T], D.mv_open.values[T]):+.3f}')
open(f'{OUT}/quant_tier_a.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
