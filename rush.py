"""Compare staffing levels using the same synthetic demand for each scenario."""
import argparse
import csv
import heapq
import math
import random
import statistics
from typing import NamedTuple


class Order(NamedTuple):
    arrival: float
    prep: float


def generate(rate, minutes, seed):
    """Exponential interarrival times and triangular prep times, in minutes."""
    if not all(math.isfinite(v) and v > 0 for v in (rate, minutes)):
        raise ValueError("Demand and duration must be positive and finite")
    rng = random.Random(seed)
    now = 0
    while (now := now + rng.expovariate(rate / 60)) < minutes:
        yield Order(now, rng.triangular(0.75, 4, 1.25))


def simulate(orders, staff):
    """Return time to start of service for each order, in arrival order."""
    if staff < 1:
        raise ValueError("At least one worker is required")
    free = [0.0] * staff
    waits = []
    previous = 0
    for arrival, prep in orders:
        if not (previous <= arrival < math.inf and 0 < prep < math.inf):
            raise ValueError("Expected sorted arrivals and positive prep times")
        previous = arrival
        start = max(free[0], arrival)
        waits.append(start - arrival)
        heapq.heapreplace(free, start + prep)
    return waits


def compare(days, workers, target):
    """Pool by customer, so busier days carry proportionally more weight."""
    for staff in workers:
        waits = sorted(w for day in days for w in simulate(day, staff))
        n = len(waits)
        if not n:
            raise ValueError("No arrivals in the simulation window")
        yield (staff, n, statistics.mean(waits), waits[math.ceil(.95*n)-1],
               100 * sum(w <= target for w in waits) / n)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hourly", type=int, default=72)
    parser.add_argument("--minutes", type=int, default=90)
    parser.add_argument("--days", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--target", type=float, default=3)
    parser.add_argument("--csv")
    args = parser.parse_args()
    if not (1 <= args.days <= 1000 and 1 <= args.hourly <= 500
            and 1 <= args.minutes <= 240 and 0 <= args.target < math.inf):
        parser.error("Use 1–1000 days, 1–500 orders/hour, 1–240 minutes and a finite nonnegative target")
    days = [list(generate(args.hourly, args.minutes, args.seed+i)) for i in range(args.days)]
    try:
        rows = list(compare(days, range(1, 7), args.target))
    except ValueError as error:
        parser.error(str(error))
    print(f"RushLab  /  {args.days} shifts  /  {args.hourly} orders per hour")
    print(f"Staff   Orders   Mean min   P95 min   Within {args.target:g} min")
    for staff, n, mean, p95, pct in rows:
        print(f"{staff:5} {n:8} {mean:10.2f} {p95:9.2f} {pct:11.1f}%  " + "━"*round(pct/5))
    if args.csv:
        with open(args.csv, "w", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["staff","orders","mean_min","p95_min","within_target_pct","target_min"])
            writer.writerows((*row, args.target) for row in rows)


if __name__ == "__main__":
    main()
