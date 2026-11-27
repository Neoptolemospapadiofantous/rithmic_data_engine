import csv, sys, collections
days = collections.OrderedDict()
for r in csv.reader(open(sys.argv[1])):
    if len(r) < 6: continue
    days.setdefault(r[0], []).append((int(float(r[1])), float(r[2]), float(r[3]), float(r[4]), float(r[5])))
rng, D = [], []
for d, b in days.items():
    if len(b) < 330: continue
    o, c = b[0][1], b[-1][4]; h = max(x[2] for x in b); l = min(x[3] for x in b)
    A = sum(rng[-14:]) / 14 if len(rng) >= 14 else None; rng.append(h - l)
    if A: D.append((d, b, o, c, A))
def era(d): return 0 if d < "2019" else 1 if d < "2023" else 2
print(f"{len(D)} sessions. 'right' = the day closes on that side of the OPEN. 'left' = move from that minute to the close, in the signal's direction (ATR; 1 ATR ~ a normal day's range).")
print(f"{'read at':<8}{'all days: right':>16}{'left':>8} | {'straight only: share':>21}{'right':>8}{'left':>8}{'left pts@470':>13}  eras(left)")
for T, nm in ((575,"09:35"),(580,"09:40"),(585,"09:45"),(590,"09:50"),(600,"10:00"),(615,"10:15"),(630,"10:30"),(660,"11:00"),(720,"12:00")):
    allr, alll, sr, sl, se = [], [], [], [], [[],[],[]]
    for d, b, o, c, A in D:
        pre = [x for x in b if x[0] < T]
        if not pre: continue
        p = pre[-1][4]
        if p == o: continue
        s = 1 if p > o else -1; r1 = max(x[2] for x in pre) - min(x[3] for x in pre)
        allr.append(s * (c - o) > 0); alll.append(s * (c - p) / A)
        st = abs(p - o) / r1 if r1 else 0; need = 0.25 * min(1, ((T - 570) / 60) ** 0.5)
        if st >= 0.55 and abs(p - o) / A >= need:
            sr.append(s * (c - o) > 0); sl.append(s * (c - p) / A); se[era(d)].append(s * (c - p) / A)
    m = lambda x: sum(x) / len(x) if x else 0
    print(f"{nm:<8}{100*m(allr):>15.1f}%{m(alll):>+8.3f} | {100*len(sr)/len(allr):>20.1f}%{100*m(sr):>7.1f}%{m(sl):>+8.3f}{m(sl)*470:>+13.1f}  " + " ".join(f"{m(e):+.3f}" for e in se))
