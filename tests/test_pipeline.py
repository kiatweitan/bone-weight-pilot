import numpy as np
import pytest
from scipy import stats

from analyze import analyze, fame_gap, partial_spearman, prepare
from simulate import simulate


@pytest.fixture(scope="module")
def planted():
    births, outcomes = simulate(seed=11, h1=0.15, h2=-0.15, h3=1.5, secondary=0.35)
    return analyze(births, outcomes, nsim=1000, seed=5, birth_counts=[100] * 12)


@pytest.fixture(scope="module")
def null():
    births, outcomes = simulate(seed=12)
    return analyze(births, outcomes, nsim=1000, seed=5)


def test_planted_main_effects(planted):
    m = planted["main"]
    assert m["H1"]["conclusion"] == "evidence for" and abs(m["H1"]["rho"] - 0.15) < 0.05
    assert m["H2"]["conclusion"] == "evidence against" and abs(m["H2"]["rho"] + 0.15) < 0.05
    assert m["H3"]["conclusion"] == "evidence for" and abs(m["H3"]["gap"] - 1.5) < 0.6


def test_planted_gap_against_random_births(planted):
    assert abs(planted["robustness"]["S13"]["gap"] - 1.5) < 0.4


def test_planted_secondary_effect(planted):
    r = planted["secondary"]["O2"]
    assert r["predicted_direction"] and r["p"] < 0.05 and r["n"] > 3900


def test_planted_effects_beat_shuffled_tables(planted):
    s3 = planted["robustness"]["S3"]
    assert all(s3[h]["share_at_least_as_large"] < 0.02 for h in ("H1", "H2", "H3"))
    # the placebo and the main tests must measure the same effects
    assert s3["H3"]["real"] == pytest.approx(planted["main"]["H3"]["gap"])
    assert s3["H1"]["real"] == pytest.approx(planted["main"]["H1"]["rho"])


def test_null_gives_no_evidence(null):
    assert all(r["conclusion"] in ("no meaningful effect", "inconclusive") for r in null["main"].values())
    assert null["robustness"]["S12"].startswith("not run")


def test_every_robustness_check_reported(planted):
    assert set(planted["robustness"]) == {f"S{i}" for i in range(1, 16)} - {"S9"}


def test_fame_gap_matches_regression_with_cell_effects():
    df = prepare(*simulate(n=600, seed=16, h3=2))
    df = df[df["famous"] != "uncertain"]
    d = df.assign(cell=df["year"].astype(str) + df["field"] + df["country"])
    X = np.column_stack([(d["famous"] == "yes").to_numpy(float),
                         (d["cell"].to_numpy(object)[:, None] == d["cell"].unique().astype(object)).astype(float)])
    beta = np.linalg.lstsq(X, d["weight"].to_numpy(float), rcond=None)[0]
    assert fame_gap(df)["gap"] == pytest.approx(beta[0])


def test_uncertain_people_do_not_affect_h3():
    df = prepare(*simulate(n=1200, seed=17))
    uncertain = df["famous"] == "uncertain"
    assert uncertain.any()
    assert fame_gap(df.assign(weight=df["weight"].mask(uncertain, 999))) == fame_gap(df)


def test_partial_spearman_without_covariates_matches_scipy():
    rng = np.random.default_rng(0)
    x = rng.integers(0, 20, 200)
    y = x + rng.normal(0, 15, 200)
    r = partial_spearman(x, y, np.ones((200, 1)))
    ref = stats.spearmanr(x, y)
    assert r["rho"] == pytest.approx(ref.statistic) and r["p"] == pytest.approx(ref.pvalue)


def test_mismatched_people_are_rejected():
    births, outcomes = simulate(n=600, seed=14)
    with pytest.raises(ValueError):
        prepare(births, outcomes.head(599))
