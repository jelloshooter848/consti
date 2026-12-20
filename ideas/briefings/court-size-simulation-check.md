# Check of the Supreme Court appointment simulations

An independent check of the [simulation transcript](../sources/supreme-court-appointment-simulations.md),
which came from a conversation with another AI on December 20, 2026. That transcript reports
50,000-run simulations but contains no code, so the runs here were made independently with
[`scripts/simulate_court.py`](../../scripts/simulate_court.py), using a fixed random seed
(1787) and 5,000 runs per scenario.

**Model differences:**
- **Mortality:** a Gompertz curve calibrated to U.S. life expectancy at age 50 (men about
  29.5 more years, women about 33.3), not the SSA table itself, which blocks automated
  downloads.
- **Same assumptions as the transcript otherwise:** the current nine justices with their
  current ages; appointment ages drawn from the current justices' (mean 50.4); 90 percent
  serve until death and 10 percent retire at 80.

## Results: the transcript's headline numbers hold

| Scenario | Transcript | This check |
|---|---|---|
| Annual appointments, no floor: long-run size | 31.0 (27–35) | 30.8 (26–35) |
| Every two years, no floor | 15.6–15.8 | 15.7 (13–19) |
| Annual, 30 percent lower mortality | 34.2 | 34.3 (30–39) |
| Annual, floor of 19 from the start: size in 2036 | 19 | 19 |
| Annual, floor of 19 from the start: refills per century | 3.15 | 3.3 |

Ranges are the middle 90 percent of runs. **The broad findings are confirmed.** Annual
appointments settle at about 31 justices. Size is roughly appointments per year times average
years of service, and it holds up under the mortality changes tested.

## Your proposal: annual appointments with a floor of 19 starting in 2040

| Year | Average size (90% range) |
|---|---|
| 2030 | 12.1 (10–13) |
| 2036 | 16.2 (14–18) |
| 2040 | 19.1 (17–21) |
| 2046 | 23.0 (21–25) |
| 2056 | 27.6 (24–31) |
| 2066 | 30.2 (26–34) |
| 2076 onward | 30.8 (26–35) |

- **In 2040, the Court is below 19 in about 30 percent of runs.** About half of all runs see
  at least one refill under the floor (0.77 on average). **Almost all of them fall in the
  2040s**, and after about 2050 the floor almost never comes into play.
- So delaying the floor moves the refills from the early 2030s to the 2040s; it doesn't remove
  them. Who controls the refills in the 2040s still matters, and that is what your
  joint-council idea addresses.
- Delaying the floor also gives up its other job. In the transcript, the floor was valuable
  mainly as an *accelerator* (19 justices by 2036). Starting it in 2040, when the Court
  averages 19 anyway, makes it purely a safety net.
- **Alternative:** to make the floor almost never trigger, start it around 2045, when the Court
  already averages about 22.

## Age of the Court

Serving until death makes for an older Court. In the long run under annual appointments:
- about **10 percent** of justices are 85 or older (about 3 of 31);
- about **5 percent** are 90 or older (1 or 2);
- with mortality 30 percent lower, about **14 percent** are 85 or older and **8 percent** are 90
  or older.

This makes the incapacity questions in CRT-5 (senior status, an incapacity procedure, a
retirement age) more pressing, not less.

## Problems with the transcript itself

1. **Its historical counts are inconsistent, as it admits itself.** The earlier group of 14
   vacancies (1956–1986) includes no deaths in office: Black and Harlan retired days before
   they died. The "four deaths" figure adds Robert Jackson (1954) from outside that sample. The
   overall conclusion still holds: about three in four modern vacancies are retirements, and
   only Jackson, Rehnquist, Scalia and Ginsburg have died in office since 1954.
2. **"Most justices will serve until death" is an assumption about behavior.** It is
   plausible, since under annual appointments with no refills a retirement gains nothing for
   either side. But health still forces some exits, and the results are only moderately
   sensitive to this assumption (90 versus 100 percent serving until death: 31.0 versus 31.6).
3. **Appointment age is a hidden control on size.** Each year younger at appointment adds
   about one year of service, so about one more justice at the long-run size. Presidents
   already favor young nominees; with no fixed size, choosing 40-year-olds would make the Court
   noticeably larger. A **minimum age** (for example 40 or 45) would curb this, if wanted.
4. **The floor rule has to be written precisely** (the transcript's appendix, item 4). This
   check used: each departure that leaves the Court below 19 owes one refill, made at the
   next scheduled date, in addition to the regular appointment. The Court is never topped up
   to 19 just because it is below.
5. **These figures assume every scheduled appointment is confirmed on time.** With one
   confirmation every year, a Senate that stalls could hold up seats indefinitely unless the
   Constitution sets a deadline (compare AUD-2d).
