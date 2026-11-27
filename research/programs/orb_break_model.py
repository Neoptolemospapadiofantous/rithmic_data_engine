#!/usr/bin/env python3
"""ORB with a model that predicts the break (2026-11-04, founder: "test orb with a model that predicts the break").

Pre-registration: research/preregistered/2026-11-04_orb_break_model.md (written before this ran).
Read-only: data/edge_lab/cache/{NQ,ES}.csv, data/regime/VIX_History.csv. Output: research/programs/out/orb_break_model.txt.

  flock /tmp/mm_research_heavy.lock nice -n 10 python3 research/programs/orb_break_model.py [--holdout]

The sealed holdout (2025-01 → cache end) is computed ONLY with --holdout, and then only for cells that PASSED in-sample.
"""
import os, sys, math, warnings, datetime as dtm
warnings.filterwarnings("ignore")
os.environ.setdefault("OMP_NUM_THREADS", "3")
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(ROOT, "data/edge_lab/cache")
HOLDOUT = "--holdout" in sys.argv
RNG = np.random.default_rng(20261104)
N_RAND, N_SHUF = 2000, 20
TEST_YEARS = list(range(2013, 2025))
HOLD_FROM = pd.Timestamp("2025-01-01")
NB = 390                      # RTH minutes 09:30..15:59
EXIT_COL = 384                # close of 15:54 bar = 15:55 price
LAST_ENTRY_COL = 150          # breaks in bars starting T .. 11:59 (col 149)
out_lines = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out_lines.append(s)

# ───────────────────────── data ─────────────────────────
def load(sym):
    df = pd.read_csv(f"{CACHE}/{sym}.csv", header=None, names=["t", "o", "h", "l", "c", "v", "bv"],
                     dtype={"t": np.int64, "o": np.float64, "h": np.float64, "l": np.float64, "c": np.float64,
                            "v": np.float64, "bv": np.float64})
    dt = pd.to_datetime(df.t, unit="s")
    df["mins"] = (dt.dt.hour * 60 + dt.dt.minute).astype(np.int32)
    df["cal"] = dt.dt.normalize()
    df["td"] = (dt + pd.Timedelta(hours=6)).dt.normalize()
    return df

def rth_pivot(df):
    r = df[(df.mins >= 570) & (df.mins < 960)]
    dates = np.unique(r.cal.values)
    di = np.searchsorted(dates, r.cal.values)
    col = r.mins.values - 570
    A = {}
    for k in ["o", "h", "l", "c", "v", "bv"]:
        a = np.full((len(dates), NB), np.nan); a[di, col] = r[k].values; A[k] = a
    return pd.DatetimeIndex(dates), A

def daily(A):
    H = np.nanmax(A["h"], 1); L = np.nanmin(A["l"], 1)
    O = A["o"][:, 0]
    C = np.array([row[~np.isnan(row)][-1] if (~np.isnan(row)).any() else np.nan for row in A["c"]])
    pc = np.r_[np.nan, C[:-1]]
    # edge_lab / readiness convention (bars.hpp): ATR14 = mean of the prior 14 RTH high-low ranges (amended 2026-11-04,
    # first run used true range incl. gaps → out/orb_break_model_trueatr.txt)
    atr = pd.Series(H - L).rolling(14).mean().shift(1).values   # prior 14 days only
    return O, H, L, C, pc, atr

P("# ORB break model — 2026-11-04 (pre-registered: research/preregistered/2026-11-04_orb_break_model.md)")
nq = load("NQ"); dates, A = rth_pivot(nq)
O, H, L, C, PC, ATR = daily(A)
ok = ~np.isnan(A["o"][:, 0]) & ~np.isnan(ATR)
# overnight (trade date D, before 09:30)
on = nq[(nq.cal < nq.td) | (nq.mins < 570)]
on = on[on.td.isin(dates)]
g = on.groupby("td")
onH = g.h.max().reindex(dates).values; onL = g.l.min().reindex(dates).values
on_last = g.c.last().reindex(dates).values
pre = on[(on.cal == on.td) & (on.mins <= 9 * 60 + 24)]
p0925 = pre.groupby("td").c.last().reindex(dates).values
del nq, on, pre, g

