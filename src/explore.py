"""python explore.py openpowerlifting.parquet exploration_table.csv [methods ...]     (30% of lifters)

Exposure: the made second attempt sits 5, 7.5 or 10 kg below a multiple of 50 kg, rather than below another multiple of ten.
Then the same for 100 lb milestones, in lifters competing in the USA and, as a check, elsewhere."""
import sys
import pandas as pd
import rn_common as u

t = u.thirds(u.meets(sys.argv[1], "round-number-lift")); rows = []
print(len(t), "third attempts,", t.id.nunique(), "lifters", flush=True)
for name, col, k, ys in (("50 kg milestones", "kg", t.kg.notna(), ["next_ten", "made", "jump", "gain"]),
                         ("100 lb milestones, USA", "lb", t.lb.notna() & (t.usa == 1), ["same_step_lb", "made", "jump", "gain"]),
                         ("100 lb milestones, elsewhere", "lb", t.lb.notna() & (t.usa == 0), ["same_step_lb", "made", "jump", "gain"])):
    q = t[k]
    for y in ys:
        for m in sys.argv[3:] or ["unadjusted", "standard", "boosting", "TabICL"]:
            e = u.effect(q[u.X].to_numpy(float), q[col].to_numpy(), q[y].to_numpy(), q.id.to_numpy(), m)
            rows.append(dict(milestone=name, outcome=y, method=m, attempts=len(q), near=int(q[col].sum()), usual=q[y][q[col] == 0].mean(), effect=e[0], lo=e[1], hi=e[2]))
            pd.DataFrame(rows).to_csv(sys.argv[2], index=False)
print(pd.DataFrame(rows).round(4).to_string(index=False))
