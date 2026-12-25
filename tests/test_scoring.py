from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from bone_weight import (GANZHI, calendar_days, indices, load_weights, part_weights,
                         score)
from clean_times import julian_to_gregorian, to_china_time

# spec 3.3
VECTORS = [
    ("1864-02-08 00:00", [12, 6, 5, 16], 39),
    ("1879-04-15 11:00", [19, 18, 9, 10], 56),
    ("1890-03-25 08:59", [9, 7, 16, 9], 41),
    ("1890-03-25 09:00", [9, 7, 16, 16], 48),
    ("1900-01-31 12:00", [7, 6, 5, 10], 28),
    ("1904-06-17 22:59", [8, 5, 15, 6], 34),
    ("1904-06-17 23:30", [8, 5, 15, 16], 44),
    ("1924-02-04 12:00", [6, 5, 6, 10], 27),
]


@pytest.mark.parametrize("when,parts,total", VECTORS)
def test_vectors(when, parts, total):
    t = datetime.fromisoformat(when)
    assert part_weights(indices(t)).tolist() == parts
    assert score(t) == total


@pytest.mark.parametrize("when,rules,total", [
    ("1900-01-31 12:00", {"year_rule": "lichun"}, 30),
    ("1904-06-17 23:30", {"late_zi": "next"}, 45),
    ("1890-03-25 09:00", {"boundary": "earlier"}, 41),
    ("1890-03-25 09:01", {"boundary": "earlier"}, 48),
])
def test_calendar_variants(when, rules, total):
    assert score(datetime.fromisoformat(when), **rules) == total


def test_leap_month_split():
    # leap 2 of 1890 starts on 03-21, so 04-04 is day 15 and 04-05 is day 16
    assert indices(datetime(1890, 4, 4), leap="split")[1:3] == [1, 14]
    assert indices(datetime(1890, 4, 5), leap="split")[1:3] == [2, 15]
    assert indices(datetime(1890, 4, 5))[1:3] == [1, 15]


def test_variant_table_changes_only_two_years():
    main, variant = load_weights(), load_weights(True)
    changed = [GANZHI[i] for i in np.flatnonzero(main["year"] != variant["year"])]
    assert changed == ["己丑", "癸亥"]
    assert score(datetime(1924, 2, 4, 12), variant) == 28


def test_expected_distribution():
    # spec 3.4
    w, cal = load_weights(), calendar_days()
    year_w = w["year"][(cal[:, 0] - 4) % 60]
    totals = (year_w + w["month"][cal[:, 1]] + w["day"][cal[:, 2]])[:, None] + w["hour"]
    assert totals.size == 262_932
    assert round(totals.mean(), 1) == 40.7
    assert round(totals.std(), 2) == 8.12
    assert np.median(totals) == 40
    assert (totals.min(), totals.max()) == (21, 71)
    assert round((totals >= 55).mean() * 100, 1) == 5.6
    by_year = pd.Series(totals.mean(axis=1)).groupby(cal[:, 0]).mean()
    assert (by_year.idxmin(), round(by_year.min(), 1)) == (1884, 35.7)
    assert (by_year.idxmax(), round(by_year.max(), 1)) == (1879, 50.6)


def test_julian_dates():
    assert julian_to_gregorian(1917, 10, 25) == datetime(1917, 11, 7)
    assert julian_to_gregorian(1870, 4, 10, 9, 30) == datetime(1870, 4, 22, 9, 30)
    assert julian_to_gregorian(1900, 2, 29) == datetime(1900, 3, 13)


def test_china_time():
    assert to_china_time(datetime(1900, 1, 1, 20), -5) == datetime(1900, 1, 2, 9)
