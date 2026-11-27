#!/usr/bin/env python3
# flagimp_mtf.py (2026-11-08) — higher-timeframe context for the 1m gap-side wick flag (arm D, wf_tfs "1").
# Pre-registration: research/preregistered/2026-11-08_flagimp_mtf.md (written before this ran).
# usage: python3 research/programs/flagimp_mtf.py BASE_CFG_0945 BASE_CFG_0930   (run from the repo root)
#   writes configs, replay CSVs and the report to research/programs/out/flagimp_mtf/
# Read-only: bars from data/edge_lab/cache/{NQ,ES}.csv, trades from data/flags_forward/wick_flag_replay. No Postgres, no build/.
import calendar, json, math, os, subprocess, sys
import numpy as np, pandas as pd

OUT = "research/programs/out/flagimp_mtf"; os.makedirs(OUT, exist_ok=True)
REPLAY = "data/flags_forward/wick_flag_replay"; CACHE = "data/edge_lab/cache"
FROM, TO = "20100701", "20261107"
DISC = (20100701, 20191231); CONF = (20200101, 20261107)
COST = 0.25; PV = 20.0; SEED = 20261108
LOG = open(f"{OUT}/report.txt", "w")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.write(s + "\n"); LOG.flush()

# ---------- configs + replays ----------
def make_cfgs(src, tag):
    base = json.load(open(src)); out = {}
    for name, ed in [("base", {}), ("super", {"wf_green_stop": False, "max_daily_trades": 50, "daily_loss_limit": -1e9}),
                     ("firstpb", {"wf_first_pb": True})]:
        c = dict(base); c.update(ed); p = f"{OUT}/cfg_{tag}_{name}.json"; json.dump(c, open(p, "w")); out[name] = p
    return out

COLS = ["date", "why", "side", "hhmm", "entry", "stop", "target", "units", "exit", "pts", "usd", "reason"]
def replay(cfg, csv):
    with open(csv, "w") as f:
        subprocess.run([REPLAY, cfg, CACHE, FROM, TO], stdout=f, stderr=subprocess.DEVNULL, check=True)
    t = pd.read_csv(csv, header=None).iloc[:, :12]; t.columns = COLS
    t["dir"] = np.where(t.side == "LONG", 1, -1)
    hh = t.hhmm.str.split(":", expand=True).astype(int); t["mins"] = hh[0] * 60 + hh[1]
    t["ep0"] = [calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) for d in t.date]
    t["E"] = t.ep0 + t.mins * 60
    t["risk"] = (t.entry - t.stop).abs(); t["R"] = (t.pts - COST) / t.risk; t["nq"] = t.pts * PV - PV * COST
    return t.reset_index(drop=True)

# ---------- bars ----------
def load(sym):
    df = pd.read_csv(f"{CACHE}/{sym}.csv", header=None, usecols=[0, 1, 2, 3, 4, 5], names=["ep", "o", "h", "l", "c", "v"])
    df = df[df.ep >= calendar.timegm((2010, 6, 1, 0, 0, 0))].sort_values("ep").reset_index(drop=True)
    return {k: df[k].to_numpy() for k in df.columns}
P("loading bars …"); NQ = load("NQ"); ES = load("ES")
NQ["m"] = (NQ["ep"] % 86400) // 60; NQ["d"] = NQ["ep"] // 86400

# prior RTH session high / low per calendar day (09:30-16:00 bars)
rth = (NQ["m"] >= 570) & (NQ["m"] < 960)
rd = pd.DataFrame({"d": NQ["d"][rth], "h": NQ["h"][rth], "l": NQ["l"][rth]}).groupby("d").agg(h=("h", "max"), l=("l", "min"))
RDAYS = rd.index.to_numpy(); RH = rd.h.to_numpy(); RL = rd.l.to_numpy()
def prior_rth(day):
    i = np.searchsorted(RDAYS, day) - 1
    return (RH[i], RL[i]) if i >= 0 else (np.nan, np.nan)

def seg(B, a, b):  # index range of bars with a <= ep < b
    return np.searchsorted(B["ep"], a), np.searchsorted(B["ep"], b)

