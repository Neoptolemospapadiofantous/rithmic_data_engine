# metals_sim.py — 2026-11-03 (prepared 2026-11-02): day grid + one-trade simulator for the METALS lane.
# research/preregistered/2026-11-02_metals_common_method.md. File clock = NY local with DST (metals_calib.py, out/metals_calib.txt).
import numpy as np, sys, datetime as dt, itertools, csv, json
from zoneinfo import ZoneInfo
S=sys.argv[1]; NY=ZoneInfo('America/New_York'); LN=ZoneInfo('Europe/London')
MULT={'xauusd':10.0,'xagusd':1000.0}; COST={'xauusd':3.5,'xagusd':11.5}
NB=1380; FLAT=22*60+45  # 16:45 offset from 18:00
def off(h,m): return ((h-18)%24)*60+m
def build(p):
    z0=np.load(f'{S}/{p}.npz'); z={n:z0[n] for n in z0.files}; t=z['t']+360  # materialise once (NpzFile re-reads per access)  # shift so 18:00 -> 00:00 ; day index = floor
    day=t//1440; mi=t%1440
    days=np.unique(day); D={}
    idx=np.searchsorted(day,days); idx=np.r_[idx,len(t)]
    O=np.full((len(days),NB),np.nan); H=O.copy(); L=O.copy(); C=O.copy()
    for k in range(len(days)):
        a,b=idx[k],idx[k+1]; m=mi[a:b]; g=m<NB
        O[k,m[g]]=z['o'][a:b][g]; H[k,m[g]]=z['h'][a:b][g]; L[k,m[g]]=z['l'][a:b][g]; C[k,m[g]]=z['c'][a:b][g]
    n=np.sum(~np.isnan(C),axis=1); dates=(days*1440).astype('datetime64[m]').astype('datetime64[D]')  # calendar date of the session END (day after 18:00)
    good=n>=0.8*NB
    rng=np.nanmax(H,axis=1)-np.nanmin(L,axis=1)
    atr=np.full(len(days),np.nan); gi=np.where(good)[0]
    for j,k in enumerate(gi):
        if j>=14: atr[k]=rng[gi[j-14:j]].mean()
    Cf=C.copy()  # forward-filled close
    for j in range(1,NB):
        m=np.isnan(Cf[:,j]); Cf[m,j]=Cf[m,j-1]
    return dict(O=O,H=H,L=L,C=C,Cf=Cf,good=good&~np.isnan(atr),atr=atr,dates=dates,p=p)
def trade(d,k,e,sgn,stop,tgt):
    """enter at open of first bar >= e; returns (net$, mae$, exit_offset, entry_offset, risk$) or None"""
    O,H,L=d['O'][k],d['H'][k],d['L'][k]
    v=np.where(~np.isnan(O[e:FLAT]))[0]
    if len(v)==0: return None
    e=e+v[0]; px=O[e]; mult=MULT[d['p']]
    sp=px-sgn*stop; tp=px+sgn*tgt
    hh=H[e:FLAT]; ll=L[e:FLAT]; oo=O[e:FLAT]
    adverse = (ll<=sp) if sgn>0 else (hh>=sp)
    fav = (hh>=tp) if sgn>0 else (ll<=tp)
    ia=np.argmax(adverse) if adverse.any() else 10**9; ifv=np.argmax(fav) if fav.any() else 10**9
    if ia<=ifv and ia<10**9:
        xi=ia; xp = oo[ia] if ((sgn>0 and oo[ia]<sp) or (sgn<0 and oo[ia]>sp)) else sp
    elif ifv<10**9:
        xi=ifv; xp = oo[ifv] if ((sgn>0 and oo[ifv]>tp) or (sgn<0 and oo[ifv]<tp)) else tp
    else:
        w=np.where(~np.isnan(d['O'][k][FLAT:NB]))[0]
        xi=FLAT-e; xp = d['O'][k][FLAT+w[0]] if len(w) else d['Cf'][k][FLAT-1]
    pre_l=ll[:xi]; pre_h=hh[:xi]
    mae=sgn*(xp-px)
    if xi>0 and np.any(~np.isnan(pre_l)):
        mae=min(mae,(np.nanmin(pre_l)-px) if sgn>0 else (px-np.nanmax(pre_h)))
    mae=min(mae,0.0)
    return (sgn*(xp-px)*mult-COST[d['p']], mae*mult, e+xi, e, stop*mult)
def px_at(d,k,o):  # last close at or before minute o-1 (i.e. bars closed by o)
    return d['Cf'][k][o-1]
def opn(d,k,o):
    v=np.where(~np.isnan(d['O'][k][o:o+5]))[0]; return d['O'][k][o+v[0]] if len(v) else np.nan
