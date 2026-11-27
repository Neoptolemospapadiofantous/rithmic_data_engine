import json,glob,csv,math,sys,os,statistics as st
sys.path.insert(0,os.path.dirname(__file__)); from mm_screen_classes import cls
R='/home/theone/Desktop/rithmic_engine/data/mm_lab/runs'; S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','mm_screen_2026-11-03')  # feature CSVs (mm_screen_features.cpp output)
def tstat(x):
    x=[v for v in x]; n=len(x)
    if n<2: return float('nan')
    sd=st.stdev(x); return st.mean(x)/(sd/math.sqrt(n)) if sd>0 else float('nan')
rows=[]  # venue,coin,var,fills,vol,pnl,bps,mk10,units[]
for f in glob.glob(R+'/screen1103_lighter_*/cards/*.json'):
    c=json.load(open(f)); coin=c['spec']['markets'][0]; var='w8' if c['id'].endswith('_w8') else 'frozen'
    a=c['idea']; rows.append(dict(venue='lighter',coin=coin,var=var,fills=a['fills'],vol=a['volume_usd'],pnl=a['pnl_usd'],bps=a['net_bps'],mk10=a['mk10_bps'],units=[u['pnl_usd'] for u in c['per_unit'] if u.get('traded',True)]))
vmap={'extended':'ext','aster':'ast','paradex':'par','hyperliquid_hist':'hyp'}
daily={}
for v in vmap:
    p=f'{R}/screen1103_daily/{v}.json'
    if os.path.exists(p):
        for r in json.load(open(p))['rows']: daily.setdefault((v,r['coin']),[]).append(r)
for v,s in vmap.items():
    for var in ('frozen','w8'):
        p=f'{R}/screen1103_{v}/cards/ms1103_{s}_{var}.json'
        if not os.path.exists(p): continue
        c=json.load(open(p))
        for pc in c['per_coin']:
            dr=daily.get((v,pc['coin']),[]); mk=None; units=[]
            if dr:
                w=sum(r['volume_usd'] for r in dr); mk=sum(r['mk10_bps']*r['volume_usd'] for r in dr)/w if w>0 else None
                units=[r['pnl_usd'] for r in dr if r['fills']>0]
            rows.append(dict(venue=v,coin=pc['coin'],var=var,fills=pc['fills'],vol=pc['volume_usd'],pnl=pc['pnl_usd'],bps=pc['net_bps'],mk10=mk if var=='frozen' else None,units=units if var=='frozen' else []))
# features
feat={}
for fn,v in (('f_lighter.csv','lighter'),('f_extended.csv','extended'),('f_aster.csv','aster'),('f_paradex.csv','paradex'),('f_hl.csv','hyperliquid_hist')):
    p=os.path.join(S,fn)
    if not os.path.exists(p): continue
    acc={}
    for r in csv.DictReader(open(p)): acc.setdefault(r['coin'],[]).append(r)
    for coin,rs in acc.items():
        g=lambda k: st.median(float(r[k]) for r in rs)
        feat[(v,coin)]=dict(spread_bps=g('spread_bps'),spread_ticks=g('spread_ticks'),tick_bps=g('tick_bps'),tpm=g('trades_per_min'),usd_day=g('usd_per_day'),vol1m=g('vol1m_bps'),top_usd=g('top_usd'))
for r in rows: r['cls']=cls(r['coin']); r.update(feat.get((r['venue'],r['coin']),{}))
json.dump(rows,open(os.path.join(S,'rows.json'),'w'),indent=0,default=str)
print(len(rows),'rows')
