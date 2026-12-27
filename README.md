# The round-number lift

**Do powerlifters stretch for round numbers, and does it cost them the lift?**

![A step that lands on a milestone is taken more often](paper/figures/round_number_lift.png)

In the USA, a step that lands on a multiple of 100 lb is taken 16 percentage points more often than the same step elsewhere on the scale. Among lifters competing in other countries, the same weights add only 2 to 3 points.

The report is in [`paper/round-number-lift.pdf`](paper/round-number-lift.pdf).

> **Exploratory stage.** These results use 30% of lifters. The other 70% stay locked until the analysis plan is registered.

## Findings so far

- Multiples of 50 kg seem to pull too, by 5 to 7 points across all lifters. Ordinary weights differ among themselves by up to 4 points, so this result is less certain.
- There is no clear price. In the USA, the share of lifts made changes by 1 to 2 points downwards after adjustment, and most intervals include zero.
- Four estimators agree, from a plain difference to TabICLv2, a tabular foundation model. In a simulation with a known answer, the plain difference is the most accurate.

## Reproduce

```powershell
conda env create -f environment.yml
conda activate round-number-lift
python src/run_all.py data/openpowerlifting_2026-12-19.parquet --quick
python src/run_all.py data/openpowerlifting_2026-12-19.parquet
```

`--quick` runs two simulation repetitions and the two simplest estimators on the real data. The full run needs an NVIDIA GPU for TabICLv2 and takes hours. Add `--without-tabicl` to skip that model. New results go to `results_new`, so the deposited ones stay untouched. See [`data/README.md`](data/README.md) for the data.

The registered analysis can be rehearsed on the exploration sample. It refuses the locked sample without the link of the published plan, [`PREREGISTRATION.md`](PREREGISTRATION.md):

```powershell
python src/confirm.py data/openpowerlifting_2026-12-19.parquet --rehearsal --out results_new
```

To rebuild the report's tables and numbers from the deposited results, no data or GPU needed:

```powershell
python tools/make_tables.py
cd paper
latexmk -pdf round-number-lift.tex
```

## Contents

| Path | What it holds |
|---|---|
| `PREREGISTRATION.md` | The analysis plan, fixed before the locked data are opened |
| `src/rn_common.py` | Sample, milestones and estimators |
| `src/rates.py` | How often each step is taken, on and off milestones |
| `src/explore.py` | Adjusted effects on the step, success and kilograms gained |
| `src/simulate.py` | Known-answer simulation |
| `src/confirm.py` | The registered analysis; locked until registration |
| `src/figure.py` | The figure |
| `tools/csv_to_parquet.py` | Converts an OpenPowerlifting CSV export |
| `src/run_all.py` | Runs everything in order |
| `results/` | Result files behind every estimate in the report |
| `tools/make_tables.py` | Writes the report's tables and quoted estimates from `results/` |
| `paper/` | LaTeX source, bibliography and PDF |
| `data/README.md` | How to get the data |

## Citing and licence

See `CITATION.cff`. Code is under the MIT licence. The report, figure and result tables are under CC BY 4.0.
