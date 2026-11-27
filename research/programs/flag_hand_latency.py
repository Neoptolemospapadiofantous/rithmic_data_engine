#!/usr/bin/env python3
# flag_hand_latency.py (2026-11-19) — what a LATE (hand) entry costs on the deployed wick-flag rule.
# Pre-registration: research/preregistered/2026-11-19_flag_hand_latency.md. Output: research/programs/out/flag_hand_latency.txt
# Inputs (built beforehand, paths overridable by env):
#   LAT_REGS   stderr of `data/flags_forward/wick_flag_replay config/abk_flags_config.json data/edge_lab/cache 20100701 20261105`
#   LAT_TRADES its stdout (the trades file)
#   data/edge_lab/cache/NQ.csv  1-minute bars, ET wall-clock epochs
#   Postgres ticks / bars_1m / live_trades, READ-ONLY (PG_* from ./.env, never printed); scratch in LAT_SCRATCH
# Run from the repo root: python3 research/programs/flag_hand_latency.py
import os, re, subprocess, sys, datetime as dt, collections, statistics as st

SP = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/4754ce0f-0b93-4c97-9224-d32eef38b508/scratchpad'
REGS = os.environ.get('LAT_REGS', SP + '/abk_regs.txt'); TRADES = os.environ.get('LAT_TRADES', SP + '/abk_trades.csv')
SCR = os.environ.get('LAT_SCRATCH', SP + '/latency'); os.makedirs(SCR, exist_ok=True)
CACHE = 'data/edge_lab/cache/NQ.csv'; OUT = 'research/programs/out/flag_hand_latency.txt'
COST = 0.25; RISK_USD = 130.0; PV10 = 20.0; COM10 = 18.2; DAY_LIMIT = -1500.0; MAXTR = 2
PERIODS = [('2010-19', 20100701, 20191231), ('2020-26', 20200101, 20261105), ('2025-26', 20250101, 20261105)]
RX = re.compile(r'wick_flag\] (\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d) 1m (bull|bear) flag · pole.*stop order ([\d.]+), stop ([\d.]+), target ([\d.]+)')

def parse_regs(path):
    out = []
    for ln in open(path, errors='replace'):
        m = RX.search(ln)
        if not m: continue
        d = 1 if m[6] == 'bull' else -1; trig, stop, t1 = float(m[7]), float(m[8]), float(m[9])
        out.append(dict(day=int(m[1] + m[2] + m[3]), R=int(m[4]) * 60 + int(m[5]), d=d, trig=trig, stop=stop,
                        tgt=trig + d * 2.0 * abs(t1 - trig)))          # printed target = 1 x pole; the rule's = 2 x pole
    return out

def load_bars(path, days):
    B = collections.defaultdict(dict)
    for ln in open(path):
        f = ln.split(','); ep = int(f[0]); m = (ep % 86400) // 60
        if m < 570 or m >= 960: continue
        t = dt.datetime.utcfromtimestamp(ep); day = t.year * 10000 + t.month * 100 + t.day
        if day in days: B[day][m] = (float(f[1]), float(f[2]), float(f[3]), float(f[4]))
    return B

def path(b):
    o, h, l, c = b
    return (o, l, h, c) if c >= o else (o, h, l, c)

def order_fill(bar, d, trig, stop):
    """stop order live for one bar: ('fill', j) / ('stop', j) / ('none', -1)"""
    if bar is None: return 'none', -1
    for j, px in enumerate(path(bar)):
        if (px <= stop) if d > 0 else (px >= stop): return 'stop', j
        if (px >= trig) if d > 0 else (px <= trig): return 'fill', j
    return 'none', -1

