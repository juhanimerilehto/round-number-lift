"""python figure.py output round_number_lift.png     (reads rates.csv, exploration_table.csv and simulation_results.csv)"""
import sys
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLUE, GREY, OR = "#0B63B5", "#6B6B6B", "#B8500B"
METHODS = [("unadjusted", "Unadjusted", "#6B6B6B", "o"), ("standard", "Regression", OR, "s"), ("boosting", "Boosting", "#2A7F62", "^"), ("TabICL", "TabICLv2 (new)", BLUE, "D")]


def draw(folder):
    r, e = pd.read_csv(f"{folder}/rates.csv"), pd.read_csv(f"{folder}/exploration_table.csv")
    fig = plt.figure(figsize=(7.08, 5.2), layout="constrained")
    T, B = fig.subfigures(2, 1, height_ratios=[1, 1.02])
    ax = T.subplots(1, 3, sharey=True)
    for a, (kind, who, title) in zip(ax, (("100 lb", "USA", "100 lb milestones, USA"), ("100 lb", "elsewhere", "100 lb milestones, elsewhere"), ("50 kg", "all", "50 kg milestones, everyone"))):
        q = r[(r.milestone == kind) & (r.lifters == who)].copy(); q["step"] = q.distance_kg % 10; q.loc[q.step == 0, "step"] = 10.0
        for near, c, mk, dx, lab in ((True, BLUE, "D", -.09, "Step lands on the milestone"), (False, GREY, "o", .09, "Same step, no milestone (3 distances)")):
            for i, s in enumerate((5.0, 7.5, 10.0)):
                w = q[(q.step == s) & ((q.distance_kg <= 10) == near)].sort_values("distance_kg")
                off = np.zeros(1) if near else np.linspace(-.09, .09, len(w))
                a.errorbar(i + dx * (1 if near else 1.6) + off, w.pct, yerr=w.half_width, fmt=mk, color=c, ms=4, lw=1, label=lab if i == 0 else None)
        a.set(xticks=range(3), xticklabels=["5", "7.5", "10"], xlim=(-.5, 2.5), ylim=(0, 45), xlabel="Step up to the third attempt (kg)")
        a.set_title(title, loc="left"); a.grid(axis="y", color="#E3E3E3", lw=.6); a.set_axisbelow(True)
    ax[0].set_ylabel("Third attempts that\ntake this step (%)")
    T.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncols=2, handletextpad=.3)
    b, c = B.subplots(1, 2, sharey=True)
    P = [("100 lb milestones, USA", "100 lb, USA"), ("100 lb milestones, elsewhere", "100 lb, elsewhere"), ("50 kg milestones", "50 kg, everyone")]
    for a, ys, lab in ((b, ("same_step_lb", "next_ten"), "Change in the share taking the step (points)"), (c, ("made",), "Change in the share of lifts made (points)")):
        for i, (k, _) in enumerate(P):
            for j, (m, name, col, mk) in enumerate(METHODS):
                w = e[(e.milestone == k) & e.outcome.isin(ys) & (e.method == m)].iloc[0]
                a.errorbar(100 * w.effect, i + (j - 1.5) * .17, xerr=[[100 * (w.effect - w.lo)], [100 * (w.hi - w.effect)]], fmt=mk, color=col, ms=4, lw=1.1, label=name if i == 0 else None)
        a.axvline(0, color="black", lw=.8, zorder=0); a.set_xlabel(lab); a.grid(axis="x", color="#E3E3E3", lw=.6); a.set_axisbelow(True)
    b.set(yticks=range(3), yticklabels=[n for _, n in P], ylim=(2.5, -.5), xlim=(-1, 20)); c.set(xlim=(-5, 5))
    B.legend(*b.get_legend_handles_labels(), loc="outside lower center", ncols=4, handletextpad=.3)
    return fig, (ax[0], b, c)


if __name__ == "__main__":
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False})
    fig, (a, b, c) = draw(sys.argv[1])
    for ax, t, x in ((a, "a", -.27), (b, "b", -.38), (c, "c", -.05)): ax.text(x, 1.03, t, transform=ax.transAxes, fontsize=10, fontweight="bold")
    fig.savefig(sys.argv[2], dpi=400, bbox_inches="tight")
