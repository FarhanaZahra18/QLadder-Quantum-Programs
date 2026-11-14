"""Tests for L2-09. Run from the repo root:  pytest  (qubit-0-first)"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
S = 1 / np.sqrt(3)
W = np.array([0, S, S, 0, S, 0, 0, 0])  # |001>, |010>, |100>


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")


def w_ok(mod) -> bool:
    return bool(np.allclose(mod.statevector(), W, atol=1e-6))


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_wrong_angle.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_statevector(impl):
    assert w_ok(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_counts_one_third_each(impl):
    counts = load(impl).sample(shots=3000)
    assert set(counts) == {"100", "010", "001"}
    assert all(850 <= counts[k] <= 1150 for k in counts)  # ~1000 each


def test_w_survives_losing_a_qubit_ghz_does_not():
    ghz = np.zeros(8); ghz[0] = ghz[7] = 1 / np.sqrt(2)
    assert common.concurrence_after_last_qubit_reads_0(ghz) < 1e-9          # GHZ: nothing left
    assert abs(common.concurrence_after_last_qubit_reads_0(W) - 1) < 1e-9   # W: a full Bell pair left


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    mod = load(bug)
    counts = mod.sample(shots=3000)
    assert set(counts) == {"100", "010", "001"}  # same three outcomes: looks like a W state...
    assert not w_ok(mod)                         # ...but the weights are wrong
