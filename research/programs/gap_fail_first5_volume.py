"""First-5-minute volume (and the full Mesfin classifier) as a filter on the large-gap-fail lead.
Plan: research/preregistered/2026-11-19_gap_fail_first5_volume.md
Usage: PGPASSWORD=… python3 gap_fail_first5_volume.py > out/gap_fail_first5_volume.txt
"""
import bisect, os, psycopg2
import large_gap_fail_after_10 as base


def feats(sym):
    con = psycopg2.connect(host="127.0.0.1", dbname="rithmic", user="rithmic_user", password=os.environ["PGPASSWORD"])
    cur = con.cursor()
    cur.execute("""with b as (select to_char(minute at time zone 'America/New_York','YYYY-MM-DD') d,
                          (extract(hour from minute at time zone 'America/New_York')*60
                         + extract(minute from minute at time zone 'America/New_York'))::int m, open, close, volume
                     from bars_1m where symbol=%s)
                   select d, sum(volume) filter (where m between 570 and 574),
                          max(open) filter (where m=570), max(close) filter (where m=599), count(*) filter (where m between 570 and 959)
                   from b where m between 570 and 959 group by d order by d""", (sym,))
    rows = [r for r in cur if r[4] >= 380 and r[1] and r[2] and r[3]]
    con.close()
    out, vols, hv, hm = {}, [], [], []          # hv/hm = sorted history for the expanding percentile
    for d, v5, o, c599, _ in rows:
        V = float(v5) / (sum(vols[-20:]) / 20) if len(vols) >= 20 else None
        M = abs(c599 - o) / o
        if V is not None and len(hv) >= 60:
            tv = hv[int(0.667 * len(hv))]; tm = hm[int(0.667 * len(hm))]
            out[d] = (V >= tv, M >= tm, V)
        if V is not None:
            bisect.insort(hv, V)
        bisect.insort(hm, M)
        vols.append(float(v5))
    return out


def cell(xs):
    return [(sum(x[1] for x in s) / len(s) if s else float("nan"), len(s))
            for s in ([x for x in xs if base.per(x[0]) == k] for k in range(3))]


def fmt(c):
    return "  ".join(f"{m:+.2f}R(n{n})" for m, n in c)


if __name__ == "__main__":
    print("FIRST-5-MIN VOLUME / MESFIN CLASSIFIER ON THE LARGE-GAP-FAIL LEAD. Periods 2010-19 | 2020-24 | 2025-26.")
    R = {}
    for sym in ("NQ", "ES"):
        days = base.load(sym)
        f = feats(sym)
        tr = [x for x in base.trades(days, sym, 0.50, 99, "A", "X1") if x[0] in f]
        hiV = [x for x in tr if f[x[0]][0]]; loV = [x for x in tr if not f[x[0]][0]]
        vvg = [x for x in tr if f[x[0]][0] and f[x[0]][1]]; rest = [x for x in tr if not (f[x[0]][0] and f[x[0]][1])]
        R[sym] = (cell(hiV), cell(loV))
        print(f"\n== {sym}  lead trades with features: {len(tr)}")
        print(f"all                         {fmt(cell(tr))}")
        print(f"1. high first-5m volume     {fmt(cell(hiV))}")
        print(f"   the rest                 {fmt(cell(loV))}")
        print(f"2. high volume + high move  {fmt(cell(vvg))}")
        print(f"   the rest                 {fmt(cell(rest))}")
        if sym == "NQ" and "2026-11-19" in f:
            print(f"   2026-11-19: high volume {f['2026-11-19'][0]} (V {f['2026-11-19'][2]:.2f}), high move {f['2026-11-19'][1]}")
    h, l = R["NQ"]
    p = all(hm > 0 and hm - lm >= 0.10 and hn >= 20 for (hm, hn), (lm, _) in zip(h, l))
    he, le = R["ES"]
    e = sum(hm > lm for (hm, _), (lm, _) in zip(he, le)) >= 2
    print(f"\nPASS RULE: NQ high-V > 0, beats the rest by >= 0.10 R, n >= 20, every period: {p}   ES better in >= 2 of 3: {e}")
    print("VERDICT:", "PASS" if p and e else "FAIL")
