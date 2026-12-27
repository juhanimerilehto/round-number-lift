"""Writes every table and quoted number of the report from results/*.csv, so that text and data cannot drift apart.

    python tools/make_tables.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R, T = ROOT / "results", ROOT / "paper" / "tables"
T.mkdir(parents=True, exist_ok=True)
END = "\n\\bottomrule%\n"
num = lambda v, d=1: f"{v:.{d}f}".replace("-", "$-$") if round(v, d) != 0 else f"{0:.{d}f}"
big = lambda v: f"{int(v):,}".replace(",", "\\,")


def save_numbers(v):
    (T / "numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{x}}}\n" for k, x in v.items()))
    print("\n".join(f"{k}: {x}" for k, x in v.items()))


e, r, s = (pd.read_csv(R / f"{f}.csv") for f in ("exploration_table", "rates", "simulation_results"))
M = [("unadjusted", "Unadjusted", "Un"), ("standard", "Regression", "Reg"), ("boosting", "Boosting", "Bo"), ("TabICL", "TabICLv2", "Tab")]
K = [("100 lb milestones, USA", "100\\,lb, USA", "US"), ("100 lb milestones, elsewhere", "100\\,lb, elsewhere", "EL"), ("50 kg milestones", "50\\,kg, everyone", "KG")]
OUT = [(("same_step_lb", "next_ten"), "Takes step", 100, 1, "Step"), (("made",), "Makes lift", 100, 1, "Made"), (("jump",), "Step size (kg)", 1, 2, "Jump"), (("gain",), "Gain (kg)", 1, 2, "Gain")]
L, v = [], {}
for k, name, kk in K:
    for i, (ys, lab, f, d, oo) in enumerate(OUT):
        q = e[(e.milestone == k) & e.outcome.isin(ys)].set_index("method")
        L.append(" & ".join([name if i == 0 else "", lab, num(f * q.usual.iloc[0], d)] + [f"{num(f * q.loc[m].effect, d)} [{num(f * q.loc[m].lo, d)}, {num(f * q.loc[m].hi, d)}]" for m, *_ in M]) + r" \\")
        for m, _, mm in M:
            v[f"{kk}{oo}{mm}"] = num(f * q.loc[m].effect, d); v[f"{kk}{oo}{mm}Ci"] = f"{num(f * q.loc[m].lo, d)} to {num(f * q.loc[m].hi, d)}"
        v[f"{kk}{oo}Usual"] = num(f * q.usual.iloc[0], d)
    v[f"{kk}N"], v[f"{kk}Near"] = big(q.attempts.iloc[0]), big(q.near.iloc[0])
    L.append(r"\addlinespace")
(T / "effects.tex").write_text("\n".join(L[:-1]) + END)
for m, _, mm in M:
    a, b = (e[(e.milestone == k) & (e.outcome == "same_step_lb") & (e.method == m)].iloc[0] for k in (K[0][0], K[1][0]))
    g, se = a.effect - b.effect, np.hypot(a.hi - a.lo, b.hi - b.lo) / 3.92
    v[f"Gap{mm}"], v[f"Gap{mm}Ci"] = num(100 * g), f"{num(100 * (g - 1.96 * se))} to {num(100 * (g + 1.96 * se))}"
L = []
for g in (5.0, 7.5, 10.0):
    row = [f"{g:g}"]
    for kind, who in (("100 lb", "USA"), ("100 lb", "elsewhere"), ("50 kg", "all")):
        q = r[(r.milestone == kind) & (r.lifters == who)]; near = q[q.distance_kg == g].iloc[0]; far = q[(q.distance_kg > 10) & ((q.distance_kg - g) % 10 == 0)]
        row += [f"{near.pct:.1f}", f"{(far.pct * far.attempts).sum() / far.attempts.sum():.1f}"]
        key = {"USA": "US", "elsewhere": "EL", "all": "KG"}[who] + {5.0: "Five", 7.5: "Seven", 10.0: "Ten"}[g]
        v[key + "On"], v[key + "Off"] = f"{near.pct:.0f}", f"{(far.pct * far.attempts).sum() / far.attempts.sum():.0f}"
    L.append(" & ".join(row) + r" \\")
(T / "rates.tex").write_text("\n".join(L) + END)
s["err"], s["hit"], s["width"] = 100 * (s.est - s.truth), (s.lo <= s.truth) & (s.truth <= s.hi), 100 * (s.hi - s.lo)
t = s.groupby(["planted", "method"]).agg(reps=("rep", "nunique"), truth=("truth", "mean"), bias=("err", "mean"), rmse=("err", lambda x: np.sqrt((x ** 2).mean())), cov=("hit", "mean"), width=("width", "median"))
L = []
for p, name in ((0.0, "No effect"), (s.planted.min(), "Lower success")):
    for i, (m, lab, mm) in enumerate(M):
        q = t.loc[(p, m)]; L.append(" & ".join([name if i == 0 else "", lab, num(100 * q.truth, 1), num(q.bias, 2), num(q.rmse, 2), f"{100 * q['cov']:.0f}", num(q.width, 1)]) + r" \\")
        v[("Null" if p == 0 else "Eff") + "Rmse" + mm] = num(q.rmse, 1)
    L.append(r"\addlinespace")
(T / "simulation.tex").write_text("\n".join(L[:-1]) + END)
v["SimReps"], v["SimTruth"] = int(t.reps.min()), num(100 * t.truth.min(), 1)
save_numbers(v)


# the rehearsal of the registered analysis (src/confirm.py --rehearsal), run on the exploration sample
q = pd.read_csv(R / "confirm_rehearsal.csv")


def plan(name, quantity, d=1, f=1, share=0.3, **where):
    """Estimate, interval, and the half-width expected in the locked sample, which is (1 - share) / share times as large."""
    w = q[q.quantity == quantity]
    for k, x in where.items(): w = w[w[k] == x]
    w = w.iloc[0]; half = f * (w.hi - w.lo) / 2 * np.sqrt(share / (1 - share))
    p[name], p[name + "Ci"], p[name + "Half"], p[name + "Power"] = num(f * w.estimate, d), f"{num(f * w.lo, d)} to {num(f * w.hi, d)}", num(half, d), num(half * 2.8 / 1.96, d)


p = {}
plan("PlanGap", "H1 takes the step, USA minus elsewhere", method="boosting"); plan("PlanMade", "makes the lift", method="boosting", where="100 lb, USA"); plan("PlanKg", "takes the step", method="boosting", where="50 kg, everyone")
plan("PlanTabKg", "takes the step", method="TabICL", where="50 kg, everyone"); plan("PlacUS", "placebo weights, takes the step", where="USA"); plan("PlacEL", "placebo weights, takes the step", where="elsewhere")
with open(T / "numbers.tex", "a") as h: h.write("".join(f"\\newcommand{{\\{k}}}{{{x}}}\n" for k, x in p.items()))
