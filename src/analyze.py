"""Main tests, secondary test and robustness checks (spec section 7).

Usage: python src/analyze.py births.csv outcomes.csv out.json --seed N [--birth-counts counts.csv]

docs/codebook.md defines the columns.
counts.csv (S12): month (1-12), births
"""
import argparse
import json

import numpy as np
import pandas as pd
from patsy import dmatrix
from scipy import stats
from statsmodels.stats.multitest import multipletests

from bone_weight import PARTS, calendar_days, indices, load_weights, on_boundary, part_weights
from clean_times import to_china_time

RHO_LIMIT = 0.10
GAP_LIMIT = 1.0
NSIM = 10_000


# ---------- H1, H2 and O2 ----------

def covariates(df, extra=()):
    terms = ["cr(year, df=4)"] + [f"C({c})" for c in ("sex", "field", "country") if df[c].nunique() > 1]
    return np.asarray(dmatrix(" + ".join(terms + list(extra)), df))


def rank_residuals(values, X):
    """Residuals of ranks on X. values: (n,) or (tables, n)."""
    q, s, _ = np.linalg.svd(X, full_matrices=False)
    q = q[:, s > s[0] * 1e-10]
    r = stats.rankdata(values, axis=-1)
    return r - (r @ q) @ q.T, q.shape[1]


def partial_spearman(x, y, X):
    rx, k = rank_residuals(np.asarray(x, float), X)
    ry, _ = rank_residuals(np.asarray(y, float), X)
    rho = float(rx @ ry / np.sqrt((rx @ rx) * (ry @ ry)))
    n = len(rx)
    dof = n - k - 1
    t = rho * np.sqrt(dof / (1 - rho**2))
    se = 1 / np.sqrt(dof - 2)

    def interval(level):
        half = stats.norm.ppf(0.5 + level / 2) * se
        return [float(v) for v in np.tanh(np.arctanh(rho) + np.array([-half, half]))]

    return {"n": n, "rho": rho, "p": float(2 * stats.t.sf(abs(t), dof)),
            "ci95": interval(0.95), "ci90": interval(0.90)}


# ---------- H3: famous against obscure ----------

def fame_design(df):
    """Famous indicator with the mean of each year x field x country cell removed, and the cells."""
    cell = df.groupby(["year", "field", "country"]).ngroup().to_numpy()
    famous = (df["famous"] == "yes").to_numpy(float)
    return famous - cell_means(famous, cell), cell


def cell_means(values, cell):
    return (np.bincount(cell, values) / np.bincount(cell))[cell]


def fame_gap(df, weight="weight"):
    """Mean weight of famous minus obscure people, within cells. Unit: 钱."""
    d = df[df["famous"] != "uncertain"]
    f, cell = fame_design(d)
    w = d[weight].to_numpy(float)
    w = w - cell_means(w, cell)
    gap = f @ w / (f @ f)
    dof = len(d) - len(np.unique(cell)) - 1
    se = np.sqrt(np.sum((w - gap * f) ** 2) / dof / (f @ f))

    def interval(level):
        half = stats.t.ppf(0.5 + level / 2, dof) * se
        return [float(gap - half), float(gap + half)]

    return {"n_famous": int((d["famous"] == "yes").sum()), "n_obscure": int((d["famous"] == "no").sum()),
            "gap": float(gap), "p": float(2 * stats.t.sf(abs(gap / se), dof)),
            "ci95": interval(0.95), "ci90": interval(0.90)}


# ---------- Random births (S11 to S13) ----------

def slot_frequencies(year, month_probs=None):
    """Chance of each lunar month and day for a random birth in one lunar year, and its slots."""
    cal = calendar_days()
    days = cal[cal[:, 0] == year]
    p = np.ones(len(days)) if month_probs is None else month_probs[days[:, 3] - 1]
    return days, p / p.sum()


