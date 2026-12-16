#!/usr/bin/env python3
"""m10_path_forward.py — research/preregistered/2026-12-16_m10_path_forward.md. Forward record, read-only.
Market entry at 10:00 on the gap's side on days the 09:30–10:00 path agrees, 1:1 bracket of 10 / 20 / 30 / 40 points (BREAK of the box as reference).
Day rule and fills = or30_box_break_pts.py (its exit_pts and gap table are executed here and every trade is checked against it).
→ data/m10_path_forward/{trades.csv,done.json,report.md}; --backfill → …/backfill/ (side look, not counted). Never changes a bot."""
import datetime as dt, io, json, math, os, subprocess, sys
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
START, JUDGE = 20261216, dt.date(2027, 12, 16)
HEAD = 'date,gap,box_high,box_low,path,kind,bracket,entry_time,entry,exit_time,exit,exit_reason,points_net'
def load():
    src = open(f'{PR}/or30_box_break_pts.py').read(); src = src[:src.index('NY = zoneinfo')]
    ns = {'__file__': f'{PR}/or30_box_break_pts.py', '__name__': 'backtest'}; exec(compile(src, 'or30_box_break_pts.py', 'exec'), ns); return ns
def hms(s): s = int(s); return f'{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}'
def detail(B, px, sec, side, ent, T):
    """the trade's exit with its time and reason; points checked against the backtest's exit_pts"""
    TICK, COST = B['TICK'], B['COST']
    if not len(px): return None
    a = side * (px - ent) >= T + TICK; z = side * (px - ent) <= -T
    ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
    if ka == kz == 10**12: r = (hms(sec[-1]), float(px[-1]), 'flat 12:00', side * (px[-1] - ent) - COST)
    elif ka < kz: r = (hms(sec[ka]), ent + side * T, 'target', T - COST)
    else: r = (hms(sec[kz]), float(px[kz]), 'stop', side * (px[kz] - ent) - COST)
    assert abs(r[3] - B['exit_pts'](px, side, ent, T)) < 1e-9; return r
def day_rows(B, d, g, p, s):
    """p, s = prints and seconds since midnight ET, 09:30:00 → 12:00:00. None = the day is unusable; [] = usable, path does not agree."""
    TICK = B['TICK']; i10 = int(np.searchsorted(s, 36000))
    if i10 < 2000 or len(p) - i10 < 2000 or s[0] > 34260: return None
    bh, bl = p[:i10].max(), p[:i10].min(); h = bh - bl; mv = p[i10 - 1] - p[0]
    if h < 1 or abs(mv) / h < 0.55 or (1 if mv > 0 else -1) != g: return []
    q, qs = p[i10:], s[i10:]; lvl = bh + TICK if g == 1 else bl - TICK; hit = np.flatnonzero((g * (q - lvl) >= 0) & (qs <= 41400)); out = []
    for T in B['TS']:
        for kind, j, ent in (('MARKET', 0, q[0] + g * TICK), ('BREAK', int(hit[0]) if len(hit) else -1, q[int(hit[0])] if len(hit) else 0.0)):
            if j < 0: continue
            x = detail(B, q[j + 1:], qs[j + 1:], g, ent, T)
            if x is None: continue
            out.append(f"{d},{'up' if g == 1 else 'down'},{bh:.2f},{bl:.2f},{mv / h:+.2f},{kind},{T},{hms(qs[j])},{ent:.2f},{x[0]},{x[1]:.2f},{x[2]},{x[3]:.2f}")
    return out
HEAD2 = 'date,gap,path,session_poc,poc_filter,bracket,entry,exit_time,exit,exit_reason,points_net'
def day_rows025(B, d, g, p, s, v):
    """second record (2026-12-16_m10_path025_forward.md): path ≥ 0.25 on the gap's side, market at 10:00, the session-POC filter's state written beside it"""
    TICK = B['TICK']; i10 = int(np.searchsorted(s, 36000))
    if i10 < 2000 or len(p) - i10 < 2000 or s[0] > 34260: return None
    h = p[:i10].max() - p[:i10].min()
    if h < 1: return []
    path = g * (p[i10 - 1] - p[0]) / h
    if path < 0.25: return []
    lo = math.floor(p[:i10].min()); w = np.bincount(np.floor(p[:i10] - lo).astype(np.int64), weights=v[:i10]); poc = lo + int(w.argmax()) + 0.5
    on = int(g * (p[i10] - poc) >= 0); ent = p[i10] + g * TICK; out = []
    for T in (10, 20):
        x = detail(B, p[i10 + 1:], s[i10 + 1:], g, ent, T)
        if x: out.append(f"{d},{'up' if g == 1 else 'down'},{path:+.2f},{poc:.2f},{on},{T},{ent:.2f},{x[0]},{x[1]:.2f},{x[2]},{x[3]:.2f}")
    return out
