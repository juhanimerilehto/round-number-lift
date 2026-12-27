# Preregistration: The round-number lift: milestones and attempt choice in powerlifting

Version 1.0. This plan was written before the locked data were opened. The date that counts is the date of the public release that contains this file, as recorded by Zenodo. Later changes appear as new versions, with the reason stated, and never replace this one.

## Metadata

### Description

Powerlifters choose the weight of their last attempt freely. We test whether they stretch or settle for a round number, whether the round numbers are those of their own unit system, and whether it costs them the lift. The hypotheses come from a random 30% of lifters. The other 70% have not been analysed and are used for the test.

### Contributors

Juhani Merilehto; Samuli Oja

### License

CC-BY 4.0

### Subject

Sports Sciences; Social and Behavioral Sciences; Applied Statistics

### Tags

powerlifting; round numbers; goals; reference points; decision making; open data

## Study information

### Research questions

1.  Do lifters competing in the USA choose 100 lb milestones more than lifters elsewhere do?

2.  Do lifters in general choose multiples of 50 kg more than other weights?

3.  Does being near a milestone lower the chance of making the lift?

### Hypotheses

- H1 (directional, primary): being one step below a multiple of 100 lb raises the chance of taking exactly that step more in the USA than elsewhere.

- H2 (directional, secondary): being one step below a multiple of 50 kg raises the chance of taking exactly that step.

- H3 (two-sided, secondary): being one step below a multiple of 100 lb changes the share of third attempts made in the USA. A change of 2 percentage points is the smallest that matters.

## Data description

### Datasets used

OpenPowerlifting, export of 19 December 2026 (revision ff7206c5; 4,100,791 entries). We use full meets in raw equipment from 2012 to 2019 with an opening attempt on record in all three lifts. Meets from 2005 on are used only for a lifter’s earlier bests and number of meets.

### Data availability

Publicly available

### Data access

No restrictions. The maintainers place the data in the public domain. The download link always gives the newest export, so the file used is identified by checksum: SHA-256 of the CSV 6e85342577b39ab55f0bf732592428185a59d7d67d00b6f481795c2232d42259.

### Data identifiers

<https://www.openpowerlifting.org>

### Access date

December 2026 (export dated 19 December 2026)

### Data collection procedures

Volunteers collect published meet results from federations worldwide. Coverage varies by country, federation and year. The sample is competitive lifters, not the public.

### Data collection procedures documentation

<https://gitlab.com/openpowerlifting/opl-data>

### Codebook

<https://openpowerlifting.gitlab.io/opl-csv/bulk-csv-docs.html>. Fields used: Name, Sex, Event, Equipment, Age, BodyweightKg, all nine attempts, TotalKg, Date, MeetCountry, Tested.

## Variables

### Manipulated variables

Not applicable. This is an observational study.

### Measured variables

- **100 lb milestones:** 92.5, 137.5, 182.5, 227.5, 272.5 and 317.5 kg, the first 2.5 kg steps at or above 200 to 700 lb.

- **50 kg milestones:** multiples of 50 kg from 100 kg up.

- **Near:** the made second attempt lies 5, 7.5 or 10 kg below a milestone.

- **Comparison:** the second attempt lies 15 to 40 kg below, where the same step leads to a weight that is no milestone of that kind.

- **Outcome for H1 and H2:** the third attempt takes exactly the step that reaches the milestone or, in the comparison group, the same step.

- **Outcome for H3:** the third attempt is made.

- **Covariates:** lift, sex, age, body weight, year, USA, drug-tested meet, number of earlier meets, step from first to second attempt, whether the opener was made, second attempt relative to earlier best, and approximate load. The load is blurred by up to 25 kg, because the exact weight reveals the exposure.

### Missing data

Missing age and missing earlier best are flagged with a value of −1. Lifters who pass the third attempt are not in the data.

### Unit of analysis

Third attempts that follow a made second attempt, with both weights in steps of 2.5 kg. One meet per lifter, picked by a fixed hash, with uncertainty calculated by lifter. The exploration sample held 77,692 attempts by 31,757 lifters, so the locked 70% should hold about 181,000 by 74,000.

