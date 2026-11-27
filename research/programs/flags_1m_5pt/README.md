# flags_1m_5pt (2026-11-09) — research/preregistered/2026-11-09_flags_1m_5pt.md
1. Export per NY day (every day with collector NQ ticks): days/<date>.json = {date, m1 (09:30-16:00 /api/chart pg bars), pre (18:00 prior
   session → 09:30), cx (/api/flags/context)} and days/<date>.ticks = epoch,price (ticks, symbol NQ, 09:30-16:01). Done from the bot
   backend's own functions (ui.routers.chart.get_chart_data, ui.routers.flags.flags_context) in a one-off python session.
2. `npx tsc bot/frontend/src/lib/flags.ts bot/frontend/src/lib/session.ts --outDir . --module commonjs --target es2022` then
   `node days.js` → days/<date>.flags.json (the page's findFlags, all-flags tier on, 1m chart, registered ≤ 10:30).
3. `python3 sim_days.py` → tick-path results, cost 0.25 pt + 1-tick slippage on entries and stop exits.
