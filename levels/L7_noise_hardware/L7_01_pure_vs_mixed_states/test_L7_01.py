"""Tests for L7-01. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_trace_not_one.py" for fw in ("qiskit", "pennylane", "cirq")]


def test_classical_facts():
    mixed = np.eye(2) / 2
    assert common.purity(mixed) == pytest.approx(0.5) and common.entropy(mixed) == pytest.approx(1.0)
    for th, ph in common.PURE_CASES:
        rho = common.classical_pure(th, ph)
        r = common.bloch(rho)
        assert common.purity(rho) == pytest.approx((1 + r @ r) / 2)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("case", common.PURE_CASES)
def test_pure_states(impl, case):
    rho = load(impl).pure(*case)
    assert np.allclose(rho, common.classical_pure(*case), atol=1e-10)
    assert common.purity(rho) == pytest.approx(1.0) and common.entropy(rho) == pytest.approx(0.0, abs=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("k", range(len(common.MIXTURES)))
def test_mixtures(impl, k):
    p, a, b = common.MIXTURES[k]
    rho = load(impl).mixture(p, a, b)
    assert np.allclose(rho, common.classical_mixture(p, a, b), atol=1e-10)
    assert common.is_valid(rho) and common.purity(rho) < 1 - 1e-6


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("theta", common.REDUCED_THETAS)
def test_reduced_state_of_entangled_pair(impl, theta):
    rho = load(impl).reduced(theta)
    assert np.allclose(rho, common.classical_reduced(theta), atol=1e-10)
    assert common.purity(rho) == pytest.approx(np.cos(theta / 2) ** 4 + np.sin(theta / 2) ** 4)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_half_half_mixtures_and_other_states(bug):
    mod = load(bug)
    for p, a, b in common.MIXTURES[:2]:                              # p = 0.5
        assert np.allclose(mod.mixture(p, a, b), common.classical_mixture(p, a, b), atol=1e-10)
    assert np.allclose(mod.pure(1.1, 0.7), common.classical_pure(1.1, 0.7), atol=1e-10)
    assert np.allclose(mod.reduced(1.0), common.classical_reduced(1.0), atol=1e-10)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_trace(bug):
    rho = load(bug).mixture(*common.MIXTURES[2])                       # p = 0.3
    assert common.trace(rho) == pytest.approx(0.6)
    assert not common.is_valid(rho)
