"""Simulated power for spec section 6. Usage: python src/power.py out.json --seed N

Correlation effects are planted as Pearson correlations between weight and a normal outcome.
Every rate has a Monte Carlo standard error below 0.8 points at REPS = 4000.
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import stats

from analyze import GAP_LIMIT, RHO_LIMIT, covariates, fame_design, famous_people, prepare, rank_residuals
from bone_weight import calendar_days, load_weights
from simulate import simulate

REPS = 4000
BATCH = 500


def smallest_detectable(effects, power, target=0.8):
    """Interpolated effect at the target power. effects start at 0."""
    return float(np.interp(target, power, effects))


def correlation_rates(seed, n, extra=()):
    rng = np.random.default_rng(seed)
    df = famous_people(prepare(*simulate(seed=seed))).sample(n, random_state=seed)
    X = covariates(df, extra)
    w = df["weight"].to_numpy(float)
    z = (w - w.mean()) / w.std()
    rx, k = rank_residuals(w, X)
    dof = n - k - 1
    effects = np.arange(0, 14) * 0.01
    rho = np.empty((len(effects), REPS))
    for e, r in enumerate(effects):
        for b in range(0, REPS, BATCH):
            y = r * z + np.sqrt(1 - r**2) * rng.standard_normal((BATCH, n))
            ry, _ = rank_residuals(y, X)
            rho[e, b:b + BATCH] = ry @ rx / np.sqrt((ry**2).sum(axis=1) * (rx @ rx))
    p = 2 * stats.t.sf(np.abs(rho) * np.sqrt(dof / (1 - rho**2)), dof)
    out = {"n": n, "effects": effects.round(3).tolist()}
    for name, alpha in (("alpha_0.05", 0.05), ("alpha_0.05/3", 0.05 / 3)):
        power = (p < alpha).mean(axis=1)
        out[name] = {"false_positive_rate": float(power[0]), "power": power.tolist(),
                     "smallest_detectable": smallest_detectable(effects, power)}
    half = stats.norm.ppf(0.95) / np.sqrt(dof - 2)
    lo, hi = np.tanh(np.arctanh(rho[0]) - half), np.tanh(np.arctanh(rho[0]) + half)
    out["ci90_coverage_at_0"] = float(((lo < 0) & (hi > 0)).mean())
    out["equivalence_power_at_0"] = float(((lo > -RHO_LIMIT) & (hi < RHO_LIMIT)).mean())
    return out


def fame_rates(seed):
    """H3, famous against obscure, with births redrawn within each person's lunar year."""
    rng = np.random.default_rng(seed)
    df = prepare(*simulate(seed=seed)).sort_values(["year", "field", "country"], ignore_index=True)
    df = df[df["famous"] != "uncertain"].reset_index(drop=True)
    f, cell = fame_design(df)
    famous, year = (df["famous"] == "yes").to_numpy(), df["year"].to_numpy()
    starts = np.flatnonzero(np.r_[True, np.diff(cell) > 0])
    size, ff = np.bincount(cell), f @ f
    dof = len(df) - len(size) - 1
    w, cal = load_weights(), calendar_days()
    slots = {}
    for y in np.unique(year):
        days = cal[cal[:, 0] == y]
        slots[y] = ((w["month"][days[:, 1]] + w["day"][days[:, 2]])[:, None] + w["hour"]).ravel().astype(float)
    effects, power, a = [], [], 0.05 / 3
    for shift in np.arange(0, 1.21, 0.15):
        gaps, ses, planted = [], [], 0.0
        probs = {}
        for y, slot in slots.items():
            p = np.exp(shift / slot.var() * (slot - slot.mean()))
            probs[y] = p / p.sum()
            planted += (probs[y] @ slot - slot.mean()) * famous[year == y].mean() / len(slots) / famous.mean()
        for _ in range(0, REPS, BATCH):
            total = np.empty((BATCH, len(df)))
            for y, slot in slots.items():
                for who, p in ((np.flatnonzero((year == y) & famous), probs[y]),
                               (np.flatnonzero((year == y) & ~famous), None)):
                    total[:, who] = slot[rng.choice(slot.size, (BATCH, len(who)), p=p)]
            gap = total @ f / ff
            within = (total**2).sum(axis=1) - (np.add.reduceat(total, starts, axis=1) ** 2 / size).sum(axis=1)
            gaps.append(gap)
            ses.append(np.sqrt((within - gap**2 * ff) / dof / ff))
        gap, se = np.concatenate(gaps), np.concatenate(ses)
        effects.append(float(planted))
        power.append(float((2 * stats.t.sf(np.abs(gap / se), dof) < a).mean()))
        if shift == 0:
            equivalent = float((np.abs(gap) + stats.t.ppf(0.95, dof) * se < GAP_LIMIT).mean())
            coverage = float((np.abs(gap) < stats.t.ppf(0.95, dof) * se).mean())
    return {"n_famous": int(famous.sum()), "n_obscure": int((~famous).sum()), "alpha": a, "effects": effects,
            "power": power, "false_positive_rate": power[0],
            "smallest_detectable": smallest_detectable(effects, power),
            "ci90_coverage_at_0": coverage, "equivalence_power_at_0": equivalent}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    with ProcessPoolExecutor(3) as pool:
        jobs = {"H1_H2": pool.submit(correlation_rates, args.seed, 4150),
                "O2": pool.submit(correlation_rates, args.seed + 1, 4000, ["np.log1p(bio_words)"]),
                "H3": pool.submit(fame_rates, args.seed + 4)}
        result = {k: job.result() for k, job in jobs.items()}
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump({"reps": REPS, "seed": args.seed, **result}, fh, indent=1)
    for k, v in result.items():
        print(k, {x: v[x] for x in v if x not in ("effects", "power") and not x.startswith("alpha_")},
              {x: (round(v[x]["false_positive_rate"], 4), round(v[x]["smallest_detectable"], 3))
               for x in v if x.startswith("alpha_")})
