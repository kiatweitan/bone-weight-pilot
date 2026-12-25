# 称骨算命 (bone-weight fortune telling) vs. real lives

称骨算命 gives each person a "bone weight" from the lunar year, month, day and hour of birth. Heavier people are said to have better lives. This repo tests that claim on 9,468 people with a recorded birth hour.

**Short answer: no.** Weight has no meaningful link with lifespan or fame, and famous people are not heavier than obscure people.

| Test | Estimate | 95% interval | p | Holm p | "Too small to matter" limit |
|---|---|---|---|---|---|
| H1 Weight and age at death (n = 4,156) | ρ = 0.029 | −0.002 to 0.059 | 0.065 | 0.19 | ±0.10 |
| H2 Weight and number of Wikipedia editions (n = 4,156) | ρ = 0.012 | −0.018 to 0.043 | 0.43 | 0.86 | ±0.10 |
| H3 Famous minus obscure (n = 4,223 and 5,245) | 0.10钱 | −0.26 to 0.46 | 0.57 | 0.86 | ±1.0钱 |
| O2 Weight and distance from birthplace to place of death (n = 3,965, secondary) | ρ = −0.004 | −0.035 to 0.027 | 0.81 | not corrected | none |

For H1 to H3, the 90% interval lies inside the limit, so the planned conclusion is "no meaningful effect". The unit is 钱 (qian); 10钱 = 1两.

![Main results](results/charts/main_results.png)
![Weights of famous and obscure people](results/charts/distributions.png)
![Age at death by weight](results/charts/lifespan.png)

