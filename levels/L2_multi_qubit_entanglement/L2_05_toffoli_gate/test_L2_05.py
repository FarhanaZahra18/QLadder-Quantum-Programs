"""Tests for L2-05. Run from the repo root:  pytest
Bitstrings: q0 q1 q2 (qubit 0 first). Target is q2."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
EXPECTED = {"000": "000", "001": "001", "010": "010", "011": "011",
            "100": "100", "101": "101", "110": "111", "111": "110"}  # only 11x flips the target


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_missing_control.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_truth_table(impl):
    assert load(impl).truth_table() == EXPECTED


@pytest.mark.parametrize("impl", IMPLS)
def test_and_gate(impl):
    mod = load(impl)
    assert [mod.quantum_and(a, b) for a in (0, 1) for b in (0, 1)] == [0, 0, 0, 1]


def test_toffoli_needs_six_cnots_on_hardware():
    assert load("qiskit_impl.py").cnot_count_after_compiling() == 6


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    mod = load(bug)
    assert mod.quantum_and(1, 1) == 1  # the "both 1" case still looks right...
    assert mod.truth_table() != EXPECTED  # ...the full table catches it
