"""Tests for L10-02. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import chi2

HERE = Path(__file__).parent
FWS = ("qiskit", "pennylane", "cirq")


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = {fw: f"{fw}_impl.py" for fw in FWS}
BUGS = {fw: f"buggy/{fw}_buggy_wrong_degrees_of_freedom.py" for fw in FWS}
PROBS = common.expected_probs("correct")


@lru_cache(maxsize=None)
def samples(fw, variant):
    """Counts for every seed, sampled once per framework and shared by the correct and the buggy test."""
    m = load(IMPLS[fw])
    return tuple(m.counts(variant, common.SHOTS, s) for s in common.SEEDS)


def pvals(path, fw, variant, reference="correct"):
    probs = common.expected_probs(reference)
    return np.array([load(path).chi_square_test(c, probs, common.SHOTS)[2] for c in samples(fw, variant)])


# --- the expected probabilities and the samples --------------------------------------------------------
def test_expected_probabilities_sum_to_one():
    assert sum(PROBS.values()) == pytest.approx(1.0) and all(p > 0 for p in PROBS.values())


@pytest.mark.parametrize("fw", FWS)
@pytest.mark.parametrize("variant", ("correct", "slightly_off"))
def test_sample_frequencies_near_expected(fw, variant):
    total = {o: sum(c.get(o, 0) for c in samples(fw, variant)) for o in common.OUTCOMES}
    n = common.SHOTS * len(common.SEEDS)
    probs = common.expected_probs(variant)
    assert all(abs(total[o] / n - probs[o]) < 0.002 for o in common.OUTCOMES)


# --- the test itself -----------------------------------------------------------------------------------
@pytest.mark.parametrize("fw", FWS)
def test_known_statistic(fw):
    """Exactly the 1 % critical value for 3 degrees of freedom."""
    e = {o: common.SHOTS * p for o, p in PROBS.items()}
    crit = chi2.isf(0.01, 3)
    c = dict(e)
    c["00"] = e["00"] + np.sqrt(crit * e["00"] * e["11"] / (e["00"] + e["11"]))
    c["11"] = e["11"] - (c["00"] - e["00"])
    stat, dof, p = load(IMPLS[fw]).chi_square_test(c, PROBS, common.SHOTS)
    assert dof == 3 and stat == pytest.approx(crit) and p == pytest.approx(0.01)


@pytest.mark.parametrize("fw", FWS)
def test_two_outcome_state_has_one_degree_of_freedom(fw):
    m = load(IMPLS[fw])
    assert m.chi_square_test({"00": 510, "11": 490}, common.expected_probs("bell"), 1000)[1] == 1


@pytest.mark.parametrize("fw", FWS)
def test_impossible_outcome_rejects(fw):
    probs = common.expected_probs("bell")
    assert load(IMPLS[fw]).chi_square_test({"00": 500, "01": 1, "11": 499}, probs, 1000)[2] == 0.0


@pytest.mark.parametrize("fw", FWS)
def test_false_alarm_rate_near_alpha(fw):
    assert np.mean(pvals(IMPLS[fw], fw, "correct") < common.ALPHA) <= 0.04


@pytest.mark.parametrize("fw", FWS)
def test_p_values_uniform_for_correct_program(fw):
    assert 0.40 < pvals(IMPLS[fw], fw, "correct").mean() < 0.60


@pytest.mark.parametrize("fw", FWS)
def test_power_against_small_error(fw):
    assert 0.2 < np.mean(pvals(IMPLS[fw], fw, "slightly_off") < common.ALPHA) < 0.7


@pytest.mark.parametrize("fw", FWS)
def test_power_against_missing_cx(fw):
    assert np.all(pvals(IMPLS[fw], fw, "missing_cx") < common.ALPHA)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("fw", FWS)
def test_bug_hidden_correct_program_passes(fw):
    assert np.mean(pvals(BUGS[fw], fw, "correct") < common.ALPHA) <= 0.04


@pytest.mark.parametrize("fw", FWS)
def test_bug_hidden_missing_cx_still_rejected(fw):
    assert np.all(pvals(BUGS[fw], fw, "missing_cx") < common.ALPHA)


@pytest.mark.parametrize("fw", FWS)
def test_bug_hidden_statistic_unchanged(fw):
    c = samples(fw, "correct")[0]
    assert load(BUGS[fw]).chi_square_test(c, PROBS, common.SHOTS)[0] == \
        pytest.approx(load(IMPLS[fw]).chi_square_test(c, PROBS, common.SHOTS)[0])


@pytest.mark.parametrize("fw", FWS)
def test_bug_caught_by_known_critical_value(fw):
    e = {o: common.SHOTS * p for o, p in PROBS.items()}
    crit = chi2.isf(0.01, 3)
    c = dict(e)
    c["00"] = e["00"] + np.sqrt(crit * e["00"] * e["11"] / (e["00"] + e["11"]))
    c["11"] = e["11"] - (c["00"] - e["00"])
    assert load(BUGS[fw]).chi_square_test(c, PROBS, common.SHOTS)[2] > 0.02    # should be 0.01


@pytest.mark.parametrize("fw", FWS)
def test_bug_caught_by_inflated_p_values(fw):
    good, bad = pvals(IMPLS[fw], fw, "correct"), pvals(BUGS[fw], fw, "correct")
    assert bad.mean() - good.mean() > 0.08 and np.all(bad >= good)


@pytest.mark.parametrize("fw", FWS)
def test_bug_caught_by_lost_power(fw):
    good = np.mean(pvals(IMPLS[fw], fw, "slightly_off") < common.ALPHA)
    bad = np.mean(pvals(BUGS[fw], fw, "slightly_off") < common.ALPHA)
    assert bad < good - 0.05
