"""Simulated births and outcomes with planted effects, for testing the pipeline (M5)."""
from datetime import timedelta

import numpy as np
import pandas as pd

from bone_weight import WINDOW, calendar_days, load_weights

# share of people and share famous in each field, copied from the counts of import_data.py
FIELDS = {"arts": (0.17, 0.58), "aviation": (0.04, 0.45), "business": (0.05, 0.26), "medicine": (0.18, 0.14),
          "military": (0.11, 0.31), "politics": (0.09, 0.87), "religion": (0.06, 0.02), "science": (0.03, 0.83),
          "sports": (0.12, 0.65), "writing": (0.15, 0.61)}


def simulate(n=9700, seed=0, h1=0.0, h2=0.0, h3=0.0, secondary=0.0):
    """Return (births, outcomes). h1, h2, secondary: correlations with weight. h3: gap in 钱."""
    rng = np.random.default_rng(seed)
    w, cal = load_weights(), calendar_days()
    mdh = (w["month"][cal[:, 1]] + w["day"][cal[:, 2]])[:, None] + w["hour"]
    years = 1864 + np.arange(n) * 60 // n
    share, rate = np.array(list(FIELDS.values())).T
    field = rng.choice(len(FIELDS), n, p=share)
    famous = rng.random(n) < rate[field]
    day_ix, hour_ix = np.empty(n, int), np.empty(n, int)
    for y in np.unique(years):
        days = np.flatnonzero(cal[:, 0] == y)
        slot = mdh[days].astype(float).ravel()
        for group, shift in ((famous, h3), (~famous, 0)):
            p = np.exp(shift / slot.var() * (slot - slot.mean()))  # tilt towards heavier slots
            who = np.flatnonzero((years == y) & group)
            pick = rng.choice(slot.size, len(who), p=p / p.sum())
            day_ix[who], hour_ix[who] = days[pick // 12], pick % 12
    # whole hours, half of them on a 时辰 boundary; 子 uses 00:00 to stay on the same day
    clock = np.where(hour_ix == 0, 0, 2 * hour_ix - rng.integers(0, 2, n))
    births = pd.DataFrame({
        "id": np.arange(n),
        "birth_local": [WINDOW[0] + timedelta(days=int(d), hours=int(c)) for d, c in zip(day_ix, clock)],
        "utc_offset": rng.choice([0, 1, np.nan], n),
    })
    total = w["year"][(years - 4) % 60] + mdh[day_ix, hour_ix]
    z = (total - total.mean()) / total.std()

    def linked(r):
        return r * z + np.sqrt(1 - r**2) * rng.standard_normal(n)

    editions = np.exp(1.2 + linked(h2)).astype(int) + 1
    out = pd.DataFrame({
        "id": births["id"],
        "famous": np.where(famous, np.where(rng.random(n) < 0.05, "uncertain", "yes"), "no"),
        "wikidata": pd.Series(np.arange(n).astype(str)).where(famous),
        "field": np.array(list(FIELDS))[field],
        "country": rng.choice(["FR", "other"], n, p=[0.78, 0.22]),
        "sex": rng.choice(["Male", "Female"], n, p=[0.93, 0.07]),
        "bio_words": np.exp(rng.normal(8.7, 1, n)).astype(int),
        "age_at_death": np.clip(76.0 + 15 * linked(h1) + (years - 1894) / 10, 18, 106).round(),
        "editions": editions,
        "editions_no_bots": (editions * 0.95).astype(int),
        "pageviews": (editions * np.exp(rng.normal(7, 0.8, n))).astype(int),
        "O2": np.exp(5 + 2 * linked(-secondary)).round(),
    })
    known_only = ["sex", "bio_words", "age_at_death", "editions", "editions_no_bots", "pageviews", "O2"]
    out.loc[~famous, known_only] = np.nan
    return births, out
