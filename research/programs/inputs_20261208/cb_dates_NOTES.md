# cb_dates.csv — notes

Built 2026-12-08. Central-bank policy ANNOUNCEMENT dates, 2010-07-01 through 2026-12-08, meetings already held only.
475 rows: ECB 150, BOE 158, BOJ 167. Dates are each bank's local calendar date. Every date was read from the
bank's own pages listed below; none was filled from memory or by pattern. No Wikipedia cross-check was done
(the official sources covered every year).

## Sources

**ECB** — the official "Monetary policy decisions" list, one include file per year (the page
`https://www.ecb.europa.eu/press/govcdec/mopo/html/index.en.html` loads them):
`https://www.ecb.europa.eu/press/govcdec/mopo/<YEAR>/html/index_include.en.html` for 2010 … 2026.
Rule used: every entry titled exactly "Monetary policy decisions" (the date in the release's file name was
checked against the listed date), plus the one unscheduled entry described below.

**BOE**
- MPC voting history spreadsheet, sheet "Bank Rate Decisions" (all dates 1997 → 2026-11-05):
  `https://www.bankofengland.co.uk/-/media/boe/files/monetary-policy-summary-and-minutes/mpcvoting.xlsx`
- Cross-check for 2010-07 … 2015-07 (all 61 months): the "Published on" date of each decision news release,
  `https://www.bankofengland.co.uk/news/<YEAR>/<month>/mpc-<month>-<YEAR>`. 55 matched the spreadsheet; 6 did not
  (see "BOE corrections").
- Spot checks after July 2015 (publish date = spreadsheet date in every case): Aug 2015, Aug 2016, Dec 2018,
  19 and 26 Mar 2020, Sep 2022, Sep 2026, Nov 2026 pages under
  `https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/…`; 11 Mar 2020:
  `https://www.bankofengland.co.uk/news/2020/march/boe-measures-to-respond-to-the-economic-shock-from-covid-19`.
- 2026 schedule (next announcement 17 December 2026, so none is missing before today):
  `https://www.bankofengland.co.uk/monetary-policy/upcoming-mpc-dates`

**BOJ**
- 2010 … 2025: `https://www.boj.or.jp/en/mopo/mpmsche_minu/past.htm`
- 2026: `https://www.boj.or.jp/en/mopo/mpmsche_minu/index.htm` (next meeting 17–18 December 2026)
- Rule used: the date in each meeting's policy-statement link (`…/mpmdeci/mpr_<YEAR>/kYYMMDD….pdf` or
  `state_<YEAR>`), which is the last day of the meeting in every row of the table.
- Unscheduled / changed meetings: the meeting minutes,
  `https://www.boj.or.jp/en/mopo/mpmsche_minu/minu_<YEAR>/gYYMMDD.pdf`.

## Count per bank per calendar year

| year | ECB | BOE | BOJ |
|---|---|---|---|
| 2010 (from 1 July) | 6 | 6 | 8 |
| 2011 | 12 | 12 | 15 |
| 2012 | 12 | 12 | 14 |
| 2013 | 12 | 12 | 14 |
| 2014 | 12 | 12 | 14 |
| 2015 | 8 | 12 | 14 |
| 2016 | 8 | 11 | 8 |
| 2017 | 8 | 8 | 8 |
| 2018 | 8 | 8 | 8 |
| 2019 | 8 | 8 | 8 |
| 2020 | 9 | 10 | 9 |
| 2021 | 8 | 8 | 8 |
| 2022 | 8 | 8 | 8 |
| 2023 | 8 | 8 | 8 |
| 2024 | 8 | 8 | 8 |
| 2025 | 8 | 8 | 8 |
| 2026 (to 8 Dec) | 7 | 7 | 7 |
| total | 150 | 158 | 167 |

The counts match the expected pattern. Differences explained: BOE 2016 = 11 (the move from 12 to 8 a year:
no October meeting); 2020 has the unscheduled dates below; 2026 lacks each bank's December meeting
(ECB and BOE 17 Dec, BOJ 18 Dec — still in the future).

## Unscheduled / emergency dates (they ARE in the CSV)

**ECB**
- 2020-03-18 (Wed) — unscheduled: "ECB announces €750 billion Pandemic Emergency Purchase Programme (PEPP)".
  It is listed in the official monetary policy decisions list for 2020 but NOT under the title "Monetary policy
  decisions"; it is the only row included on a different title. The release came out late in the evening
  European time, so the first full market session after it is 2020-03-19. Drop the row if you want only
  regular meetings.

**BOE**
- 2020-03-11 (Wed) — unscheduled: special meeting ending 10 March, cut to 0.25 % announced 11 March.
- 2020-03-19 (Thu) — unscheduled: special meeting, cut to 0.1 % and £200bn of purchases.
  (2020-03-26 is the regular March meeting.)

**BOJ** (the minutes call these "unscheduled Monetary Policy Meeting")
- 2010-08-30 (Mon) — unscheduled.
- 2011-11-30 (Wed) — unscheduled (coordinated central bank action on dollar funding).
- 2020-05-22 (Fri) — unscheduled.
- 2020-03-16 (Mon) — scheduled meeting brought forward from 18–19 March (minutes say so); treat as emergency.

## Scheduled meetings whose date differs from the usual pattern (not emergencies)

- ECB on a Wednesday: 2012-04-04, 2012-06-06, 2013-10-02, 2015-04-15, 2015-06-03, 2019-04-10 (as listed by the ECB).
- BOE 2015-05-11 (Mon): meeting 7–8 May, release published 11 May.
- BOJ meetings shortened to one day on the day: 2011-03-14 and 2011-08-04 (minutes: "originally scheduled to be
  held over two days"), 2020-04-27 (minutes record a change in schedule). Other one-day BOJ meetings
  (late April / late October 2010–2015) are in the official table as one-day meetings and their minutes do not
  contain the word "unscheduled".

## BOE corrections to the spreadsheet

For six meetings the voting spreadsheet carries the day the meeting ENDED, not the announcement day. The CSV
uses the publish date of the Bank's own decision release:

| spreadsheet | CSV (release published) |
|---|---|
| 2013-10-09 | 2013-10-10 |
| 2014-04-09 | 2014-04-10 |
| 2014-10-08 | 2014-10-09 |
| 2015-05-08 | 2015-05-11 |
| 2015-06-03 | 2015-06-04 |
| 2015-07-08 | 2015-07-09 |

## Not confirmed / limits

- No year is missing or partly filled for any bank.
- BOE after July 2015: dates come from the spreadsheet with 10 spot checks against release pages, not a check
  of every meeting. All are Thursdays except 2020-03-11.
- Only formal decision announcements on the lists above are included. Policy news released outside them is
  NOT in the file and was not searched for — for example ECB statements between meetings (bond-purchase
  announcements in 2011 and the ad hoc Governing Council meeting of June 2022), the Bank of England's gilt-market
  operation of September 2022 (not an MPC decision), and Bank of Japan operational notices. Those examples are
  from general knowledge, not verified here.
- The file has dates only, no times. Announcement times differ by bank and era (Tokyo midday for BOJ, London
  noon / 07:00 for BOE, Frankfurt early afternoon for ECB), which matters when mapping to a US session.