HEAD3 = 'date,gap,path,first_points,first_exit_time,source,entry_time,entry,exit_time,exit,exit_reason,points_net,points_10,points_40'
EL = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
def list_signals():
    """cascade / gap-retest list signals at or after 10:00 by day, and the last day the lists' bars reach (their MANIFEST)"""
    import csv, re
    sig = {}
    for nm, fn in (('CASCADE', 'so_cascade__full'), ('RETEST', 'gap_or_retest__full')):
        for r in csv.DictReader(open(f'{EL}/reports/{fn}.wf_trades.csv')):
            t = int(r['entry_epoch']) % 86400
            if t >= 36000: sig.setdefault(int(r['date']), []).append((t, nm, int(r['dir'])))
    m = re.search(r'bars to (\d{4})-(\d{2})-(\d{2})', open(f'{EL}/MANIFEST.txt').read())
    return sig, int(''.join(m.groups())) if m else 0
def day_second(B, d, g, p, s, ev):
    """third record (2026-12-16_m10_second_forward.md): None = not a whole session, [] = no second trade, else one row"""
    TICK = B['TICK']; i10 = int(np.searchsorted(s, 36000))
    if len(p) < 20000 or s[0] > 34260 or s[-1] < 57000 or i10 < 2000: return None
    h = p[:i10].max() - p[:i10].min()
    if h < 1: return []
    path = g * (p[i10 - 1] - p[0]) / h
    if path < 0.25: return []
    f = detail(B, p[i10 + 1:], s[i10 + 1:], g, p[i10] + g * TICK, 10); fx = int(np.searchsorted(s, int(f[0][:2]) * 3600 + int(f[0][3:5]) * 60 + int(f[0][6:]), side='right'))
    for tt, nm, sd in sorted(ev):
        i = int(np.searchsorted(s, tt))
        if sd != g or i <= fx or i >= len(p) - 100: continue
        ent = p[i] + g * TICK; x = {T: detail(B, p[i + 1:], s[i + 1:], g, ent, T) for T in (10, 20, 40)}
        return [f"{d},{'up' if g == 1 else 'down'},{path:+.2f},{f[3]:.2f},{f[0]},{nm},{hms(s[i])},{ent:.2f},{x[20][0]},{x[20][1]:.2f},{x[20][2].replace('12:00', '15:55')},{x[20][3]:.2f},{x[10][3]:.2f},{x[40][3]:.2f}"]
    return []
HEAD4 = 'date,gap,path,delay_s,bracket,entry_time,entry,exit_time,exit,exit_reason,points_net'
def day_delayed(B, d, g, p, sf):
    """fourth record (2026-12-16_m10_delayed_forward.md): the path ≥ 0.25 entry filled 0 / 1 / 3 s after 10:00:00"""
    TICK = B['TICK']; s = sf.astype(np.int64); i10 = int(np.searchsorted(sf, 36000.0))
    if i10 < 2000 or len(p) - i10 < 2000 or sf[0] > 34260: return None
    h = p[:i10].max() - p[:i10].min()
    if h < 1: return []
    path = g * (p[i10 - 1] - p[0]) / h; out = []
    if path < 0.25: return []
    for D in (0, 1, 3):
        i = int(np.searchsorted(sf, 36000.0 + D)); ent = p[i] + g * TICK
        for T in (10, 20):
            x = detail(B, p[i + 1:], s[i + 1:], g, ent, T)
            if x: out.append(f"{d},{'up' if g == 1 else 'down'},{path:+.2f},{D},{T},{hms(s[i])},{ent:.2f},{x[0]},{x[1]:.2f},{x[2]},{x[3]:.2f}")
    return out
