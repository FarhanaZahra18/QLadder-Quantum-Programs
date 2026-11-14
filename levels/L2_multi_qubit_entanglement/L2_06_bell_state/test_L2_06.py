"""Tests for L2-06. Run from the repo root:  pytest  (qubit-0-first)"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
R = 1 / np.sqrt(2)


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def is_bell(mod) -> bool:
    counts = mod.sample(shots=1000)
    return (set(counts) <= {"00", "11"}                       # always agree
            and 400 <= counts.get("11", 0) <= 600             # each outcome ~50%
            and abs(mod.concurrence(mod.statevector()) - 1) < 1e-6)  # maximally entangled


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_h_on_target.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_statevector(impl):
    assert np.allclose(load(impl).statevector(), [R, 0, 0, R], atol=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_bell_state_properties(impl):
    assert is_bell(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_product_state_has_zero_concurrence(impl):
    mod = load(impl)
    assert mod.concurrence(np.kron([R, R], [1, 0])) < 1e-9  # |+>|0>: not entangled


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    mod = load(bug)
    assert abs(mod.concurrence(mod.statevector())) < 1e-6  # not entangled at all
    assert not is_bell(mod)
