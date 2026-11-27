# metals_ideas.py — the 80 pre-registered variants (M1..M7), research/preregistered/2026-11-02_metals_*.md. usage: python3 metals_ideas.py DATA_DIR
import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from metals_sim import *
import pickle
G,A=pickle.load(open(f'{S}/built.pkl','rb'))
def lon_off(date,h,m):
    t=dt.datetime(date.year,date.month,date.day,h,m,tzinfo=LN).astimezone(NY); return off(t.hour,t.minute)
def pydate(d,k): return d['dates'][k].astype(object)
res={}  # (idea) -> variant -> {k: (net,mae,xo,eo,risk,sgn,ereq,stop,tgt)}
def add(idea,var,d,k,e,sgn,sa,tr):
    stop=sa*d['atr'][k]; r=trade(d,k,e,sgn,stop,tr*stop)
    if r: res.setdefault(idea,{}).setdefault(var,{})[k]=r+(sgn,e,stop,tr*stop)
for idea,d in (('M1_gold_pathdir',G),('M2_silver_pathdir',A)):
    for k in np.where(d['good'])[0]:
        a=opn(d,k,860)
        if np.isnan(a): continue
        for T in (off(9,30),off(10,0),off(10,30)):
            hi=np.nanmax(d['H'][k][860:T]); lo=np.nanmin(d['L'][k][860:T]); px=px_at(d,k,T)
            if not hi>lo: continue
            if abs(px-a)/(hi-lo)<0.55 or px==a: continue
            s=1 if px>a else -1
            for sa in (0.25,0.35):
                for tr in (1,2): add(idea,(T,sa,tr),d,k,T,s,sa,tr)
d=G
for k in np.where(d['good'])[0]:
    dd=pydate(d,k)
    for idea,(h,m) in (('M3_gold_pmfix',(15,0)),('M4_gold_amfix',(10,30))):
        f=lon_off(dd,h,m)
        for W in (30,60):
            mv=(px_at(d,k,f)-px_at(d,k,f-W))/d['atr'][k]
            if np.isnan(mv): continue
            for thr in (0.10,0.20):
                if abs(mv)<thr: continue
                for dirn,sg in (('fade',-1),('follow',1)):
                    for tr in (1,2): add(idea,(W,thr,dirn,tr),d,k,f,sg*int(np.sign(mv)),0.25,tr)
    # M5
    hi=np.nanmax(d['H'][k][0:860]); lo=np.nanmin(d['L'][k][0:860]); w=(hi-lo)/d['atr'][k]
    cc=d['C'][k][860:off(10,59)+1]
    br=np.where((cc>hi)|(cc<lo))[0]
    if len(br):
        i=860+br[0]; s=1 if d['C'][k][i]>hi else -1
        for sa in (0.25,0.35):
            for tr in (1,2):
                for flt in ('none','w<0.6'):
                    if flt=='w<0.6' and not w<0.6: continue
                    add('M5_gold_onbreak',(sa,tr,flt),d,k,i+1,s,sa,tr)
    # M6
    mv=(opn(d,k,860)-opn(d,k,0))/d['atr'][k]
    if not np.isnan(mv):
        for thr in (0.2,0.4):
            if abs(mv)<thr: continue
            for sa in (0.25,0.5):
                for tr in (1,2): add('M6_gold_onfade',(thr,sa,tr),d,k,860,-int(np.sign(mv)),sa,tr)
# M7
amap={A['dates'][k]:k for k in np.where(A['good'])[0]}
for k in np.where(G['good'])[0]:
    k2=amap.get(G['dates'][k])
    if k2 is None: continue
    g=(px_at(G,k,960)-opn(G,k,860))/G['atr'][k]; s=(px_at(A,k2,960)-opn(A,k2,860))/A['atr'][k2]
    if np.isnan(g) or np.isnan(s) or np.sign(g)==np.sign(s) or s==0: continue
    for thr in (0.3,0.5):
        if abs(g-s)<thr: continue
        for sa in (0.25,0.35):
            for tr in (1,2): add('M7_gold_silverdiv',(thr,sa,tr),G,k,960,int(np.sign(s)),sa,tr)
pickle.dump(res,open(f'{S}/res.pkl','wb'))
for i,v in res.items(): print(i,len(v),'variants', sum(len(x) for x in v.values()),'trades')
