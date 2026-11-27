# Is the Noise Area strategy anything the book does not already have? (pre-registered 2026-11-11, after noise_area_momentum ran)

noise_area_momentum.py: FAIL by the letter (2010-19 no better than "follow the open at 10:00"), but NQ net per session is positive in
every year 2011-26 (daily t 4.31) and above the other-day twins in both eras. Before it is called a candidate it has to show it is not
the cascade / flags again. Seen so far: the noise-area results above only; nothing about its overlap with the book.
Program: research/programs/noise_area_overlap.py → out/noise_area_overlap.txt.

## Series (NQ, 1 contract, points per session, each net of $5 per trade = 0.25 pt)
NA = noise-area positions of the day (as in noise_area_momentum.py). K = cascade, F = arm F flags, W = weak-day long, exactly as
account_distributions.py builds them (unscaled points). Common sessions only.

## Checks
1. Correlation of NA with K, F, W and with K + F, per era (2010-19, 2020-26).
2. Regression NA_d = a + b·K_d + c·F_d + e_d over 2010-26 and per era: intercept a (points per session) with Newey-West t (5 lags).
3. NA on sessions where neither the cascade nor a flag traded: mean and t per era; and on sessions where they did.
4. Book with and without it, own-account terms: mean, t and worst 252-session sum of (K + F + W) vs (K + F + W + NA), per era.

## Verdict
"ADDS SOMETHING" only if the intercept is > 0 in both eras with t ≥ 2.5 over 2010-26 AND NA is > 0 in both eras on the sessions where
neither K nor F traded. Then it becomes a paper candidate (it would still need its own account-level test). Otherwise: "the same bet
— nothing to add".
