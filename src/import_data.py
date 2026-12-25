"""Join OGDB births to the cross-verified dataset of notable people (spec section 4).

Writes data/raw/births.csv and data/raw/outcomes.csv. Computes no weights.
Usage: python src/import_data.py
"""
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
OGDB = RAW / "ogdb-time.csv.zip"
NOTABLE = RAW / "cross-verified-database.csv.gz"
FIRST_DAY, LAST_DAY = "1864-02-08", "1924-02-04"
MAX_KM = 100
BOT_HEAVY = {"cebwiki", "svwiki", "warwiki", "arzwiki", "viwiki"}
# by the first OGDB occupation code; every other code is a sport or "other"
FIELD_CODES = {
    "medicine": "physician",
    "military": "military-personnel",
    "aviation": "aircraft-pilot",
    "politics": "politician revolutionary suffragette monarch",
    "religion": "catholic-priest religious-leader saint mystic",
    "business": "executive",
    "science": "scientist mathematician physicist engineer computer-scientist naturalist "
               "social-scientist political-economist humanities-scholar historian-of-science romanist",
    "writing": "writer journalist novelist poet fictional-writer factual-writer",
    "arts": "painter actor musician conductor-of-military-band artist composer singer opera-singer "
            "cartoonist conductor dancer architect photographer pianist sculptor graphic-artist",
    "other": "miscelaneous partner-of-celebrity lawyer jurist",
}
FIELD = {code: field for field, codes in FIELD_CODES.items() for code in codes.split()}


def field_of(occupation):
    code = occupation.split("+")[0]
    return FIELD.get(code, "sports") if code else "other"


def tokens(name):
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return frozenset(re.sub("[^a-z]+", " ", plain).split())


def km(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def number(series):
    return pd.to_numeric(series, errors="coerce").to_numpy(float, copy=True)


def parse(times):
    """Local or universal time to the minute. NaT if absent or impossible, such as 24:35 or 12-47."""
    return pd.to_datetime(times.str[:16], format="%Y-%m-%d %H:%M", errors="coerce")


def read_ogdb(path=OGDB):
    d = pd.read_csv(path, sep=";", dtype=str, keep_default_na=False)
    day = d["DATE"].str[:10]
    d = d[(day >= FIRST_DAY) & (day <= LAST_DAY) & (d["DATE"].str.len() >= 16) & parse(d["DATE"]).notna()]
    return d.sort_values("OGID").reset_index(drop=True)


def read_notable(path=NOTABLE):
    cols = ["wikidata_code", "birth", "death", "name", "gender", "level3_main_occ", "number_wiki_editions",
            "list_wikipedia_editions", "wiki_readers_2015_2018", "total_count_words_b",
            "bplo1", "bpla1", "dplo1", "dpla1"]
    chunks = pd.read_csv(path, usecols=cols, dtype=str, keep_default_na=False, encoding="utf-8",
                         encoding_errors="replace", chunksize=200_000)
    c = pd.concat(k[pd.to_numeric(k["birth"], errors="coerce").between(1864, 1924)] for k in chunks)
    return c.reset_index(drop=True)


def match(ogdb, notable):
    """Row in notable for each OGDB person: -1 no match, -2 uncertain."""
    index = defaultdict(set)
    names = [tokens(n) for n in notable["name"]]
    for i, (name, year) in enumerate(zip(names, notable["birth"].astype(float).astype(int))):
        for word in name:
            index[year, word].add(i)
    lon, lat = number(ogdb["LG"]), number(ogdb["LAT"])
    missing = (lon == 0) & (lat == 0)
    lon[missing] = np.nan
    blon, blat = number(notable["bplo1"]), number(notable["bpla1"])
    rows = []
    for k, p in enumerate(ogdb.itertuples()):
        family, given = tokens(p.FNAME), tokens(p.GNAME)
        year = int(p.DATE[:4])
        found = set.intersection(*(index.get((year, w), set()) for w in family)) if family else set()
        found = [i for i in found if not given or given & names[i]]
        if len(found) != 1:
            rows.append(-2 if found or not family else -1)
            continue
        i = found[0]
        # some OGDB longitudes have the wrong sign
        far = min(km(lon[k], lat[k], blon[i], blat[i]), km(-lon[k], lat[k], blon[i], blat[i]))
        rows.append(-2 if far > MAX_KM else i)
    rows = pd.Series(rows)
    rows[(rows >= 0) & rows.duplicated(keep=False)] = -2
    return rows.to_numpy()


def confirm(outcomes, checked):
    """Make a match uncertain unless Wikidata gives the same birth day."""
    same = outcomes["id"].isin(checked.loc[checked["day_difference"] == 0, "id"])
    return outcomes.assign(famous=outcomes["famous"].mask((outcomes["famous"] == "yes") & ~same, "uncertain"))


def build(ogdb, notable):
    row = match(ogdb, notable)
    local, ut = parse(ogdb["DATE"]), parse(ogdb["DATE-UT"])
    offset = ((local - ut).dt.total_seconds() / 3600).round(4)
    births = pd.DataFrame({"id": ogdb["OGID"], "birth_local": ogdb["DATE"].str[:16],
                           "utc_offset": offset.where(offset.abs() <= 14)})  # some DATE-UT are wrong by years
    m = notable.reindex(np.where(row >= 0, row, -1)).reset_index(drop=True)
    editions = m["list_wikipedia_editions"].fillna("").map(lambda s: set(s.split("|")) - {""})
    out = pd.DataFrame({
        "id": ogdb["OGID"],
        "famous": np.select([row >= 0, row == -1], ["yes", "no"], "uncertain"),
        "field": ogdb["OCCU"].map(field_of),
        "country": np.where(ogdb["CY"] == "FR", "FR", "other"),
        "wikidata": m["wikidata_code"],
        "sex": m["gender"],
        "occupation_detail": m["level3_main_occ"],
        "bio_words": number(m["total_count_words_b"]),
        "age_at_death": number(m["death"]) - number(m["birth"]),
        "editions": number(m["number_wiki_editions"]),
        "editions_no_bots": editions.map(lambda s: len(s - BOT_HEAVY)).where(row >= 0),
        "pageviews": number(m["wiki_readers_2015_2018"]),
        "O2": km(number(m["bplo1"]), number(m["bpla1"]), number(m["dplo1"]), number(m["dpla1"])).round(1),
    })
    return births, out


if __name__ == "__main__":
    births, outcomes = build(read_ogdb(), read_notable())
    checked = RAW / "wikidata_births.csv"
    if checked.exists():
        outcomes = confirm(outcomes, pd.read_csv(checked))
    else:
        print("birth days not confirmed yet: run check_matches.py, then this script again")
    births.to_csv(RAW / "births.csv", index=False)
    outcomes.to_csv(RAW / "outcomes.csv", index=False)
    famous = outcomes[outcomes["famous"] == "yes"]
    print("people", len(births), "| utc_offset known", int(births["utc_offset"].notna().sum()))
    print(outcomes["famous"].value_counts().to_dict())
    print("famous with: age", famous["age_at_death"].notna().sum(), "| O2", famous["O2"].notna().sum())
    print(outcomes.groupby("field")["famous"].value_counts().unstack(fill_value=0))
