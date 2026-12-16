import csv, json, datetime as dtm, numpy as np
R = '/home/theone/Desktop/rithmic_engine'; S = '/tmp/claude-1000/s/241522469300/scratchpad'
A = np.loadtxt('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4)); EP = A[:, 0].astype(np.int64)
def eday(d): return (dtm.date(d // 10000, d // 100 % 100, d % 100) - dtm.date(1970, 1, 1)).days
T = {}
for src, path in (('backtest', f'{S}/m10_backtest_trades.csv'), ('sidelook', f'{R}/data/m10_path_forward/backfill/trades.csv'), ('forward', f'{R}/data/m10_path_forward/trades.csv')):
    for r in csv.DictReader(open(path)):
        d = int(r['date']); rec = T.setdefault(d, dict(d=d, src=src, bh=float(r['box_high']), bl=float(r['box_low']), gap=r['gap'], side='long' if r['gap'] == 'up' else 'short', path=float(r['path']), t={}))
        rec['t'][('M' if r['kind'] == 'MARKET' else 'B') + r['bracket']] = dict(et=r['entry_time'], e=float(r['entry']), xt=r['exit_time'], x=float(r['exit']), why=r['exit_reason'], pts=float(r['points_net']))
out = []
for d in sorted(T):
    rec = T[d]; ed = eday(d); a = int(np.searchsorted(EP, ed * 86400 + 34200)); b = int(np.searchsorted(EP, ed * 86400 + 43200)); bars = A[a:b]
    if len(bars) < 100: print('no bars', d); continue
    base = float(min(bars[:, 3].min(), rec['bl'])); rec['base'] = base; rec['m'] = [int((e % 86400) // 60 - 570) for e in bars[:, 0]]
    rec['b'] = [int(round((v - base) * 4)) for row in bars[:, 1:5] for v in row]; out.append(rec)
open(f'{S}/m10page/trades.json', 'w').write('[\n' + ',\n'.join(json.dumps(r, separators=(',', ':')) for r in out) + '\n]\n')
import collections; print(len(out), collections.Counter(r['src'] for r in out))
