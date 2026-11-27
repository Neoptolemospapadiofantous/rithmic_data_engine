import json,itertools,math,sys
rows=json.load(open(sys.argv[1]))
F=['spread_ticks','spread_bps','tpm','usd_day','vol1m','tick_bps','top_usd']
def rank(x):
    s=sorted(range(len(x)),key=lambda i:x[i]); r=[0]*len(x)
    for k,i in enumerate(s): r[i]=k
    return r
def spear(a,b):
    ra,rb=rank(a),rank(b); n=len(a); ma=sum(ra)/n; mb=sum(rb)/n
    num=sum((x-ma)*(y-mb) for x,y in zip(ra,rb)); den=math.sqrt(sum((x-ma)**2 for x in ra)*sum((y-mb)**2 for y in rb))
    return num/den if den else float('nan')
V=['lighter','extended','aster','hyperliquid_hist']
print("Spearman(feature, market P&L $), markets with fills, frozen | w8")
for v in V:
  out=[]
  for f in F:
    for var in ('frozen','w8'):
      R=[r for r in rows if r['venue']==v and r['var']==var and r['fills']>0 and f in r]
      out.append(f"{f}:{spear([r[f] for r in R],[r['pnl'] for r in R]):+.2f}")
  print(v, ' '.join(out))
def sel(R,rule):
    return [r for r in R if all(r[f]>=x if op=='>=' else r[f]<x for f,op,x in rule)]
def stats(R):
    vol=sum(r['vol'] for r in R); pnl=sum(r['pnl'] for r in R)
    return len(R),sum(r['pnl']>0 for r in R),pnl,(pnl/vol*1e4 if vol else 0)
for var in ('frozen','w8'):
  L=[r for r in rows if r['venue']=='lighter' and r['var']==var and 'tpm' in r]
  best=None
  qs={f:sorted(set(round(r[f],4) for r in L)) for f in F}
  for f1,f2 in itertools.combinations(F,2):
    for o1 in ('>=','<'):
      for o2 in ('>=','<'):
        for x in qs[f1][2:-2]:
          for y in qs[f2][2:-2]:
            rule=[(f1,o1,x),(f2,o2,y)]; s=sel(L,rule)
            if len(s)<6: continue
            n,p,pnl,bps=stats(s)
            score=pnl
            if best is None or score>best[0]: best=(score,rule,stats(s))
  print('\n==',var,'best Lighter rule',best)
  rule=best[1]
  for v in V+['paradex']:
    R=[r for r in rows if r['venue']==v and r['var']==var and 'tpm' in r]
    s=sel(R,rule); u=[r for r in R if r not in s]
    print(f"  {v:17s} selected n={stats(s)[0]} pos={stats(s)[1]} pnl=\${stats(s)[2]:.2f} net={stats(s)[3]:.2f}bps | rest n={stats(u)[0]} pnl=\${stats(u)[2]:.2f} net={stats(u)[3]:.2f}bps")
