# 2026-10-31 multiple_testing.py — how many strategy tests has this research program run on NQ/ES, and which "passes"
# survive a multiple-testing correction? Read-only: reads edge_lab reports, the readiness scorecard inputs, the research ledger and
# pre-registrations; writes only stdout (saved as research/programs/out/multiple_testing.txt).
# Method and assumptions: research/preregistered/2026-10-31_multiple_testing_audit.md.
#   python3 -I research/programs/multiple_testing.py > research/programs/out/multiple_testing.txt
import csv, glob, json, math, os, re, collections

ROOT = '/home/theone/Desktop/rithmic_engine'
os.chdir(ROOT)

def p_one(t):            # one-sided p of a t-stat, normal approximation (every n here is >= 50)
    return 0.5 * math.erfc(t / math.sqrt(2))

def z_of(p):             # inverse of p_one (bisection, enough for a report)
    lo, hi = 0.0, 12.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if p_one(mid) > p: lo = mid
        else: hi = mid
    return (lo + hi) / 2

print('MULTIPLE-TESTING AUDIT — NQ/ES strategy research, 2026-09-21 → 2026-10-31\n')

# ---------------------------------------------------------------- 1. edge_lab: every idea, its variants, its walk-forward OOS t
rows = []
for f in sorted(glob.glob('data/edge_lab/reports/*.json')):
    d = json.load(open(f)); sc = d.get('screen') or {}; o = d.get('oos') or {}; da = d.get('data') or {}
    rows.append(dict(id=os.path.basename(f)[:-5], verdict=d.get('verdict') or '', var=sc.get('variants') or 0,
                     t=o.get('t'), n=o.get('n'), sym=da.get('symbol')))
nq_es = [r for r in rows if r['sym'] in ('NQ', 'ES', None)]
ts = [r['t'] for r in nq_es if r['t'] is not None and r['n']]
print('1. EDGE_LAB (data/edge_lab/reports/*.json, = Postgres research_ideas)')
print(f'   ideas {len(rows)} (NQ/ES/unspecified {len(nq_es)}), screen variants summed {sum(r["var"] for r in rows)}, '
      f'ideas with a walk-forward OOS t {len(ts)}')
vc = collections.Counter(r['verdict'].split(' (')[0] for r in rows)
print('   verdicts:', ', '.join(f'{k} {v}' for k, v in vc.most_common()))
for thr in (2, 2.5, 3, 3.5, 4):
    k = sum(1 for t in ts if t > thr)
    print(f'   OOS t > {thr}: {k:3d} ideas  (null expectation if all {len(ts)} independent and edge-free: {len(ts) * p_one(thr):.2f})')
fam = collections.Counter()
for r in nq_es:
    if r['t'] and r['t'] > 3:
        i = r['id']
        key = ('gap retest / gap' if re.search(r'gap_or_retest|^gor_|gap_breakout|pdm_gap|bdh', i) else
               'cascade (09:50 move side)' if re.search(r'casc|so_', i) else
               'path x direction / momentum' if re.search(r'pdm|pdx|dpf|m1_10am|rdir|union', i) else
               'flags' if 'flag' in i else
               'other: ' + i)
        fam[key] += 1
print('   families of the t > 3 ideas:', '; '.join(f'{k} {v}' for k, v in fam.most_common()))
print('   -> the right tail is NOT what independent nulls give (0.6 expected above t 3), but it is ~4 correlated families, not 38 findings.\n')

# ---------------------------------------------------------------- 2. one-off programs + ledger: grid sizes quoted in the text
pat = re.compile(r'(\d{1,3}(?:,\d{3})+|\d{3,6})\s+(configs|configurations|combinations|combos|settings|cells|variants|specs|setups)\b', re.I)
files = ['research/README.md'] + sorted(glob.glob('research/preregistered/*.md'))
grid = {}
for f in files:
    for line in open(f, errors='ignore'):
        for m in pat.finditer(line):
            n = int(m.group(1).replace(',', ''))
            if n < 100 or n in (2010, 2011, 2015, 2018, 2019, 2022, 2023, 2024, 2025, 2026):
                continue
            grid.setdefault(n, (m.group(2), os.path.basename(f)))   # the same grid is quoted in README + its pre-registration
