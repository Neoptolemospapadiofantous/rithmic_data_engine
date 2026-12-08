"""T3 - the 10-year note leading NQ overnight. Pre-registered: research/preregistered/2026-12-08_night_five.md (T3).
Output out/night_zn_lead.txt. Read-only."""
import glob, os
import numpy as np, pandas as pd
from night_common import LIVE, H18, load_nq, sessions, summarize, Out, COST, SLIP_SIDE, STOP_EXTRA

ZN = os.environ.get('NIGHT_ZN', (glob.glob(f'{LIVE}/zn_1m/*.csv.zst') or [''])[0])
WINDOWS = {'Asia 19:00-02:00': (60, 480), 'London 03:00-08:00': (540, 840)}


def load_zn():
    z = pd.read_csv(ZN, usecols=['ts_event', 'close'])
    t = pd.to_datetime(z.ts_event, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
    z['ep'] = (t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)
    z = z.sort_values('ep').drop_duplicates('ep')
    z['sid'] = (z.ep - H18) // 86400; z['m'] = ((z.ep - H18) % 86400) // 60
    return z[['sid', 'm', 'close']]


def slot_prices(df, col, slots):
    """Price at each slot time = the last close in the 5 minutes before it, per session. Wide table sid x slot."""
    out = {}
    for s in slots:
        w = df[(df.m >= s - 5) & (df.m < s)]
        out[s] = w.groupby('sid')[col].last()
    return pd.DataFrame(out)


def main():
    b = load_nq(); g = sessions(b); z = load_zn(); O = Out('night_zn_lead.txt'); say = O.say
    A = {k: b[k].to_numpy(float) for k in 'ohlc'}; M = b.m.to_numpy()
    say('T3 - ZN (10-year note) 30-minute move with NQ flat: trade NQ for the next 30 minutes (points per trade after cost)')
    say(f'ZN bars {len(z):,}, NQ sessions {len(g)}'); say()
    npass = 0; nread = 0
    for wname, (w0, w1) in WINDOWS.items():
        slots = list(range(w0, w1 + 1, 30))
        pn = slot_prices(b.rename(columns={'c': 'close'}), 'close', slots); pz = slot_prices(z, 'close', slots)
        idx = pn.index.intersection(pz.index); pn, pz = pn.loc[idx], pz.loc[idx]
        rn, rz = pn.diff(axis=1).iloc[:, 1:], pz.diff(axis=1).iloc[:, 1:]              # 30-minute moves ending at each slot
        zn_z = rz / rz.rolling(20, min_periods=15).std().shift(1)
        nq_z = rn / rn.rolling(20, min_periods=15).std().shift(1)
        # 60-session rolling correlation of the two 30-minute moves inside this window (previous sessions only)
        n_ = rn.notna() & rz.notna()
        x = rz.where(n_); y = rn.where(n_)
        sx, sy, sxy, sxx, syy, cnt = (v.sum(axis=1).rolling(60, min_periods=30).sum().shift(1) for v in (x, y, x * y, x * x, y * y, n_.astype(float)))
        cov = sxy / cnt - (sx / cnt) * (sy / cnt)
        corr = cov / np.sqrt((sxx / cnt - (sx / cnt) ** 2) * (syy / cnt - (sy / cnt) ** 2))
        zprev = zn_z.shift(1)                                                             # control: yesterday's ZN move, same slot
        rows, ctrl = [], []
        for sid in idx:
            if sid not in g.index: continue
            r = g.loc[sid]; s, e = int(r.start), int(r.end); atr = r.atr; cr = corr.get(sid, np.nan)
            if not (atr > 0) or not np.isfinite(cr) or abs(cr) < 0.05: continue
            m = M[s:e]
            for t in slots[1:]:
                if t > w1 - 30: continue
                i = int(np.searchsorted(m, t, side='left')); j = int(np.searchsorted(m, t + 29, side='right')) - 1
                if i >= len(m) or m[i] - t > 5 or j <= i or t + 29 - m[j] > 5: continue      # thin minutes have no bar
                nz = nq_z.at[sid, t]
                if not np.isfinite(nz) or abs(nz) >= 0.5: continue
                for zz, bucket in ((zn_z.at[sid, t], rows), (zprev.at[sid, t], ctrl)):
                    if not np.isfinite(zz) or abs(zz) < 1.5 or abs(zz) > 8: continue
                    side = int(np.sign(zz) * np.sign(cr))
                    entry = A['o'][s + i]; stop = entry - side * 0.10 * atr; px = A['c'][s + j]; extra = 0.0
                    for x_ in range(s + i, s + j + 1):
                        if (side > 0 and A['l'][x_] <= stop) or (side < 0 and A['h'][x_] >= stop):
                            px = min(stop, A['o'][x_]) if side > 0 else max(stop, A['o'][x_]); extra = STOP_EXTRA; break
                    bucket.append((r.day, side * (px - entry) - COST - 2 * SLIP_SIDE - extra))
        ok, _ = summarize(wname, rows, ctrl, 60, say); npass += ok; nread += 1
    say(); say('Control = the same rule with the ZN move taken from the previous session at the same clock time.')
    O.close(npass, nread, 'ZN 30-minute move leading NQ overnight')


if __name__ == '__main__':
    main()
