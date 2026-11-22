"""Tests for L9-04. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_y_rotation_missing_sdg.py" for fw in FWS]
NAMES = tuple(common.STATES)
CASES = [(n, l) for n in NAMES for l in common.OBSERVABLES]
NO_Y = [(n, l) for n, l in CASES if "Y" not in l]


def weight(label):
    return sum(p != "I" for p in label)


# --- common --------------------------------------------------------------------------------------------
def test_settings_are_uniform():
    recipes, _ = common.draw_settings()
    counts = np.bincount(recipes.ravel(), minlength=3) / recipes.size
    assert np.allclose(counts, 1 / 3, atol=0.01)


def test_snapshot_value_rules():
    recipes, bits = np.array([[2, 2, 0], [0, 2, 2]]), np.array([[0, 1, 0], [0, 0, 0]])
    assert list(common.snapshot_values("ZZI", recipes, bits)) == [-9, 0]
    assert list(common.snapshot_values("III", recipes, bits)) == [1, 1]


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name,label", CASES)
def test_estimator_is_unbiased_exactly(impl, name, label):
    m = load(impl)
    assert common.exact_mean_of_estimator(label, m.setting_probs(name)) == pytest.approx(m.exact(name, label), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name,label", CASES)
def test_shadow_estimate_within_four_standard_errors(impl, name, label):
    m = load(impl)
    est, se = m.shadow_estimate(name, label)
    assert abs(est - m.exact(name, label)) < 4 * se + 1e-9


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_error_bar_grows_with_weight(impl, name):
    se = {l: load(impl).shadow_estimate(name, l)[1] for l in ("ZII", "ZZI", "XXX")}
    assert se["ZII"] < se["ZZI"] < se["XXX"]


@pytest.mark.parametrize("impl", IMPLS)
def test_probabilities_sum_to_one(impl):
    assert all(sum(p) == pytest.approx(1.0) for p in load(impl).setting_probs("ghz").values())


@pytest.mark.parametrize("label", common.OBSERVABLES)
def test_pennylane_builtin_classical_shadow_agrees(label):
    m = load("pennylane_impl.py")
    assert m.builtin_estimate("ghz", label) == pytest.approx(m.shadow_estimate("ghz", label)[0], abs=1e-9)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", NAMES)
def test_frameworks_agree(fw, name):
    a, b = load("qiskit_impl.py").setting_probs(name), load(f"{fw}_impl.py").setting_probs(name)
    assert all(np.allclose(a[s], b[s], atol=1e-9) for s in common.SETTINGS)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name,label", NO_Y)
def test_bug_hidden_without_y(bug, name, label):
    m = load(bug)
    assert common.exact_mean_of_estimator(label, m.setting_probs(name)) == pytest.approx(m.exact(name, label), abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("label", ("YYX", "XYY"))
def test_bug_hidden_where_y_and_x_both_average_zero(bug, label):
    m = load(bug)
    est, se = m.shadow_estimate("rotated", label)
    assert abs(est - m.exact("rotated", label)) < 4 * se


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_ghz_single_y(bug):
    m = load(bug)
    assert abs(m.shadow_estimate("ghz", "IYI")[0]) < 0.05


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("label", ("YYX", "XYY"))
def test_bug_caught_by_ghz_sign(bug, label):
    assert load(bug).shadow_estimate("ghz", label)[0] > 0.8           # should be -1


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_single_y(bug):
    m = load(bug)
    est, se = m.shadow_estimate("rotated", "IYI")
    assert abs(est - m.exact("rotated", "IYI")) > 20 * se


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_exact_estimator_mean(bug):
    m = load(bug)
    assert common.exact_mean_of_estimator("IYI", m.setting_probs("rotated")) == pytest.approx(0.0, abs=1e-9)
