# Bone-weight pilot

This study tests whether 袁天罡称骨算命 (bone-weight fortune telling) describes real lives. The design is in [spec.md](spec.md). The plan was pushed to GitHub before the analysis was run once, on 2026-12-25. Files in `results/simulated/` come from simulated people and say nothing about 称骨.

## Result

**No meaningful effect** in any of the three main tests. The limits were ±0.10 for correlations and ±1.0钱 for the gap.

| Test | Estimate | 95% interval | Holm p |
|---|---|---|---|
| H1 Weight and lifespan | correlation 0.029 | −0.002 to 0.059 | 0.19 |
| H2 Weight and fame | correlation 0.012 | −0.018 to 0.043 | 0.86 |
| H3 Famous minus obscure | 0.10钱 | −0.26 to 0.46 | 0.86 |
| O2 Weight and distance from home (secondary) | correlation −0.004 | −0.035 to 0.027 | 0.81 (not corrected) |

![Main results](results/charts/main_results.png)

All robustness checks are in `results/main.json`. S12 was not run, because we have no monthly birth counts. The lifespan and distribution charts were made after the main run and are descriptive.

Birth records: [Open Gauquelin Database](https://opengauquelin.org/), CC-BY-SA-4. Outcomes: [Laouenan et al. (2022)](https://doi.org/10.1038/s41597-022-01369-4).

## Setup

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Data

Put `ogdb-time.csv.zip` and `cross-verified-database.csv.gz` in `data/raw/`. `docs/permissions.md` gives their sources, terms and hashes.

## Commands

```
.venv/bin/python src/import_data.py
.venv/bin/python src/check_matches.py
.venv/bin/python src/import_data.py
.venv/bin/python -m pytest
.venv/bin/python src/power.py results/simulated/power.json --seed 20261225
.venv/bin/python src/analyze.py data/raw/births.csv data/raw/outcomes.csv results/main.json --seed 20261225
.venv/bin/python src/charts.py
```

`docs/codebook.md` defines the columns of the two input files.

## Milestones

| Milestone | Status |
|---|---|
| M1 Scoring | Done |
| M2 Permissions | Done. See `docs/permissions.md` |
| M3 Feasibility | Done |
| M4 Verses | Withdrawn |
| M5 Analysis code | Done |
| M6 Plan published | `docs/analysis_plan.md` |
| M7 Data | Withdrawn: no hand coding |
| M8 Run | Done once. See `results/main.json` |
| M9 Publish | Article in progress |
