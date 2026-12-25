"""Rebuilds every result and figure.

    python src/run_all.py data/openpowerlifting_2026-12-19.parquet --quick     (test: 2 repetitions, simple estimators on the real data, results in results_quick)
    python src/run_all.py data/openpowerlifting_2026-12-19.parquet             (full run, needs an NVIDIA GPU; results in results_new)
"""
import argparse
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("data", type=Path)
ap.add_argument("--quick", action="store_true")
ap.add_argument("--without-tabicl", action="store_true", help="only the three estimators that need no GPU")
a = ap.parse_args()
data = a.data.resolve()
out = SRC.parent / ("results_quick" if a.quick else "results_new")
out.mkdir(exist_ok=True)


def run(script, *args):
    print(f"\n== {script}", flush=True)
    code = subprocess.run([sys.executable, str(SRC / script), *map(str, args)]).returncode
    if code:
        raise SystemExit(f"{script} stopped (code {code}); see the message above.")


methods = ["unadjusted", "standard", "boosting"] + ([] if a.without_tabicl else ["TabICL"])
run("rates.py", data, out / "rates.csv")
run("explore.py", data, out / "exploration_table.csv", *(["unadjusted", "standard"] if a.quick else methods))
run("simulate.py", data, out / "simulation_results.csv", "--reps", 2 if a.quick else 100, "--methods", *methods)
if not a.quick and not a.without_tabicl:
    run("figure.py", out, out / "round_number_lift.png")
print(f"\nDone. Results are in {out}")
