# metals_calib.py — 2026-11-03: clock calibration for the METALS lane (research/preregistered/2026-11-02_metals_common_method.md).
# Mean |1-min log return| by FILE minute-of-day, Jan/Feb vs Jul/Aug. NY-with-DST is confirmed if the 08:20/08:30 spike sits at the
# same file minute in both seasons; if it moves one hour (summer one hour EARLIER on the file clock) the file is fixed EST.
# usage: python3 metals_calib.py DATA_DIR   (DATA_DIR holds xauusd.npz / xagusd.npz written by metals_load.py)
import numpy as np, sys
S = sys.argv[1]
for p in ['xauusd', 'xagusd']:
    z = np.load(f'{S}/{p}.npz'); t = z['t']; c = z['c']
    r = np.abs(np.diff(np.log(c))); t1 = t[1:]; ok = np.diff(t) == 1
    dt = t1.astype('datetime64[m]'); mon = (dt.astype('datetime64[M]').astype(int) % 12) + 1
    yr = dt.astype('datetime64[Y]').astype(int) + 1970; mod = t1 % 1440
    for months, name in (((1, 2), 'JanFeb'), ((7, 8), 'JulAug')):
        m = ok & np.isin(mon, months) & (yr >= 2010) & (yr <= 2024)
        s = np.bincount(mod[m], weights=r[m], minlength=1440) / np.maximum(np.bincount(mod[m], minlength=1440), 1)
        win = range(6 * 60, 11 * 60)   # file 06:00-11:00 — where the COMEX open / 08:30 data must sit
        top = sorted(win, key=lambda i: -s[i])[:5]
        cnt = np.bincount(mod[m], minlength=1440); sparse = [i for i in range(1440) if cnt[i] < cnt.max() * 0.2]
        print(p, name, 'top file minutes 06-11:', [f'{i//60:02d}:{i%60:02d} {s[i]/np.median(s):.1f}x' for i in top],
              '| daily break (sparse file minutes):', f'{sparse[0]//60:02d}:{sparse[0]%60:02d}..{sparse[-1]//60:02d}:{sparse[-1]%60:02d}' if sparse else 'none', len(sparse))
