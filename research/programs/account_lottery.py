#!/usr/bin/env python3
"""account_lottery.py — research/preregistered/2026-11-24_account_lottery.md. Research only. → out/account_lottery.txt
Size ladder up to 1 NQ per leg on Lucid Flex 50K, read per evaluation bought (per ticket)."""
ROOT = '/home/theone/Desktop/rithmic_engine'
src = open(f'{ROOT}/research/programs/survivors_book.py').read()
exec(src.split("sd0 = book2(CUR)[0].std()")[0])
L[0] = 'account_lottery.py — each prop account as a lottery ticket (research/preregistered/2026-11-24_account_lottery.md)'
BOOKS = {'CURRENT 3 / weak 1 / cascade 3': CUR}
for q in (1, 3, 5, 10): BOOKS[f'FLAGS only {q}'] = {'flags': q}
for a, b, c in ((3, 1, 3), (6, 2, 6), (10, 3, 10), (10, 10, 10)): BOOKS[f'PAGE3 {a} / {b} / {c}'] = {'flags': a, 'm10': b, 'casc': c}
PER = {'2020-26': (20200101, 20261231), '2024-26': (20240101, 20261231)}
PM = {k: np.nonzero((idx >= lo) & (idx <= hi))[0] for k, (lo, hi) in PER.items()}
for fr in ('S', 'U'):
    say(f'== frame {fr} — one continuous path: tickets / yr · cash per ticket · NET per ticket · net / yr · payouts / yr · daily sd')
    for per in PER:
        pos = PM[per]; yrs = (pd.Timestamp(str(idx[pos[-1]])) - pd.Timestamp(str(idx[pos[0]]))).days / 365.25
        for nm, spec in BOOKS.items():
            cl, wo = book2(spec, fr); cash, fees, e, bl, pp = sim_lu(cl[pos].tolist(), wo[pos].tolist())
            say(f'  {per} {nm:32s} tickets {e / yrs:5.1f} · cash/ticket {cash / e:+7.0f} · net/ticket {(cash - fees) / e:+7.0f} · net/yr {(cash - fees) / yrs:+8.0f} · payouts {len(pp) / yrs:4.1f} · sd ${cl[pos].std():,.0f}')
        say()
say('== bootstrap, frame S, 2020-26, 300 resamples of 20-session blocks (same days for all books): 5 / 50 / 95 %')
pos = PM['2020-26']; rng_ = np.random.default_rng(20261124); nb = len(pos) // 20; yrs = len(pos) / 252.0
ARR = {nm: book2(spec) for nm, spec in BOOKS.items()}; NT = {nm: [] for nm in BOOKS}; NY = {nm: [] for nm in BOOKS}
for _ in range(300):
    st = rng_.integers(0, len(pos) - 20, nb); sl = np.concatenate([pos[s:s + 20] for s in st])
    for nm in BOOKS:
        cl, wo = ARR[nm]; cash, fees, e, bl, pp = sim_lu(cl[sl].tolist(), wo[sl].tolist()); NT[nm].append((cash - fees) / e); NY[nm].append((cash - fees) / yrs)
REF = 'PAGE3 3 / 1 / 3'; works = []
for nm in BOOKS:
    t = np.array(NT[nm]); y = np.array(NY[nm]); d = y - np.array(NY[REF]); p = np.percentile
    say(f'  {nm:32s} net/ticket {p(t, 5):+6.0f} {p(t, 50):+6.0f} {p(t, 95):+6.0f} | net/yr {p(y, 5):+8.0f} {p(y, 50):+8.0f} {p(y, 95):+8.0f} | net/yr minus {REF}: {p(d, 5):+8.0f} {p(d, 50):+8.0f} {p(d, 95):+8.0f}')
    if nm != REF and not nm.startswith('CURRENT') and np.median(t) > np.median(NT[REF]) and p(d, 5) > 0: works.append(nm)
say()
say('VERDICT: ' + ('LOTTERY WORKS for ' + ' · '.join(works) if works else 'the lottery does NOT work — no bigger size beats 3 / 1 / 3 per ticket with a net-per-year gain clear of noise'))
open(f'{OUT}/account_lottery.txt', 'w').write('\n'.join(L) + '\n')
