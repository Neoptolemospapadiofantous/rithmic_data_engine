#!/usr/bin/env python3
"""ts_feature_parity.py — 2026-11-02 (chain_gaps E1). Diff the live take/skip model's feature vector, as logged by the engine
(`[TREND …] take/skip features dir=… px=… name=value …`, one line per model evaluation, dated by the preceding `Session trade_date=` /
`Day rollover … → DATE` line), against edge_lab's `meta --page` features.csv for the same days, and compare the decisions.
usage: ts_feature_parity.py REPLAY_STDERR FEATURES_CSV TRADES_CSV [FROM_YYYYMMDD]"""
import sys, re, csv, math
err, fcsv, tcsv = sys.argv[1:4]; FROM = int(sys.argv[4]) if len(sys.argv) > 4 else 0
eng = []; date = None; pred = None
for ln in open(err):
    m = re.search(r'Day rollover \S+ → (\d{4}-\d{2}-\d{2})', ln) or re.search(r'Session trade_date=(\d{4}-\d{2}-\d{2})', ln)
    if m: date = int(m.group(1).replace('-', '')); continue
    m = re.search(r'take/skip model ([+-][\d.]+) R', ln)
    if m: pred = float(m.group(1)); continue
    m = re.search(r'take/skip features dir=(-?\d) px=([\d.]+) (.*)$', ln.strip())
    if m:
        f = {k: (float('nan') if v == 'nan' else float(v)) for k, v in (kv.split('=') for kv in m.group(3).split())}
        eng.append(dict(date=date, dir=int(m.group(1)), px=float(m.group(2)), pred=pred, f=f))
lab = {int(r['date']): r for r in csv.DictReader(open(fcsv)) if int(r['date']) >= FROM}
tr = {int(r['date']): r for r in csv.DictReader(open(tcsv)) if int(r['date']) >= FROM}
ed = {e['date']: e for e in eng if e['date'] and e['date'] >= FROM}
print(f'engine signals {len(ed)} days; edge_lab trades {len(lab)} days')
print('engine-only days:', sorted(set(ed) - set(lab)), ' edge_lab-only days:', sorted(set(lab) - set(ed)))
common = sorted(set(ed) & set(lab))
print(f'common days {len(common)}: direction agree {sum(1 for d in common if ed[d]["dir"] == int(lab[d]["dir"]))}/{len(common)}')
feats = list(eng[0]['f']) if eng else []
print(f"{'feature':10} {'n':>3} {'mean|Δ|':>8} {'max|Δ|':>8} {'nan eng/lab':>11}  worst day")
for k in feats:
    ds = []; ne = nl = 0
    for d in common:
        a = ed[d]['f'].get(k, float('nan')); b = float(lab[d][k]) if lab[d].get(k) not in (None, '', 'nan') else float('nan')
        ne += math.isnan(a); nl += math.isnan(b)
        if not math.isnan(a) and not math.isnan(b): ds.append((abs(a - b), d, a, b))
    if ds:
        w = max(ds); print(f"{k:10} {len(ds):3d} {sum(x[0] for x in ds) / len(ds):8.4f} {w[0]:8.4f} {ne:5d}/{nl:<5d}  {w[1]} eng {w[2]:.4f} lab {w[3]:.4f}")
    else: print(f"{k:10}   0        —        — {ne:5d}/{nl:<5d}")
agree = 0
print('\nper common day:')
for d in common:
    e = ed[d]; t = tr.get(d); lp = float(t['pred_gbm']) if t else float('nan'); lt = t['take'] if t else '?'
    et = '1' if e['pred'] > 0 else '0'; agree += (et == lt)
    print(f"  {d} dir eng {e['dir']:+d} lab {int(lab[d]['dir']):+d}  px {e['px']:.2f}  pred eng {e['pred']:+.3f} lab {lp:+.3f}  take eng {et} lab {lt}")
print(f'decision agreement {agree}/{len(common)}')
