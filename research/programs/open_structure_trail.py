#!/usr/bin/env python3
"""open_structure_trail.py — research/preregistered/2026-12-08_open_structure_trail.md. Read-only research.
Seconds-chart structure change in the first 30 minutes with a short trail, perfect vs honest fills. → out/open_structure_trail.txt"""
import bisect, datetime as dt, math, os, subprocess, sys
import numpy as np
from scipy import stats

ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = os.environ.get('OST_OUT', f'{ROOT}/research/programs/out/open_structure_trail.txt')
FIRST = dt.date.fromisoformat(os.environ.get('OST_FROM', '2026-09-21'))
LAST = dt.date.fromisoformat(os.environ['OST_TO']) if os.environ.get('OST_TO') else None
TICK, BAR, LAT, COMM = 0.25, 5.0, 0.25, 0.25
ENTRY_END, FLAT, MAXT, RMIN, RMAX = 1800.0, 2700.0, 6, 2.0, 15.0
LN = []
def say(s=''): LN.append(s)


def pg_env():
    env = dict(os.environ)
    for line in open(f'{ROOT}/.env'):
        if line.startswith(('PG_', 'PGPASSWORD')) and '=' in line:
            k, v = line.strip().split('=', 1); env[k] = v.strip('\'"')
    env['PGPASSWORD'] = env.get('PGPASSWORD') or env.get('PG_PASSWORD', '')
    return env
ENV = pg_env()
def psql(sql):
    r = subprocess.run(['psql', '-X', '-q', '-At', '-F', ',', '-h', ENV.get('PG_HOST', 'localhost'), '-U', ENV.get('PG_USER', 'rithmic_user'),
                        '-d', ENV.get('PG_DB', 'rithmic'), '-c', sql], env=ENV, capture_output=True, text=True, check=True)
    return r.stdout


def load_day(d):
    """(T seconds since 09:30 ET, P prices) of the day's trades 09:30:00-10:15:00 ET, in order."""
    out = psql(f"SELECT round(extract(epoch FROM ts_event - ('{d} 09:30:00 America/New_York')::timestamptz)::numeric, 4), price FROM ticks "
               f"WHERE symbol = 'NQ' AND ts_event >= ('{d} 09:30:00 America/New_York')::timestamptz "
               f"AND ts_event < ('{d} 10:15:00 America/New_York')::timestamptz ORDER BY ts_event, seq")
    if not out.strip(): return None
    a = np.array([l.split(',') for l in out.strip().split('\n')], float)
    return a[:, 0], a[:, 1]


