import glob, sys, zoneinfo, numpy as np, pandas as pd
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_path_forward as F
B = F.load(); NY = zoneinfo.ZoneInfo('America/New_York'); seen = set(); rows = []; used = 0
for f in sorted(glob.glob('/media/theone/381C48C51C48803C/databento_20261110/all_ticks/*.csv.zst')):
    z = pd.read_csv(f, header=None, names=list('abcde'), usecols=['a', 'b', 'c'], dtype={'a': 'category'}); z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    et = ((t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)).to_numpy(np.int64); px = z.c.to_numpy(float)
    k = (et % 86400 >= 34200) & (et % 86400 < 43200); et, px = et[k], px[k]; day = et // 86400; sec = et % 86400
    for dd in np.unique(day):
        g = B['GAP'].get(int(dd))
        if not g or dd in seen: continue
        m = day == dd; x = pd.Timestamp(int(dd) * 86400, unit='s'); d = x.year * 10000 + x.month * 100 + x.day
        r = F.day_rows(B, d, g, px[m], sec[m])
        if r is None: continue
        seen.add(dd); used += 1; rows += r
open(sys.argv[1], 'w').write(F.HEAD + '\n' + '\n'.join(rows) + '\n')
T = pd.read_csv(sys.argv[1])
for k in ('MARKET', 'BREAK'):
    for b in (10, 20, 30, 40):
        x = T.points_net[(T.kind == k) & (T.bracket == b)]; print(k, b, len(x), f'{x.mean():+.2f}', f'{100*(x>0).mean():.0f}%')
print('days', used)