def htf_struct(E, ep0, tf, side):
    """HH+HL (long) / LH+LL (short) on completed tf-minute bars from 18:00 the previous evening up to E."""
    a = ep0 - 6 * 3600; i0, i1 = seg(NQ, a, E)
    if i1 - i0 < 10: return False
    ep = NQ["ep"][i0:i1]; k = (ep - a) // (tf * 60)
    last_complete = (E - a) // (tf * 60)  # buckets < this are complete
    m = k < last_complete
    if m.sum() < 5: return False
    df = pd.DataFrame({"k": k[m], "h": NQ["h"][i0:i1][m], "l": NQ["l"][i0:i1][m]}).groupby("k").agg(h=("h", "max"), l=("l", "min"))
    h = df.h.to_numpy(); l = df.l.to_numpy(); n = len(h); sh = []; sl = []
    for i in range(2, n - 2):
        if h[i] > h[i-1] and h[i] > h[i-2] and h[i] > h[i+1] and h[i] > h[i+2]: sh.append(h[i])
        if l[i] < l[i-1] and l[i] < l[i-2] and l[i] < l[i+1] and l[i] < l[i+2]: sl.append(l[i])
    if len(sh) < 2 or len(sl) < 2: return False
    return (sh[-1] > sh[-2] and sl[-1] > sl[-2]) if side > 0 else (sh[-1] < sh[-2] and sl[-1] < sl[-2])

