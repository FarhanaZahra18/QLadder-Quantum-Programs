"""Tests for L5-13. Run from the repo root:  pytest  (price register q0-first, q3 objective)"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_price_bits_reversed.py" for fw in ("qiskit", "pennylane", "cirq")]
SKEWED = np.array([0.30, 0.05, 0.05, 0.25, 0.05, 0.05, 0.05, 0.20])


def test_classical_reference():
    assert common.PROBS.sum() == pytest.approx(1.0)
    assert common.F_MAX == 1.5 and common.exact_price() == pytest.approx(7.5 / 42)
    assert common.exact_a() * common.F_MAX == pytest.approx(common.exact_price())
    a = 0.3
    hits = common.counts_from_probs([np.sin((2 * k + 1) * np.arcsin(np.sqrt(a))) ** 2 for k in common.SCHEDULE])
    assert common.mlae(hits) == pytest.approx(a, abs=5e-3)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("probs", [common.PROBS, common.UNIFORM, SKEWED])
def test_distribution_is_loaded(impl, probs):
    assert np.allclose(load(impl).price_probs(probs), probs, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("probs", [common.PROBS, common.UNIFORM, SKEWED])
def test_objective_probability_is_scaled_expected_payoff(impl, probs):
    assert load(impl).p_good(0, probs) == pytest.approx(common.exact_a(probs), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("k", common.SCHEDULE)
def test_grover_powers_follow_sin_squared(impl, k):
    th = np.arcsin(np.sqrt(common.exact_a()))
    assert load(impl).p_good(k) == pytest.approx(np.sin((2 * k + 1) * th) ** 2, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_option_value_estimate(impl):
    assert load(impl).estimate_price() == pytest.approx(common.exact_price(), abs=5e-3)


@pytest.mark.parametrize("k", common.SCHEDULE)
def test_frameworks_agree(k):
    vals = [load(i).p_good(k, SKEWED) for i in IMPLS]
    assert np.allclose(vals, vals[0], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_with_uniform_distribution(bug):
    mod = load(bug)
    assert np.allclose(mod.price_probs(common.UNIFORM), common.UNIFORM, atol=1e-9)
    assert mod.p_good(0, common.UNIFORM) == pytest.approx(common.exact_a(common.UNIFORM), abs=1e-9)
    assert mod.estimate_price(common.UNIFORM) == pytest.approx(common.exact_price(common.UNIFORM), abs=5e-3)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_loader_is_fine(bug):
    assert np.allclose(load(bug).price_probs(), common.PROBS, atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_with_bell_shaped_distribution(bug):
    mod = load(bug)
    assert mod.p_good(0) == pytest.approx(29 / 126, abs=1e-9)                # should be 15 / 126
    assert mod.estimate_price() == pytest.approx(0.3448, abs=1e-3)            # should be 0.1786