es = load("ES"); edates, EA = rth_pivot(es); del es
_, _, _, _, _, EATR = daily(EA)
emap = {d: i for i, d in enumerate(edates)}
eidx = np.array([emap.get(d, -1) for d in dates])

vix = pd.read_csv(os.path.join(ROOT, "data/regime/VIX_History.csv"))
vix["d"] = pd.to_datetime(vix.DATE, format="%m/%d/%Y"); vix = vix.sort_values("d")
vd = vix.d.values; vc = vix.CLOSE.values
k = np.searchsorted(vd, dates.values) - 1           # last VIX close strictly before D
VIX = np.where(k >= 0, vc[np.clip(k, 0, None)], np.nan)
VIXC = np.where(k >= 1, np.log(vc[np.clip(k, 0, None)] / vc[np.clip(k - 1, 0, None)]), np.nan)

def third_friday(y, m):
    d = dtm.date(y, m, 15); return d + dtm.timedelta(days=(4 - d.weekday()) % 7)
roll = []
for y in range(2010, 2028):
    for m in (3, 6, 9, 12):
        thu = pd.Timestamp(third_friday(y, m)) - pd.Timedelta(days=8); roll.append(thu)
ROLLWIN = np.array([any((d >= r - pd.Timedelta(days=3)) and (d <= r + pd.Timedelta(days=6)) for r in roll) for d in dates])
YEAR = dates.year.values
ATR_TODAY = ATR[~np.isnan(ATR)][-1]
P(f"days {len(dates)} ({dates[0].date()} → {dates[-1].date()}), today's ATR14 = {ATR_TODAY:.1f} pts")

# ───────────────────────── trade simulation ─────────────────────────
def sim(d, fc, side, entry, R):
    """from fill bar fc to EXIT_COL: (gross pts, exit kind) kind 0=time 1=target -1=stop"""
    hi = A["h"][d, fc:EXIT_COL + 1]; lo = A["l"][d, fc:EXIT_COL + 1]; cl = A["c"][d, fc:EXIT_COL + 1]
    if side > 0: s = lo <= entry - R; t = hi >= entry + R
    else:        s = hi >= entry + R; t = lo <= entry - R
    s = np.nan_to_num(s.astype(float)).astype(bool); t = np.nan_to_num(t.astype(float)).astype(bool)
    is_ = np.argmax(s) if s.any() else 10**9; it = np.argmax(t) if t.any() else 10**9
    if is_ == 10**9 and it == 10**9:
        v = cl[~np.isnan(cl)]
        return (side * (v[-1] - entry) if len(v) else 0.0), 0
    return (-R, -1) if is_ <= it else (R, 1)

def costs(gross, kind, d, fc):
    sc = ATR_TODAY / ATR[d]
    kk = 0.010 if fc == 30 else 0.002
    cost = 0.91 + 0.45 + kk * ATR_TODAY + (0.5 if kind == -1 else 0.0)
    return gross * sc - cost, gross - 1.0, cost

def first_break(d, m, side):
    rhi = np.nanmax(A["h"][d, :m]); rlo = np.nanmin(A["l"][d, :m])
    c = A["c"][d, m:LAST_ENTRY_COL]
    hit = (c > rhi) if side > 0 else (c < rlo)
    hit = np.nan_to_num(hit.astype(float)).astype(bool)
    if not hit.any(): return None
    bc = m + int(np.argmax(hit))
    fc = bc + 1
    while fc <= EXIT_COL and np.isnan(A["o"][d, fc]): fc += 1
    if fc > EXIT_COL: return None
    entry = A["o"][d, fc]
    R = max(entry - rlo if side > 0 else rhi - entry, 0.05 * ATR[d])
    gross, kind = sim(d, fc, side, entry, R)
    gross_f, kind_f = sim(d, fc, -side, entry, R)       # same entry, flipped side (random-direction control)
    return dict(bc=bc, fc=fc, entry=entry, R=R, gross=gross, kind=kind, gross_f=gross_f, kind_f=kind_f)