ledger_rows = sum(1 for l in open('research/README.md') if l.startswith('| ') and not l.startswith('| ---') and 'Question' not in l and '| id |' not in l)
print('2. ONE-OFF PROGRAMS + LEDGER (research/README.md, research/preregistered/*.md)')
print(f'   pre-registration files {len(glob.glob("research/preregistered/*.md"))}, README ledger table rows ~{ledger_rows}')
print(f'   distinct grid sizes quoted (>= 100, deduplicated by size; "candidates" = trades, excluded): {len(grid)}, '
      f'summed {sum(grid):,} configurations')
for n in sorted(grid, reverse=True)[:12]:
    print(f'     {n:>7,} {grid[n][0]:<14} {grid[n][1]}')
print('   memory project_prop_account_math.md: tally ~1,240 setups on NQ/ES bars by 2026-10-13 (before edge_lab)')
print('   research/catalogue/README.md (2026-10-19): 218 ledger/prereg tests, 462 edge_lab ideas, 172 pre-edge_lab studies, 66 desk variants')
print('   paper fleet (CLAUDE.md): 4,818 forward/replayed strategies + 948 overnight + 12,031 staged combos (+ crypto mirrors, not counted)\n')

# ---------------------------------------------------------------- 3. M estimates
M = {'low': 1_000, 'central': 10_000, 'high': 350_000}
print('3. NUMBER OF INDEPENDENT-ISH HYPOTHESES M')
print('   low      1,000  one test per study / idea (edge_lab ideas 468 + ledger tests ~330 + pre-edge_lab studies 172 + desk 10);')
print('                   each idea\'s own grid paid inside it (walk-forward re-selection or best-of-N already reported)')
print('   central 10,000  edge_lab ~1,400 (468 ideas x ~3 effective variants of 10,296) + ~1,240 setups (10-13 tally) + paper fleet')
print('                   ~1,500 effective bases of ~5,800 ids + ~45 one-off grids x ~130 effective cells (~6,000); grids of')
print('                   neighbouring parameters are strongly correlated, so raw counts overstate M')
print(f'   high    350,000  every configuration as independent: {sum(grid):,} grid configs + 10,296 edge_lab variants + ~5,800 fleet')
print('                   + 12,031 combos + 1,240 setups (upper bound — not a realistic effective M)')
print('   luck bar = expected max |t| of M null tests ~ sqrt(2 ln M); Bonferroni one-sided 5 % critical t = z(0.05/M)')
bars = {}
for k, m in M.items():
    bars[k] = (math.sqrt(2 * math.log(m)), z_of(0.05 / m), z_of(0.10 / m))
    print(f'     {k:<8} M {m:>7,}: luck bar {bars[k][0]:.2f} · Bonferroni/Holm-top t > {bars[k][1]:.2f} (5 %) / {bars[k][2]:.2f} (10 %)')
print()

# ---------------------------------------------------------------- 4. the setups that matter: walk-forward 2011-24 t + holdout t
# Same statistic as research/programs/readiness.cpp (scorecard): z = net / ATR per trade, t = mean / sd * sqrt(n), sd population.
ins = list(csv.DictReader(open('data/readiness/inputs.tsv'), delimiter='\t'))
def stats(z):
    n = len(z)
    if n < 2: return n, 0.0, 0.0
    mu = sum(z) / n; sd = math.sqrt(max(0.0, sum(x * x for x in z) / n - mu * mu))
    return n, mu, (mu / sd * math.sqrt(n) if sd > 0 else 0.0)
ready = {}
for r in ins:
    f = r['wf_file']; mkt = r['market']; cost = 0.5 if mkt == 'ES' else 1.5
    wf, ho = [], []
    with open(f) as fh:
        rd = csv.reader(fh); hdr = next(rd); wave = hdr[1] == 'et_hhmm'
        for v in rd:
            date = int(v[0])
            if wave: net, atr = float(v[5]) - cost, float(v[7])
            else: net, atr = float(v[5]), float(v[10])
            if not (atr > 0): continue
            if 20110701 <= date <= 20241231: wf.append(net / atr)
            elif 20250101 <= date <= 20261023: ho.append(net / atr)
    ready[r['id']] = dict(mkt=mkt, sealed=r['sealed'] == '1', wf=stats(wf), ho=stats(ho))
