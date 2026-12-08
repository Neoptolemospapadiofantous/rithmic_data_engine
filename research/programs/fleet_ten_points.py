#!/usr/bin/env python3
"""fleet_ten_points.py — research/preregistered/2026-12-08_fleet_ten_points.md. Read-only (one TEMP table in its own session).
Every fleet entry 2021-26 scored on +10 before −10 from the next minute's open. → out/fleet_ten_points.txt"""
import os, subprocess, io, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/fleet_ten_points.txt'; SCR = os.environ.get('SCR', '/tmp/claude-1000/s/146014398093/scratchpad'); LN = []
def say(s=''): print(s, flush=True); LN.append(s)
T = 10.0; K = 240; BE0, BE4 = 53.75, 61.25
A = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3], names=['ep', 'o', 'h', 'l']); A = A[A.ep >= 1609459200 - 86400].sort_values('ep').reset_index(drop=True)
O, H, L = A.o.values, A.h.values, A.l.values; n = len(A); lg = np.zeros(n, np.int8); sh = np.zeros(n, np.int8)
for k in range(K):
    hh = np.concatenate([H[k:], np.full(k, np.nan)]); ll = np.concatenate([L[k:], np.full(k, np.nan)])
    up = hh >= O + T; dn = ll <= O - T
    u = lg == 0; lg[u & dn] = -1; lg[u & up & ~dn] = 1                    # long: the stop first when both in one bar
    u = sh == 0; sh[u & up] = -1; sh[u & dn & ~up] = 1
