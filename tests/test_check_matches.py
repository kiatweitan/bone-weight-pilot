import pandas as pd

from check_matches import difference


def test_difference():
    day = pd.Timestamp("1900-01-13")
    assert difference(day, []) is None
    assert difference(day, [pd.Timestamp("1899-12-01"), pd.Timestamp("1900-01-01")]) == 12
    assert difference(day, [pd.Timestamp("1900-01-15")]) == -2
