"""Compare matched people with Wikidata birth dates (spec section 4.2).

Writes data/raw/wikidata_births.csv. Run import_data.py before and after this script.
Usage: python src/check_matches.py
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

from import_data import RAW, read_ogdb

URL = "https://query.wikidata.org/sparql"
QUERY = """SELECT ?p ?dob ?precision ?calendar ?pLabel ?placeLabel ?jobLabel WHERE {
  VALUES ?p { %s }
  OPTIONAL { ?p p:P569/psv:P569 ?v. ?v wikibase:timeValue ?dob; wikibase:timePrecision ?precision;
             wikibase:timeCalendarModel ?calendar. }
  OPTIONAL { ?p wdt:P19 ?place. }
  OPTIONAL { ?p wdt:P106 ?job. }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,fr,de,it,es,nl,mul". } }"""


def fetch(ids):
    data = urllib.parse.urlencode({"query": QUERY % " ".join(f"wd:{i}" for i in ids), "format": "json"}).encode()
    request = urllib.request.Request(URL, data, {"User-Agent": "birth-record-check/0.1",
                                                 "Accept": "application/sparql-results+json"})
    with urllib.request.urlopen(request, timeout=70) as r:
        rows = json.load(r)["results"]["bindings"]
    return [{k: v["value"].rsplit("/", 1)[-1] for k, v in row.items()} for row in rows]


def difference(ogdb_day, days):
    """Smallest difference in days between the OGDB date and any full Wikidata date."""
    gaps = [(ogdb_day - d).days for d in days]
    return min(gaps, key=abs) if gaps else None


if __name__ == "__main__":
    out = pd.read_csv(RAW / "outcomes.csv", usecols=["id", "wikidata"])
    out = out[out["wikidata"].notna()].merge(read_ogdb(), left_on="id", right_on="OGID")
    rows, ids = [], out["wikidata"].tolist()
    for start in range(0, len(ids), 400):
        rows += fetch(ids[start:start + 400])
        time.sleep(1)
    w = pd.DataFrame(rows)
    full = w[(w["precision"] == "11") & w["dob"].str.match(r"\d{4}-\d\d-\d\d")]
    days = full.groupby("p")["dob"].agg(lambda s: sorted({pd.Timestamp(d[:10]) for d in s}))
    join = lambda s: "; ".join(sorted(set(s.dropna())))
    info = w.groupby("p").agg(wikidata_name=("pLabel", "first"), wikidata_place=("placeLabel", join),
                              wikidata_occupation=("jobLabel", join),
                              julian=("calendar", lambda s: (s == "Q1985786").any()))
    out = out.merge(info, left_on="wikidata", right_index=True, how="left")
    out["wikidata_births"] = [days.get(i, []) for i in out["wikidata"]]
    out["day_difference"] = [difference(pd.Timestamp(d[:10]), b) for d, b in zip(out["DATE"], out["wikidata_births"])]
    out["wikidata_births"] = out["wikidata_births"].map(lambda b: "; ".join(str(d.date()) for d in b))
    out = out.rename(columns={"DATE": "ogdb_birth", "PLACE": "ogdb_place", "CY": "ogdb_country", "OCCU": "ogdb_occupation"})
    out["ogdb_name"] = out["GNAME"] + " " + out["FNAME"]
    out["link"] = "https://www.wikidata.org/wiki/" + out["wikidata"]
    columns = ["id", "ogdb_name", "wikidata_name", "ogdb_birth", "wikidata_births", "day_difference", "ogdb_place",
               "ogdb_country", "wikidata_place", "ogdb_occupation", "wikidata_occupation", "julian", "link"]
    out[columns].to_csv(RAW / "wikidata_births.csv", index=False)