# ───────────────────────── features ─────────────────────────
def featsA(d, m):
    a = ATR[d]; o = A["o"][d, 0]
    rhi = np.nanmax(A["h"][d, :m]); rlo = np.nanmin(A["l"][d, :m]); cT = A["c"][d, m - 1]
    w = rhi - rlo
    cs = A["c"][d, :m]; path = np.nansum(np.abs(np.diff(np.r_[o, cs])))
    gap = np.nan if ROLLWIN[d] else (o - PC[d]) / a
    onr = onH[d] - onL[d]
    vol = np.nansum(A["v"][d, :m])
    bvs = np.nansum(A["bv"][d, :m])
    delta = (2 * bvs - vol) / vol if (dates[d] >= pd.Timestamp("2023-03-01") and vol > 0 and bvs > 0) else np.nan
    e = eidx[d]
    if e >= 0 and not np.isnan(EATR[e]) and not np.isnan(EA["o"][e, 0]) and not np.isnan(EA["c"][e, m - 1]):
        esr = (EA["c"][e, m - 1] - EA["o"][e, 0]) / EATR[e]
    else: esr = np.nan
    pd_rng = H[d - 1] - L[d - 1] if d > 0 else np.nan
    f = dict(
        gap=np.clip(gap, -3, 3) if not np.isnan(gap) else np.nan,
        on_range=onr / a, on_pos=(on_last[d] - onL[d]) / onr if onr > 0 else np.nan,
        prev_ibs=(C[d - 1] - L[d - 1]) / pd_rng if d > 0 and pd_rng > 0 else np.nan,
        prev_range=pd_rng / a if d > 0 else np.nan,
        prev_body=(C[d - 1] - O[d - 1]) / pd_rng if d > 0 and pd_rng > 0 else np.nan,
        vix=VIX[d], vix_chg=VIXC[d],
        width=w / a, rret=(cT - o) / a, rpos=(cT - rlo) / w if w > 0 else np.nan,
        straight=(cT - o) / path if path > 0 else np.nan,
        delta=delta, es_ret=esr, nq_es=(cT - o) / a - esr if not np.isnan(esr) else np.nan,
        lean=(o - p0925[d]) / a if not np.isnan(p0925[d]) else np.nan,
        dow=float(dates[d].dayofweek),
    )
    return f

def featsB(fa, d, m, side, tr):
    a = ATR[d]; bc = tr["bc"]
    rhi = np.nanmax(A["h"][d, :m]); rlo = np.nanmin(A["l"][d, :m]); w = rhi - rlo
    f = dict(fa)
    for k in ["gap", "rret", "es_ret", "straight", "lean", "delta", "nq_es"]:
        f[k + "_s"] = fa[k] * side if not np.isnan(fa[k]) else np.nan
    f["on_pos_s"] = (fa["on_pos"] - 0.5) * side if not np.isnan(fa["on_pos"]) else np.nan
    f["side"] = float(side); f["brk_min"] = float(bc - m)
    f["brk_bar"] = (A["h"][d, bc] - A["l"][d, bc]) / a
    f["overshoot"] = ((A["c"][d, bc] - rhi) if side > 0 else (rlo - A["c"][d, bc])) / w if w > 0 else np.nan
    v = A["v"][d, bc]; bv = A["bv"][d, bc]
    f["brk_delta_s"] = side * (2 * bv - v) / v if (dates[d] >= pd.Timestamp("2023-03-01") and v > 0 and bv > 0) else np.nan
    tp = (A["h"][d, :bc + 1] + A["l"][d, :bc + 1] + A["c"][d, :bc + 1]) / 3; vv = A["v"][d, :bc + 1]
    vw = np.nansum(tp * vv) / np.nansum(vv) if np.nansum(vv) > 0 else np.nan
    f["vwap_s"] = side * (A["c"][d, bc] - vw) / a
    return f

