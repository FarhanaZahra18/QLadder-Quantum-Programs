"""Tests for L1-02. Run from the repo root:  pytest"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
SHOTS = 1000
EXPECTED = {"1": SHOTS}  # after X, the qubit is always measured as 1


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("impl", ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"])
def test_correct_version_always_measures_one(impl):
    assert load(impl).run(shots=SHOTS) == EXPECTED


@pytest.mark.parametrize("bug", ["buggy/qiskit_buggy_double_x.py",
                                 "buggy/pennylane_buggy_double_x.py",
                                 "buggy/cirq_buggy_double_x.py"])
def test_buggy_version_is_caught(bug):
    # The same check must FAIL for the buggy version: this proves our test can detect the bug.
    assert load(bug).run(shots=SHOTS) != EXPECTED
