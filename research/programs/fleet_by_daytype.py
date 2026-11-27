import sys, collections, math
D = collections.defaultdict(dict)      # (dim,cell) -> strat -> {per: (ndays, ntr, sum, sumsq)}
for ln in open(sys.argv[1]):
    p = ln.rstrip("\n").split("|")
    if len(p) != 8: continue
    s, per, dim, cell, nd, nt, sm, sq = p
    D[(dim, cell)].setdefault(s, {})[int(per)] = (int(nd), int(nt), float(sm), float(sq))
def rank(xs):
    o = sorted(range(len(xs)), key=lambda i: xs[i]); r = [0] * len(xs)
    for k, i in enumerate(o): r[i] = k
    return r
def spearman(a, b):
    ra, rb = rank(a), rank(b); n = len(a); ma = (n - 1) / 2
    num = sum((x - ma) * (y - ma) for x, y in zip(ra, rb)); den = sum((x - ma) ** 2 for x in ra)
    return num / den if den else 0
MIN = 40
out = []
def P(s=""): out.append(s); print(s)
P("FLEET BY DAY TYPE — hist_trades, NQ RTH entries, net $ per MNQ per trade. Period 1 = nq_bars 2021-01 → 2023-02, period 2 = nq_hist 2024-03 → 2026-10.")
P(f"Only strategies with >= {MIN} trades in the cell in BOTH periods. 'top 10%' = the best tenth by period-1 result in that cell, read in period 2.\n")
P(f"{'day type':<38}{'strats':>7} | {'avg $/trade':>12}{'':>9} | {'% of strategies > 0':>20} | {'rank corr':>9} | {'top 10% of P1, in P2':>22}")
P(f"{'':<38}{'':>7} | {'P1':>10}{'P2':>10} | {'P1':>10}{'P2':>10} | {'P1→P2':>9} | {'$/trade':>10}{'% > 0':>8}{'P1 was':>9}")
keep = {}
for key in sorted(D, key=lambda k: (k[0] != 'all', k)):
    rows = [(s, v[1][2] / v[1][1], v[2][2] / v[2][1]) for s, v in D[key].items() if 1 in v and 2 in v and v[1][1] >= MIN and v[2][1] >= MIN]
    if len(rows) < 200: continue
    a = [r[1] for r in rows]; b = [r[2] for r in rows]; n = len(rows)
    top = sorted(rows, key=lambda r: -r[1])[: max(1, n // 10)]
    keep[key] = {r[0]: (r[1], r[2]) for r in rows}
    P(f"{key[0] + ': ' + key[1]:<38}{n:>7} | {sum(a)/n:>10.2f}{sum(b)/n:>10.2f} | {100*sum(x>0 for x in a)/n:>9.0f}%{100*sum(x>0 for x in b)/n:>9.0f}% | {spearman(a,b):>+9.2f} | {sum(r[2] for r in top)/len(top):>10.2f}{100*sum(r[2]>0 for r in top)/len(top):>7.0f}%{sum(r[1] for r in top)/len(top):>9.2f}")
P("\nDOES KNOWING THE DAY TYPE ADD ANYTHING? For each strategy: its result inside the cell minus its own result on all days (the 'lift').")
P("If day type mattered for strategy choice, the lift would repeat: strategies that gained from a cell in period 1 would gain again in period 2.")
P(f"{'day type':<38}{'strats':>7} | {'avg lift P1':>11}{'avg lift P2':>12} | {'rank corr of lift':>18} | {'top 10% lift in P1 → lift in P2':>32}")
allk = keep.get(('all', 'all'), {})
for key in sorted(keep):
    if key[0] == 'all': continue
    rows = [(s, v[0] - allk[s][0], v[1] - allk[s][1]) for s, v in keep[key].items() if s in allk]
    if len(rows) < 200: continue
    a = [r[1] for r in rows]; b = [r[2] for r in rows]; n = len(rows); top = sorted(rows, key=lambda r: -r[1])[: n // 10]
    P(f"{key[0] + ': ' + key[1]:<38}{n:>7} | {sum(a)/n:>+11.2f}{sum(b)/n:>+12.2f} | {spearman(a,b):>+18.2f} | {sum(r[2] for r in top)/len(top):>+20.2f}  ({100*sum(r[2]>0 for r in top)/len(top):.0f}% > 0)")
open(sys.argv[2], "w").write("\n".join(out) + "\n")
