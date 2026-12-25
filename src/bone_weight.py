"""称骨 scoring (spec section 3). Unit: 钱."""
import csv
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path

import numpy as np
from lunar_python import LunarMonth, Solar

RULES = Path(__file__).resolve().parent.parent / "rules"
GANZHI = ["甲乙丙丁戊己庚辛壬癸"[i % 10] + "子丑寅卯辰巳午未申酉戌亥"[i % 12] for i in range(60)]
HOURS = "子丑寅卯辰巳午未申酉戌亥"
KEYS = {
    "year": GANZHI,
    "month": [str(i) for i in range(1, 13)],
    "day": [str(i) for i in range(1, 31)],
    "hour": list(HOURS),
}
PARTS = list(KEYS)
WINDOW = (datetime(1864, 2, 8), datetime(1924, 2, 4))


@lru_cache
def load_weights(variant=False):
    """Return {part: weight array in KEYS order}. variant=True applies weights_variant.csv."""
    table = {}
    for name in ["weights_main.csv"] + (["weights_variant.csv"] if variant else []):
        with open(RULES / name, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                table[row["part"], row["key"]] = int(row["weight"])
    return {part: np.array([table[part, k] for k in keys]) for part, keys in KEYS.items()}


def on_boundary(t):
    return t.hour % 2 == 1 and t.minute == 0


@lru_cache(maxsize=None)
def lunar_date(year, month, day):
    lunar = Solar.fromYmd(year, month, day).getLunar()
    return lunar.getYearInGanZhi(), lunar.getMonth(), lunar.getDay()


def indices(t, year_rule="lunar", leap="same", late_zi="same", boundary="later"):
    """Positions of a local birth time in KEYS, as [year, month, day, hour].

    Variants: year_rule="lichun", leap="split", late_zi="next", boundary="earlier".
    """
    if boundary == "earlier" and on_boundary(t):
        t -= timedelta(minutes=1)
    hour = ((t.hour + 1) // 2) % 12
    if late_zi == "next" and t.hour == 23:
        t += timedelta(hours=1)
    year, month, day = lunar_date(t.year, t.month, t.day)
    if year_rule == "lichun":
        year = Solar.fromYmdHms(t.year, t.month, t.day, t.hour, t.minute, 0).getLunar().getYearInGanZhiExact()
    if leap == "split" and month < 0 and day >= 16:
        month = -month % 12 + 1
    return [GANZHI.index(year), abs(month) - 1, day - 1, hour]


def part_weights(idx, weights=None):
    """Weights of each part, shape (n, 4), for an (n, 4) array of indices."""
    weights = weights or load_weights()
    idx = np.asarray(idx)
    return np.stack([weights[p][idx[..., i]] for i, p in enumerate(PARTS)], axis=-1)


def score(t, weights=None, **rules):
    return int(part_weights(indices(t, **rules), weights).sum())


@lru_cache
def calendar_days():
    """Every day in the birth window: lunar year, month index, day index, Gregorian month."""
    rows = []
    t = WINDOW[0]
    while t <= WINDOW[1]:
        lunar = Solar.fromYmd(t.year, t.month, t.day).getLunar()
        year, month = lunar.getYear(), lunar.getMonth()
        for day in range(LunarMonth.fromYm(year, month).getDayCount()):
            rows.append((year, abs(month) - 1, day, t.month))
            t += timedelta(days=1)
    return np.array(rows)
