"""T1 - overnight fade entered with a resting limit, against the same signals entered at market.
Pre-registered: research/preregistered/2026-12-08_night_five.md (T1). Output out/night_limit_fade.txt. Read-only."""
import numpy as np
from night_common import load_nq, sessions, summarize, Out, COST, SLIP_SIDE, STOP_EXTRA

TICK = 0.25
WINDOWS = {'Asia 19:00-02:00': (60, 480), 'London 03:00-08:00': (540, 840)}
KS = (1.5, 2.0); MAXT = 3


def run_session(o, h, l, c, v, m, w0, w1, k, limit):
    """Trades of one session in one window. Returns list of (net, exit kind, filled-then-stopped flag)."""
    tp = (h + l + c) / 3.0
    cv = np.cumsum(v); ok = cv > 0
    vw = np.where(ok, np.cumsum(tp * v) / np.where(ok, cv, 1), np.nan)
    var = np.where(ok, np.cumsum(tp * tp * v) / np.where(ok, cv, 1) - vw * vw, np.nan)
    sd = np.sqrt(np.clip(var, 0, None))
    out = []; i = 0; n = len(c); taken = 0
    idx = np.flatnonzero((m >= w0) & (m < w1))
    if len(idx) < 3: return out
    last = idx[-1]; i = idx[0]
    while i < last and taken < MAXT:
        j = i + 1
        if m[i] < 60 or not (sd[i] > 0) or m[j] - m[i] > 5:
            i += 1; continue
        lb = np.floor((vw[i] - k * sd[i]) / TICK) * TICK; ls = np.ceil((vw[i] + k * sd[i]) / TICK) * TICK
        side = 0; entry = 0.0
        if limit:
            buy = l[j] <= lb - TICK; sell = h[j] >= ls + TICK
            if buy and not sell: side, entry = 1, min(lb, o[j])
            elif sell and not buy: side, entry = -1, max(ls, o[j])
        else:
            if c[i] <= lb: side, entry = 1, o[j]
            elif c[i] >= ls: side, entry = -1, o[j]
        if side == 0:
            i += 1; continue
        target = vw[i]; stop = entry - side * sd[i]
        if side * (target - entry) <= 0:          # already through the mean: no trade
            i += 1; continue
        x = j; kind = None; px = 0.0
        while True:
            # stop first, also inside the fill bar (after the fill the bar may have gone on)
            if (side > 0 and l[x] <= stop) or (side < 0 and h[x] >= stop):
                px = (min(stop, o[x]) if side > 0 else max(stop, o[x])) if x > j else stop
                kind = 'stop'; break
            if x > j and ((side > 0 and h[x] >= target + TICK) or (side < 0 and l[x] <= target - TICK)):
                px = (max(target, o[x]) if side > 0 else min(target, o[x])); kind = 'target'; break
            if x >= last:
                px = c[x]; kind = 'time'; break
            x += 1
        cost = COST + (0.0 if limit else SLIP_SIDE) + (0.0 if kind == 'target' else SLIP_SIDE) + (STOP_EXTRA if kind == 'stop' else 0.0)
        out.append((side * (px - entry) - cost, kind))
        taken += 1; i = x + 1
    return out


def main():
    b = load_nq(); g = sessions(b); O = Out('night_limit_fade.txt'); say = O.say
    A = {k: b[k].to_numpy(float) for k in 'ohlcv'}; M = b.m.to_numpy()
    say('T1 - overnight fade with a resting limit vs the same signals at market (NQ 1m, points per trade after cost)')
    say(f'sessions {len(g)}, {g.day.iloc[0]} -> {g.day.iloc[-1]}'); say()
    npass = 0; nread = 0
    for wname, (w0, w1) in WINDOWS.items():
        for k in KS:
            lim, mkt, kinds = [], [], {'stop': 0, 'target': 0, 'time': 0}
            for sid, r in g.iterrows():
                s, e = int(r.start), int(r.end)
                args = (A['o'][s:e], A['h'][s:e], A['l'][s:e], A['c'][s:e], A['v'][s:e], M[s:e], w0, w1, k)
                for net, kind in run_session(*args, True): lim.append((r.day, net)); kinds[kind] += 1
                for net, kind in run_session(*args, False): mkt.append((r.day, net))
            ok, _ = summarize(f'{wname} k {k} LIMIT', lim, mkt, 60, say); npass += ok; nread += 1
            tot = max(1, sum(kinds.values()))
            say(f'    exits of the limit version: target {100 * kinds["target"] / tot:.0f}%  stop {100 * kinds["stop"] / tot:.0f}%  time {100 * kinds["time"] / tot:.0f}% | '
                f'market version: n {len(mkt)}, mean {np.mean([x[1] for x in mkt]) if mkt else float("nan"):+.2f} pts')
    say()
    O.close(npass, nread, 'overnight VWAP-SD fade entered with a resting limit (control = the same signals at market)')


if __name__ == '__main__':
    main()
