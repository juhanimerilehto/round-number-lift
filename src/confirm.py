"""The registered analysis of round numbers. The locked 70% of lifters open only with a link to the registration.

    python src/confirm.py data/openpowerlifting_2026-12-19.parquet --rehearsal --out results_new                               (exploration sample, as a test)
    python src/confirm.py data/openpowerlifting_2026-12-19.parquet --registration https://doi.org/10.5281/zenodo.XXXXXXX --out results_confirm   (locked sample)
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

import rn_common as u

MAIN, PULL, COST = "boosting", 0.05, 0.02      # a pull above 5 points exceeds what ordinary weights show; a loss of 2 points is the smallest that matters
CAP = 25000                                  # training rows that TabICLv2 reads per fit; a fixed random draw if there are more
_models = u.models


class Capped:
    def __init__(self, model): self.model = model

    def fit(self, X, y):
        i = np.random.default_rng(0).permutation(len(X))[:CAP]      # always shuffled: TabICLv2's answers depend on the row order
        self.model.fit(X[i], y[i]); return self.model


u.models = lambda kind, seed: tuple(Capped(m) for m in _models(kind, seed)) if kind == "TabICL" else _models(kind, seed)


def arguments(what):
    """The locked sample opens only with the link of the registration; --rehearsal uses the exploration sample."""
    ap = argparse.ArgumentParser(); ap.add_argument("data", type=Path, help=what); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rehearsal", action="store_true"); ap.add_argument("--registration"); ap.add_argument("--without-gpu", action="store_true")
    a = ap.parse_args()
    if a.rehearsal == bool(a.registration):
        raise SystemExit("Give either --rehearsal or --registration LINK.")
    if a.registration and not re.fullmatch(r"https://doi\.org/10\.5281/zenodo\.\d+|https://github\.com/juhanimerilehto/round-number-lift/releases/tag/v[\w.-]+", a.registration):
        raise SystemExit("The locked sample stays closed: give the link of the published plan, such as https://doi.org/10.5281/zenodo.1234567")
    a.out.mkdir(parents=True, exist_ok=True)
    return a


def save(a, rows, verdicts):
    t, name = pd.DataFrame(rows), "rehearsal" if a.rehearsal else "confirm"
    t.to_csv(a.out / f"{name}.csv", index=False)
    (a.out / f"{name}.json").write_text(json.dumps(dict(sample="exploration" if a.rehearsal else "locked", registration=a.registration, verdicts=verdicts), indent=1))
    print(t.round(3).to_string(index=False)); print(json.dumps(verdicts, indent=1))


def test(q, col, y, kind):
    e, phi = u.effect(q[u.X].to_numpy(float), q[col].to_numpy(), q[y].to_numpy(), q.id.to_numpy(), kind, full=True)
    return e, np.sqrt((pd.Series(phi).groupby(q.id.to_numpy()).sum() ** 2).sum()) / len(q)


def placebo(m, usa):
    """The same comparison around weights 20 kg above each 100 lb milestone, which are round in neither unit."""
    real, u.LB = u.LB, u.LB + 20
    try:
        t = u.thirds(m); gap = np.where(u.LB[None] - t.a2.to_numpy()[:, None] > 0, u.LB[None] - t.a2.to_numpy()[:, None], 1e9).min(axis=1)
        return t[t.lb.notna() & (t.usa == usa) & ~np.isin(gap, [25, 27.5, 30])]          # from there the same step would land on a real milestone
    finally:
        u.LB = real


if __name__ == "__main__":
    a = arguments("OpenPowerlifting file"); m = u.meets(a.data, "round-number-lift", exploration=a.rehearsal); t = u.thirds(m); rows, R = [], {}
    S = {"100 lb, USA": (t[t.lb.notna() & (t.usa == 1)], "lb", "same_step_lb"), "100 lb, elsewhere": (t[t.lb.notna() & (t.usa == 0)], "lb", "same_step_lb"), "50 kg, everyone": (t[t.kg.notna()], "kg", "next_ten")}
    add = lambda q, k, w, e, s, n=np.nan: rows.append(dict(quantity=q, method=k, where=w, estimate=100 * e, lo=100 * (e - 1.96 * s), hi=100 * (e + 1.96 * s), attempts=n))
    for k in [MAIN, "unadjusted", "standard"] + ([] if a.without_gpu else ["TabICL"]):
        for w, (q, c, y) in S.items():
            for name, o in (("takes the step", y), ("makes the lift", "made")): R[k, w, name] = test(q, c, o, k); add(name, k, w, *R[k, w, name], len(q))
        (e1, s1), (e0, s0) = R[k, "100 lb, USA", "takes the step"], R[k, "100 lb, elsewhere", "takes the step"]; R[k, "gap"] = e1 - e0, np.hypot(s1, s0); add("H1 takes the step, USA minus elsewhere", k, "100 lb", *R[k, "gap"])
    for usa, w in ((1, "USA"), (0, "elsewhere")):
        q = placebo(m, usa); add("placebo weights, takes the step", MAIN, w, *test(q, "lb", "same_step_lb", MAIN), len(q))
    pull = lambda lo: "supported, and larger than ordinary weights show" if lo > PULL else "a pull, but no larger than ordinary weights can show" if lo > 0 else "not supported"
    iv = lambda r: (r[0] - 1.96 * r[1], r[0] + 1.96 * r[1]); (l1, h1), (l2, _), (l3, h3) = iv(R[MAIN, "gap"]), iv(R[MAIN, "50 kg, everyone", "takes the step"]), iv(R[MAIN, "100 lb, USA", "makes the lift"])
    save(a, rows, {"H1": pull(l1), "H2": pull(l2),
                   "H3": "lifters pay a clear price" if h3 < -COST else "no meaningful price" + (" (a small one is likely)" if h3 < 0 else "") if l3 > -COST and h3 < COST else "a price, possibly too small to matter" if h3 < 0 else "the data cannot settle it"})
