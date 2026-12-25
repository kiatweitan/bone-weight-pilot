# Bone-weight pilot

This study tests whether 袁天罡称骨算命 (bone-weight fortune telling) describes real lives. The design is in [spec.md](spec.md). The two source files are joined, but **no weight has been computed for a real person**, and none may be before the plan is on GitHub. Files in `results/simulated/` come from simulated people and say nothing about 称骨.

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
.venv/bin/python src/analyze.py data/raw/births.csv data/raw/outcomes.csv results/main.json --seed N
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
| M8 and M9 | Not started. Do not run `analyze.py` on real data before M6 |
