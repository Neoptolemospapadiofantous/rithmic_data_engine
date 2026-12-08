"""Shared helpers for the 2026-12-08 night tests (research/preregistered/2026-12-08_night_five.md). Read-only.
NQ bars: ET wall-clock epochs, all hours. A session runs 18:00 -> 17:00 ET; m = minutes since 18:00 (02:00 = 480, 03:00 = 540,
08:00 = 840, 09:25 = 925). Trading day of a session = the calendar day it ends on."""
import math, os, datetime as dt
import numpy as np, pandas as pd
from scipy import stats

ROOT = '/home/theone/Desktop/rithmic_engine'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110'
NQ_CSV = os.environ.get('NIGHT_NQ', f'{LIVE}/edge_lab_live/cache/NQ.csv')
OUTDIR = os.environ.get('NIGHT_OUT', f'{ROOT}/research/programs/out')
H18 = 18 * 3600
READS_TOTAL = 9                      # reads in the registration after T4 and T5 were withdrawn
COST, SLIP_SIDE, STOP_EXTRA = 0.25, 0.125, 0.25     # points: round trip, per MARKET side, more on a stop exit


def load_nq():
    b = pd.read_csv(NQ_CSV, header=None, usecols=[0, 1, 2, 3, 4, 5], names=['ep', 'o', 'h', 'l', 'c', 'v']).sort_values('ep')
    b = b.drop_duplicates('ep').reset_index(drop=True)
    b['sid'] = (b.ep - H18) // 86400
    b['m'] = ((b.ep - H18) % 86400) // 60
    b = b[b.m < 23 * 60].reset_index(drop=True)          # 17:00-18:00 is the daily halt
    return b


def sessions(b):
    """sid -> (start, end) row slice; and per-session table with day, weekday, ATR (mean range of the previous 14 sessions)."""
    sid = b.sid.to_numpy()
    cut = np.flatnonzero(np.diff(sid)) + 1
    starts = np.r_[0, cut]; ends = np.r_[cut, len(sid)]
    g = b.groupby('sid').agg(hi=('h', 'max'), lo=('l', 'min'), n=('c', 'size'))
    g['atr'] = (g.hi - g.lo).rolling(14).mean().shift(1)
    g['day'] = [dt.datetime.utcfromtimestamp((s + 1) * 86400).date() for s in g.index]
    g['dow'] = [d.weekday() for d in g.day]               # 0 = Monday
    g['start'] = starts; g['end'] = ends
    return g


def period(day):
    return 'A' if day.year < 2020 else 'B'


def summarize(name, rows, ctrl, min_n, say):
    """rows / ctrl: list of (day, net points). Prints the read and returns (passed, pooled one-sided p)."""
    x = np.array([r[1] for r in rows], float); days = [r[0] for r in rows]
    xa = np.array([v for d, v in zip(days, x) if period(d) == 'A']); xb = np.array([v for d, v in zip(days, x) if period(d) == 'B'])
    y = np.array([r[1] for r in ctrl], float)
    if len(x) < 3:
        say(f'{name}: {len(x)} trades - too few to judge'); return False, 1.0
    t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if x.std(ddof=1) > 0 else 0.0
    p = float(stats.t.sf(t, len(x) - 1))
    pw = float(stats.ttest_ind(x, y, equal_var=False, alternative='greater').pvalue) if len(y) > 2 else float('nan')
    ma = xa.mean() if len(xa) else float('nan'); mb = xb.mean() if len(xb) else float('nan')
    ok = (len(xa) >= min_n and len(xb) >= min_n and ma > 0 and mb > 0 and t >= 2.5 and p <= 0.05 / READS_TOTAL and pw < 0.05)
    say(f'{name}: n {len(x)} (A {len(xa)}, B {len(xb)}) | mean pts A {ma:+.2f}  B {mb:+.2f}  all {x.mean():+.2f} | win {100 * (x > 0).mean():.0f}% | '
        f't {t:+.2f} p {p:.4f} | control n {len(y)} mean {y.mean() if len(y) else float("nan"):+.2f}, better-than-control p {pw:.4f} | '
        f'{"PASS" if ok else "FAIL"}')
    return ok, p


class Out:
    def __init__(self, fname):
        self.path = f'{OUTDIR}/{fname}'; self.ln = []
    def say(self, s=''):
        self.ln.append(s)
    def close(self, npass, n, what):
        self.say(f'Bar per read: >= min trades in each period, mean > 0 in both, t >= 2.5, p <= 0.05/{READS_TOTAL} (Bonferroni over the nine '
                 f'registered reads - stricter than the registered Holm, so a FAIL here is checked by hand against Holm), better than control p < 0.05.')
        self.say(f'VERDICT: {"PASS" if npass else "FAIL"} {npass} of {n} - {what}')
        os.makedirs(OUTDIR, exist_ok=True)
        open(self.path, 'w').write('\n'.join(self.ln) + '\n')
        print(self.ln[-1])
