# Analysis plan: does the 称骨 birth weight describe real lives?

Written on 2026-12-25, before the analysis was run. It is published on GitHub, not in a formal registry. Full design: `spec.md` v0.6.

## 1. Question and hypotheses

称骨 gives each person a weight from the lunar year, month, day and hour of birth. The tradition says that heavier people have better lives.

| ID | Hypothesis from 称骨 | Outcome |
|---|---|---|
| H1 | Heavier people live longer | Death year minus birth year |
| H2 | Heavier people are more eminent | Number of Wikipedia language editions |
| H3 | Famous people are heavier than obscure people | Weight, compared within lunar birth year, field and country group |
| O2 (secondary) | Heavier people die closer to home | Distance from birthplace to place of death |

All tests are two-sided. We expect no meaningful effect.

## 2. What we know already

- The data existed before this plan. We joined the births to the outcomes and counted people.
- We saw the distribution of recorded birth hours and minutes, the match rate per field, and summary statistics of the outcomes.
- **We have not computed a weight for any real person, and we have not related any outcome to a birth month, day or hour.** We did compare the birth hours of confirmed and unconfirmed matches.
- We tested the code on simulated people, and on the real outcomes with random fake birth times.

## 3. Data

- Births: Open Gauquelin Database (CC-BY-SA-4). Outcomes: cross-verified database of notable people (Laouenan et al., 2022).
- Eligible: a valid local birth time from 1864-02-08 to 1924-02-04.
- Famous: exactly one match on name and birth year, no conflict in birthplace, and the same birth day in Wikidata.
- Obscure: no match. Uncertain people are left out.
- Sample: 4,223 famous people (4,156 with a death year) and 5,245 obscure people. There is no further sampling or stopping rule.

## 4. Weights

The weight table and calendar rules are in `spec.md`, section 3, and `rules/weights_main.csv`. The table comes from a website, because we have not found a citable printed edition.

## 5. Analysis

- **H1, H2, O2:** partial Spearman correlation with weight, adjusted for lunar birth year (natural cubic spline, 4 degrees of freedom), sex, field and country group. O2 is also adjusted for log article length.
- **H3:** linear regression of weight on famous or obscure, with one effect for each combination of lunar birth year, field and country group.
- **Correction:** Holm across H1, H2 and H3, at 0.05. O2 is tested alone at 0.05.
- **Too small to matter:** within ±0.10 for H1 and H2, and within ±1.0钱 for H3, judged by the 90% interval.

| Result | Conclusion |
|---|---|
| Significant in the predicted direction | Evidence for 称骨, to be replicated |
| Significant in the opposite direction | Evidence against 称骨 |
| Not significant, 90% interval inside the limit | No meaningful effect |
| Not significant, 90% interval not inside the limit | Inconclusive |

**Power:** 80% to detect a correlation of 0.05 (H1, H2) and a gap of 0.59钱 (H3).

## 6. Robustness checks

S1 to S15 in `spec.md`, section 7.4. S9 is withdrawn, and S12 runs only if monthly birth counts are found. All results will be reported. They do not change the conclusions in section 5, but we will say so if a conclusion depends on one rule.

## 7. Known limits

- The sample is mostly French, and contains no ordinary people.
- 71% of birth times are whole hours, and 37% fall exactly on a 时辰 boundary.
- There are too few recorded births just after midnight.
- Dates of obscure people cannot be confirmed in Wikidata.

## 8. Run

One run, after this plan is pushed to GitHub:

```
.venv/bin/python src/analyze.py data/raw/births.csv data/raw/outcomes.csv results/main.json --seed 20261225
```

Any later change will be reported as a deviation. An AI assistant (Claude) helped to write the design and code. The author is responsible for the content.

## 9. File hashes (SHA-256)

```
825b67b88b5a91f6cab749f480c5f8abc0afa5f274983e2f1c834fef4b9e6542  rules/weights_main.csv
ad84b2083378145e12e88fdca3131cbb66a1177dace56e64b6dc07632a4296a2  rules/weights_variant.csv
27216e98bb36e1f72b6ea5126297cdbbeb5a5372c57bb87f77e36a38728860db  src/analyze.py
5141ec783c438396be6d9fe15c7e5d0673325c6c29262908c128686d82e60645  src/bone_weight.py
78cc00e3c280a3d1b77d29355c7463a79f9fb8c63574ebc47f0b992246933bf9  src/clean_times.py
64b15c7a1d5468ef8c79f3d2127d5eb2dfca64d298a150a52f9f0856346b3176  src/import_data.py
4cd3d37c0fca2f65a251f085733d84209e70447a42d8e9ba206902727cfee1a8  src/check_matches.py
382681ee876e6f71bc14625ae22b5023d282e83c71ac68dd442ec01ed46eb334  requirements.txt
c7cb47823a942a057f953416d2faa24afe6703762d6179221c4a3f2fd78402c3  data/raw/ogdb-time.csv.zip
fe44aa6f97cf9f6c12d040137f92a9f4d0fd1f50e28f7f5d80eeae29b487828d  data/raw/cross-verified-database.csv.gz
dd75af4509a4323e67b92b215b48371b84dd2da7cd0bced7ef15118ed95dce98  data/raw/wikidata_births.csv
0fe331d11fe4d04f168c6b3ed2ca6f62de98c39e0d820d28974e64cec3dfbb50  data/raw/births.csv
9adeddfa76c1b4d2946e9a35d383a4d158b49dd2635fdf2a727f8eef22483e09  data/raw/outcomes.csv
```