sc = {r['id']: r for r in csv.DictReader(open('data/readiness/scorecard.csv'))}
print('4. READINESS SETUPS — recomputed from data/readiness/reports/*__full.wf_trades.csv (readiness.cpp statistic)')
print('   setup              mkt  WF n   WF t (scorecard)  holdout n  mean z   t     sealed')
for k, v in ready.items():
    print(f'   {k:<18} {v["mkt"]:<3} {v["wf"][0]:5d}  {v["wf"][2]:5.2f} ({float(sc[k]["t"]):5.2f})   {v["ho"][0]:5d}   {v["ho"][1]:+.3f}  {v["ho"][2]:5.2f}  {"sealed" if v["sealed"] else "seen"}')
print()

# The setups the question names. t = walk-forward OOS 2011-24 from the readiness files where they exist; others from the cited file.
# ATR ratio 2025-26 / 2019-24 (NQ, same trade file) — the path-direction holdout is reported in raw points, so its per-trade sd is
# the 2019-24 sd scaled by how much bigger NQ's ATR was in 2025-26.
_a = collections.defaultdict(list)
for r in csv.DictReader(open('data/readiness/reports/gap_or_retest__full.wf_trades.csv')):
    d = int(r['date']); _a['19' if 20190101 <= d <= 20241231 else '25' if d >= 20250101 else 'x'].append(float(r['atr']))
ATR_RATIO = (sum(_a['25']) / len(_a['25'])) / (sum(_a['19']) / len(_a['19']))
print(f'   NQ ATR 2025-26 / 2019-24 (gap_or_retest trade days) = {ATR_RATIO:.2f} — used to scale the path-direction holdout sd\n')
SD_GAP = 28.26 * math.sqrt(163) / 4.26 * ATR_RATIO; SD_MOM = 22.16 * math.sqrt(170) / 3.36 * ATR_RATIO
S = [  # name, t, source, holdout t, holdout source, sealed?, note
    ('gap_or_retest', ready['gap_or_retest']['wf'][2], 'readiness WF 2011-24', ready['gap_or_retest']['ho'][2], 'readiness 2025-26', True, ''),
    ('pd_gap_1000 (pdm_gap_confirm)', 4.26, 'prereg 2026-10-18_path_direction_map: confirm 2019-24 n 163 (pick 1 of 30 cells, t 2.46 in 2010-18)',
     18.4 / SD_GAP * math.sqrt(50), 'ESTIMATE: 50 trades +18.4/trade, sd = 2019-24 sd (84.7) x ATR ratio', True,
     'holdout called "not perfectly clean" (related gap retest seen on 2025+)'),
    ('pd_mom_1000 (pdm_mom_confirm)', 3.36, 'same prereg: confirm 2019-24 n 170',
     46.2 / SD_MOM * math.sqrt(53), 'ESTIMATE: 53 trades +46.2/trade, sd = 2019-24 sd (86.0) x ATR ratio', True,
     'shares ~half its days with pd_gap'),
    ('weak_day_long (VIX param)', ready['weak_day_long']['wf'][2], 'readiness WF 2011-24', ready['weak_day_long']['ho'][2], 'readiness 2025-26', False, ''),
    ('monday_long', ready['monday_long']['wf'][2], 'readiness WF 2011-24', ready['monday_long']['ho'][2], 'readiness 2025-26', True, ''),
    ('so_cascade', ready['so_cascade']['wf'][2], 'readiness WF 2011-24', ready['so_cascade']['ho'][2], 'readiness 2025-26', False, ''),
    ('es_cascade', ready['es_cascade']['wf'][2], 'readiness WF 2011-24', ready['es_cascade']['ho'][2], 'readiness 2025-26', False, ''),
    ('flag5_trend', ready['flag5_trend']['wf'][2], 'readiness WF 2011-24', ready['flag5_trend']['ho'][2], 'readiness 2025-26', True, ''),
    ('bdh_opt', ready['bdh_opt']['wf'][2], 'readiness WF 2011-24', ready['bdh_opt']['ho'][2], 'readiness 2025-26', True, ''),
    # VWAP book: no valid trade file exists. out/ny_e2e.txt is PRE-FIX (3x inflated, CHANGES.md 2026-10-30) — its "- 150 1" row is
    # mean/sd 0.095 per day over 1,615 days (t ~3.8) and must not be used. Corrected: +3.9 pts/session OOS 2015-26 (CHANGES.md); with the
    # pre-fix daily sd (~112 pts = 10.62 / 0.095) that is mean/sd ~0.035/session → t ~ 0.035 * sqrt(~2,900 sessions) ~ 1.9. Rough.
    ('VWAP trend book (ny_e2e)', 0.035 * math.sqrt(2900), 'ESTIMATE from CHANGES.md +3.9/session, sd from pre-fix out/ny_e2e.txt',
     None, 'no clean holdout: menu designed with all data visible', False, 'only forward paper is a clean test'),
]
K = len(S)
HO_LOOKS = 21   # one-look holdouts judged in this set: the 19 readiness setups + the 2 path-direction picks
print('5. CORRECTIONS (one-sided; Holm/BH rank among the M tests treating the unknown rest as weaker — generous to these setups)')
# BH and Holm need the full p-vector. Known p's: these setups + every edge_lab OOS t (correlated, mostly the same families).
# The other M - known are assumed to have p larger than every p listed (best case for the listed setups).
known = sorted([p_one(t) for t in ts] + [p_one(s[1]) for s in S if not any(abs(s[1] - t) < 1e-9 for t in ts)])
def holm_ok(p, m, a=0.05):
    j = len(known)                           # step-down: reject the sorted p's until the first q_i > a/(m-i)
    for i, q in enumerate(known):
        if q > a / (m - i): j = i; break
    return j > 0 and p <= known[j - 1]
