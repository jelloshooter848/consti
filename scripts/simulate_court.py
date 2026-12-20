#!/usr/bin/env python3
"""Reproducible Monte Carlo model of a Supreme Court with scheduled appointments.

Rules modelled (see ideas/ideas.md, CRT-1):
  * One scheduled appointment every `interval` years (1 = annual, 2 = biennial).
  * Vacancies are not refilled, except under an optional floor. Once the floor
    is in force, each departure that leaves the Court below the floor is
    refilled at the next scheduled date, in addition to the scheduled seat.
  * Justices serve until death, except a fraction who retire at a fixed age.

Mortality: a Gompertz curve, mu(x) = a * exp(b * x), calibrated so that
remaining life expectancy at 50 matches roughly recent U.S. period tables
(male about 29.5, female about 33.3). It's an approximation, not the SSA
table (which could not be downloaded here). Use --mortality-scale to test
sensitivity: for example 0.7 means mortality 30 percent lower.

Usage:
  python3 scripts/simulate_court.py --interval 1 --floor 19 --floor-start 2040
"""
import argparse
import math
import random
import statistics

# Sitting justices, December 2026: (age, sex)
START = [(78, "M"), (76, "M"), (72, "F"), (71, "M"), (66, "F"),
         (61, "M"), (59, "M"), (56, "F"), (54, "F")]
# Ages at appointment of the same nine justices (mean 50.4)
APPOINT_AGES = [43, 55, 55, 50, 50, 53, 49, 51, 48]
B = 0.085  # Gompertz slope, typical for U.S. adult mortality


def life_expectancy(a, b, age):
    """Remaining life expectancy at `age` under mu(x) = a e^{bx}, by summation."""
    s, surv = 0.0, 1.0
    for x in range(age, 121):
        q = 1 - math.exp(-a * (math.exp(b * (x + 1)) - math.exp(b * x)) / b)
        s += surv * (1 - q / 2)
        surv *= 1 - q
    return s


def calibrate(target, b=B, age=50):
    lo, hi = 1e-7, 1e-3
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        if life_expectancy(mid, b, age) > target:
            lo = mid
        else:
            hi = mid
    return mid


A = {"M": calibrate(29.5), "F": calibrate(33.3)}


def q(age, sex, scale):
    a = A[sex] * scale
    return min(1.0, 1 - math.exp(-a * (math.exp(B * (age + 1)) - math.exp(B * age)) / B))


def run(rng, years, interval, floor, floor_start, retire_frac, retire_age, scale, female_share):
    court = [[age, sex, rng.random() < retire_frac] for age, sex in START]
    pending = 0          # refills owed under the floor
    floor_refills = 0
    sizes, old85, old90 = {}, [], []
    for t in range(1, years + 1):
        year = 2026 + t
        # departures during the year
        survivors = []
        for j in court:
            age, sex, retirer = j
            if rng.random() < q(age, sex, scale) or (retirer and age >= retire_age):
                continue  # departs
            j[0] += 1
            survivors.append(j)
        departures = len(court) - len(survivors)
        court = survivors
        if floor and year >= floor_start:
            # each departure that left the Court below the floor is owed a refill
            short = floor - len(court) - pending
            pending += max(0, min(departures, short))
        if t % interval == 0:
            n_new = 1 + pending
            floor_refills += pending
            pending = 0
            for _ in range(n_new):
                sex = "F" if rng.random() < female_share else "M"
                court.append([rng.choice(APPOINT_AGES), sex, rng.random() < retire_frac])
        sizes[year] = len(court)
        if t > years - 40:
            old85.append(sum(1 for j in court if j[0] >= 85) / len(court))
            old90.append(sum(1 for j in court if j[0] >= 90) / len(court))
    return sizes, floor_refills, statistics.mean(old85), statistics.mean(old90)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--interval", type=int, default=1)
    p.add_argument("--floor", type=int, default=0)
    p.add_argument("--floor-start", type=int, default=2027)
    p.add_argument("--runs", type=int, default=20000)
    p.add_argument("--years", type=int, default=100)
    p.add_argument("--retire-frac", type=float, default=0.10)
    p.add_argument("--retire-age", type=int, default=80)
    p.add_argument("--mortality-scale", type=float, default=1.0)
    p.add_argument("--female-share", type=float, default=0.45)
    p.add_argument("--seed", type=int, default=1787)
    a = p.parse_args()
    rng = random.Random(a.seed)
    allsizes, refills, o85, o90 = [], [], [], []
    for _ in range(a.runs):
        s, r, x85, x90 = run(rng, a.years, a.interval, a.floor, a.floor_start,
                             a.retire_frac, a.retire_age, a.mortality_scale, a.female_share)
        allsizes.append(s); refills.append(r); o85.append(x85); o90.append(x90)
    print(f"interval={a.interval} floor={a.floor or 'none'} floor_start={a.floor_start} "
          f"runs={a.runs} seed={a.seed} mortality_scale={a.mortality_scale}")
    print(f"calibrated e50: M={life_expectancy(A['M'], B, 50):.1f} F={life_expectancy(A['F'], B, 50):.1f}")
    for yr in [2030, 2036, 2040, 2046, 2056, 2066, 2076, 2096, 2126]:
        if yr - 2026 > a.years:
            continue
        v = sorted(s[yr] for s in allsizes)
        print(f"  {yr}: mean {statistics.mean(v):5.1f}  5-95% {v[len(v)//20]}-{v[-len(v)//20]}")
    if a.floor:
        print(f"  floor refills per century: mean {statistics.mean(refills):.2f}; "
              f"runs with any refill: {sum(1 for r in refills if r) / len(refills):.1%}")
        below = sum(1 for s in allsizes if s.get(a.floor_start, 99) < a.floor) / len(allsizes)
        print(f"  share of runs below floor in {a.floor_start}: {below:.1%}")
    print(f"  last 40 yrs: share of justices aged 85+: {statistics.mean(o85):.1%}, 90+: {statistics.mean(o90):.1%}")


if __name__ == "__main__":
    main()
