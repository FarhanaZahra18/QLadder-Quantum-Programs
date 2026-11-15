"""Tests for L3-02. Run from the repo root:  pytest  (patterns are qubit-0-first)"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_wrong_control_order.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("n", [2, 3, 4])
def test_all_ones_fires_only_on_all_ones(impl, n):
    assert load(impl).fires_on(n) == ["1" * n]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pattern", ["110", "011", "100", "000", "1101", "0010"])
def test_pattern_fires_exactly_once_on_itself(impl, pattern):
    assert load(impl).fires_on(len(pattern), pattern) == [pattern]


def test_toffoli_truth_table_matches_L2_05():
    mod = load("qiskit_impl.py")
    assert [mod.mcx_output(b) for b in ("00", "01", "10", "11")] == [0, 0, 0, 1]


def test_cnot_cost_grows_fast():
    costs = [load("qiskit_impl.py").cnot_cost(n) for n in (2, 3, 4)]
    assert costs[0] == 6 and costs[0] < costs[1] < costs[2]


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_hidden_by_palindrome(bug):
    mod = load(bug)
    for p in ("111", "101", "0110"):
        assert mod.fires_on(len(p), p) == [p]          # weak test: bug invisible


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_asymmetric_pattern(bug):
    assert load(bug).fires_on(3, "110") == ["011"]     # fires on the reversed bitstring
