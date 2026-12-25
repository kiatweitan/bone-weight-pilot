import pandas as pd

from import_data import build, confirm, field_of, parse

OGDB = pd.DataFrame(
    [("a", "DURAND", "Paul", "1880-05-01 09:00", "1880-05-01 08:51", "2.35", "48.85", "FR", "painter"),
     ("b", "MÜLLER", "Karl", "1890-01-02 10:00", "", "0", "0", "DE", "physician"),
     ("c", "PETIT", "Jean", "1900-03-04 11:30", "1893-03-04 11:21", "2.35", "48.85", "FR", "cyclist+executive"),
     ("d", "ROUX", "Anne", "1901-03-04 11:30", "", "-2.35", "48.85", "FR", "actor"),
     ("e", "BLANC", "Luc", "1902-03-04 11:30", "", "2.35", "48.85", "FR", "writer"),
     ("f", "NOIR", "Guy", "1903-03-04 11:30", "", "2.35", "48.85", "FR", "writer")],
    columns=["OGID", "FNAME", "GNAME", "DATE", "DATE-UT", "LG", "LAT", "CY", "OCCU"])
NOTABLE = pd.DataFrame(
    [("Q1", "1880", "1950", "Paul_Durand", "2.35", "48.85"),
     ("Q2", "1890", "1960", "Karl_Müller_(Arzt)", "13.4", "52.5"),
     ("Q3", "1901", "1970", "Anne_Roux", "2.35", "48.85"),
     ("Q4", "1902", "1970", "Luc_Blanc", "-73.0", "40.0"),
     ("Q5", "1903", "1970", "Guy_Noir", "2.35", "48.85"),
     ("Q6", "1903", "", "Guy_Noir_(fils)", "2.35", "48.85")],
    columns=["wikidata_code", "birth", "death", "name", "bplo1", "bpla1"]).assign(
    gender="Male", level3_main_occ="x", number_wiki_editions="2", list_wikipedia_editions="frwiki|cebwiki",
    wiki_readers_2015_2018="10", total_count_words_b="500", dplo1="2.35", dpla1="48.85")


def test_build():
    births, out = build(OGDB, NOTABLE)
    # a: match, b: match without coordinates, c: no namesake, d: match with the longitude sign reversed,
    # e: namesake born far away, f: two namesakes
    assert out["famous"].tolist() == ["yes", "yes", "no", "yes", "uncertain", "uncertain"]
    assert out["wikidata"].tolist()[:2] == ["Q1", "Q2"] and out["wikidata"].isna().sum() == 3
    assert out["age_at_death"][0] == 70 and out["O2"][0] == 0 and out["editions_no_bots"][0] == 1
    assert out["field"].tolist() == ["arts", "medicine", "sports", "arts", "writing", "writing"]
    assert births["utc_offset"][0] == 0.15
    assert pd.isna(births["utc_offset"][2])  # universal time wrong by years


def test_duplicate_matches_are_uncertain():
    twice = pd.concat([OGDB.head(1), OGDB.head(1).assign(OGID="z")], ignore_index=True)
    assert build(twice, NOTABLE)[1]["famous"].tolist() == ["uncertain", "uncertain"]


def test_only_same_day_matches_stay_famous():
    out = build(OGDB, NOTABLE)[1]
    checked = pd.DataFrame({"id": ["a", "b"], "day_difference": [0, 1]})  # d has no Wikidata date
    assert confirm(out, checked)["famous"].tolist() == ["yes", "uncertain", "no", "uncertain", "uncertain", "uncertain"]


def test_impossible_times_are_rejected():
    times = pd.Series(["1923-03-31 24:35", "1893-12-47 15:30", "1900-01-01", "", "1900-01-01 09:55:17"])
    assert parse(times).notna().tolist() == [False, False, False, False, True]


def test_field_of():
    assert field_of("military-personnel+politician") == "military"
    assert field_of("boxer") == "sports" and field_of("") == "other"