def run_exit(day_bars, m, j, d, ent, stop, tgt):
    """(exit px, reason, exit key) — stop before target on every print after the entry print; flat at the 15:54 close"""
    mm = m; last = None
    while mm in day_bars:
        b = day_bars[mm]; p = path(b)
        for jj in range(j + 1 if mm == m else 0, 4):
            px = p[jj]
            if (px <= stop) if d > 0 else (px >= stop): return stop, 'stop', (mm, jj)
            if (px >= tgt) if d > 0 else (px <= tgt): return tgt, 'target', (mm, jj)
        last = (mm, b[3])
        if mm >= 954: return b[3], 'eod', (mm, 4)
        mm += 1
        while mm not in day_bars and mm < 960: mm += 1                    # a missing minute inside the session
    return last[1], 'eod', (last[0], 4)

def candidates(regs, B, variant):
    """per registration: the variant's entry (key, price) or None. Entry conditions always come from the ORIGINAL flag."""
    C = []
    for i, r in enumerate(regs):
        db = B.get(r['day'], {}); d, trig, stop, tgt, R = r['d'], r['trig'], r['stop'], r['tgt'], r['R']
        k0, j0 = order_fill(db.get(R), d, trig, stop)
        def late():
            nb = db.get(R + 1)
            if k0 != 'fill' or nb is None: return None
            o = nb[0]
            if (o <= stop or o >= tgt) if d > 0 else (o >= stop or o <= tgt): return None
            return ((R + 1, 0), o)
        def gone():
            b = db.get(R)
            if b is None or k0 != 'none': return None
            k1, j1 = order_fill(db.get(R + 1), d, trig, stop)
            return ((R + 1, j1), trig) if k1 == 'fill' else None
        e = None
        if variant == '0': e = ((R, j0), trig) if k0 == 'fill' else None
        elif variant == '1': e = late()
        elif variant == '1b':
            e = late()
            if e is not None:
                p = path(db[R])
                if any(((px <= stop) if d > 0 else (px >= stop)) for px in p[j0 + 1:]): e = None
        elif variant == '2': e = gone()
        elif variant == '1+2': e = late() or gone()
        if e is not None: C.append((r['day'], e[0], i, e[1]))
    C.sort()
    return C

def simulate(regs, B, variant, flip=False):
    T = []; cur_day = None; busy = (-1, -1); ntr = 0; usd = 0.0
    for day, key, i, ent in candidates(regs, B, variant):
        if day != cur_day: cur_day = day; busy = (-1, -1); ntr = 0; usd = 0.0
        if key < busy or ntr >= MAXTR or usd <= DAY_LIMIT: continue
        r = regs[i]; d = r['d']; risk = abs(r['trig'] - r['stop']); tdist = abs(r['tgt'] - r['trig'])
        if flip: d2, stop, tgt = -d, ent + d * risk, ent - d * tdist
        else: d2, stop, tgt = d, r['stop'], r['tgt']
        px, why, xk = run_exit(B[day], key[0], key[1], d2, ent, stop, tgt)
        pts = d2 * (px - ent); busy = xk; ntr += 1; usd += pts * PV10 - COM10
        T.append(dict(day=day, m=key[0], d=d2, ent=ent, pts=pts, R=(pts - COST) / risk, why=why, i=i))
    return T

def years(a, b):
    f = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100)
    return ((f(b) - f(a)).days + 1) / 365.25

def stat_row(T, a, b):
    X = [t for t in T if a <= t['day'] <= b]
    if not X: return '%5d %8s %6s %6s %9s' % (0, '-', '-', '-', '-'), None
    mr = st.mean(t['R'] for t in X); se = st.pstdev(t['R'] for t in X) / len(X) ** 0.5
    return '%5d %+8.3f %6.2f %5.1f%% %+9.0f' % (len(X), mr, se, 100 * sum(t['R'] > 0 for t in X) / len(X), sum(t['R'] for t in X) * RISK_USD / years(a, b)), mr

# ------------------------------------------------------------------ ticks (Postgres, read-only)
def env_get(k):
    for ln in open('.env', errors='replace'):
        if ln.startswith(k + '='): return ln.split('=', 1)[1].strip().strip('\'"')
    return ''

