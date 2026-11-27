import json,bisect,glob,os,datetime as dt,zoneinfo,math
NY=zoneinfo.ZoneInfo("America/New_York"); RISK=5.0; COM=0.25; SLIP=0.25
def sim(T,ts,f,tg,end):
    s=f["side"]; e=f["entry"]; i=bisect.bisect_left(ts,f["entryTime"])
    while i<len(T) and (T[i][1]-e)*s<0: i+=1
    if i>=len(T) or T[i][0]>=end: return None
    fill=e+s*SLIP; stop=e-s*RISK; tgt=e+s*tg
    for t,p in T[i+1:]:
        if t>=end: return (T[i][0],t,"flat",(p-fill)*s-COM)
        if (p-stop)*s<=0: return (T[i][0],t,"stop",(stop-s*SLIP-fill)*s-COM)
        if (p-tgt)*s>=0: return (T[i][0],t,"target",(tgt-fill)*s-COM)
    return (T[i][0],T[-1][0],"open",(T[-1][1]-fill)*s-COM)
out={}
for ff in sorted(glob.glob("days/*.flags.json")):
    d=os.path.basename(ff)[:10]; F=sorted([f for f in json.load(open(ff)) if f["entry"] is not None],key=lambda f:f["entryTime"])
    T=[tuple(map(float,l.split(","))) for l in open(f"days/{d}.ticks")]; ts=[t[0] for t in T]
    end=dt.datetime.fromisoformat(d).replace(hour=15,minute=55,tzinfo=NY).timestamp()
    out[d]={tg:[r for r in (sim(T,ts,f,tg,end) for f in F) if r] for tg in (5,10)}
json.dump(out,open("sim_days.json","w"))
def rule(trs):
    tk=[];busy=0
    for r in sorted(trs):
        if r[0]<busy: continue
        tk.append(r); busy=r[1]
        if r[3]>0 or len(tk)>=2: break
    return tk
for tg in (5,10):
  for lab,keep in (("all 35 days",lambda d:True),("without 11-09",lambda d:d!="2026-11-09")):
    D=[d for d in sorted(out) if keep(d)]
    allf=[r for d in D for r in out[d][tg]]; ru={d:rule(out[d][tg]) for d in D}; rr=[r for d in D for r in ru[d]]
    h=len(D)//2; h1=sum(r[3] for d in D[:h] for r in ru[d]); h2=sum(r[3] for d in D[h:] for r in ru[d])
    m=sum(r[3] for r in rr)/len(rr); sd=math.sqrt(sum((r[3]-m)**2 for r in rr)/(len(rr)-1))
    win=sum(1 for d in D if sum(r[3] for r in ru[d])>0)
    print(f"T={tg:2} {lab:14} | every flag: {len(allf)} trades, win {100*sum(r[2]=='target' for r in allf)/len(allf):.0f} %, net {sum(r[3] for r in allf)/len(allf):+.2f} pts/trade"
          f" | RULE: {len(rr)} trades on {len(D)} days, win {100*sum(r[2]=='target' for r in rr)/len(rr):.0f} %, net {m:+.2f} pts/trade (t {m/sd*math.sqrt(len(rr)):.1f}), total {sum(r[3] for r in rr):+.1f} pts, halves {h1:+.1f} / {h2:+.1f}, green days {win}/{len(D)}")
