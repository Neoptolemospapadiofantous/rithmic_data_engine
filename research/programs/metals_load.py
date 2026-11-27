# metals_load.py — HistData XAUUSD/XAGUSD 1-min zips (histdata_download.sh OUTDIR/data) -> xauusd.npz / xagusd.npz. usage: python3 metals_load.py DATA_DIR
import zipfile, glob, sys, numpy as np, io
S=sys.argv[1]
for p in ['xauusd','xagusd']:
    ts=[];o=[];h=[];l=[];c=[]
    for z in sorted(glob.glob(f'{S}/data/{p}_*.zip')):
        zf=zipfile.ZipFile(z)
        for n in zf.namelist():
            if not n.endswith('.csv'): continue
            a=np.genfromtxt(io.BytesIO(zf.read(n)),delimiter=';',dtype=None,encoding=None,usecols=(0,1,2,3,4))
            ts+= [x[0] for x in a]; o+=[x[1] for x in a];h+=[x[2] for x in a];l+=[x[3] for x in a];c+=[x[4] for x in a]
    ts=np.array(ts); o,h,l,c=map(np.array,(o,h,l,c))
    # file clock string -> naive minutes since epoch (file clock)
    import datetime as dt
    d=np.array([np.datetime64(f'{t[:4]}-{t[4:6]}-{t[6:8]}T{t[9:11]}:{t[11:13]}') for t in ts]).astype('datetime64[m]').astype(np.int64)
    k=np.argsort(d,kind='stable'); d=d[k]; u=np.r_[True,d[1:]!=d[:-1]]
    np.savez(f'{S}/{p}.npz',t=d[k][u] if False else d[u],o=o[k][u],h=h[k][u],l=l[k][u],c=c[k][u])
    print(p,len(d[u]),np.datetime64(int(d[0]),'m'),np.datetime64(int(d[-1]),'m'))