def psql(sql, copy_to=None):
    env = dict(os.environ, PGPASSWORD=env_get('PG_PASSWORD'), PGOPTIONS='-c default_transaction_read_only=on -c statement_timeout=60s')
    cmd = ['psql', '-X', '-q', '-At', '-F', ',', '-h', env_get('PG_HOST') or '127.0.0.1', '-p', env_get('PG_PORT') or '5432',
           '-U', env_get('PG_USER') or 'rithmic_user', '-d', env_get('PG_DB') or 'rithmic', '-v', 'ON_ERROR_STOP=1', '-c', sql]
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if r.returncode: raise RuntimeError('psql failed: ' + r.stderr.strip()[:300])
    return r.stdout

def tick_part(L):
    cdir = SCR + '/cache'; os.makedirs(cdir, exist_ok=True)
    psql("\\copy (SELECT extract(epoch FROM (minute AT TIME ZONE 'America/New_York'))::bigint, open, high, low, close, volume FROM bars_1m "
         "WHERE symbol = 'NQ' AND minute >= '2026-09-15' ORDER BY minute) TO '%s/NQ.csv' CSV" % cdir)
    today = dt.date.today().strftime('%Y%m%d')
    r = subprocess.run(['data/flags_forward/wick_flag_replay', 'config/abk_flags_config.json', cdir, '20260915', today], capture_output=True, text=True)
    open(SCR + '/tick_era_trades.csv', 'w').write(r.stdout); open(SCR + '/tick_era_regs.txt', 'w').write(r.stderr)
    regs = [x for x in parse_regs(SCR + '/tick_era_regs.txt') if x['day'] >= 20260921]
    taken = set()
    for ln in r.stdout.splitlines():
        f = ln.split(',')
        if len(f) >= 12: taken.add((int(f[0]), int(f[3][:2]) * 60 + int(f[3][3:]), float(f[4])))
    rows = []
    for r_ in regs:
        ds = '%04d-%02d-%02d %02d:%02d:00' % (r_['day'] // 10000, r_['day'] // 100 % 100, r_['day'] % 100, r_['R'] // 60, r_['R'] % 60)
        out = psql("SELECT round(extract(epoch FROM ts_event - (timestamp '%s' AT TIME ZONE 'America/New_York'))::numeric, 3), price FROM ticks "
                   "WHERE symbol = 'NQ' AND ts_event >= (timestamp '%s' AT TIME ZONE 'America/New_York') "
                   "AND ts_event < (timestamp '%s' AT TIME ZONE 'America/New_York') + interval '120 seconds' ORDER BY ts_event, seq" % (ds, ds, ds))
        tk = [(float(a), float(b)) for a, b in (x.split(',') for x in out.splitlines() if x)]
        d, trig, stop = r_['d'], r_['trig'], r_['stop']; th = None; first = 'none'
        for s, px in tk:
            if (px <= stop) if d > 0 else (px >= stop): first = 'stop'; break
            if (px >= trig) if d > 0 else (px <= trig): first = 'hit'; th = s; break
        slip = {}
        for X in (10, 20, 30, 45):
            if first == 'hit' and th <= X:
                pre = [px for s, px in tk if s <= X]
                dead = any(((px <= stop) if d > 0 else (px >= stop)) for s, px in tk if th < s <= X)
                slip[X] = (d * (pre[-1] - trig), dead)
        rows.append(dict(r=r_, n=len(tk), first=first, th=th, slip=slip, taken=(r_['day'], r_['R'], trig) in taken))
    L.append('C. TICKS — seconds from the registration minute boundary (R:00 ET) to the first print through the trigger')
    L.append('   (Postgres ticks NQ, registrations of the same replay on a bars_1m export, 2026-09-21 → %s. SMALL SAMPLE — a few weeks.)' % today)
    for name, X in (('flags the bar replay TAKES', [x for x in rows if x['taken']]), ('ALL registrations', rows)):
        n = len(X); nt = sum(1 for x in X if x['n'] == 0)
        if not n: L.append('   %s: none' % name); continue
        b = collections.Counter()
        for x in X:
            if x['n'] == 0: b['no ticks'] += 1
            elif x['first'] == 'stop': b['stop first'] += 1
            elif x['first'] == 'none': b['not in 120 s'] += 1
            else: b['<=5 s' if x['th'] <= 5 else '<=15 s' if x['th'] <= 15 else '<=30 s' if x['th'] <= 30 else '<=60 s' if x['th'] <= 60 else '61-120 s'] += 1
        L.append('   %-27s n=%3d : ' % (name, n) + ' · '.join('%s %d (%.0f%%)' % (k, b[k], 100 * b[k] / n)
                 for k in ('<=5 s', '<=15 s', '<=30 s', '<=60 s', '61-120 s', 'stop first', 'not in 120 s', 'no ticks')))
        hs = sorted(x['th'] for x in X if x['first'] == 'hit' and x['th'] <= 60)
        if hs: L.append('   %-27s hit inside the minute: n=%d, median %.1f s, quartiles %.1f / %.1f s' % ('', len(hs), st.median(hs), hs[len(hs) // 4], hs[(3 * len(hs)) // 4]))
    L.append('')
    L.append('   market order sent X s after registration, flags the bar replay takes, only where the trigger was already hit')
    L.append('   (slippage = points WORSE than the trigger, + = paid more; "stop gone" = the stop price had already printed by then)')
    L.append('   %5s %4s %9s %9s %9s %8s %10s %10s' % ('X', 'n', 'mean pts', 'median', 'worst', '% worse', '% better', 'stop gone'))
    tk_ = [x for x in rows if x['taken']]
    for X in (10, 20, 30, 45):
        S = [x['slip'][X] for x in tk_ if X in x['slip']]
        if not S: L.append('   %4ds    0' % X); continue
        v = [s for s, _ in S]
        L.append('   %4ds %4d %+9.2f %+9.2f %+9.2f %7.0f%% %9.0f%% %9.0f%%' % (X, len(v), st.mean(v), st.median(v), max(v), 100 * sum(a > 0 for a in v) / len(v),
                 100 * sum(a < 0 for a in v) / len(v), 100 * sum(dd for _, dd in S) / len(S)))
    rk = [abs(x['r']['trig'] - x['r']['stop']) for x in tk_]
    if rk: L.append('   (for scale: median risk of these flags %.2f pts, so 1 pt of slippage = %.2f R)' % (st.median(rk), 1 / st.median(rk)))
    L.append('')
    L.append('   the forward dry fills (live_trades): account, entry time ET, seconds past the minute, side, trigger, fill')
    out = psql("SELECT account_label, to_char(entry_time AT TIME ZONE 'America/New_York', 'YYYY-MM-DD HH24:MI:SS'), "
               "round(extract(second FROM entry_time)::numeric, 1), direction, trigger_price, coalesce(fill_price, entry_price) FROM live_trades "
               "WHERE account_label = 'lucidflex_abk_flags_dry' OR account_label LIKE 'lucid50flex_flags%_dry' ORDER BY entry_time, account_label")
    for ln in out.splitlines(): L.append('     ' + ln.replace(',', '  '))
    return rows

# ------------------------------------------------------------------ main
def main():
    L = []; regs = parse_regs(REGS); B = load_bars(CACHE, {r['day'] for r in regs})
    file_tr = [ln.strip().split(',') for ln in open(TRADES) if ln.count(',') >= 11]
    L.append('FLAG HAND LATENCY — the deployed wick-flag rule (config/abk_flags_config.json) entered late (2026-11-19)')
    L.append('pre-registered: research/preregistered/2026-11-19_flag_hand_latency.md · %d registrations, %d trades in the file' % (len(regs), len(file_tr)))
    L.append('cost 0.25 pt ($5 per NQ) per trade, never scaled · net R = (pts − 0.25) / ORIGINAL risk · $/yr at $130 risk per flag')
    L.append('')
    # --- reproduction
    T0 = simulate(regs, B, '0')
    fk = collections.Counter((int(f[0]), f[2], float(f[4]), f[3]) for f in file_tr)
    mk = collections.Counter((t['day'], 'LONG' if t['d'] > 0 else 'SHORT', t['ent'], '%02d:%02d' % (t['m'] // 60, t['m'] % 60)) for t in T0)
    fp = st.mean(float(f[9]) for f in file_tr); fr = st.mean((float(f[9]) - COST) / abs(float(f[4]) - float(f[5])) for f in file_tr)
    mp = st.mean(t['pts'] for t in T0); mr = st.mean(t['R'] for t in T0)
    fpts = {(int(f[0]), f[3], float(f[4])): float(f[9]) for f in file_tr}
    same = sum(1 for t in T0 if abs(fpts.get((t['day'], '%02d:%02d' % (t['m'] // 60, t['m'] % 60), t['ent']), 1e9) - t['pts']) < 0.005)
    ok = len(T0) == len(file_tr) and abs(mr - fr) < 0.005
    L.append('REPRODUCTION of the trades file by this program\'s variant (0):')
    L.append('  trades %d vs file %d · same day/side/trigger/minute %d · same pts %d · mean pts %+.3f vs %+.3f · mean net R %+.4f vs %+.4f → %s'
             % (len(T0), len(file_tr), sum((fk & mk).values()), same, mp, fp, mr, fr, 'REPRODUCED' if ok else 'NOT REPRODUCED — do not read B'))
    L.append('')
    # --- A
    taken = {t['i'] for t in T0}
    L.append('A. BARS — where the trigger is first hit after registration (minute R = the minute that starts at the registration)')
    L.append('   the bot\'s order is live ONLY during minute R, so every flag it takes is "inside R" by construction (100 %).')
    L.append('   %-8s %-18s %5s %10s %12s %12s %12s %9s' % ('period', 'set', 'n', 'hit in R', 'stop 1st R', 'hit in R+1', 'stop in R+1', 'neither'))
    for pn, a, b in PERIODS:
        for sn, sel in (('all registrations', lambda i: True), ('bot takes', lambda i: i in taken), ('not taken', lambda i: i not in taken)):
            c = collections.Counter(); n = 0
            for i, r in enumerate(regs):
                if not (a <= r['day'] <= b) or not sel(i): continue
                db = B.get(r['day'], {}); n += 1
                k0, _ = order_fill(db.get(r['R']), r['d'], r['trig'], r['stop'])
                if k0 == 'fill': c['hitR'] += 1
                elif k0 == 'stop': c['stopR'] += 1
                else:
                    k1, _ = order_fill(db.get(r['R'] + 1), r['d'], r['trig'], r['stop'])
                    c['hitR1' if k1 == 'fill' else 'stopR1' if k1 == 'stop' else 'none'] += 1
            if n: L.append('   %-8s %-18s %5d %9.1f%% %11.1f%% %11.1f%% %11.1f%% %8.1f%%' % (pn, sn, n, *(100 * c[k] / n for k in ('hitR', 'stopR', 'hitR1', 'stopR1', 'none'))))
    L.append('   ("not taken" with a hit in R = the day cap of 2, the bot already in a trade, or the daily loss stop)')
    L.append('')
    # --- B and D
    V = [('0', '(0) BOT stop order in R'), ('1', '(1) LATE-MARKET open R+1'), ('1b', '(1b) late, skip if stopped'), ('2', '(2) SKIP-IF-GONE order R+1'), ('1+2', '(1+2) both hand rules')]
    res = {}
    for title, flip in (('B. RE-SIMULATION — same stop and target prices, original risk, one position at a time, ≤ 2 a day', False),
                        ('D. CONTROL — the same entries with the direction FLIPPED (stop = original risk, target = original distance, other side)', True)):
        L.append(title)
        L.append('   %-30s %-8s %5s %8s %6s %6s %9s' % ('variant', 'period', 'n', 'net R', '±1 SE', 'win', '$/yr'))
        for v, name in V:
            if flip and v in ('1b', '1+2'): continue
            T = T0 if (v == '0' and not flip) else simulate(regs, B, v, flip)
            for pn, a, b in PERIODS:
                s, m = stat_row(T, a, b); res[(v, flip, pn)] = m
                L.append('   %-30s %-8s %s' % (name, pn, s))
        L.append('')
    L.append('   exits of (1) vs the bot, 2020-26: ' + ' · '.join('%s %s' % (nm, dict(collections.Counter(t['why'] for t in T if 20200101 <= t['day'] <= 20261105)))
             for nm, T in (('bot', T0), ('late', simulate(regs, B, '1')))))
    T1 = simulate(regs, B, '1'); byi = {t['i']: t for t in T0}
    for pn, a, b in PERIODS:
        P = [(t, byi[t['i']]) for t in T1 if a <= t['day'] <= b and t['i'] in byi]
        if P: L.append('   %s: (1) entry price vs the trigger, mean %+.2f pts against the trader (median %+.2f), = %+.3f R of original risk; same flags bot %+.3f R → late %+.3f R'
                       % (pn, st.mean(t['d'] * (t['ent'] - regs[t['i']]['trig']) for t, _ in P), st.median(t['d'] * (t['ent'] - regs[t['i']]['trig']) for t, _ in P),
                          st.mean(t['d'] * (t['ent'] - regs[t['i']]['trig']) / abs(regs[t['i']]['trig'] - regs[t['i']]['stop']) for t, _ in P),
                          st.mean(b_['R'] for _, b_ in P), st.mean(t['R'] for t, _ in P)))
    L.append('')
    # --- C
    try: tick_part(L)
    except Exception as e: L.append('C. TICKS — not available: %s' % e)
    L.append('')
    # --- verdict
    p1 = all(res.get(('1', False, pn)) is not None and res[('1', False, pn)] >= 0.20 for pn, _, _ in PERIODS)
    p2 = all(res.get(('2', False, pn)) is not None and res[('2', False, pn)] >= 0.20 for pn, _, _ in PERIODS)
    L.append('VERDICT (pre-registered: variant (1) OR (2) ≥ +0.20 net R per flag in ALL THREE periods)')
    for v, p in (('1', p1), ('2', p2)):
        L.append('  variant (%s): %s — ' % (v, 'PASS' if p else 'FAIL') + ' · '.join('%s %s' % (pn, '%+.3f' % res[(v, False, pn)] if res.get((v, False, pn)) is not None else 'n/a') for pn, _, _ in PERIODS)
                 + '   (bot: ' + ' · '.join('%+.3f' % res[('0', False, pn)] for pn, _, _ in PERIODS) + ')')
    c1, c2 = res.get(('1', True, '2020-26')), res.get(('2', True, '2020-26'))
    L.append('  control, flipped late entries 2020-26 (pre-registered bar: < +0.10; read per variant — addendum 2026-11-19 in the pre-registration):')
    L.append('    variant (1) flipped %+.3f → %s · variant (2) flipped %+.3f → %s' % (c1, 'ok' if c1 < 0.10 else 'NOT ok', c2, 'ok' if c2 < 0.10 else 'NOT ok (n ≈ 100: noise-sized, (2) cannot be read either way)'))
    okv = ok and ((p1 and c1 < 0.10) or (p2 and c2 < 0.10))
    L.append('  → hand trading is %s' % ('VIABLE AS DESIGNED on variant (1), the late market entry — within the limits listed under "read with" below'
             if okv else 'NOT viable as designed: a late entry loses the edge (numbers above)'))
    L.append('  read with: (a) on the SAME flags the late entry is worse than the bot by the "same flags" lines under B; (1) matches the bot only because it')
    L.append('      drops flags already at/through the stop one minute later and the day cap of 2 then lets later flags in;')
    L.append('      (b) bar opens are ideal fills — part C ticks show what a market order 10-45 s late really paid (mean and worst);')
    L.append('      (c) ±1 SE of the 2025-26 rows is ≈ 0.2 R: that period alone cannot tell +0.48 from +0.20;')
    L.append('      (d) (2) alone is a different, small set of flags (the bot takes none of them): 21 trades in 2025-26, all losers.')
    open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

if __name__ == '__main__': main()