def swings(T, P):
    """Confirmed swings as two lists of (confirm time, price): highs and lows, from 5-second bars."""
    b = (T // BAR).astype(int); nb = int(b[-1]) + 1
    H2 = np.full(nb, -np.inf); L2 = np.full(nb, np.inf); np.maximum.at(H2, b, P); np.minimum.at(L2, b, P)
    for k in range(1, nb):                                    # an empty bar carries the last price
        if not np.isfinite(H2[k]): H2[k] = L2[k] = H2[k - 1] if np.isfinite(H2[k - 1]) else P[0]
    hi, lo = [], []
    for k in range(4, nb):
        c = k - 2; conf = (k + 1) * BAR                       # known when bar k has closed
        if H2[c] > max(H2[c - 2], H2[c - 1], H2[c + 1], H2[c + 2]): hi.append((conf, float(H2[c])))
        if L2[c] < min(L2[c - 2], L2[c - 1], L2[c + 1], L2[c + 2]): lo.append((conf, float(L2[c])))
    return hi, lo


def fill_after(T, P, i, honest, level):
    """Fill for a trigger at tick i: PERFECT = the level; HONEST = the first trade at least LAT seconds later. Returns (index, price)."""
    if not honest: return i, level
    j = bisect.bisect_left(T, T[i] + LAT, lo=i)
    if j >= len(T): j = len(T) - 1
    return j, float(P[j])


def manage(T, P, hi, lo, i0, side, entry, stop, r0, mode, honest):
    """From tick i0 with a position; returns (exit index, exit price, kind)."""
    opp = lo if side > 0 else hi                              # swings that move a STRUCT stop
    sw_t = [s[0] for s in opp]; k = bisect.bisect_right(sw_t, T[i0])
    best = entry
    for i in range(i0, len(T)):
        t, p = T[i], P[i]
        if t >= FLAT: return i, float(p), 'flat'
        if mode == 'STRUCT':
            while k < len(opp) and opp[k][0] <= t:
                lvl = opp[k][1] - side * TICK
                if side * (lvl - stop) > 0 and side * (p - lvl) > 0: stop = lvl
                k += 1
        else:
            if side * (p - best) > 0: best = p
            lvl = best - side * 0.5 * r0
            if side * (lvl - stop) > 0: stop = lvl
        if side * (p - stop) <= 0 and i > i0:
            j, px = fill_after(T, P, i, honest, stop)
            return j, px, 'stop'
    return len(T) - 1, float(P[-1]), 'flat'


def signals(T, P, hi, lo, mode, honest):
    """The session's trades: list of dict(t, side, r0, net, kind, entry)."""
    out = []; ih = il = 0; H = []; L = []; used_h = used_l = None; i = 0; n = len(T)
    while i < n and len(out) < MAXT:
        t, p = T[i], P[i]
        if t >= ENTRY_END: break
        while ih < len(hi) and hi[ih][0] <= t: H.append(hi[ih][1]); ih += 1
        while il < len(lo) and lo[il][0] <= t: L.append(lo[il][1]); il += 1
        side = 0
        if len(H) >= 2 and len(L) >= 1 and H[-1] < H[-2] and used_h != (len(H), H[-1]) and p >= H[-1] + TICK:
            side, level, stop = 1, H[-1] + TICK, L[-1] - TICK; used_h = (len(H), H[-1])
        elif len(L) >= 2 and len(H) >= 1 and L[-1] > L[-2] and used_l != (len(L), L[-1]) and p <= L[-1] - TICK:
            side, level, stop = -1, L[-1] - TICK, H[-1] + TICK; used_l = (len(L), L[-1])
        if side == 0: i += 1; continue
        j, entry = fill_after(T, P, i, honest, level)
        r0 = side * (entry - stop)
        if not (RMIN <= r0 <= RMAX) or T[j] >= ENTRY_END: i += 1; continue
        x, px, kind = manage(T, P, hi, lo, j, side, entry, stop, r0, mode, honest)
        out.append(dict(t=float(T[j]), side=side, r0=r0, net=side * (px - entry) - COMM, kind=kind))
        i = x + 1
    return out


def twin(T, P, hi, lo, tr, mode):
    """The same clock time, side, R0 and exit version on another session, honest fills. None when there is no tick."""
    j = bisect.bisect_left(T, tr['t'])
    if j >= len(T) or T[j] >= ENTRY_END + 60: return None
    entry = float(P[j]); x, px, kind = manage(T, P, hi, lo, j, tr['side'], entry, entry - tr['side'] * tr['r0'], tr['r0'], mode, True)
    return tr['side'] * (px - entry) - COMM


def main():
    days = [l for l in psql("SELECT d::date FROM generate_series('%s'::date, (now() AT TIME ZONE 'America/New_York')::date - 1, '1 day') d "
                            "WHERE extract(isodow FROM d) < 6" % FIRST).split()]
    if LAST: days = [d for d in days if d <= str(LAST)]
    say('# Structure change on a 5-second chart, first 30 minutes, short trail — research/preregistered/2026-12-08_open_structure_trail.md')
    data = {}
    for d in days:
        r = load_day(d)
        if r is None or len(r[0]) < 20000: continue
        hi, lo = swings(*r); data[d] = (r[0], r[1], hi, lo)
    ds = sorted(data); half = ds[len(ds) // 2] if ds else ''
    say(f'sessions with ticks: {len(ds)} ({ds[0] if ds else "-"} → {ds[-1] if ds else "-"}) · ticks per session median {int(np.median([len(v[0]) for v in data.values()])) if ds else 0:,} · '
        f'swings per session median {int(np.median([len(v[2]) + len(v[3]) for v in data.values()])) if ds else 0}')
    npass = 0
    for mode in ('STRUCT', 'HALF-R'):
        say(f'\n## {mode}')
        res = {}
        for honest in (False, True):
            rows = []
            for d in ds:
                T, P, hi, lo = data[d]
                for tr in signals(T, P, hi, lo, mode, honest): rows.append((d, tr))
            res[honest] = rows
            x = np.array([r[1]['net'] for r in rows]); rr = np.array([r[1]['net'] / r[1]['r0'] for r in rows])
            if len(x) == 0: say(f'  {"HONEST" if honest else "PERFECT"}: no trades'); continue
            w = rr[rr > 0]; l = rr[rr <= 0]
            say(f'  {"HONEST " if honest else "PERFECT"} trades {len(x)} ({len(x) / max(1, len(ds)):.1f} a session) · mean {x.mean():+.2f} pts ({rr.mean():+.3f} R0) · win {100 * (x > 0).mean():.0f}% · '
                f'avg win {w.mean() if len(w) else 0:+.2f} R0, avg loss {l.mean() if len(l) else 0:+.2f} R0 · mean R0 {np.mean([r[1]["r0"] for r in rows]):.1f} pts · '
                f'flat at 10:15: {100 * np.mean([r[1]["kind"] == "flat" for r in rows]):.0f}%')
        hp = res[True]
        if len(hp) < 3: say('  too few honest trades to judge'); continue
        x = np.array([r[1]['net'] for r in hp]); a = np.array([r[1]['net'] for r in hp if r[0] < half]); b = np.array([r[1]['net'] for r in hp if r[0] >= half])
        tw = []
        for d, tr in hp:
            k = ds.index(d)
            if k == 0: continue
            v = twin(*data[ds[k - 1]], tr, mode)
            if v is not None: tw.append(v)
        tw = np.array(tw); t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))); p = float(stats.t.sf(t, len(x) - 1))
        pw = float(stats.ttest_ind(x, tw, equal_var=False, alternative='greater').pvalue) if len(tw) > 2 else float('nan')
        pf = np.array([r[1]['net'] for r in res[False]])
        ok = len(x) >= 150 and len(a) and len(b) and a.mean() > 0 and b.mean() > 0 and t >= 2.5 and p <= 0.025 and pw < 0.05
        npass += bool(ok)
        say(f'  judged (honest): n {len(x)} · halves {a.mean() if len(a) else float("nan"):+.2f} / {b.mean() if len(b) else float("nan"):+.2f} pts · t {t:+.2f} p {p:.4f} · '
            f'twin n {len(tw)} mean {tw.mean() if len(tw) else float("nan"):+.2f}, better-than-twin p {pw:.4f} · '
            f'cost of execution (perfect − honest) {pf.mean() - x.mean() if len(pf) else float("nan"):+.2f} pts a trade → {"PASS" if ok else "FAIL"}')
    say(f'\nVERDICT: {"PASS" if npass else "FAIL"} {npass} of 2 — seconds-chart structure change in the first 30 minutes with a short trail (honest fills, {len(ds)} sessions)')
    os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])


if __name__ == '__main__':
    main()
