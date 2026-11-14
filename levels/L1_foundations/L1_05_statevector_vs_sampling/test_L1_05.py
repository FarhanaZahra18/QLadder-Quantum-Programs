"""Tests for L1-05. Run from the repo root:  pytest"""
import importlib.util
from math import sqrt
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
R = 1 / sqrt(2)
EXPECTED_STATE = {"plus": [R, R], "minus": [R, -R]}


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def probabilities_are_valid(mod) -> bool:
    for s in ("plus", "minus"):
        p = mod.probabilities(s)
        if not (np.all(p >= 0) and np.isclose(p.sum(), 1) and np.allclose(p, [0.5, 0.5], atol=1e-6)):
            return False
    return True


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_no_square.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("state", ["plus", "minus"])
def test_statevector_is_exact(impl, state):
    assert np.allclose(load(impl).statevector(state), EXPECTED_STATE[state], atol=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_probabilities_follow_born_rule(impl):
    assert probabilities_are_valid(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_sampling_cannot_tell_plus_from_minus(impl):
    mod = load(impl)
    assert not np.allclose(mod.statevector("plus"), mod.statevector("minus"))  # states differ...
    for s in ("plus", "minus"):                                               # ...but counts look the same
        assert 400 <= mod.sample(s, shots=1000).get("1", 0) <= 600


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not probabilities_are_valid(load(bug))
