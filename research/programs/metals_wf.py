# metals_wf.py — walk-forward (prior-12-month best variant, stand aside if <= 0), controls (300 seeds random direction + other-day
# same-month timing), NQ-pair correlation, holdout. usage: python3 metals_wf.py DATA_DIR _ [holdout|insample] [IDEA,IDEA]
# Prepared 2026-11-02, run 2026-11-03. Holdout is printed only when argv[3]==holdout — run it only for in-sample passers.
import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from metals_sim import *
import pickle, random
G,A=pickle.load(open(f'{S}/built.pkl','rb')); res=pickle.load(open(f'{S}/res.pkl','rb'))
HOLD = len(sys.argv)>3 and sys.argv[3]=='holdout'
ONLY = sys.argv[4].split(',') if len(sys.argv)>4 else None
mk=lambda d,k: int(str(d['dates'][k])[:7].replace('-',''))  # yyyymm
pair={}
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','metals_input_pair_1r.wf_trades.csv'))):
    pair[r['date']]=pair.get(r['date'],0)+float(r['net_pts'])
def months(a,b):
    out=[];y,m=a//100,a%100
    while y*100+m<=b: out.append(y*100+m); m+=1; y,m=(y+1,1) if m>12 else (y,m)
    return out
def prev12(M):
    y,m=M//100,M%100; s=[]
    for i in range(1,13):
        mm=m-i; yy=y
        while mm<1: mm+=12; yy-=1
        s.append(yy*100+mm)
    return set(s)
def wf(idea,d,end):
    V=res[idea]; bym={}
    for v,tr in V.items():
        for k,r in tr.items(): bym.setdefault(v,{}).setdefault(mk(d,k),[]).append((k,r))
    out=[]
    for M in months(201001,end):
        P=prev12(M); best=None;bn=0
        for v in V:
            n=sum(r[0] for mm in P for _,r in bym[v].get(mm,[]))
            if n>bn: bn,best=n,v
        if best: out+= [(k,best,r) for k,r in bym[best].get(M,[])]
    return out
def stats(tr,d):
    if not tr: return None
    net=np.array([r[0] for _,_,r in tr]); yrs=np.array([int(str(d['dates'][k])[:4]) for k,_,_ in tr])
    risk=np.array([r[4] for _,_,r in tr])
    py={y:net[yrs==y].sum() for y in range(2010,2025)}
    nyrs=(yrs.max()-yrs.min()+1) if len(set(yrs))>1 else 1
    w=net[net>0].sum(); l=-net[net<0].sum()
    return dict(n=len(net),tpy=len(net)/max(1,len(set(yrs)) if False else 15),wr=(net>0).mean(),avg=net.mean(),pf=w/l if l else np.inf,
                net=net.sum(),ypos=sum(v>0 for v in py.values()),worst=min(py.items(),key=lambda x:x[1]),perR=net.mean()/risk.mean(),avgR=(net/risk).mean(),py=py)
cache={}
def tr_cached(d,k,e,s,stop,tgt):
    key=(d['p'],k,e,s,round(stop,6),round(tgt,6))
    if key not in cache: cache[key]=trade(d,k,e,s,stop,tgt)
    return cache[key]
def controls(tr,d,seeds=300):
    act=sum(r[0] for _,_,r in tr); rng=random.Random(7)
    # random direction
    both=[]
    for k,v,r in tr:
        o=tr_cached(d,k,r[6],-r[5],r[7],r[8]); both.append((r[0],o[0] if o else 0))
    rd=[sum(b[rng.random()<0.5] for b in both) for _ in range(seeds)]
    # other day same month
    good=np.where(d['good'])[0]; bym={}
    for k in good: bym.setdefault(mk(d,k),[]).append(k)
    od=[]
    for _ in range(seeds):
        s=0
        for k,v,r in tr:
            c=[x for x in bym[mk(d,k)] if x!=k]
            if not c: continue  # month with one good day (2023-07 data hole): this trade adds 0 to the seed
            k2=rng.choice(c)
            o=tr_cached(d,k2,r[6],r[5],r[7]*d['atr'][k2]/d['atr'][k],r[8]*d['atr'][k2]/d['atr'][k])
            s+= o[0] if o else 0
        od.append(s)
    return np.mean(np.array(rd)>=act), np.mean(np.array(od)>=act), np.mean(rd), np.mean(od)
def corr(tr,d):
    dm={}
    for k,v,r in tr: dm[str(d['dates'][k]).replace('-','')]=r[0]
    both=[k for k in dm if k in pair]
    a=np.array([dm[k] for k in both]); b=np.array([pair[k] for k in both])
    c1=np.corrcoef(a,b)[0,1] if len(both)>5 else np.nan
    days=[str(d['dates'][k]).replace('-','') for k in np.where(d['good'])[0]]
    days=[x for x in days if '20110701'<=x<='20241231']
    a=np.array([dm.get(x,0) for x in days]); b=np.array([pair.get(x,0) for x in days])
    return c1,len(both),np.corrcoef(a,b)[0,1]
for idea in res:
    if ONLY and idea not in ONLY: continue
    d=A if 'silver_path' in idea else G
    tr=wf(idea,d,202412 if not HOLD else 202610)
    ins=[t for t in tr if str(d['dates'][t[0]])<'2025']; ho=[t for t in tr if str(d['dates'][t[0]])>='2025']
    s=stats(ins,d); 
    if not s: print(idea,'no trades'); continue
    print(f"\n== {idea}: {len(res[idea])} variants | WF 2010-24 n {s['n']} ({s['n']/15:.0f}/yr) WR {s['wr']:.1%} avg ${s['avg']:.2f}/micro PF {s['pf']:.2f} net ${s['net']:.0f} | avgR {s['avgR']:+.3f}, net/1R {s['perR']:+.3f} | yrs+ {s['ypos']}/15 worst {s['worst'][0]} ${s['worst'][1]:.0f}")
    print('   by year:',' '.join(f"{y%100:02d}:{v:+.0f}" for y,v in s['py'].items()))
    c1,nb,c2=corr(ins,d); print(f'   corr with NQ pair: both-traded days {c1:+.3f} (n {nb}), daily zero-filled {c2:+.3f}')
    gates=s['net']>0 and (s['wr']>=0.55 or s['pf']>=1.4) and s['n']/15>=20 and s['ypos']>=11
    pr,po,mr,mo=controls(ins,d); print(f'   controls: rand-dir p={pr:.3f} (mean ${mr:.0f}), other-day p={po:.3f} (mean ${mo:.0f}) | WF gates {"PASS" if gates else "FAIL"}')
    if HOLD:
        h=stats(ho,d) if ho else None
        if h: print(f"   HOLDOUT 2025-01..2026-10: n {h['n']} WR {h['wr']:.1%} avg ${h['avg']:.2f} PF {h['pf']:.2f} net ${h['net']:.0f}")
    OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out',f"metals_{idea}_trades{'_with_holdout' if HOLD else '_2010_24'}.csv")
    if True:
        with open(OUT,'w') as f:
            f.write('date,entry_hhmm,exit_hhmm,dir,net_dollars_per_micro,mae_dollars_per_micro,variant\n')
            hm=lambda o:f'{((o+1080)%1440)//60:02d}{(o+1080)%60:02d}'
            for k,v,r in tr: f.write(f"{str(d['dates'][k]).replace('-','')},{hm(r[3])},{hm(r[2])},{r[5]},{r[0]:.2f},{r[1]:.2f},\"{v}\"\n")
