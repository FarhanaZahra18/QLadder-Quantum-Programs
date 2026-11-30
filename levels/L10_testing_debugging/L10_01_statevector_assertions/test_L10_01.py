"""Tests for L10-01. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
FWS = ("qiskit", "pennylane", "cirq")


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_exact_counts_assertion.py" for fw in FWS]
EXP = common.EXPECTED_STATE["correct"]
EXP_P = common.probabilities(EXP)
BASIS_P = common.probabilities(common.EXPECTED_STATE["basis"])


@lru_cache(maxsize=None)
def counts(path, variant, seed=0):
    return load(path).counts(variant, common.SHOTS, seed)


# --- the program and its framework results -------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
def test_correct_state(impl):
    assert np.allclose(load(impl).state("correct"), EXP, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("variant", ("correct", "missing_cx"))
def test_counts_add_up(impl, variant):
    assert sum(counts(impl, variant).values()) == common.SHOTS


@pytest.mark.parametrize("impl", IMPLS)
def test_counts_reproducible_per_seed(impl):
    assert load(impl).counts("correct", common.SHOTS, 7) == load(impl).counts("correct", common.SHOTS, 7)


# --- the assertions ------------------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("variant,ok", [("correct", True), ("global_phase", True),
                                        ("relative_phase", False), ("missing_cx", False)])
def test_state_assertion(impl, variant, ok):
    m = load(impl)
    assert m.states_equal(m.state(variant), EXP) is ok


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("variant,ok", [("correct", True), ("global_phase", True),
                                        ("relative_phase", True), ("missing_cx", False)])
def test_probability_assertion_cannot_see_phases(impl, variant, ok):
    m = load(impl)
    assert m.probabilities_equal(common.probabilities(m.state(variant)), EXP_P) is ok


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("seed", common.SEEDS)
def test_counts_assertion_accepts_correct_program(impl, seed):
    assert load(impl).counts_consistent(counts(impl, "correct", seed), EXP_P, common.SHOTS)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("seed", common.SEEDS[:5])
def test_counts_assertion_rejects_missing_cx(impl, seed):
    assert not load(impl).counts_consistent(counts(impl, "missing_cx", seed), EXP_P, common.SHOTS)


@pytest.mark.parametrize("impl", IMPLS)
def test_counts_assertion_rejects_wrong_frequencies(impl):
    biased = {"00": 800, "11": 200}                               # 681 expected: 7.5 sigma away
    assert not load(impl).counts_consistent(biased, EXP_P, common.SHOTS)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("variant", tuple(common.VARIANTS))
def test_frameworks_agree_on_states(fw, variant):
    a, b = load("qiskit_impl.py").state(variant), load(f"{fw}_impl.py").state(variant)
    assert np.allclose(a, b, atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("seed", common.SEEDS[:5])
def test_bug_hidden_for_deterministic_outcome(bug, seed):
    assert load(bug).counts_consistent(counts(bug, "basis", seed), BASIS_P, common.SHOTS)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("seed", common.SEEDS[:5])
def test_bug_hidden_by_rejecting_broken_program(bug, seed):
    assert not load(bug).counts_consistent(counts(bug, "missing_cx", seed), EXP_P, common.SHOTS)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("variant", ("correct", "relative_phase"))
def test_bug_hidden_in_state_assertions(bug, variant):
    m = load(bug)
    assert m.states_equal(m.state(variant), EXP) is (variant == "correct")


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_false_alarms_on_correct_program(bug):
    m = load(bug)
    accepted = sum(m.counts_consistent(counts(bug, "correct", s), EXP_P, common.SHOTS) for s in common.SEEDS)
    assert accepted <= 2                                           # correct program fails nearly always


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_exact_expected_counts(bug):
    exact = {"00": round(EXP_P["00"] * common.SHOTS), "11": round(EXP_P["11"] * common.SHOTS)}
    near = {"00": exact["00"] + 1, "11": exact["11"] - 1}          # off by one shot
    assert not load(bug).counts_consistent(near, EXP_P, common.SHOTS)
