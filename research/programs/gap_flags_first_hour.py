# gap_flags_first_hour.py (2026-11-09) — research/preregistered/2026-11-09_gap_flags_first_hour.md. Reads wick_flag_replay CSVs pr_{NQ,ES}_{V,B,VL,VS}.csv from DIR (configs: arm F + wf_tfs 1-5 + wf_to 60 = V; arm F = B; V per side with wf_gap off = VL/VS), prints T1-T3. usage: gap_flags_first_hour.py DIR
import csv,collections,datetime as dt,math,sys
S=sys.argv[1]; C="/home/theone/Desktop/rithmic_engine/data/edge_lab/cache"
M={"NQ":(0.25,20.0),"ES":(0.10,50.0)}
P=[("2010-19","2010","2019"),("2020-26","2020","2026"),("2025-26","2025","2026")]
def days_gap(sym):
    day=collections.defaultdict(list)
    for ln in open(f"{C}/{sym}.csv"):
        p=ln.split(","); t=dt.datetime.fromtimestamp(int(p[0]),dt.UTC); m=t.hour*60+t.minute
        if 570<=m<960: day[t.strftime("%Y%m%d")].append((m,float(p[1]),float(p[4])))
    gap={};pc=None
    for d in sorted(day):
        b=day[d]; o=[x for x in b if x[0]==570]
        if pc is not None and o: gap[d]="LONG" if o[0][1]>pc else "SHORT" if o[0][1]<pc else None
        c=[x for x in b if x[0]==959]; pc=c[-1][2] if c else b[-1][2]
    return set(day),gap
def load(f,cost):
    out=collections.defaultdict(list)
    for r in csv.reader(open(f)):
        e,s,pts=float(r[4]),float(r[5]),float(r[9]); net=pts-cost
        out[r[0]].append((r[3],r[2],net,net/max(0.25,abs(e-s))))
    return out
def stats(rows,alldays,a,b,pv):
    T=[t for d,v in rows.items() if a<=d[:4]<=b for t in v]; nd=sum(1 for d in alldays if a<=d[:4]<=b); n=len(T)
    if n<5: return None
    rr=[t[3] for t in T]; m=sum(rr)/n; sd=math.sqrt(sum((x-m)**2 for x in rr)/(n-1))
    yrs=collections.defaultdict(float)
    for d,v in rows.items():
        if a<=d[:4]<=b: yrs[d[:4]]+=sum(t[2] for t in v)*pv
    return n,m,m/sd*math.sqrt(n),sum(t[2] for t in T)*pv/nd,sum(x>0 for x in yrs.values()),len(yrs),100*sum(x>0 for x in rr)/n
for sym in ("ES","NQ"):
    cost,pv=M[sym]; alld,gap=days_gap(sym)
    V=load(f"{S}/pr_{sym}_V.csv",cost); B=load(f"{S}/pr_{sym}_B.csv",cost)
    L=load(f"{S}/pr_{sym}_VL.csv",cost); Sh=load(f"{S}/pr_{sym}_VS.csv",cost)
    Cc={}
    for d,g in gap.items():
        if g is None: continue
        src=Sh if g=="LONG" else L
        if d in src: Cc[d]=sorted(src[d])[:2]
    print(f"\n=== {sym} (cost {cost} pt, 1 contract = ${pv:g}/pt)")
    print(f"{'set':28}{'period':9}{'trades':>7}{'win%':>6}{'R/tr':>7}{'t':>6}{'$/day':>8}{'yrs+':>7}")
    for name,rows in (("V first hour, 1-5m, gap",V),("B arm F (1m, to 11:30)",B),("C V against the gap",Cc)):
        for pn,a,b in P:
            st=stats(rows,alld,a,b,pv)
            if st: n,m,t,dd,yp,ny,w=st; print(f"{name:28}{pn:9}{n:7}{w:6.1f}{m:+7.3f}{t:6.1f}{dd:+8.2f}{yp:4}/{ny}")
        st=stats(rows,alld,"2010","2026",pv); print(f"{name:28}{'pooled':9}{st[0]:7}{st[6]:6.1f}{st[1]:+7.3f}{st[2]:6.1f}{st[3]:+8.2f}{st[4]:4}/{st[5]}")