### Statistical outliers

None are removed. Two covariates are limited to plausible ranges, as set in the code.

### Sampling weights

None exist and none are used.

## Knowledge of data

### Prior publication or dissemination

None published by us. Exploratory technical reports on this and other questions in the same archive are drafted.

### Prior knowledge

Both authors know all results from the exploration sample. With the main method, being near a 100 lb milestone raised the chance of the step by 15.9 points in the USA and 3.0 elsewhere, and being near a 50 kg milestone by 5.5 points. In the USA, the share of lifts made changed by −1.2 points (−2.6 to 0.1).

Our other studies used overlapping lifters for other questions. In them, attempts entered as a share of lifts made and, in a study of missed squats, as made or missed. Third-attempt choices around milestones have not been looked at in the locked lifters. The analysis script refuses to open them without the link of this registration.

Two parts of the design changed after exploratory results were seen. The covariates that revealed the exact weight were blurred or limited, and the placebo weights were added on 26 December 2026.

## Analyses

### Statistical models

All estimates use a doubly robust average effect. Models for being near a milestone and for the outcome are fitted on one half of the lifters and applied to the other. The main method is gradient boosting (scikit-learn: 120 iterations, learning rate 0.05, 15 leaves, at least 40 records per leaf, seed 0). Estimated chances of being near are limited to 0.02 to 0.98. Intervals are clustered by lifter.

- **H1:** the effect in the USA minus the effect elsewhere

- **H2:** the effect of 50 kg milestones over all lifters

- **H3:** the effect of 100 lb milestones on lifts made in the USA

All settings are fixed in src/confirm.py in this repository.

### Effect size

A pull is called clear only above 5 percentage points, because ordinary weights differ among themselves by up to about that much. For lifts made, 2 points is the smallest change that matters.

### Statistical power

Precision is scaled from the exploration sample to one 7/3 as large. The expected half-widths are 1.1 points for H1, 0.6 for H2 and 0.9 for H3. With 80% power, we would detect 1.6 points in H1 and 1.3 points in H3. If the pull towards 50 kg equals the exploratory 5.5 points, its lower limit will fall close to 5, so the wording for H2 is open.

### Inference criteria

Two-sided 95% intervals.

| Result                                          | What the paper will say                                           |
|-------------------------------------------------|-------------------------------------------------------------------|
| H1 or H2: interval wholly above 5 points        | A clear pull, larger than ordinary weights show                   |
| H1 or H2: interval above 0 but reaching below 5 | A pull, but no larger than ordinary weights can show              |
| H1 or H2: interval includes 0 or lies below it  | Not supported                                                     |
| H3: interval wholly below −2 points             | Lifters pay a clear price                                         |
| H3: interval wholly between −2 and +2           | No meaningful price; if it is also below 0, a small one is likely |
| H3: interval below 0 but on both sides of −2    | A price, possibly too small to matter                             |
| H3: anything else                               | The data cannot settle it                                         |

H1 is the only primary test, so no correction for multiple tests is made.

### Assumption violation or model non-convergence

If TabICLv2 cannot be run, its check is reported as not done. Any other departure from the code is listed in the paper with its reason.

### Reliability and robustness testing

- **Placebo weights:** the same comparison around weights 20 kg above each 100 lb milestone, which are round in neither unit. In the exploration sample it gave −4.4 points in the USA and −1.3 elsewhere, not 0. This is why a clear pull must exceed 5 points.

- **Other estimators:** plain difference, regression with splines, and TabICLv2 (tabicl 2.2.1, at most 25,000 training rows per fit, in random order with a fixed seed). They are reported whatever they show.

- **Known-answer test, done:** all four estimators were nearly unbiased in simulations of lifts made.

The complete script has been run on the exploration sample and gives the results of the report, apart from small changes for TabICLv2, whose answers depend on the order of its training rows.

### Exploratory analysis

Results by lift, sex, experience and single milestone, the average step and the kilograms gained may be shown. They are labelled exploratory. Lifters plan ahead, so the estimates describe behaviour around milestones and not the effect of placing a lifter there by chance.
