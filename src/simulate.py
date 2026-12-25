"""python simulate.py openpowerlifting.parquet simulation_results.csv --reps 100

Known-answer test: real second attempts and records, made-up third-attempt results. Chance of success follows a made-up curve of the
record; near a 50 kg milestone it changes by 0 or -4 percentage points on average."""
import argparse, os, time
import numpy as np
import pandas as pd
import rn_common as u

ap = argparse.ArgumentParser()
ap.add_argument("parquet"); ap.add_argument("out"); ap.add_argument("--reps", type=int, default=100); ap.add_argument("--n", type=int, default=8000)
ap.add_argument("--methods", nargs="+", default=["unadjusted", "standard", "boosting", "TabICL"])
a = ap.parse_args()
t = u.thirds(u.meets(a.parquet, "round-number-lift")); t = t[t.kg.notna()].reset_index(drop=True)
z = lambda v: ((v - v.mean()) / v.std()).to_numpy()
base = 0.5 - 0.5 * z(t.rel) * (t.lift != 1) - 0.4 * (t.lift == 1) + 0.35 * np.tanh(z(t.jump12)) + 0.5 * t.opener_made - 0.6 * (t.vs_best > 1.02) - 0.15 * z(t.level) ** 2 / 2
rows = pd.read_csv(a.out).to_dict("records") if os.path.exists(a.out) else []
done, start = {(r["rep"], r["planted"]) for r in rows}, time.time()
for rep in range(a.reps):
    for eff in (0.0, -0.17):
        if (rep, eff) in done: continue
        g = np.random.default_rng([4715, rep]); i = g.choice(len(t), a.n, replace=False); q = t.loc[i]
        lo, x = base.loc[i].to_numpy(float), q.kg.to_numpy()
        p0, p1 = 1 / (1 + np.exp(-lo)), 1 / (1 + np.exp(-(lo + eff)))
        y = (g.random(a.n) < np.where(x == 1, p1, p0)).astype(float)
        for m in a.methods:
            e = u.effect(q[u.X].to_numpy(float), x, y, q.id.to_numpy(), m, seed=rep)
            rows.append(dict(rep=rep, planted=eff, method=m, truth=(p1 - p0).mean(), est=e[0], lo=e[1], hi=e[2]))
        pd.DataFrame(rows).to_csv(a.out, index=False)
    if rep % 10 == 9: print(rep + 1, round(time.time() - start), "s", flush=True)
d = pd.DataFrame(rows); d["err"] = 100 * (d.est - d.truth); d["hit"] = (d.lo <= d.truth) & (d.truth <= d.hi); d["width"] = 100 * (d.hi - d.lo)
print(d.groupby(["planted", "method"], sort=False).agg(reps=("rep", "nunique"), truth=("truth", lambda v: 100 * v.mean()), bias=("err", "mean"), rmse=("err", lambda v: (v ** 2).mean() ** .5), coverage=("hit", "mean"), width=("width", "median")).round(2).to_string())
