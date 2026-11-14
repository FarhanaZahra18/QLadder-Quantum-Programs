"""Tests for L2-11. Run from the repo root:  pytest"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
PLUS = np.array([[0.5, 0.5], [0.5, 0.5]])   # |+><+|
ZERO = np.array([[1, 0], [0, 0]])           # |0><0|


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_wrong_qubit_traced.py" for fw in ("qiskit", "pennylane", "cirq")]


def product_ok(mod) -> bool:
    return np.allclose(mod.reduced("product", 0), PLUS, atol=1e-6) and np.allclose(mod.reduced("product", 1), ZERO, atol=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("keep", [0, 1])
def test_bell_half_is_maximally_mixed(impl, keep):
    rho = load(impl).reduced("bell", keep)
    assert np.allclose(rho, np.eye(2) / 2, atol=1e-6)
    assert abs(common.purity(rho) - 0.5) < 1e-6
    assert np.allclose(common.bloch(rho), [0, 0, 0], atol=1e-6)  # centre of the Bloch sphere


@pytest.mark.parametrize("impl", IMPLS)
def test_product_halves_are_pure(impl):
    mod = load(impl)
    assert product_ok(mod)
    assert abs(common.purity(mod.reduced("product", 0)) - 1) < 1e-6


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    mod = load(bug)
    assert np.allclose(mod.reduced("bell", 0), np.eye(2) / 2, atol=1e-6)  # Bell hides the bug...
    assert not product_ok(mod)                                            # ...the product state reveals it