The [plan, rules and code](https://github.com/kiatweitan/bone-weight-pilot/commit/8e865433fc0f54f630b5e8afaf502d1ab8ddb90d) were pushed before any weight was computed for a real person. The analysis was then [run once](https://github.com/kiatweitan/bone-weight-pilot/commit/8d84cf2). This is a publicly posted plan, not a formal preregistration. The data already existed, and `docs/analysis_plan.md` lists what had been seen.

## Method

### 1. Scoring

The total is the sum of four table weights: lunar year (60 干支), month (12), day (30) and 时辰 (12). `rules/weights_main.csv` holds the table.

Example: 1879-03-14 11:30 (Einstein) is 己卯 year (19), month 2 (7), day 22 (9), 午 hour (10). The total is 45钱, or 4两5钱.

| Rule | Main analysis | Variant (S2) |
|---|---|---|
| Year changes at | Lunar New Year | 立春 |
| Leap month | Same weight as the regular month | From day 16, the next month |
| Birth at 23:00–23:59 | 子 hour, same day | 子 hour, next day |
| Time exactly on a boundary, e.g. 9:00 | Later 时辰 | Earlier 时辰 |
| Clock | Local time as recorded | China time (UTC+8) |

Over all days and hours from 1864-02-08 to 1924-02-04, the mean is 40.7钱, the SD is 8.12 and the range is 21 to 71. The tests check this distribution and eight worked examples.

### 2. Sample

| Step | People |
|---|---|
| Records with a birth time in the Open Gauquelin Database (OGDB) | 24,539 |
| Valid **local** time, born 1864-02-08 to 1924-02-04 (one 60-year cycle) | 9,850 |
| → **Famous:** one match in the cross-verified database of notable people, and the same birth day in Wikidata | 4,223 |
| → **Obscure:** no match | 5,245 |
| → **Uncertain:** left out | 382 |

A match needs the same birth year, every family-name word, at least one given-name word, and birthplaces within 100 km when both are known. When we shifted the birth year by 7 years as a test, 0.6% of people still found a match.

### 3. Tests

- **H1, H2, O2: partial Spearman correlation.** Rank the weight and the outcome. Regress both on the covariates, then correlate the residuals. The covariates are lunar birth year (natural cubic spline, 4 df), sex, field and country group (France or other). O2 also uses log article length. Intervals use the Fisher transformation.
- **H3: fixed-effects regression.** Regress weight on famous (1) or obscure (0), with one effect for each lunar year × field × country cell. This compares people of the same birth year, field and country group.
- **Why birth year matters:** the year weight is the same for everyone born in one lunar year. Average weights run from 35.7钱 (1884) to 50.6钱 (1879), so a comparison across years would mix weight with changes between generations.
- **Multiple tests:** Holm correction across H1 to H3.
- **Equivalence:** "no meaningful effect" needs a non-significant result **and** a 90% interval inside the limit. This is the same as two one-sided tests at 5%.

### 4. Power

From 4,000 simulated studies per effect size, at α = 0.05/3 (`src/power.py`):

| Test | Smallest effect found 80% of the time | False-positive rate (target 0.0167) |
|---|---|---|
| H1, H2 | ρ = 0.053 | 0.0175 |
| H3 | 0.59钱 | 0.0165 |

### 5. Robustness checks

| Check | H1 (ρ) | H2 (ρ) | H3 (钱) |
|---|---|---|---|
| **Main analysis** | 0.029 | 0.012 | 0.10 |
| S1 Second version of the weight table | 0.028 | 0.012 | 0.10 |
| S2 Year changes at 立春 | 0.029 | 0.011 | 0.10 |
| S2 Leap month split | 0.028 | 0.011 | 0.17 |
| S2 23:00 births count as the next day | 0.028 | 0.017 | −0.04 |
| S2 Boundary times count as the earlier 时辰 | **0.035** | 0.007 | 0.09 |
| S2 China time (people with a known offset) | 0.033 | −0.009 | −0.25 |
| S5 Year weight alone | 0.008 | −0.011 | – |
| S5 Month weight alone | **0.037** | 0.004 | −0.11 |
| S5 Day weight alone | 0.007 | 0.023 | 0.13 |
| S5 Hour weight alone | −0.004 | 0.014 | 0.08 |
| S6 Without athletes | 0.032 | 0.023 | 0.06 |
| S7 Without births on a 时辰 boundary | 0.030 | −0.010 | 0.29 |
| S14 French births only | – | – | 0.22 |
| S15 With the 238 matches whose birth day is not confirmed | 0.026 | 0.010 | 0.08 |

**Bold** means p < 0.05 before any correction (0.024 and 0.017). There are 44 such tests, and chance alone gives about 2. The month result could also reflect birth season, which this study does not separate from the month weight.

- **S3, shuffled tables:** we shuffled the weights 10,000 times within year, month, day and hour. The share of shuffled tables with an effect at least as large as the real table is 11% (H1), 43% (H2) and 60% (H3).
- **S4, the hour:** the hour can change a person's total by up to 10钱.
- **S8 and S10, other fame measures:** without bot-heavy Wikipedia editions, ρ = 0.011. With Wikipedia readers in 2015–2018, ρ = 0.022.
- **S11 and S13, random births:** famous people differ from random births in the same lunar years by −0.16钱 (p = 0.15), and by 0.01钱 on the day weight alone (p = 0.85).
- S9 was withdrawn before the run. S12 was not run, because we have no monthly birth counts.

`results/main.json` holds every estimate, interval and p-value. The distribution and lifespan charts were made after the main run and are descriptive.

## Reproduce

Requires Python 3.14 (the version we used; the pinned packages may not install on older versions).

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest
```

Put the two source files in `data/raw/`. `docs/permissions.md` gives their terms and hashes.
- `ogdb-time.csv.zip` from [OGDB downloads](https://opengauquelin.org/downloads)
- `cross-verified-database.csv.gz` from [Sciences Po](https://doi.org/10.21410/7E4/RDAG3O)

```
.venv/bin/python src/import_data.py          # joins the sources
.venv/bin/python src/check_matches.py        # fetches birth days from Wikidata
.venv/bin/python src/import_data.py          # keeps only confirmed matches
.venv/bin/python src/analyze.py data/raw/births.csv data/raw/outcomes.csv results/main.json --seed 20261225
.venv/bin/python src/export_people.py
.venv/bin/python src/charts.py
.venv/bin/python src/power.py results/simulated/power.json --seed 20261225
```

Wikidata changes over time, so a new download can confirm slightly different matches.

## Files

| Path | What it is |
|---|---|
| `data/final/people.csv` | Every person: birth time, lunar date, the four weights, the total and the group |
| `results/main.json` | All results |
| `results/simulated/power.json` | Power simulation (simulated people only) |
| `rules/` | Weight tables |
| `src/bone_weight.py` | Scoring and calendar rules |
| `src/import_data.py`, `src/check_matches.py` | Joining and checking the sources |
| `src/analyze.py` | All tests |
| `docs/analysis_plan.md` | The plan, with file hashes |
| `spec.md` | Full design |
| `docs/codebook.md`, `docs/decision_log.md`, `docs/permissions.md` | Columns, decisions, and data terms |

## Limitations

- About 78% of the people were born in France. None of the groups is a Chinese sample.
- There are no ordinary people. The obscure group consists of professionals who were in a historical collection.
- 71% of birth times are whole hours, and 37% fall exactly on a 时辰 boundary. Few births are recorded just after midnight.
- Birth days are confirmed for the famous group only.
- Age at death is death year minus birth year, so it can be one year too high.
- Wikipedia editions measure fame today, including notoriety.
- The weight table comes from a website. We found no citable printed edition.
- The verses that go with each weight were not tested.

## Data and credits

- Birth records: [Open Gauquelin Database](https://opengauquelin.org/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We filtered the records, and added weights and groups.
- Lives and fame: [Laouenan et al. (2022)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9184645/), *Scientific Data* 9, 290, DOI 10.1038/s41597-022-01369-4.
- `data/final/people.csv` and the charts are shared under CC BY-SA 4.0.

Earlier project: [Chinese name numerology vs. real lives](https://github.com/kiatweitan/name-numerology-pilot).

## AI use

The AI assistant Claude (Anthropic) helped with the design, code, statistics, charts and text, under the direction of the author, who is responsible for the content.
