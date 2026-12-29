# RushLab

How many people should be preparing drinks during a morning rush? This Python simulation compares six staffing levels against exactly the same generated orders.

## Reproduce the experiment

With Python 3.10+ and no third-party packages, run

```sh
python3 rush.py --hourly 72 --minutes 90 --days 100 --seed 42 --target 3 --csv results.csv
python3 -m unittest
```

~~~
RushLab  /  100 shifts  /  72 orders per hour
Staff   Orders   Mean min   P95 min   Within 3 min
    1    10826      63.96    129.41         3.4%  ━
    2    10826      11.23     27.62        19.9%  ━━━━
    3    10826       1.00      3.76        90.9%  ━━━━━━━━━━━━━━━━━━
    4    10826       0.19      1.19        99.8%  ━━━━━━━━━━━━━━━━━━━━
    5    10826       0.05      0.41       100.0%  ━━━━━━━━━━━━━━━━━━━━
    6    10826       0.01      0.00       100.0%  ━━━━━━━━━━━━━━━━━━━━
~~~

For these synthetic shifts, a fourth worker reduces the 95th percentile wait from 3.76 to 1.19 minutes. Wait ends when preparation starts. The CSV includes unrounded percentages.

## Model and tradeoffs

Each shift starts empty. A seeded Poisson process generates arrivals, with triangular preparation times (0.75 min minimum, 1.25 mode, 4 maximum). One line feeds identical workers. Each arriving order takes the earliest free worker from a min-heap in O(log staff) time. Orders arriving before closing stay in the simulation until served.

Replaying arrivals and preparation times isolates the effect of changing capacity. Pooling waits gives each customer equal weight. Sorting for the nearest-rank percentile takes O(n log n) time per scenario.

Real cafés have shared machines, breaks, batching and changing demand. These examples use no employer data. Try increasing demand to 100 orders per hour and compare the smallest team that starts 95% of orders within three minutes.