def random_births(df, weights, nsim, seed, parts=("month", "day", "hour"), month_probs=None):
    """Compare the mean weight of real births with random births in the same lunar years."""
    rng = np.random.default_rng(seed)
    use = {p: weights[p] if p in parts else np.zeros_like(weights[p]) for p in PARTS}
    sums = np.zeros(nsim)
    for year, count in df["year"].value_counts(sort=False).sort_index().items():
        days, p = slot_frequencies(year, month_probs)
        day_w = use["month"][days[:, 1]] + use["day"][days[:, 2]]
        pick = rng.choice(len(days), (nsim, count), p=p)
        hours = rng.integers(0, 12, (nsim, count))
        sums += (day_w[pick] + use["hour"][hours]).sum(axis=1)
    sim = sums / len(df)
    idx = np.stack(df["idx"])
    real = part_weights(idx, use)[:, 1:].sum(axis=1).mean()
    centre, se = sim.mean(), sim.std(ddof=1)
    gap = real - centre
    # +1 counts the real sample as one of the draws, so p is never 0
    p = (np.sum(np.abs(sim - centre) >= abs(gap)) + 1) / (nsim + 1)

    def interval(level):
        half = stats.norm.ppf(0.5 + level / 2) * se
        return [float(gap - half), float(gap + half)]

    return {"n": len(df), "gap": float(gap), "p": float(p),
            "ci95": interval(0.95), "ci90": interval(0.90)}


# ---------- Decisions ----------

def holm(results):
    keys = list(results)
    adjusted = multipletests([results[k]["p"] for k in keys], method="holm")[1]
    for k, p in zip(keys, adjusted):
        results[k]["p_holm"] = float(p)


def conclude(result, estimate, limit):
    if result["p_holm"] < 0.05:
        return "evidence for" if result[estimate] > 0 else "evidence against"
    lo, hi = result["ci90"]
    return "no meaningful effect" if -limit < lo and hi < limit else "inconclusive"


def famous_people(df):
    """People for H1, H2 and O2."""
    return df[(df["famous"] == "yes") & df["age_at_death"].notna()]


def three_tests(df, h2="editions", weight="weight"):
    d = famous_people(df)
    X = covariates(d)
    return {"H1": partial_spearman(d[weight], d["age_at_death"], X),
            "H2": partial_spearman(d[weight], d[h2], X),
            "H3": fame_gap(df, weight)}


def main_tests(df):
    res = three_tests(df)
    holm(res)
    for k, r in res.items():
        r["conclusion"] = conclude(r, *(("gap", GAP_LIMIT) if k == "H3" else ("rho", RHO_LIMIT)))
    return res


def secondary_test(df):
    """O2: distance from birthplace to place of death, adjusted for article length as well."""
    d = famous_people(df)
    d = d[d["O2"].notna()]
    r = partial_spearman(d["weight"], d["O2"], covariates(d, ["np.log1p(bio_words)"]))
    r["predicted_direction"] = r["rho"] < 0
    return {"O2": r}


# ---------- Robustness ----------

def shuffled_tables(nsim, seed):
    rng = np.random.default_rng(seed)
    return {p: rng.permuted(np.tile(w, (nsim, 1)), axis=1) for p, w in load_weights().items()}


def placebo(df, nsim, seed):
    """S3: share of shuffled tables whose effect is at least as large as the real table's."""
    tables, real = shuffled_tables(nsim, seed), load_weights()
    tables = {p: np.vstack([real[p], tables[p]]) for p in PARTS}  # row 0 is the real table
    d, known = famous_people(df), df[df["famous"] != "uncertain"]
    X = covariates(d)
    ry = {h: rank_residuals(d[col].to_numpy(float), X)[0] for h, col in (("H1", "age_at_death"), ("H2", "editions"))}
    f, _ = fame_design(known)
    idx, idx_known = np.stack(d["idx"]), np.stack(known["idx"])
    # the H3 gap is linear in the weights
    share = {p: np.bincount(idx_known[:, i], f, tables[p].shape[1]) / (f @ f) for i, p in enumerate(PARTS)}
    stat = {"H1": [], "H2": [], "H3": sum(tables[p] @ share[p] for p in PARTS)}
    for start in range(0, nsim + 1, 500):
        totals = sum(tables[p][start:start + 500][:, idx[:, i]] for i, p in enumerate(PARTS))
        rx, _ = rank_residuals(totals, X)
        for h, r in ry.items():
            stat[h].append(rx @ r / np.sqrt((rx**2).sum(axis=1) * (r @ r)))
    stat = {h: np.concatenate(v) if isinstance(v, list) else v for h, v in stat.items()}
    return {h: {"real": float(v[0]), "share_at_least_as_large": float((np.abs(v) >= abs(v[0]) - 1e-12).mean()),
                "percentile": float((v[1:] < v[0]).mean())} for h, v in stat.items()}


