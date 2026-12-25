# Codebook

`src/import_data.py` writes both files to `data/raw/`.

## births.csv

| Column | Values |
|---|---|
| `id` | OGDB ID |
| `birth_local` | Gregorian local time as recorded, `YYYY-MM-DD HH:MM` |
| `utc_offset` | Hours from UTC. Blank if unknown or impossible |

## outcomes.csv

| Column | Values |
|---|---|
| `id` | Same as in `births.csv` |
| `famous` | `yes`, `no`, `uncertain` (spec section 4.2) |
| `field` | Group of the first OGDB occupation code. The groups are in `import_data.py` |
| `country` | `FR` or `other` |
| `wikidata`, `sex`, `occupation_detail` | From the cross-verified file. Blank if not famous |
| `bio_words` | Article length in words |
| `age_at_death` | Death year minus birth year (H1) |
| `editions`, `editions_no_bots`, `pageviews` | H2, S8, S10 |
| `O2` | Great-circle distance from birthplace to place of death, km |
