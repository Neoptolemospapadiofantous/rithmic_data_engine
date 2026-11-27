import json,math,statistics as st,sys
rows=json.load(open(sys.argv[1]))
def t(x):
    return st.mean(x)/(st.stdev(x)/math.sqrt(len(x))) if len(x)>2 and st.stdev(x)>0 else float('nan')
V=['lighter','extended','aster','paradex','hyperliquid_hist']
print("== venue x class")
for v in V:
  for var in ('frozen','w8'):
    for c in ['major','alt','meme','ALL']:
      R=[r for r in rows if r['venue']==v and r['var']==var and (c=='ALL' or r['cls']==c) and r['fills']>0]
      if not R: continue
      vol=sum(r['vol'] for r in R); pnl=sum(r['pnl'] for r in R); fl=sum(r['fills'] for r in R)
      # per-$ normalised per-market net bps for t
      b=[r['pnl']/r['vol']*1e4 for r in R]
      print(f"{v:17s} {var:6s} {c:5s} mk={len(R):3d} pos={sum(r['pnl']>0 for r in R):3d} fills={fl:6d} vol=${vol:9.0f} pnl=${pnl:7.2f} net={pnl/vol*1e4:7.2f}bps  t_mkt(pnl)={t([r['pnl'] for r in R]):5.2f}")
