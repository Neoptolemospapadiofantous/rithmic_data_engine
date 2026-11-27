#!/usr/bin/env python3
"""m10_human_noise.py — research/preregistered/2026-11-11_m10_human_noise.md. Read-only research.
The validated 10:00 momentum $300 / 30-pt plan with human-like randomness injected (late entry, worse price, early exit, stop by feel,
skipped days, off-plan trades). → out/m10_human_noise.txt"""
import sys, numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/m10_human_noise.txt'
TGT, STOP, RUNS = 15.25, 30.0, 500
L = []
def say(s=''): L.append(s); print(s, flush=True)


def one(d, s, rng, delay=0, px=0.0, early=(1.0, 1.0), sfeel=(1.0, 1.0)):
    em = 30 + (int(rng.integers(0, delay + 1)) if delay else 0)
    tg = TGT * rng.uniform(*early); sp = STOP * rng.uniform(*sfeel)
    slip = rng.uniform(0, px) / 0.25 if px else 0.0                # adverse ticks on entry only
    mm = d['mm']; k = np.flatnonzero(mm == em)
    if len(k) == 0: return None
    # entry slippage: shift the fill, keep exits relative to the intended (signal) price levels → the cost of a worse fill
    r = V.trade(d, s, tg, sp, entry_m=em)
    return None if r is None else r - slip * 0.25 * 20


def main():
    NQ = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ')
    sd = [(d, V.side(d)) for d in NQ if 20200101 <= d['day'] <= 20261231]
    SIG = [(d, s) for d, (s, _) in sd if s]; NON = [d for d, (s, _) in sd if not s]
    yrs = len(set(d['day'] // 10000 for d, _ in sd)) - 0.15            # 2026 is ~85 % of a year
    exact = [V.trade(d, s, TGT, STOP) for d, s in SIG]; ex = np.array([x for x in exact if x is not None])
    say(f'10:00 momentum $300 / 30 pts, 1 NQ, 2020-26: {len(SIG)} signal days, {len(NON)} other days. EXACT plan: '
        f'{ex.sum() / yrs:+,.0f} $/yr, winning days {100 * (ex > 0).mean():.0f} %')
    say('cell                                   median $/yr   5th..95th pct $/yr     versions > 0   winning days')

    def run(name, delay=0, px=0.0, early=(1, 1), sfeel=(1, 1), skip=0.0, off=0.0, seed=1):
        rng = np.random.default_rng(seed); tot = []; wins = []
        for _ in range(RUNS):
            v = []
            for d, s in SIG:
                if skip and rng.random() < skip: continue
                x = one(d, s, rng, delay, px, early, sfeel)
                if x is not None: v.append(x)
            if off:
                for d in NON:
                    if rng.random() < off:
                        x = one(d, int(rng.choice([1, -1])), rng, delay, px, early, sfeel)
                        if x is not None: v.append(x)
            v = np.array(v); tot.append(v.sum() / yrs); wins.append(100 * (v > 0).mean())
        t = np.array(tot)
        say(f'{name:38s} {np.median(t):+10,.0f}   {np.percentile(t, 5):+8,.0f} .. {np.percentile(t, 95):+8,.0f}      '
            f'{100 * (t > 0).mean():5.1f} %       {np.median(wins):4.0f} %')
        return np.median(t), (t > 0).mean()

    for dl in (1, 2, 3, 5): run(f'N1 enter 0-{dl} min late', delay=dl)
    for p in (1, 2, 4): run(f'N2 entry 0-{p} pts worse', px=p)
    for e in ((0.5, 1.0), (0.7, 1.0)): run(f'N3 take profit at {int(e[0] * 100)}-100 % of $300', early=e)
    for f in ((0.7, 1.3), (0.5, 1.5)): run(f'N4 stop × {f[0]}-{f[1]}', sfeel=f)
    for sk in (0.1, 0.2, 0.3): run(f'N5 skip {int(sk * 100)} % of signal days', skip=sk)
    for of in (0.1, 0.2, 0.3): run(f'N6 off-plan trade on {int(of * 100)} % of other days', off=of)
    say('combined:')
    run('REALISTIC (all noises, mid levels)', delay=2, px=2, early=(0.7, 1), sfeel=(0.7, 1.3), skip=0.1, off=0.1)
    run('CONTAINED (≤1 min late, no off-plan)', delay=1, px=2, early=(0.7, 1), sfeel=(0.7, 1.3), skip=0.1, off=0.0)
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
