"""Tests for L4-06. Run from the repo root:  pytest  (bitstrings qubit-0-first)"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_iterations_ignore_marked_count.py" for fw in ("qiskit", "pennylane", "cirq")]
ALL_SINGLE = [[format(k, "03b")] for k in range(8)]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("marked", common.MARKED_SETS + ALL_SINGLE, ids=str)
@pytest.mark.parametrize("k", range(7))
def test_matches_sin_squared_formula(impl, marked, k):
    assert abs(load(impl).p_success(marked, k) - common.p_theory(3, len(marked), k)) < 1e-9


@pytest.mark.parametrize("impl", IMPLS)
def test_optimal_iterations(impl):
    mod = load(impl)
    assert [mod.optimal_iterations(3, m) for m in (1, 2, 3)] == [2, 1, 1]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("marked", common.MARKED_SETS, ids=str)
def test_best_k_beats_one_fewer_and_one_more(impl, marked):
    mod = load(impl)
    k = mod.optimal_iterations(3, len(marked))
    best = mod.p_success(marked, k)
    assert best > mod.p_success(marked, k + 1)                 # overshoot after the first peak
    if k > 0:
        assert best > mod.p_success(marked, k - 1)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("marked", [["101"], ["000"]], ids=str)
def test_buggy_hidden_with_one_marked_item(bug, marked):
    assert abs(load(bug).p_success(marked) - common.p_theory(3, 1, 2)) < 1e-9


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_with_several_marked_items(bug):
    mod = load(bug)
    assert mod.optimal_iterations(3, 2) == 2                   # should be 1
    assert abs(mod.p_success(["011", "110"]) - 0.25) < 1e-9    # should be 1.0
    assert mod.p_success(["001", "010", "111"]) < 0.05         # should be 0.844