def bh_ok(p, m, a=0.10):
    kmax = 0
    for i, q in enumerate(known, 1):
        if q <= i * a / m: kmax = i
    return kmax > 0 and p <= known[kmax - 1]
print(f'   known p-values used: {len(known)} (edge_lab OOS t of {len(ts)} ideas + the named setups)')
print(f'   {"setup":<30} {"t":>5} {"p":>9}  ' + '  '.join(f'{k[:4]}:Bon/Holm/BH10' for k in M) + '   holdout t  p_ho   ho-Bonf(21)  Stouffer t')
res = []
for name, t, src, tho, hsrc, sealed, note in S:
    p = p_one(t); cells = []
    for k, m in M.items():
        cells.append(f'{"Y" if p <= 0.05 / m else "n"}/{"Y" if holm_ok(p, m) else "n"}/{"Y" if bh_ok(p, m) else "n"}')
    if tho is None:
        ho_s, pho, hb, stou = '   -   ', '   -   ', '   -  ', '  -  '
    else:
        pho = p_one(tho); hb = 'Y' if (sealed and pho <= 0.05 / HO_LOOKS) else ('n' if sealed else 'seen')
        stou = (t + tho) / math.sqrt(2)
        ho_s, pho, stou = f'{tho:7.2f}', f'{pho:7.4f}', f'{stou:5.2f}'
    print(f'   {name:<30} {t:5.2f} {p:9.2e}  ' + '  '.join(f'{c:>14}' for c in cells) + f'   {ho_s}  {pho}  {hb:>10}   {stou}')
    res.append((name, t, p, tho, sealed))
print('   Bonferroni uses a/M; Holm at the top of the list is the same test; BH at q 10 %. Stouffer = equal-weight combination of the')
print('   in-sample-era t and the holdout t; compare it to the luck bar only if the holdout is sealed (else it is not independent).')
print()
print('6. FISHER COMBINATION — Bonferroni-adjusted WF p (x central M) and Bonferroni-adjusted holdout p (x 21 looks), sealed only')
for name, t, p, tho, sealed in res:
    if tho is None or not sealed: continue
    # the holdout alone, adjusted for 21 looks, is the cleaner test: printed as adj p_holdout
    pa = min(1.0, p * M['central']); pho = min(1.0, p_one(tho) * HO_LOOKS)
    x = -2 * (math.log(max(pa, 1e-300)) + math.log(max(pho, 1e-300)))
    pf = math.exp(-x / 2) * (1 + x / 2)            # chi-square, 4 df
    print(f'   {name:<30} adj p_WF {pa:7.3f}  adj p_holdout {pho:7.4f}  Fisher p {pf:7.4f}  -> {"survives 5 %" if pf < 0.05 else "does not survive"}')
print('\nCAVEATS: (1) "WF t" of the readiness setups is after walk-forward re-selection inside each idea (variant search partly paid),')
print('but the IDEAS were designed after looking at 2010-26 behaviour maps, so the program-level M still applies. (2) Holdout 2025-26')
print('was looked at by many related ideas (research/catalogue README "holdout overlap"); "sealed" means only that this spec was cut')
print('at 2024-12 before its first run. (3) Trades inside a setup overlap days with other setups (gap, cascade, path-direction share')
print('days), so the families are not independent: the effective number of distinct NY-open direction bets is ~1-2, not 9.')
