"""Tests for L1-12. Run from the repo root:  pytest"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent

# P(outcome "0") for each state in each basis: 1 = certain "0", 0 = certain "1", 0.5 = random
EXPECTED = {
    "0":  {"Z": 1, "X": 0.5, "Y": 0.5},
    "1":  {"Z": 0, "X": 0.5, "Y": 0.5},
    "+":  {"Z": 0.5, "X": 1, "Y": 0.5},
    "-":  {"Z": 0.5, "X": 0, "Y": 0.5},
    "+i": {"Z": 0.5, "X": 0.5, "Y": 1},
    "-i": {"Z": 0.5, "X": 0.5, "Y": 0},
}


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def table_ok(mod) -> bool:
    return all(abs(mod.p0(s, b) - p) < 1e-6 for s, row in EXPECTED.items() for b, p in row.items())


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_y_basis_missing_sdg.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_probability_table(impl):
    assert table_ok(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_each_state_is_certain_in_its_own_basis(impl):
    mod = load(impl)
    for state, basis, outcome in [("0", "Z", "0"), ("1", "Z", "1"), ("+", "X", "0"),
                                  ("-", "X", "1"), ("+i", "Y", "0"), ("-i", "Y", "1")]:
        assert mod.measure(state, basis, shots=300) == {outcome: 300}


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not table_ok(load(bug))
