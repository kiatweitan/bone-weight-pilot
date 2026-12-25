# Decision log

Decisions D1 to D7 are in `spec.md`, section 2. This file records later decisions and the choices that the code makes where the spec is silent. Entries are fixed once the plan is on GitHub.

| Date | Decision | Reason |
|---|---|---|
| 2026-12-25 | The p-value against random births is (k + 1) / (draws + 1), not k / draws | A simulated p-value must not be 0 |
| 2026-12-25 | The interval against random births is the gap ± z × the SD of the random means | The spec asks for an interval but gives no method |
| 2026-12-25 | H1 and H2: rank weight and outcome, remove birth year (natural cubic spline, 4 df), sex, field and country group, then correlate the residuals. Intervals use the Fisher transformation | The spec says "smooth curve" but gives no form. Simulated false-positive rates and coverage are correct |
| 2026-12-25 | "Birth year" is the lunar year, for covariates, strata and H3 | The year weight belongs to the lunar year |
| 2026-12-25 | The 立春 variant changes the year at the exact solar-term time | `lunar_python` also offers a whole-day version |
| 2026-12-25 | The "earlier" boundary variant applies only to a time exactly on the hour, e.g. 9:00 | Matches the wording of section 3.2 |
| 2026-12-25 | v0.4: OGDB and the cross-verified database replace Astro-Databank (D3, D4) | Astro-Databank needs a paid subscription and closes its site to AI agents. The new sources are free and larger |
| 2026-12-25 | v0.4: H3 compares famous with obscure people inside year × field × country cells (D7). Random births move to S11 to S13 (D8) | Real births share the same rounding and seasonal patterns |
| 2026-12-25 | v0.4: main tests use every eligible person, not a sample of 500 (D9) | Outcomes are already in the files |
| 2026-12-25 | v0.4: a match needs the same birth year, every family-name word and one given-name word, and birthplaces within 100 km when both are known | A year shift of 7 finds a match for 0.6% of people |
| 2026-12-25 | v0.4: country group is a new covariate | Lifespan and Wikipedia coverage differ between countries |
| 2026-12-25 | v0.4: S9 withdrawn, S13 and S14 added | The file marks almost nobody as known for crimes. 78% of births are French |
| 2026-12-25 | v0.4: a match counts only if Wikidata gives the same birth day. The other 238 are uncertain, and S15 puts them back | Simpler than a hand check, and it costs 5% of the famous group. The drop rate is the same near midnight as at other hours |
| 2026-12-25 | v0.5: verse test and outcomes O1 and O3 to O6 withdrawn | They need hand coding, an edition and extra raters. The study does not depend on them |
| 2026-12-25 | v0.5: equivalence limits are ±0.10 (H1, H2) and ±1.0钱 (H3), instead of ±0.15 and ±1.5钱 | The larger sample supports tighter limits. Chosen before any weight was computed |
| 2026-12-25 | v0.6: the plan is published on GitHub before the run, not registered on OSF | The result goes into a Medium article, not a journal |

## Checks of the spec

| Date | Check | Result |
|---|---|---|
| 2026-12-25 | Weight table against k366 | All 114 values match |
| 2026-12-25 | Variant values (己丑 8, 癸亥 7) against the udn blog | Not checked: the site refused the request (HTTP 403) |
| 2026-12-25 | Test vectors (3.3) and distribution (3.4) | Reproduced |
| 2026-12-25 | Seasonal and hourly bias (5.3) | Reproduced: 0.27钱 month, 0.15钱 hour, 0.002钱 day |
| 2026-12-25 | Matches against Wikidata birth dates | 95.0% agree to the day. 148 differ by more than 1 day |
| 2026-12-25 | Julian dates | None found |
| 2026-12-25 | Sample-size table (section 6) | Simulated. See `results/simulated/power.json` |
