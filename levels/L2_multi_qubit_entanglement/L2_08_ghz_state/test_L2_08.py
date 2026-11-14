"""Tests for L2-08. Run from the repo root:  pytest  (qubit-0-first)"""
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


def expected_state(n: int) -> np.ndarray:
    v = np.zeros(2 ** n)
    v[0] = v[-1] = 1 / np.sqrt(2)
    return v


def ghz_ok(mod, n: int) -> bool:
    counts = mod.sample(n, shots=1000)
    return (np.allclose(mod.statevector(n), expected_state(n), atol=1e-6)
            and set(counts) == {"0" * n, "1" * n}
            and 400 <= counts["1" * n] <= 600)


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_off_by_one.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_ghz(impl, n):
    assert ghz_ok(load(impl), n)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not ghz_ok(load(bug), 3)