MS = (5, 15, 30)
DAYS = {}
for m in MS:
    rows = []
    vol_hist = []
    for d in range(1, len(dates)):
        if not ok[d] or np.isnan(A["c"][d, m - 1]): continue
        fa = featsA(d, m)
        up = first_break(d, m, +1); dn = first_break(d, m, -1)
        first = None
        if up and dn: first = (+1, up) if up["bc"] < dn["bc"] else (-1, dn) if dn["bc"] < up["bc"] else None
        elif up: first = (+1, up)
        elif dn: first = (-1, dn)
        rows.append(dict(d=d, fa=fa, up=up, dn=dn, first=first))
    # relative opening volume vs the same window's prior-20-day mean
    vols = np.array([np.nansum(A["v"][r["d"], :m]) for r in rows])
    rel = vols / pd.Series(vols).rolling(20).mean().shift(1).values
    for r, x in zip(rows, rel): r["fa"]["rvol"] = x
    for r in rows:
        if r["first"]:
            s, tr = r["first"]; r["fb"] = featsB(r["fa"], r["d"], m, s, tr)
    DAYS[m] = rows
    P(f"m={m}: {len(rows)} days, first break by 11:59 on {sum(1 for r in rows if r['first'])}")

FA = list(DAYS[15][0]["fa"].keys())
FB = list(next(r for r in DAYS[15] if r["first"])["fb"].keys())

# ───────────────────────── models ─────────────────────────
def mk(kind):
    if kind == "GBM":
        return HistGradientBoostingClassifier(max_depth=2, max_iter=150, learning_rate=0.05, min_samples_leaf=60,
                                              max_bins=10, random_state=0)
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))

def fitpred(kind, Xtr, ytr, Xte):
    mdl = mk(kind); mdl.fit(Xtr, ytr)
    return mdl, mdl.predict_proba(Xtr)[:, 1], mdl.predict_proba(Xte)[:, 1]

def trade_rec(r, side, tr):
    net, raw, cost = costs(tr["gross"], tr["kind"], r["d"], tr["fc"])
    netf, rawf, _ = costs(tr["gross_f"], tr["kind_f"], r["d"], tr["fc"])
    sc = ATR_TODAY / ATR[r["d"]]
    return dict(d=r["d"], y=YEAR[r["d"]], side=side, net=net, raw=raw, cost=cost, netf=netf,
                Rtoday=tr["R"] * sc, win=tr["kind"] == 1)

def run_rules(m, kind, years, shuffle_seed=None, collect_auc=False):
    """walk-forward: returns dict rule -> list of trade records, and OOS auc stuff"""
    rows = DAYS[m]
    XA = np.array([[r["fa"][k] for k in FA] for r in rows], float)
    yA = np.array([1 if r["first"] and r["first"][0] > 0 else 0 for r in rows])
    hasA = np.array([r["first"] is not None for r in rows])
    hasB = hasA
    XB = np.array([[r["fb"][k] for k in FB] if r["first"] else [np.nan] * len(FB) for r in rows], float)
    yB = np.array([1 if r["first"] and costs(r["first"][1]["gross"], r["first"][1]["kind"], r["d"], r["first"][1]["fc"])[0] > 0 else 0 for r in rows])
    yrs = np.array([YEAR[r["d"]] for r in rows]); dts = np.array([dates[r["d"]] for r in rows])
    out = {k: [] for k in ["R1", "R2", "R3", "R4", "R5"]}
    aucs = dict(a_y=[], a_p=[], b_y=[], b_p=[])
    imp = []
    for Y in years:
        if Y == "HOLD":
            tr_m = dts < HOLD_FROM; te_m = dts >= HOLD_FROM
        else:
            tr_m = yrs < Y; te_m = yrs == Y
        trA = tr_m & hasA; trB = tr_m & hasB
        ya = yA[trA].copy(); yb = yB[trB].copy()
        if shuffle_seed is not None:
            rs = np.random.default_rng(shuffle_seed * 1000 + (Y if Y != "HOLD" else 9999))
            rs.shuffle(ya); rs.shuffle(yb)
        te = np.where(te_m)[0]
        mA, ptrA, pA = fitpred(kind, XA[trA], ya, XA[te])
        conf_med = np.median(np.abs(ptrA - 0.5))
        teB = te[hasB[te]]
        mB, ptrB, pBv = fitpred(kind, XB[trB], yb, XB[teB])
        pB = dict(zip(teB, pBv)); pBmed = np.median(ptrB)
        if collect_auc:
            ha = hasA[te]; aucs["a_y"] += list(yA[te][ha]); aucs["a_p"] += list(pA[ha])
            aucs["b_y"] += list(yB[teB]); aucs["b_p"] += list(pBv)
            if kind == "GBM":   # permutation importance on the OOS fold (AUC drop)
                rsi = np.random.default_rng(7)
                base_a = roc_auc_score(yA[te][ha], pA[ha]) if len(set(yA[te][ha])) > 1 else np.nan
                base_b = roc_auc_score(yB[teB], pBv) if len(set(yB[teB])) > 1 else np.nan
                ia = {}; ib = {}
                for j, f in enumerate(FA):
                    Xp = XA[te][ha].copy(); Xp[:, j] = rsi.permutation(Xp[:, j])
                    ia[f] = base_a - roc_auc_score(yA[te][ha], mA.predict_proba(Xp)[:, 1])
                for j, f in enumerate(FB):
                    Xp = XB[teB].copy(); Xp[:, j] = rsi.permutation(Xp[:, j])
                    ib[f] = base_b - roc_auc_score(yB[teB], mB.predict_proba(Xp)[:, 1])
                imp.append((ia, ib, len(te)))
        for i, j in enumerate(te):
            r = rows[j]; pu = pA[i]; ps = 1 if pu >= 0.5 else -1
            conf = abs(pu - 0.5) >= conf_med
            if r["first"]:
                s, tr = r["first"]
                agree = s == ps; ft = pB[j] >= pBmed
                if agree: out["R1"].append(trade_rec(r, s, tr))
                if agree and conf: out["R3"].append(trade_rec(r, s, tr))
                if ft: out["R4"].append(trade_rec(r, s, tr))
                if agree and ft: out["R5"].append(trade_rec(r, s, tr))
            tr2 = r["up"] if ps > 0 else r["dn"]
            if tr2: out["R2"].append(trade_rec(r, ps, tr2))
    return out, aucs, imp