say('# Every fleet signal scored on +10 before −10 — research/preregistered/2026-12-08_fleet_ten_points.md')
say(f'minutes scored {n:,} · every minute LONG: win {100*(lg==1).sum()/(lg!=0).sum():.1f}% of resolved · every minute SHORT: {100*(sh==1).sum()/(sh!=0).sum():.1f}% (the base rate)')
oc = f'{SCR}/fleet10_oc.csv'; pd.DataFrame({'m': A.ep.values // 60, 'l': lg, 's': sh}).to_csv(oc, index=False, header=False)
sql = f"""
set statement_timeout='900s'; set work_mem='512MB';
create temp table oc(m bigint primary key, l smallint, s smallint);
\\copy oc from '{oc}' csv
create temp table sc as select h.strategy_id, h.account_label lab, extract(hour from (h.entry_time at time zone 'America/New_York'))::int hr,
  (h.entry_time at time zone 'America/New_York')::date d, case when h.direction='LONG' then o.l else o.s end r
  from hist_trades h join oc o on o.m = floor(extract(epoch from (h.entry_time at time zone 'America/New_York'))/60)::bigint + 1
  where h.account_label in ('nq_bars','nq_hist');
\\copy (select strategy_id, lab, count(*) n, sum((r=1)::int) w, sum((r=-1)::int) l, count(distinct d) days from sc group by 1,2) to '{SCR}/fleet10_ids.csv' csv header
\\copy (select lab, hr, count(*) n, sum((r=1)::int) w, sum((r=-1)::int) l from sc group by 1,2) to '{SCR}/fleet10_hr.csv' csv header
\\copy (select strategy_id, coalesce(nullif(mode,''), params_json->>'mode', engine) fam from paper_strategies where account_label in ('tradeify','staging','nq_hist','nq_bars')) to '{SCR}/fleet10_fam.csv' csv header
"""
env = dict(os.environ); r = subprocess.run(['psql', '-X', '-q', '-h', 'localhost', '-U', 'rithmic_user', '-d', 'rithmic', '-v', 'ON_ERROR_STOP=1'], input=sql, text=True, capture_output=True, env=env)
if r.returncode: say('psql failed: ' + r.stderr[-600:]); open(OUT, 'w').write('\n'.join(LN) + '\n'); raise SystemExit(1)
os.remove(oc)
I = pd.read_csv(f'{SCR}/fleet10_ids.csv'); I['res'] = I.w + I.l; I['win'] = 100 * I.w / I.res.clip(lower=1); I['perday'] = I.n / I.days.clip(lower=1)
tr = I[I.lab == 'nq_bars'].set_index('strategy_id'); te = I[I.lab == 'nq_hist'].set_index('strategy_id'); J = tr.join(te, lsuffix='_tr', rsuffix='_te', how='inner')
say(f'entries scored: 2021-23 {int(tr.n.sum()):,} over {len(tr):,} ids · 2024-26 {int(te.n.sum()):,} over {len(te):,} ids · unresolved after {K} minutes: {100*(1-(I.res.sum()/I.n.sum())):.1f}%')
say(f'ALL entries together: 2021-23 win {100*tr.w.sum()/tr.res.sum():.1f}% · 2024-26 win {100*te.w.sum()/te.res.sum():.1f}% · break-even {BE0}% ideal, {BE4}% at the fills the bot pays')
E_ = J[(J.res_tr >= 300) & (J.res_te >= 300)].copy()
say(f'\n## Ids with ≥ 300 resolved entries in both periods: {len(E_):,}')
for lab, c in (('2021-23', 'win_tr'), ('2024-26', 'win_te')):
    q = E_[c].quantile([0.05, 0.25, 0.5, 0.75, 0.95, 1.0]).values
    say(f'  {lab} win share: 5% {q[0]:.1f} · 25% {q[1]:.1f} · median {q[2]:.1f} · 75% {q[3]:.1f} · 95% {q[4]:.1f} · best {q[5]:.1f} · at or above {BE0}%: {100*(E_[c]>=BE0).mean():.1f}% of ids · at or above {BE4}%: {100*(E_[c]>=BE4).mean():.2f}% ({int((E_[c]>=BE4).sum())})')
say(f'  does 2021-23 predict 2024-26? rank correlation {E_.win_tr.corr(E_.win_te, method="spearman"):+.2f}')
top = E_.sort_values('win_tr', ascending=False).head(10)
say('\n## The 10 best on 2021-23 (chosen without 2024-26), and what they did afterwards')
for sid, r_ in top.iterrows(): say(f'  {sid[:46]:<46} | 2021-23 win {r_.win_tr:5.1f}% n {int(r_.res_tr):5d} | 2024-26 win {r_.win_te:5.1f}% n {int(r_.res_te):5d} · {r_.perday_te:.1f} a day on {int(r_.days_te)} days · net at our fills {(r_.win_te/100*20-10-2.25):+.2f} pts')
F = pd.read_csv(f'{SCR}/fleet10_fam.csv').drop_duplicates('strategy_id').set_index('strategy_id'); E_['fam'] = F.fam.reindex(E_.index).fillna('?')
G = E_.groupby('fam').agg(ids=('win_te', 'size'), w_tr=('w_tr', 'sum'), r_tr=('res_tr', 'sum'), w_te=('w_te', 'sum'), r_te=('res_te', 'sum')); G['tr'] = 100 * G.w_tr / G.r_tr; G['te'] = 100 * G.w_te / G.r_te
say('\n## By strategy family (all entries of the family), best 12 on 2024-26')
for f, r_ in G[G.ids >= 5].sort_values('te', ascending=False).head(12).iterrows(): say(f'  {f:<22} ids {int(r_.ids):4d} · 2021-23 {r_.tr:5.1f}% · 2024-26 {r_.te:5.1f}% ({int(r_.r_te):,} entries)')
Hh = pd.read_csv(f'{SCR}/fleet10_hr.csv'); Hh['win'] = 100 * Hh.w / (Hh.w + Hh.l)
say('\n## By entry hour (New York), all entries'); P_ = Hh.pivot(index='hr', columns='lab', values='win')
say('  ' + ' · '.join(f'{int(h):02d}h {P_.loc[h].get("nq_bars", float("nan")):.0f}/{P_.loc[h].get("nq_hist", float("nan")):.0f}' for h in P_.index) + '   (2021-23 / 2024-26)')
say('\n## HINDSIGHT, not usable: the 5 best ids on 2024-26')
for sid, r_ in E_.sort_values('win_te', ascending=False).head(5).iterrows(): say(f'  {sid[:46]:<46} | 2024-26 win {r_.win_te:5.1f}% n {int(r_.res_te)} | 2021-23 win {r_.win_tr:5.1f}%')
ok = len(top) > 0 and top.win_te.iloc[0] >= BE4 and (top.win_te >= BE4).sum() >= 5
say(f'\ntop 2021-23 id on 2024-26: {top.win_te.iloc[0]:.1f}% · of the top 10, at or above {BE4}% on 2024-26: {int((top.win_te >= BE4).sum())}')
say(f'\nVERDICT: {"PASS" if ok else "FAIL"} — a fleet signal that reaches +10 before −10 often enough to pay, chosen on 2021-23 and judged on 2024-26')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
