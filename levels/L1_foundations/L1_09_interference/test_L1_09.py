"""Tests for L1-09. Run from the repo root:  pytest"""
import importlib.util
from math import pi, sin
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
PHIS = np.linspace(0, 2 * pi, 13)


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def follows_interference_law(mod) -> bool:
    return all(abs(mod.p1(phi) - sin(phi / 2) ** 2) < 1e-6 for phi in PHIS)


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_missing_second_h.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_p1_equals_sin_squared_half_phi(impl):
    assert follows_interference_law(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_full_cancellation_in_counts(impl):
    mod = load(impl)
    assert mod.sample(0, shots=500) == {"0": 500}    # H H = I: |1> cancels completely
    assert mod.sample(pi, shots=500) == {"1": 500}   # H Z H = X: |0> cancels completely


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not follows_interference_law(load(bug))