def plain(m, sel):
    """C0 plain ORB and gap-side ORB trades on days selected by sel(year/date)"""
    c0, gs = [], []
    for r in DAYS[m]:
        if not sel(r) or not r["first"]: continue
        s, tr = r["first"]; rec = trade_rec(r, s, tr); c0.append(rec)
        g = r["fa"]["gap"]
        if not np.isnan(g) and abs(g) >= 0.1 and np.sign(g) == s: gs.append(rec)
    return c0, gs

def stats(tr):
    if not tr: return dict(n=0, mean=np.nan)
    net = np.array([t["net"] for t in tr]); raw = np.array([t["raw"] for t in tr]); cost = np.array([t["cost"] for t in tr])
    Rr = net / np.array([t["Rtoday"] for t in tr]); y = np.array([t["y"] for t in tr])
    pos = net[net > 0].sum(); neg = -net[net < 0].sum()
    yrs = sorted(set(y)); ym = {Y: net[y == Y].mean() for Y in yrs}
    e1 = net[(y >= 2013) & (y <= 2018)]; e2 = net[(y >= 2019) & (y <= 2024)]
    return dict(n=len(net), mean=net.mean(), raw=raw.mean(), pf=pos / neg if neg > 0 else np.inf, expR=Rr.mean(),
                t=net.mean() / net.std(ddof=1) * math.sqrt(len(net)) if len(net) > 2 else np.nan,
                win=np.mean([t["win"] for t in tr]), ypos=sum(1 for v in ym.values() if v > 0), ny=len(yrs), ym=ym,
                e1=e1.mean() if len(e1) else np.nan, e2=e2.mean() if len(e2) else np.nan, x2=(net - cost).mean(),
                peryr=net.sum() / max(1, len(yrs)))

def fmt(s):
    if s["n"] == 0: return "n 0"
    return (f"n {s['n']:4d} ({s['n']/max(1,s['ny']):.0f}/yr) mean {s['mean']:+6.2f} raw@1.0 {s['raw']:+6.2f} PF {s['pf']:.2f} "
            f"expR {s['expR']:+.3f} t {s['t']:+.2f} win {s['win']*100:.0f}% yrs+ {s['ypos']}/{s['ny']} "
            f"13-18 {s['e1']:+.2f} 19-24 {s['e2']:+.2f} 2×cost {s['x2']:+.2f}")