def main():
    BACK = '--backfill' in sys.argv; OD = f'{ROOT}/data/m10_path_forward' + ('/backfill' if BACK else ''); os.makedirs(OD, exist_ok=True)
    env = dict(os.environ)
    for ln in open(f'{ROOT}/.env'):
        if '=' in ln and not ln.lstrip().startswith('#'):
            k, v = ln.strip().split('=', 1); env.setdefault(k, v.strip('"').strip("'"))
    env['PGPASSWORD'] = env.get('PG_PASSWORD', '')
    def ticks(day): return _ticks(day, '12:00:00')
    def _ticks(day, end, frac=False):
        sql = ("set default_transaction_read_only=on; copy (select extract(epoch from (ts_event at time zone 'America/New_York')), price, size from ticks where symbol='NQ' "
               f"and ts_event >= timestamptz '{day} 09:30:00 America/New_York' and ts_event < timestamptz '{day} {end} America/New_York' order by ts_event, seq) to stdout with csv")
        r = subprocess.run(['psql', '-X', '-q', '-h', env.get('PG_HOST', 'localhost'), '-p', env.get('PG_PORT', '5432'), '-U', env.get('PG_USER', 'rithmic_user'),
                            '-d', env.get('PG_DB', 'rithmic'), '-v', 'ON_ERROR_STOP=1', '-c', sql], capture_output=True, text=True, env=env)
        if r.returncode: sys.exit(r.stderr)
        if not r.stdout: return np.zeros(0), np.zeros(0), np.zeros(0)
        z = pd.read_csv(io.StringIO(r.stdout), header=None).to_numpy(float); return (z[:, 1], z[:, 0] % 86400, z[:, 2]) if frac else (z[:, 1], (z[:, 0] % 86400).astype(np.int64), z[:, 2])
    def ticks_day(day):
        return _ticks(day, '15:55:00')
    B = load(); DJ = f'{OD}/done.json'; done = json.load(open(DJ)) if os.path.exists(DJ) else dict(days=[], agree=[], skipped=[])
    if not os.path.exists(f'{OD}/trades.csv'): open(f'{OD}/trades.csv', 'w').write(HEAD + '\n')
    f = open(f'{OD}/trades.csv', 'a'); E0 = dt.date(1970, 1, 1)
    for ed in sorted(B['GAP']):
        x = E0 + dt.timedelta(days=ed); d = x.year * 10000 + x.month * 100 + x.day; g = B['GAP'][ed]
        if d in done['days'] or (d < 20260922 or d >= START if BACK else d < START): continue
        done['days'].append(d)
        if not g: continue
        p, s, _ = ticks(x); rows = day_rows(B, d, g, p, s)
        if rows is None: done['skipped'].append(f'{d}: {len(p)} prints, not a whole morning'); continue
        if rows: done['agree'].append(d); f.write('\n'.join(rows) + '\n')
    f.close()
    if not os.path.exists(f'{OD}/trades_025.csv'): open(f'{OD}/trades_025.csv', 'w').write(HEAD2 + '\n')
    f = open(f'{OD}/trades_025.csv', 'a'); done.setdefault('days025', []); done.setdefault('skipped025', [])
    for ed in sorted(B['GAP']):
        x = E0 + dt.timedelta(days=ed); d = x.year * 10000 + x.month * 100 + x.day; g = B['GAP'][ed]
        if d in done['days025'] or (d < 20260922 or d >= START if BACK else d < START): continue
        done['days025'].append(d)
        if not g: continue
        p, s, v = ticks(x); rows = day_rows025(B, d, g, p, s, v)
        if rows is None: done['skipped025'].append(f'{d}: {len(p)} prints, not a whole morning'); continue
        if rows: f.write('\n'.join(rows) + '\n')
    f.close()
    if not os.path.exists(f'{OD}/second.csv'): open(f'{OD}/second.csv', 'w').write(HEAD3 + '\n')
    f = open(f'{OD}/second.csv', 'a'); done.setdefault('days2', []); done.setdefault('skipped2', []); SIG, upto = list_signals()
    for ed in sorted(B['GAP']):
        x = E0 + dt.timedelta(days=ed); d = x.year * 10000 + x.month * 100 + x.day; g = B['GAP'][ed]
        if d in done['days2'] or d > upto or (d < 20260922 or d >= START if BACK else d < START): continue
        done['days2'].append(d)
        if not g: continue
        p, s, _ = ticks_day(x); rows = day_second(B, d, g, p, s, SIG.get(d, []))
        if rows is None: done['skipped2'].append(f'{d}: {len(p)} prints, not a whole session'); continue
        if rows: f.write('\n'.join(rows) + '\n')
    f.close()
    if not os.path.exists(f'{OD}/delayed.csv'): open(f'{OD}/delayed.csv', 'w').write(HEAD4 + '\n')
    f = open(f'{OD}/delayed.csv', 'a'); done.setdefault('days_d', []); done.setdefault('skipped_d', [])
    for ed in sorted(B['GAP']):
        x = E0 + dt.timedelta(days=ed); d = x.year * 10000 + x.month * 100 + x.day; g = B['GAP'][ed]
        if d in done['days_d'] or (d < 20260922 or d >= START if BACK else d < START): continue
        done['days_d'].append(d)
        if not g: continue
        p, sf, _ = _ticks(x, '12:00:00', True); rows = day_delayed(B, d, g, p, sf)
        if rows is None: done['skipped_d'].append(f'{d}: {len(p)} prints, not a whole morning'); continue
        if rows: f.write('\n'.join(rows) + '\n')
    f.close(); json.dump(done, open(DJ + '.new', 'w')); os.replace(DJ + '.new', DJ)
    T = pd.read_csv(f'{OD}/trades.csv'); due = dt.date.today() >= JUDGE; L = []
    L.append(f'# {"SIDE LOOK (not counted): 2026-09-22 → 2026-12-15" if BACK else "Forward record: market entry at 10:00 on path-agree days"} — written {dt.datetime.now():%Y-%m-%d %H:%M}')
    L.append(f'sessions done: {len(done["days"])} · path-agree days: {len(done["agree"])} · skipped {len(done["skipped"])}' + ('' if BACK else f' · counted from {START} · judged once on {JUDGE}')); L.append('')
    L.append('| entry | bracket | trades | mean points after $5 | win | PF |'); L.append('|---|---|---|---|---|---|')
    for kind in ('MARKET', 'BREAK'):
        for b in B['TS']:
            x = T.points_net[(T.kind == kind) & (T.bracket == b)].to_numpy(float)
            g = x[x > 0].sum(); l = -x[x < 0].sum()
            L.append(f'| {kind}{" (PRIMARY)" if (kind, b) == ("MARKET", 10) else ""} | {b} / {b} | {len(x)} | ' + (f'{x.mean():+.2f} | {100 * (x > 0).mean():.0f} % | {g / l if l > 0 else float("nan"):.2f} |' if len(x) else '— | — | — |'))
    x = T.points_net[(T.kind == 'MARKET') & (T.bracket == 10)].to_numpy(float)
    if BACK: st = 'side look, not judged'
    elif not due: st = f'open ({len(x)} trades; judged {JUDGE})'
    elif len(x) < 30: st = 'not enough (under 30): open one more year'
    else:
        t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))); p = 0.5 * math.erfc(t / math.sqrt(2)); st = f'{"PASS" if x.mean() > 0 and p < 0.10 else "CLOSED"} (t {t:+.2f}, p {p:.3f})'
    L.append(''); L.append(f'Primary (MARKET 10 / 10): {st}')
    if done['skipped']: L.append(''); L.append('Skipped: ' + '; '.join(done['skipped'][-8:]))
    T2 = pd.read_csv(f'{OD}/trades_025.csv'); L.append(''); L.append('## Second record: path ≥ 0.25, market at 10:00, session-POC filter (2026-12-16_m10_path025_forward.md)')
    L.append('| POC filter | bracket | trades | mean points after $5 | win | PF |'); L.append('|---|---|---|---|---|---|')
    for on, nm in ((1, 'ON'), (0, 'OFF (reference)')):
        for b in (10, 20):
            x = T2.points_net[(T2.poc_filter == on) & (T2.bracket == b)].to_numpy(float); g = x[x > 0].sum(); l = -x[x < 0].sum()
            L.append(f'| {nm}{" (PRIMARY)" if (on, b) == (1, 10) else ""} | {b} / {b} | {len(x)} | ' + (f'{x.mean():+.2f} | {100 * (x > 0).mean():.0f} % | {g / l if l > 0 else float("nan"):.2f} |' if len(x) else '— | — | — |'))
    x = T2.points_net[(T2.poc_filter == 1) & (T2.bracket == 10)].to_numpy(float)
    if BACK: st = 'side look, not judged'
    elif not due: st = f'open ({len(x)} trades; judged {JUDGE})'
    elif len(x) < 40: st = 'not enough (under 40): open one more year'
    else:
        t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))); p_ = 0.5 * math.erfc(t / math.sqrt(2)); st = f'{"PASS" if x.mean() > 0 and p_ < 0.10 else "CLOSED"} (t {t:+.2f}, p {p_:.3f})'
    L.append(''); L.append(f'Primary (path ≥ 0.25, POC filter ON, 10 / 10): {st}')
    T3 = pd.read_csv(f'{OD}/second.csv'); L.append(''); L.append('## Third record: the second trade on signal days, after the first exit (2026-12-16_m10_second_forward.md)')
    L.append(f'sessions done: {len(done["days2"])} · skipped {len(done["skipped2"])}'); L.append('| bracket | trades | mean points after $5 | win | PF |'); L.append('|---|---|---|---|---|')
    for b, col in ((20, 'points_net'), (10, 'points_10'), (40, 'points_40')):
        x = T3[col].to_numpy(float); g = x[x > 0].sum(); l = -x[x < 0].sum()
        L.append(f'| {b} / {b}{" (PRIMARY)" if b == 20 else ""} | {len(x)} | ' + (f'{x.mean():+.2f} | {100 * (x > 0).mean():.0f} % | {g / l if l > 0 else float("nan"):.2f} |' if len(x) else '— | — | — |'))
    x = T3.points_net.to_numpy(float)
    if BACK: st = 'side look, not judged'
    elif not due: st = f'open ({len(x)} trades; judged {JUDGE})'
    elif len(x) < 25: st = 'not enough (under 25): open one more year'
    else:
        t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))); p_ = 0.5 * math.erfc(t / math.sqrt(2)); st = f'{"PASS" if x.mean() > 0 and p_ < 0.10 else "CLOSED"} (t {t:+.2f}, p {p_:.3f})'
    L.append(''); L.append(f'Primary (second trade, 20 / 20): {st}')
    T4 = pd.read_csv(f'{OD}/delayed.csv'); L.append(''); L.append('## Fourth record: the path ≥ 0.25 entry with a reachable fill (2026-12-16_m10_delayed_forward.md)')
    L.append('The three records above fill at the first print at or after 10:00:00; the backtest edge is gone 0.25 s later (m10_entry_delay), so read them as the instant-fill reference only.')
    L.append('| delay | bracket | trades | mean points after $5 | win | PF |'); L.append('|---|---|---|---|---|---|')
    for D in (0, 1, 3):
        for b in (10, 20):
            x = T4.points_net[(T4.delay_s == D) & (T4.bracket == b)].to_numpy(float); g = x[x > 0].sum(); l = -x[x < 0].sum()
            L.append(f'| {D} s{" (PRIMARY)" if (D, b) == (1, 10) else " (reference)" if D == 0 else ""} | {b} / {b} | {len(x)} | ' + (f'{x.mean():+.2f} | {100 * (x > 0).mean():.0f} % | {g / l if l > 0 else float("nan"):.2f} |' if len(x) else '— | — | — |'))
    x = T4.points_net[(T4.delay_s == 1) & (T4.bracket == 10)].to_numpy(float)
    if BACK: st = 'side look, not judged'
    elif not due: st = f'open ({len(x)} trades; judged {JUDGE})'
    elif len(x) < 40: st = 'not enough (under 40): open one more year'
    else:
        t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))); p_ = 0.5 * math.erfc(t / math.sqrt(2)); st = f'{"PASS" if x.mean() > 0 and p_ < 0.10 else "CLOSED"} (t {t:+.2f}, p {p_:.3f})'
    L.append(''); L.append(f'Primary (1 s late, 10 / 10): {st}')
    open(f'{OD}/report.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
if __name__ == '__main__': main()
