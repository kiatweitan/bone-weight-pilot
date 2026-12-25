# SPEC: Testing 袁天罡称骨算命 (bone-weight fortune telling) against real lives

Status: v0.6, 2026-12-25. Sections 3 to 7 are frozen. This is a published plan, not a formal preregistration.
Predecessor: [name-numerology-pilot](https://github.com/kiatweitan/name-numerology-pilot)

Log each change in `docs/decision_log.md`. After the plan is pushed to GitHub, report any change to sections 3 to 7 as a deviation.

## 1. Question

称骨 gives each person a weight from the lunar year, month, day and hour of birth. It says that the weight describes how life will go. Does it?

A null result must support a positive claim ("any effect is smaller than X"), not just "not significant".

**In scope:** one total weight per person, and outcomes that can be checked in records.
**Out of scope:** the 称骨 verses, BaZi, name numerology, zodiac signs, self-reported happiness, and any claim about Chinese populations specifically.

## 2. Decisions so far

| # | Decision | Reason |
|---|---|---|
| D1 | Use people with a recorded birth hour | The hour is one of the four weights (6 to 16钱). It was missing in the predecessor pilot |
| D2 | Drop the 203 Chinese names from the predecessor | No birth hours |
| D3 | Births from the Open Gauquelin Database (OGDB), outcomes from the cross-verified database of notable people (v0.4) | Both may be used for research at no cost. Astro-Databank requires a paid subscription and closes its site to AI agents |
| D4 | Gauquelin data are used (reversed in v0.4) | OGDB has an open licence, a separate field for local time, and readable occupation codes |
| D5 | One secondary outcome: distance from birthplace to place of death (v0.5) | It is already in the files. Marriage, children, wealth, health and violent death would need hand coding |
| D6 | Test the weight only, not the verse (v0.5) | Verses need a chosen edition and two raters, and the test was only exploratory |
| D7 | The main control for famous people is obscure people from OGDB, compared within birth year, field and country (v0.4) | They are real births, so rounded hours and birth seasons affect both groups in a similar way |
| D8 | Random births, keeping each person's own lunar birth year, are a second check (v0.4) | Real births are not spread evenly over hours and seasons |
| D9 | Every test uses every eligible person (v0.4) | The outcomes are already in the files, so a smaller sample would only lose power |

## 3. Scoring rules

Unit: 钱. 10钱 = 1两. Total = year + month + day + hour.

### 3.1 Main weight table

**Year (干支)**

| | | | | | |
|---|---|---|---|---|---|
| 甲子 12 | 乙丑 9 | 丙寅 6 | 丁卯 7 | 戊辰 12 | 己巳 5 |
| 庚午 9 | 辛未 8 | 壬申 7 | 癸酉 8 | 甲戌 15 | 乙亥 9 |
| 丙子 16 | 丁丑 8 | 戊寅 8 | 己卯 19 | 庚辰 12 | 辛巳 6 |
| 壬午 8 | 癸未 7 | 甲申 5 | 乙酉 15 | 丙戌 6 | 丁亥 16 |
| 戊子 15 | 己丑 7* | 庚寅 9 | 辛卯 12 | 壬辰 10 | 癸巳 7 |
| 甲午 15 | 乙未 6 | 丙申 5 | 丁酉 14 | 戊戌 14 | 己亥 9 |
| 庚子 7 | 辛丑 7 | 壬寅 9 | 癸卯 12 | 甲辰 8 | 乙巳 7 |
| 丙午 13 | 丁未 5 | 戊申 14 | 己酉 5 | 庚戌 9 | 辛亥 17 |
| 壬子 5 | 癸丑 7 | 甲寅 12 | 乙卯 8 | 丙辰 8 | 丁巳 6 |
| 戊午 19 | 己未 6 | 庚申 8 | 辛酉 16 | 壬戌 10 | 癸亥 6* |

\* A second source gives 己丑 8 and 癸亥 7. These are the only year weights on which the two sources differ. See S1 in section 7.4.

**Lunar month**

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | 7 | 18 | 9 | 5 | 16 | 9 | 15 | 18 | 8 | 9 | 5 |

**Lunar day**

| Days | Weights in order |
|---|---|
| 1–10 | 5, 10, 8, 15, 16, 15, 8, 16, 8, 16 |
| 11–20 | 9, 17, 8, 17, 10, 8, 9, 18, 5, 15 |
| 21–30 | 10, 9, 8, 9, 15, 18, 7, 8, 16, 6 |

**Hour (时辰)**

| 子 | 丑 | 寅 | 卯 | 辰 | 巳 | 午 | 未 | 申 | 酉 | 戌 | 亥 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 16 | 6 | 7 | 10 | 9 | 16 | 10 | 8 | 8 | 9 | 6 | 6 |

Sources: [k366](https://m.k366.com/gj/chenggu.htm) (main), [udn blog](https://blog.udn.com/giveman/3613197) (variant).
Both are websites. We have not found a citable printed edition, and the article must say so.

### 3.2 Calendar rules

| Issue | Main rule | Variant |
|---|---|---|
| Year boundary | Lunar New Year | 立春 |
| Leap month | Same weight as the regular month | From day 16, use the next month |
| Birth at 23:00–23:59 | 子 hour, same calendar day | 子 hour, next lunar day |
| Time exactly on a boundary (e.g. 9:00) | Counts as the later 时辰 (巳) | Counts as the earlier one (辰) |
| Clock | Recorded local time at the birthplace | Converted to China time (UTC+8) |

**Do not reuse `bazi()` from the predecessor's `scoring.py`.** Its year pillar changes at 立春. Use `getLunar().getYearInGanZhi()` from `lunar_python`.

Hour index: `((hour + 1) // 2) % 12`, with 子 = 0.

### 3.3 Test vectors

Main rules, computed with `lunar_python` 1.5.0.

| Local birth time | Year | Month | Day | Hour | Sum | Total |
|---|---|---|---|---|---|---|
| 1864-02-08 00:00 | 甲子 | 1 | 1 | 子 | 12+6+5+16 | 39 |
| 1879-04-15 11:00 | 己卯 | 3 | 24 | 午 | 19+18+9+10 | 56 |
| 1890-03-25 08:59 | 庚寅 | leap 2 | 5 | 辰 | 9+7+16+9 | 41 |
| 1890-03-25 09:00 | 庚寅 | leap 2 | 5 | 巳 | 9+7+16+16 | 48 |
| 1900-01-31 12:00 | 庚子 | 1 | 1 | 午 | 7+6+5+10 | 28 |
| 1904-06-17 22:59 | 甲辰 | 5 | 4 | 亥 | 8+5+15+6 | 34 |
| 1904-06-17 23:30 | 甲辰 | 5 | 4 | 子 | 8+5+15+16 | 44 |
| 1924-02-04 12:00 | 癸亥 | 12 | 30 | 午 | 6+5+6+10 | 27 |

Variant checks:
- 1900-01-31 falls before 立春, so the 立春 variant uses 己亥 (9) and gives 30.
- 1904-06-17 23:30 under the next-day variant uses day 5 (16) and gives 45.

### 3.4 Expected distribution

All day-and-hour slots from 1864-02-08 to 1924-02-04, equally weighted (262,932 slots):

| Quantity | Value |
|---|---|
| Mean, SD | 40.7钱, 8.12钱 |
| Median | 40钱 |
| Range | 21 to 71钱 |
| Share at 55钱 or more | 5.6% |
| Lowest and highest birth-year mean | 35.7 (1884), 50.6 (1879) |

- Birth-year means differ widely, so every test must handle birth year.
- With this table no birth can reach 72钱, although some versions of the song have a 7两2 verse.

## 4. Sample

Birth window: **1864-02-08 to 1924-02-04**, one full 甲子–癸亥 cycle. Everyone would now be over 102, so nearly all lifespans are complete.

### 4.1 Sources

| Source | Gives | Lacks |
|---|---|---|
| [OGDB](https://opengauquelin.org/downloads), file `ogdb-time.csv.zip` | Name, local birth date and time, place, occupation | Death date, fame |
| [Cross-verified database](https://doi.org/10.21410/7E4/RDAG3O), file `cross-verified-database.csv.gz` | Wikidata ID, birth and death year, sex, Wikipedia editions, readers, article length, coordinates | Birth month, day and hour |

`src/import_data.py` joins them.

### 4.2 Eligibility and matching

- **Eligible:** a valid *local* birth time (OGDB field `DATE`) inside the window. People with universal time only are excluded, because converting it back adds errors.
- **Match:** the same birth year, every family-name word, and at least one given-name word.
- **`famous = yes`:** exactly one match, not used by another OGDB person, birthplaces within 100 km when both are known, and **the same birth day in Wikidata**.
- **`famous = no`:** no match. These people are called *obscure*.
- **`famous = uncertain`:** everyone else. They are left out of all tests.

| Group | People |
|---|---|
| Eligible | 9,850 |
| Famous | 4,223 |
| Famous, with a death year | 4,156 |
| Obscure | 5,245 |
| Uncertain | 382 |

Every birth decade holds at least 389 famous people with a death year.

When the birth year was shifted by 7 years as a test, 0.6% of people still found a match. This is the approximate false-match rate.

**Check against Wikidata birth dates** (`src/check_matches.py`). Only the first row counts as famous:

| OGDB date compared with Wikidata | Matches |
|---|---|
| Same day | 4,223 (95.0% of those with a full date) |
| 1 day apart | 73 |
| More than 1 day apart | 148 |
| No full date in Wikidata | 17 |

- The 238 people in the other rows count as uncertain. S15 puts them back.
- Dropping them does not favour some hours: 5.4% are dropped for births from 22:00 to 01:59, and 5.3% for other births.
- Obscure people have no Wikidata entry, so their dates cannot be checked this way.

Most differences look like date errors in one of the sources, not wrong people. Wikidata may have copied some dates from the same collections, so this check is not fully independent.

### 4.3 Known data traps

1. **Rounded hours.** About 71% of times are whole hours, and 37% fall exactly on a 时辰 boundary. Always run the boundary variant and S7.
2. **Few births just after midnight.** The hour from 00:00 has 165 births, against about 410 expected. 子 is one of the heaviest hours, so this lowers the famous mean against random births (S13). It should affect H3 much less.
3. **Transcription errors.** OGDB lists 2,328 open issues, and only 75 times are tied to a birth certificate. Impossible dates and times are rejected.
4. **Wrong universal times.** Some are wrong by years. An offset above 14 hours counts as unknown.
5. **Wrong longitude signs.** Some OGDB longitudes have east and west reversed. The match accepts either sign. O2 does not use OGDB coordinates.
6. **Old calendars.** No conversion is needed. No eligible person was born in a place that used the Julian calendar, and no match differs from Wikidata by 12 or 13 days.
7. **Broken text.** A few names in the cross-verified file contain broken characters. These people can fail to match.

## 5. Outcomes

### 5.1 Main

| ID | Outcome | Prediction from 称骨 |
|---|---|---|
| H1 | Age at death, in complete years | Heavier people live longer |
| H2 | Eminence: number of Wikipedia language editions with an article, counted on one fixed date | Heavier people are more eminent |
| H3 | Mean weight of famous people against obscure people (section 5.3) | Famous people are heavier |

H2 tests *how* famous people are, among people in the cross-verified database. H3 tests whether being in it goes with a heavier weight.

H1 uses death year minus birth year, so an age can be one year too high.

**Counting rules for H2**
- Use the edition count in the cross-verified file (`number_wiki_editions`). It comes from one fixed dataset for everyone.
- Use the count as a rank. Do not split people into more groups.

### 5.2 Secondary

| ID | Dimension | Measure | Prediction |
|---|---|---|---|
| O2 | 离乡 Leaving home | Distance from birthplace to place of death, km | Heavier: shorter |

The coordinates come from the cross-verified file. People without both places are left out of this test. O1 and O3 to O6 were withdrawn in v0.5.

### 5.3 Controls for H3

**Main control: obscure people**

1. Put famous and obscure people into cells with the same lunar birth year, field and country group (France or other).
2. Compare the mean weight of famous and obscure people inside each cell.
3. Combine the cells with a regression that has one effect per cell. Report the gap in 钱.

- The comparison holds the year weight fixed, so H3 tests month, day and hour.
- Compare within field, because match rates differ: about 85% of politicians match, but 2% of religious figures.
- Obscure people are still selected professionals. They are not ordinary people.
- Some obscure people are in the cross-verified database but failed to match. This makes a real gap look smaller.

**Second control: random births (S11 to S13)**

1. For each famous person, keep the real lunar birth year.
2. Replace the date with a random day in that lunar year, and the time with a random one of the 12 时辰.
3. Score all random births and take the mean. Repeat 10,000 times.
4. The two-sided p-value is (k + 1) / (10,000 + 1), where k is the number of random means at least as far from the centre as the real mean.

- **Do not draw dates uniformly from the whole window.** Birth-year means run from 35.7 to 50.6钱.
- **Known bias:** with a smooth 20% swing in seasons and hours, the worst-case shift is about 0.4钱 (0.27 from month, 0.15 from hour). Missing midnight births add to it. Do not read a gap of 0.5钱 or less in S13 as evidence.
- **Cleanest version:** the lunar-day weight alone (S11). Lunar days fall evenly across the seasons, so this bias nearly vanishes.

## 6. Sample size

80% power, two-sided, from 4,000 simulated studies per effect size (`src/power.py`, `results/simulated/power.json`). H1 to H3 are Holm-corrected, shown at the strictest α = 0.05/3. O2 is one test at α = 0.05.

| Test | People | Smallest detectable effect |
|---|---|---|
| H1 and H2, correlation | 4,150 | 0.05 |
| H3, famous against obscure | 4,230 and 5,250 | 0.59钱 |
| O2, correlation | 4,000 | 0.05 |

False-positive rates and interval coverage are close to their nominal values. If there is no effect, H1, H2 and H3 almost always support "no meaningful effect".

## 7. Analysis

### 7.1 Main tests

- **H1 and H2:** partial Spearman correlation between weight and the outcome, adjusted for lunar birth year (cubic spline, 4 degrees of freedom), sex, field and country group.
- **H3:** regression with one effect per cell, as in section 5.3. Report the gap in 钱 with its interval.
- **Correction:** Holm across H1, H2 and H3.

### 7.2 Equivalence

- H1 and H2: the 90% interval lies within ±0.10.
- H3: the 90% interval for the gap lies within ±1.0钱.

Both limits are judgements of "too small to matter". A correlation of 0.10 explains 1% of the variation in an outcome. A gap of 1.0钱 is about one eighth of the spread (SD) of 称骨 weights.

| Result | Conclusion |
|---|---|
| Significant in the predicted direction | Evidence for 称骨; replicate before believing it |
| Significant in the opposite direction | Evidence against it |
| Not significant, inside the limit | No meaningful effect |
| Not significant, not inside the limit | Inconclusive |

### 7.3 Secondary test

O2: the same method as H1 and H2, with article length as an extra covariate. It has no equivalence limit and does not change the main conclusions.

### 7.4 Robustness

| ID | Check |
|---|---|
| S1 | Variant weights for 己丑 and 癸亥 |
| S2 | Each calendar variant in section 3.2, one at a time. The China-time variant uses only people with a known offset |
| S3 | Placebo: 10,000 tables with the weights shuffled within year, month, day and hour. Where does the real table rank? |
| S4 | Score everyone at all 12 hours. How much does the total depend on the hour? |
| S5 | Each part (year, month, day, hour) tested alone |
| S6 | Leave out athletes, whose birth months often cluster |
| S7 | Leave out births recorded exactly on a 时辰 boundary |
| S8 | H2 without the bot-heavy Wikipedia editions: Cebuano, Swedish, Waray, Egyptian Arabic, Vietnamese |
| S9 | Withdrawn in v0.4: the file marks almost nobody as known mainly for crimes |
| S10 | H2 with Wikipedia readers in 2015–2018 instead of editions |
| S11 | Lunar-day weight alone: famous against obscure, and famous against random births |
| S12 | Famous against random births weighted by real monthly birth counts, where available |
| S13 | Famous against random births, full weight |
| S14 | H3 with French births only |
| S15 | H1 to H3 with the 238 matches whose birth day is not confirmed |

Report every check, whatever it shows. Give effect sizes and 95% intervals throughout.

## 8. Permissions

**Settled on 2026-12-25.** Evidence is in `docs/permissions.md`.

| Source | Terms | What we must do |
|---|---|---|
| OGDB | CC-BY-SA-4, also GPL and FDL | Credit OGDB. Publish data derived from it under CC-BY-SA-4 |
| Cross-verified database | "It can be used for research purposes" | Cite Laouenan et al. (2022). Do not republish the file or its columns, because the record does not state redistribution terms |
| Astro-Databank | Paid research subscription | Not used. Do not collect from its site |

- **Published data:** OGDB ID, birth data, weights, Wikidata ID and `famous`. Readers can rebuild the outcomes with `src/import_data.py`.
- Source files and joined files stay in `data/raw/`, which is git-ignored. **Never commit them to a public repo.**

**Possible extension:** the [INSEE death file](https://www.data.gouv.fr/datasets/fichier-des-personnes-decedees/) (French Open Licence 2.0) could test lifespan in ordinary people without the hour weight. It is not part of this study. Anyone who republishes its records must remove the people on INSEE's opposition list.

## 9. Repository layout

```
spec.md
README.md
requirements.txt          pinned versions
docs/
  decision_log.md         date, decision, reason
  codebook.md             columns of the joined files
  permissions.md          terms of each source, with evidence
  analysis_plan.md        the plan, with file hashes
rules/
  weights_main.csv
  weights_variant.csv
src/
  bone_weight.py          scoring and variants
  clean_times.py          calendar and clock conversion
  import_data.py          joins the two sources
  check_matches.py        compares birth days with Wikidata
  simulate.py             simulated people with planted effects
  power.py
  charts.py               charts for the article
  analyze.py
tests/
data/
  raw/                    git-ignored
  final/                  publishable files and their hashes
results/                  written by scripts only
```

## 10. Milestones

- [x] **M1 Scoring.** `bone_weight.py`, the weight files and tests. Every vector in 3.3 and the distribution in 3.4 are reproduced.
- [x] **M2 Permissions.** Terms of both sources checked and logged.
- [x] **M3 Feasibility.** Eligible people are counted, matches are confirmed by birth day, and Julian dates are checked.
- **M4 Verses.** Withdrawn in v0.5.
- [x] **M5 Analysis code.** The pipeline runs on simulated data and recovers planted effects. Power is simulated.
- [x] **M6 Publish the plan.** Push `docs/analysis_plan.md`, the rules and the code to GitHub before the analysis is run. **Sections 3 to 7 freeze here.**
- **M7 Data.** Withdrawn in v0.5. There is no hand coding, and the joined files are ready.
- [x] **M8 Run once.** Confirmatory analysis, then robustness checks.
- [ ] **M9 Publish.** Medium article, code and permitted data, whatever the result.

**Do not compute a weight for a real person before M6.**

## 11. Limits to state in the article

- The sample is mostly Western. The study tests 称骨 as a universal claim about birth time.
- The study tests the weight, not the verses that go with it.
- The sample contains only notable people and professionals. It has no ordinary people.
- About 78% of the people were born in France.
- Most birth times come from older collections and are not tied to a birth certificate.
- Gauquelin collected many of these births for research on astrology. His selection could differ from a random draw of professionals.
- Wikipedia counts measure fame today, including notoriety, not honour in a person's lifetime.
- Recorded birth times are often rounded.
- AI assistance must be disclosed; the human author is responsible for the content.

## 12. Open items

- Citable printed source for the weight table. Without one, the article must say that the table comes from a website.
