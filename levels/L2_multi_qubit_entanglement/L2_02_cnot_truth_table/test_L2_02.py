"""Tests for L2-02. Run from the repo root:  pytest
All bitstrings are qubit 0 first."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
CNOT_0_TO_1 = {"00": "00", "01": "01", "10": "11", "11": "10"}  # q1 -> q1 XOR q0
CNOT_1_TO_0 = {"00": "00", "01": "11", "10": "10", "11": "01"}  # q0 -> q0 XOR q1


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_swapped_control_target.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_truth_tables(impl):
    mod = load(impl)
    assert mod.truth_table(0, 1) == CNOT_0_TO_1
    assert mod.truth_table(1, 0) == CNOT_1_TO_0


@pytest.mark.parametrize("impl", IMPLS)
def test_sampled_matches_exact(impl):
    assert load(impl).sample(1, 0, shots=100) == {"11": 100}


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    mod = load(bug)
    assert mod.truth_table(0, 1)["00"] == "00"   # input 00 hides the bug...
    assert mod.truth_table(0, 1) != CNOT_0_TO_1  # ...the full table catches it