# ───────────────────────── in-sample walk-forward 2013-24 ─────────────────────────
P("\n## Baselines, OOS years 2013-24 (pts per trade at today's size − today's cost; raw@1.0 = era points − 1.0)")
insel = lambda r: 2013 <= YEAR[r["d"]] <= 2024
BASE = {}
for m in MS:
    c0, gs = plain(m, insel); BASE[m] = (c0, gs)
    P(f"m={m:2d} plain ORB (C0)   {fmt(stats(c0))}")
    P(f"m={m:2d} gap-side ORB     {fmt(stats(gs))}")
    # gap rule accuracy for target (a)
    a = [(np.sign(r['fa']['gap']) > 0) == (r['first'][0] > 0) for r in DAYS[m] if insel(r) and r['first'] and not np.isnan(r['fa']['gap']) and abs(r['fa']['gap']) >= 0.1]
    P(f"       gap-side predicts the first break on {np.mean(a)*100:.1f}% of {len(a)} gap days")

def ctrl_random_dir(tr):
    net = np.array([t["net"] for t in tr]); netf = np.array([t["netf"] for t in tr])
    flips = RNG.random((N_RAND, len(tr))) < 0.5
    rnd = np.where(flips, netf, net).mean(1)
    return (net.mean() > rnd).mean()

def ctrl_random_skip(tr, c0):
    y = np.array([t["y"] for t in tr]); c0y = np.array([t["y"] for t in c0]); c0n = np.array([t["net"] for t in c0])
    target = np.array([t["net"] for t in tr]).mean(); means = np.zeros(N_RAND)
    idx_by = {Y: np.where(c0y == Y)[0] for Y in set(c0y)}
    for s in range(N_RAND):
        pick = []
        for Y in set(y):
            k = min((y == Y).sum(), len(idx_by.get(Y, [])))
            if k: pick.append(RNG.choice(idx_by[Y], k, replace=False))
        means[s] = c0n[np.concatenate(pick)].mean()
    return (target > means).mean()

RESULTS = {}
AUC = {}
IMP = {}
for m in MS:
    for kind in ("GBM", "LOGIT"):
        out, aucs, imp = run_rules(m, kind, TEST_YEARS, collect_auc=True)
        AUC[(m, kind)] = aucs; IMP[(m, kind)] = imp
        RESULTS[(m, kind)] = out
        P(f"  fitted m={m} {kind}")

P("\n## Model quality OOS 2013-24 (AUC; accuracy for target a)")
P("| m | model | (a) first-break side AUC | (a) accuracy | (b) follow-through AUC | (b) base win rate |")
P("|---|---|---|---|---|---|")
for m in MS:
    for kind in ("GBM", "LOGIT"):
        a = AUC[(m, kind)]
        aa = roc_auc_score(a["a_y"], a["a_p"]); acc = np.mean((np.array(a["a_p"]) >= 0.5) == np.array(a["a_y"]))
        ab = roc_auc_score(a["b_y"], a["b_p"])
        P(f"| {m} | {kind} | {aa:.3f} | {acc*100:.1f}% | {ab:.3f} | {np.mean(a['b_y'])*100:.1f}% |")

P("\n## Permutation importance (GBM, OOS AUC drop summed over folds weighted by days; top 6)")
for m in MS:
    imp = IMP[(m, "GBM")]; W = sum(x[2] for x in imp)
    ia = {f: sum(x[0][f] * x[2] for x in imp) / W for f in FA}; ib = {f: sum(x[1][f] * x[2] for x in imp) / W for f in FB}
    P(f"m={m} (a): " + ", ".join(f"{k} {v:+.4f}" for k, v in sorted(ia.items(), key=lambda kv: -kv[1])[:6]))
    P(f"m={m} (b): " + ", ".join(f"{k} {v:+.4f}" for k, v in sorted(ib.items(), key=lambda kv: -kv[1])[:6]))

P("\n## Shuffled-label refits (C2), 20 seeds per model × range")
SHUF = {}
for m in MS:
    for kind in ("GBM", "LOGIT"):
        sm = {k: [] for k in ["R1", "R2", "R3", "R4", "R5"]}
        for s in range(N_SHUF):
            o, _, _ = run_rules(m, kind, TEST_YEARS, shuffle_seed=s + 1)
            for k in sm: sm[k].append(np.mean([t["net"] for t in o[k]]) if o[k] else -1e9)
        SHUF[(m, kind)] = sm
        P(f"  m={m} {kind} shuffled done")

