# Permissions

**Settled on 2026-12-25 for the two sources that the study uses.** This is a reading of the published terms, not legal advice.

## Open Gauquelin Database (OGDB): used

- The [About page](https://opengauquelin.org/about) says: "The content of this site and related software are released under the following licences": GPL, FDL and CC-BY-SA-4. The home page says the data "are released under a Creative Commons license".
- We use CC-BY-SA-4. Credit OGDB, link to the licence, say what was changed, and publish data derived from OGDB under the same licence.
- File: `ogdb-time.csv.zip`, downloaded 2026-12-25 from <https://opengauquelin.org/downloads>
- SHA-256: `c7cb47823a942a057f953416d2faa24afe6703762d6179221c4a3f2fd78402c3`

## Cross-verified database of notable people: used

- The [DataCite record](https://api.datacite.org/dois/10.21410/7E4/RDAG3O) says that the dataset "can be used for research purposes" and that the paper should be cited instead of the data.
- Citation: Laouenan, M., Bhargava, P., Eyméoud, J.-B., Gergaud, O., Plique, G. & Wasmer, E. (2022). A cross-verified database of notable people, 3500BC-2018AD. *Scientific Data* 9, 290. DOI 10.1038/s41597-022-01369-4. Free copy: <https://pmc.ncbi.nlm.nih.gov/articles/PMC9184645/>
- The paper is under CC BY 4.0. The dataset record names no licence, so do not republish the file or its columns.
- File: `cross-verified-database.csv.gz`, supplied by the author of this study on 2026-12-25
- SHA-256: `fe44aa6f97cf9f6c12d040137f92a9f4d0fd1f50e28f7f5d80eeae29b487828d`

## INSEE death file: possible extension, not used

- French Open Licence 2.0, from the [data.gouv.fr record](https://www.data.gouv.fr/datasets/fichier-des-personnes-decedees/).
- Anyone who republishes records must remove the people on INSEE's opposition list.

## Astro-Databank: not used

- The [licensing page](https://www.astro.com/astro-databank/Help:Licensing) says: "Researchers also need to purchase a subscription of at least one year."
- [robots.txt](https://www.astro.com/robots.txt) closes the site to the agent `anthropic-ai`. Do not use Claude to collect records from it.