def breakout(E, ep0, side):
    i0, i1 = seg(NQ, ep0 + 570 * 60, E)
    if i1 <= i0: return False
    ph, pl = prior_rth(ep0 // 86400)
    if np.isnan(ph): return False
    return NQ["h"][i0:i1].max() >= ph if side > 0 else NQ["l"][i0:i1].min() <= pl

def es_agree(E, ep0, side):
    i0, i1 = seg(ES, ep0 + 570 * 60, E)
    if i1 <= i0: return False
    o = ES["o"][i0]; tp = (ES["h"][i0:i1] + ES["l"][i0:i1] + ES["c"][i0:i1]) / 3; v = ES["v"][i0:i1]
    vw = (tp * v).sum() / v.sum() if v.sum() > 0 else tp.mean(); c = ES["c"][i1 - 1]
    return (c > o and c > vw) if side > 0 else (c < o and c < vw)

def extreme_time(E, ep0, side):  # epoch of the session low (long) / high (short) from 09:30 to before E
    i0, i1 = seg(NQ, ep0 + 570 * 60, E)
    if i1 <= i0: return ep0 + 570 * 60
    j = np.argmin(NQ["l"][i0:i1]) if side > 0 else np.argmax(NQ["h"][i0:i1])
    return NQ["ep"][i0 + j]

def first_pb_posthoc(t):
    """superset flag kept iff no earlier superset flag of the same side that day entered after the session extreme."""
    keep = []
    for i, r in t.iterrows():
        x = extreme_time(r.E, r.ep0, r.dir)
        prev = t[(t.date == r.date) & (t.dir == r.dir) & (t.E < r.E) & (t.E >= x)]
        keep.append(len(prev) == 0)
    return np.array(keep)

def cond_all(E, ep0, side):
    return {"V1_5m_struct": htf_struct(E, ep0, 5, side), "V2_15m_struct": htf_struct(E, ep0, 15, side),
            "V4_breakout_day": breakout(E, ep0, side), "V5_ES_agrees": es_agree(E, ep0, side)}

# ---------- sequencing ----------
def sequence(t, keep):
    """the strategy's day rules on a filtered superset: stop once day usd > 0, <= 5 trades, no entry once usd <= -300."""
    rows = []
    for d, g in t[keep].groupby("date", sort=True):
        usd = 0.0; n = 0
        for i, r in g.iterrows():
            if usd > 0 or n >= 5 or usd <= -300: break
            rows.append(i); usd += r.usd; n += 1
    return t.loc[rows]

def per(t, lo, hi):
    return t[(t.date >= lo) & (t.date <= hi)]

def yrs(lo, hi):
    a = pd.Timestamp(str(lo)); b = pd.Timestamp(str(hi)); return (b - a).days / 365.25

def stats(t, lo, hi):
    x = per(t, lo, hi); n = len(x)
    if n == 0: return dict(n=0, win=0, usd=0, usd_yr=0, R=0)
    return dict(n=n, win=100 * (x.pts - COST > 0).mean(), usd=x.nq.sum(), usd_yr=x.nq.sum() / yrs(lo, hi), R=x.R.mean())

def daydiff(v, b, lo, hi):
    vb = per(v, lo, hi).groupby("date").nq.sum(); bb = per(b, lo, hi).groupby("date").nq.sum()
    days = vb.index.union(bb.index); d = vb.reindex(days, fill_value=0) - bb.reindex(days, fill_value=0)
    n = len(d); m = d.mean(); sd = d.std(ddof=1)
    t = m / (sd / math.sqrt(n)) if sd > 0 else 0.0
    return d.sum(), m, t, n

def norm_p(t):  # one-sided p for t>0
    return 0.5 * math.erfc(t / math.sqrt(2))

# ---------- twins ----------
def sim(E, ep0, s, sd, td):
    i0, i1 = seg(NQ, E, ep0 + 955 * 60)
    if i1 <= i0: return None
    en = NQ["o"][i0]; st = en - s * sd; tg = en + s * td; ex = NQ["c"][i1 - 1]
    for j in range(i0, i1):
        lo, hi = NQ["l"][j], NQ["h"][j]
        if (s > 0 and lo <= st) or (s < 0 and hi >= st): ex = st; break
        if (s > 0 and hi >= tg) or (s < 0 and lo <= tg): ex = tg; break
    return (s * (ex - en) - COST) / sd

def twins(t, wfrom, rng):
    """SAME-DAY random-timing twin (as pre-registered): market entry at a random 1m bar open in the window, same side, same
    stop / target distance, stop first if both in a bar, flat at the 15:54 bar close. CARRIES LOOK-AHEAD: the twin's side is
    the side of a flag that formed later that day (a flag needs the session to have moved that way) — see the amendment."""
    out = []
    for i, r in t.iterrows():
        E = r.ep0 + int(rng.integers(570 + wfrom, 660)) * 60
        R = sim(E, r.ep0, r.dir, r.risk, abs(r.target - r.entry))
        out.append(None if R is None else [dict(E=E, ep0=r.ep0, R=R)])
    return out

def twins_other(t, rng, k=3):
    """OTHER-DAY twin (amendment): the same clock minute, side, stop and target distance on k random other RTH days within
    ±365 days; the condition is evaluated on that day at that minute."""
    out = []
    for i, r in t.iterrows():
        day = r.ep0 // 86400; pool = RDAYS[(np.abs(RDAYS - day) <= 365) & (RDAYS != day)]
        L = []
        for d2 in rng.choice(pool, size=k, replace=False):
            ep0 = int(d2) * 86400; E = ep0 + r.mins * 60
            R = sim(E, ep0, r.dir, r.risk, abs(r.target - r.entry))
            if R is not None: L.append(dict(E=E, ep0=ep0, R=R))
        out.append(L if L else None)
    return out

def twin_conds(S, tw):
    tc = []
    for (i, r), L in zip(S.iterrows(), tw):
        if L is None: tc.append(None); continue
        cl = []
        for w in L:
            cc = cond_all(w["E"], w["ep0"], r.dir); x = extreme_time(w["E"], w["ep0"], r.dir)
            cc["V3_first_pb_posthoc"] = len(S[(S.ep0 == w["ep0"]) & (S.dir == r.dir) & (S.E < w["E"]) & (S.E >= x)]) == 0
            cl.append(cc)
        tc.append(cl)
    return tc

# ---------- run ----------
def run(tag, src, wfrom, judged):
    P(f"\n================ WINDOW {tag} (registrations from 09:{30 + wfrom:02d}) ================")
    c = make_cfgs(src, tag)
    B = replay(c["base"], f"{OUT}/trades_{tag}_base.csv")
    S = replay(c["super"], f"{OUT}/trades_{tag}_super.csv")
    FP = replay(c["firstpb"], f"{OUT}/trades_{tag}_firstpb.csv")
    chk = sequence(S, np.ones(len(S), bool))
    same = len(chk) == len(B) and np.allclose(chk.pts.to_numpy(), B.pts.to_numpy()) and (chk.date.to_numpy() == B.date.to_numpy()).all()
    P(f"superset {len(S)} flags; resequenced unfiltered superset = baseline export: {same} ({len(chk)} vs {len(B)} trades)")
    P("computing conditions …")
    conds = pd.DataFrame([cond_all(r.E, r.ep0, r.dir) for _, r in S.iterrows()])
    conds["V3_first_pb_posthoc"] = first_pb_posthoc(S)
    rng = np.random.default_rng(SEED + wfrom)
    tw_same = twins(S, wfrom, rng); tc_same = twin_conds(S, tw_same)
    tw_oth = twins_other(S, np.random.default_rng(SEED + 1000 + wfrom)); tc_oth = twin_conds(S, tw_oth)
    pd.concat([S, conds], axis=1).to_csv(f"{OUT}/super_{tag}_conditions.csv", index=False)

    hdr = f"{'variant':24s} {'period':5s} {'n':>5s} {'win%':>5s} {'$1NQ':>9s} {'$/yr':>8s} {'R/tr':>7s} | {'d$ tot':>9s} {'d$/day':>7s} {'t':>6s} {'days':>5s}"
    P(hdr)
    for lo, hi, nm in [(DISC[0], DISC[1], "disc"), (CONF[0], CONF[1], "conf")]:
        s = stats(B, lo, hi)
        P(f"{'BASELINE':24s} {nm:5s} {s['n']:5d} {s['win']:5.1f} {s['usd']:9.0f} {s['usd_yr']:8.0f} {s['R']:7.3f} |")
    res = {}
    variants = [("V1_5m_struct", None), ("V2_15m_struct", None), ("V3_first_pb", FP), ("V3_first_pb_posthoc", None),
                ("V4_breakout_day", None), ("V5_ES_agrees", None)]
    for name, exact in variants:
        V = exact if exact is not None else sequence(S, conds[name].to_numpy())
        res[name] = {}
        for lo, hi, nm in [(DISC[0], DISC[1], "disc"), (CONF[0], CONF[1], "conf")]:
            s = stats(V, lo, hi); dt, dm, tt, nd = daydiff(V, B, lo, hi)
            res[name][nm] = dict(s, dtot=dt, dm=dm, t=tt, days=nd)
            P(f"{name:24s} {nm:5s} {s['n']:5d} {s['win']:5.1f} {s['usd']:9.0f} {s['usd_yr']:8.0f} {s['R']:7.3f} | {dt:9.0f} {dm:7.2f} {tt:6.2f} {nd:5d}")
        V.to_csv(f"{OUT}/trades_{tag}_{name}.csv", index=False)
    # control: uplift in R (kept − all) on superset flags vs twins (same-day = pre-registered, look-ahead; other-day = amendment, judged)
    for cname, tw, tconds in [("SAME-DAY random-timing twins (pre-registered; look-ahead — not judged)", tw_same, tc_same),
                              ("OTHER-DAY twins, same minute, 3 per flag (amendment; judged)", tw_oth, tc_oth)]:
        P(f"\nCONTROL — filter uplift in mean R (kept − all): superset flags vs {cname}")
        P(f"{'variant':24s} {'period':5s} {'flag all':>8s} {'flag kept':>9s} {'uplift':>7s} {'n kept':>6s} | {'twin all':>8s} {'twin kept':>9s} {'uplift':>7s} {'n kept':>6s} | {'net':>6s}")
        judged_ctrl = tw is tw_oth
        for name in ["V1_5m_struct", "V2_15m_struct", "V3_first_pb_posthoc", "V4_breakout_day", "V5_ES_agrees"]:
            for lo, hi, nm in [(DISC[0], DISC[1], "disc"), (CONF[0], CONF[1], "conf")]:
                m = (S.date >= lo) & (S.date <= hi)
                fa = S.R[m].mean(); kk = m & conds[name]; fk = S.R[kk].mean()
                tr = [(w["R"], c[name]) for L, CL, mm in zip(tw, tconds, m) if L is not None and mm for w, c in zip(L, CL)]
                ta = np.mean([a for a, _ in tr]); tk = [a for a, b in tr if b]; tkm = np.mean(tk) if tk else float("nan")
                net = (fk - fa) - (tkm - ta)
                if judged_ctrl:
                    ctrl_name = "V3_first_pb" if name == "V3_first_pb_posthoc" else name
                    res[ctrl_name].setdefault(nm, {})["ctrl_net"] = net
                    if name == "V3_first_pb_posthoc": res[name][nm]["ctrl_net"] = net
                P(f"{name:24s} {nm:5s} {fa:8.3f} {fk:9.3f} {fk - fa:7.3f} {int(kk.sum()):6d} | {ta:8.3f} {tkm:9.3f} {tkm - ta:7.3f} {len(tk):6d} | {net:6.3f}")
    if judged:
        P("\nVERDICTS (primary window, pre-registered rule; Holm over V1, V2, V3 exact, V4, V5 on the confirmation one-sided p)")
        fam = ["V1_5m_struct", "V2_15m_struct", "V3_first_pb", "V4_breakout_day", "V5_ES_agrees"]
        ps = sorted([(norm_p(res[v]["conf"]["t"]), v) for v in fam]); holm = {}; run_max = 0
        for k, (p, v) in enumerate(ps):
            run_max = max(run_max, min(1.0, p * (len(fam) - k))); holm[v] = run_max
        for v in fam:
            c_, d_ = res[v]["conf"], res[v]["disc"]
            ok1 = c_["dm"] > 0 and (c_["t"] >= 2 or holm[v] < 0.05); ok2 = d_["dm"] > 0
            ok3 = c_["usd_yr"] >= stats(B, *CONF)["usd_yr"]; ok4 = c_.get("ctrl_net", -1) > 0
            P(f"{v:20s} conf t {c_['t']:+.2f} Holm p {holm[v]:.3f} | disc d$/day {d_['dm']:+.2f} | $/yr {c_['usd_yr']:.0f} vs base "
              f"{stats(B, *CONF)['usd_yr']:.0f} | control net {c_.get('ctrl_net', float('nan')):+.3f} → {'PASS' if ok1 and ok2 and ok3 and ok4 else 'FAIL'}")
    return res

if __name__ == "__main__":
    r945 = run("0945", sys.argv[1], 15, True)
    r930 = run("0930", sys.argv[2], 0, False)
    json.dump({"0945": r945, "0930": r930}, open(f"{OUT}/results.json", "w"), indent=1, default=float)