def rescored(df, weights=None, china=False, **rules):
    d = df.copy()
    if china:
        d = d[d["utc_offset"].notna()].copy()
    times = d["birth_local"]
    if china:
        times = [to_china_time(t, o) for t, o in zip(times, d["utc_offset"])]
    d["idx"] = [indices(t, **rules) for t in times]
    d["weight"] = part_weights(np.stack(d["idx"]), weights).sum(axis=1)
    return d


def robustness(df, nsim, seed, birth_counts=None):
    main, out = load_weights(), {}
    famous = df[df["famous"] == "yes"]
    out["S1"] = three_tests(rescored(df, load_weights(True)))
    out["S2"] = {name: three_tests(rescored(df, **kw)) for name, kw in {
        "lichun_year": {"year_rule": "lichun"}, "leap_split": {"leap": "split"},
        "late_zi_next_day": {"late_zi": "next"}, "boundary_earlier": {"boundary": "earlier"},
        "china_time": {"china": True}}.items()}
    out["S3"] = placebo(df, nsim, seed)

    parts = part_weights(np.stack(df["idx"]))
    df = df.assign(**{f"part_{p}": parts[:, i] for i, p in enumerate(PARTS)})
    # the other three parts are fixed for a person, so only the hour weight varies
    out["S4"] = {"hour_sd": float(main["hour"].std()), "hour_range": int(np.ptp(main["hour"])),
                 "total_sd": float(df["weight"].std()),
                 "corr_total_with_hour_averaged_total":
                     float(np.corrcoef(df["weight"], parts[:, :3].sum(axis=1))[0, 1])}
    d = famous_people(df)
    X = covariates(d)
    out["S5"] = {}
    for p in PARTS:
        out["S5"][p] = {"H1": partial_spearman(d[f"part_{p}"], d["age_at_death"], X),
                        "H2": partial_spearman(d[f"part_{p}"], d["editions"], X)}
        if p != "year":  # H3 compares people born in the same lunar year
            out["S5"][p]["H3"] = fame_gap(df, f"part_{p}")
    boundary = df["birth_local"].map(on_boundary)
    out["S6"] = three_tests(df[df["field"] != "sports"])
    out["S7"] = {"share_on_boundary": float(boundary.mean()), **three_tests(df[~boundary])}
    out["S8"] = {"H2": partial_spearman(d["weight"], d["editions_no_bots"], X)}
    out["S10"] = {"H2": partial_spearman(d["weight"], d["pageviews"], X)}
    out["S11"] = {"obscure": out["S5"]["day"]["H3"],
                  "random_births": random_births(famous, main, nsim, seed, parts=("day",))}
    if birth_counts is None:
        out["S12"] = "not run: no monthly birth counts supplied"
    else:
        month_length = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
        per_day = np.asarray(birth_counts, float) / month_length
        out["S12"] = random_births(famous, main, nsim, seed, month_probs=per_day)
    out["S13"] = random_births(famous, main, nsim, seed)
    out["S14"] = {"H3": fame_gap(df[df["country"] == "FR"])}
    out["S15"] = three_tests(df.assign(famous=df["famous"].mask(df["wikidata"].notna(), "yes")))
    return out


def prepare(births, outcomes):
    df = births.merge(outcomes, on="id", validate="one_to_one")
    if not len(df) == len(births) == len(outcomes):
        raise ValueError("births and outcomes hold different people")
    df["birth_local"] = pd.to_datetime(df["birth_local"])
    df = rescored(df)
    # lunar year, recovered from the cycle position: 1864 is 甲子
    df["year"] = 1864 + np.stack(df["idx"])[:, 0]
    return df


def analyze(births, outcomes, nsim=NSIM, seed=0, birth_counts=None):
    df = prepare(births, outcomes)
    return {"n": len(df), "main": main_tests(df), "secondary": secondary_test(df),
            "robustness": robustness(df, nsim, seed, birth_counts)}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("births")
    p.add_argument("outcomes")
    p.add_argument("out")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--birth-counts")
    a = p.parse_args()
    counts = pd.read_csv(a.birth_counts).sort_values("month")["births"] if a.birth_counts else None
    result = analyze(pd.read_csv(a.births), pd.read_csv(a.outcomes), seed=a.seed, birth_counts=counts)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
