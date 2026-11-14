"""Tests for L1-11. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_exact_compare.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_states_are_prepared_correctly(impl):
    mod = load(impl)
    r = 1 / np.sqrt(2)
    assert np.allclose(mod.state("plus"), [r, r], atol=1e-6)
    assert np.allclose(mod.state("plus_global"), np.exp(1j * np.pi / 4) * np.array([r, r]), atol=1e-6)
    assert np.allclose(mod.state("plus_relative"), [r, 1j * r], atol=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_global_phase_is_unobservable(impl):
    mod = load(impl)
    a, b = mod.state("plus"), mod.state("plus_global")
    assert not np.allclose(a, b)                                          # the arrays differ...
    assert np.allclose(common.bloch(a), common.bloch(b), atol=1e-6)       # ...same Bloch point
    assert np.allclose(common.probs_x_basis(a), common.probs_x_basis(b))  # ...same results in any basis


@pytest.mark.parametrize("impl", IMPLS)
def test_relative_phase_is_observable(impl):
    mod = load(impl)
    a, c = mod.state("plus"), mod.state("plus_relative")
    assert not np.allclose(common.bloch(a), common.bloch(c))
    assert not np.allclose(common.probs_x_basis(a), common.probs_x_basis(c))


def oracle_is_right(mod) -> bool:
    p, g, r = (mod.state(k) for k in ("plus", "plus_global", "plus_relative"))
    return mod.same_physical_state(p, g) and not mod.same_physical_state(p, r)


@pytest.mark.parametrize("impl", IMPLS)
def test_oracle(impl):
    assert oracle_is_right(load(impl))


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_oracle_is_caught(bug):
    assert not oracle_is_right(load(bug))