P("\n## Cells, OOS 2013-24")
P("cell | stats | C0 plain mean | C1 rand-dir | C2 shuffled beaten | C3 rand-skip | gap-side overlap | PASS?")
PASSED = []
ROWS = []
for m in MS:
    c0, gs = BASE[m]; s0 = stats(c0)
    gskey = {(t["d"], t["side"]) for t in gs}
    for kind in ("GBM", "LOGIT"):
        for rule in ["R1", "R2", "R3", "R4", "R5"]:
            tr = RESULTS[(m, kind)][rule]; s = stats(tr)
            if s["n"] == 0: P(f"m{m} {kind} {rule}: no trades"); continue
            c1 = ctrl_random_dir(tr); c3 = ctrl_random_skip(tr, c0)
            c2 = sum(1 for v in SHUF[(m, kind)][rule] if s["mean"] > v)
            ov = np.mean([(t["d"], t["side"]) in gskey for t in tr])
            gates = dict(
                g1=s["n"] >= 150 and s["mean"] > 0 and s["pf"] >= 1.15 and s["expR"] >= 0.08,
                g2=s["mean"] > s0["mean"],
                g3=c1 >= 0.99 and c3 >= 0.99 and c2 >= 19,
                g4=s["ypos"] >= 0.6 * 12 and s["e1"] > 0 and s["e2"] > 0,
                g5=s["t"] >= 3.0, g6=s["x2"] > 0)
            ps = all(gates.values())
            fails = ",".join(k for k, v in gates.items() if not v) or "-"
            P(f"m{m:2d} {kind:5s} {rule} | {fmt(s)} | C0 {s0['mean']:+.2f} | {c1*100:.1f}% | {c2}/20 | {c3*100:.1f}% | "
              f"{ov*100:.0f}% | {'PASS' if ps else 'FAIL ' + fails}")
            ROWS.append((m, kind, rule, s, s0, c1, c2, c3, ov, ps, fails))
            if ps: PASSED.append((m, kind, rule, ov))

P("\n## Per-year mean (pts/trade, today-cost) — plain ORB vs gap side vs the best cell per range (either model)")
for m in MS:
    c0, gs = BASE[m]; a = stats(c0)["ym"]; b = stats(gs)["ym"]
    best = max([x for x in ROWS if x[0] == m], key=lambda x: x[3]["mean"])
    c = best[3]["ym"]
    P(f"m={m} best cell {best[1]} {best[2]}")
    P("  year  plain   gapside  best")
    for Y in TEST_YEARS:
        P(f"  {Y}  {a.get(Y, np.nan):+6.2f}  {b.get(Y, np.nan):+6.2f}  {c.get(Y, np.nan):+6.2f}")

P(f"\nIn-sample PASS cells: {len(PASSED)}" + ("" if not PASSED else " → " + ", ".join(f"m{m} {k} {r} (gap overlap {o*100:.0f}%)" for m, k, r, o in PASSED)))

if HOLDOUT:
    P("\n## SEALED HOLDOUT 2025-01 → cache end (looked at once; passing cells only)")
    if not PASSED: P("no in-sample PASS → holdout not opened")
    hsel = lambda r: dates[r["d"]] >= HOLD_FROM
    for m, kind, rule, ov in PASSED:
        o, _, _ = run_rules(m, kind, ["HOLD"]); s = stats(o[rule]); c0, gs = plain(m, hsel)
        s0 = stats(c0)
        ok_h = s["n"] >= 30 and s["mean"] > 0 and s["mean"] > s0["mean"]
        P(f"m{m} {kind} {rule}: {fmt(s)} | plain {s0['mean']:+.2f} ({s0['n']}) | gap side {stats(gs)['mean']:+.2f} ({len(gs)}) | {'HOLDOUT PASS' if ok_h else 'HOLDOUT FAIL'}")

os.makedirs(os.path.join(ROOT, "research/programs/out"), exist_ok=True)
fn = os.path.join(ROOT, "research/programs/out/orb_break_model" + ("_holdout" if HOLDOUT else "") + ".txt")
open(fn, "w").write("\n".join(out_lines) + "\n")
print("wrote", fn)
