"""python rates.py openpowerlifting.parquet output/rates.csv     (exploration sample; group-level rates only)

How often the third attempt takes the exact step that reaches the milestone, or, further away, the same step towards a weight that
is not a milestone. Intervals are clustered by lifter."""
import sys
import numpy as np
import pandas as pd
import rn_common as u

t = u.thirds(u.meets(sys.argv[1], "round-number-lift")); rows = []


def add(kind, where, dist, k, y):
    m = k[y].mean(); r = (k[y] - m).groupby(k.id).sum()
    rows.append(dict(milestone=kind, lifters=where, distance_kg=dist, attempts=len(k), pct=100 * m, half_width=196 * np.sqrt((r ** 2).sum()) / len(k)))


d = u.LB[None] - t.a2.to_numpy()[:, None]; t["gap"] = np.where(d > 0, d, 1e9).min(axis=1)
for usa, name in ((1, "USA"), (0, "elsewhere")):
    for g in (5, 7.5, 10, 15, 17.5, 20, 25, 27.5, 30, 35, 37.5, 40):
        add("100 lb", name, g, t[(t.usa == usa) & (t.gap == g)], "same_step_lb")
for off in (45, 42.5, 40, 35, 32.5, 30, 25, 22.5, 20, 15, 12.5, 10):
    add("50 kg", "all", 50 - off, t[t.kg.notna() & (t.a2 % 50 == off)], "next_ten")
pd.DataFrame(rows).to_csv(sys.argv[2], index=False)
print(pd.DataFrame(rows).round(1).to_string(index=False))
