"""Tests for L5-07. Run from the repo root:  pytest  (a on q0-q1, b on q2-q3, work q4-q6; MSB first)"""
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


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_wrong_group_order.py" for fw in ("qiskit", "pennylane", "cirq")]


def test_group_facts():
    assert [pow(2, k, 5) for k in range(5)] == [1, 2, 4, 3, 1]      # g = 2 has order 4 mod 5
    for k in (1, 2, 3, 4):
        M = common.mult_matrix(k)
        assert np.allclose(M.T @ M, np.eye(8))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("x", range(4))
def test_outcomes_satisfy_d_equals_x_c(impl, x):
    probs = load(impl).outcome_probs(x)
    assert len(probs) == 4 and all(abs(p - 0.25) < 1e-9 for p in probs.values())
    assert all(d == (x * c) % 4 for c, d in probs)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("x", range(4))
def test_finds_x_with_probability_one_half(impl, x):
    assert load(impl).p_success(x) == 0.5                         # c = 1 or 3 (invertible mod 4)


@pytest.mark.parametrize("impl", IMPLS)
def test_classical_step(impl):
    mod = load(impl)
    assert mod.solve(3, 1, 3) == 3                                 # 1 * 3^-1 = 1 * 3 = 3 (mod 4); 2^3 = 3 (mod 5)
    assert mod.solve(2, 2, 3) is None                              # 2 has no inverse mod 4
    assert mod.solve(0, 0, 3) is None


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("x", [0, 1])
def test_buggy_passes_weak_threshold_for_small_x(bug, x):
    assert load(bug).p_success(x) >= 0.5                           # even 0.75, "better" than correct code


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_for_x_2_and_3_and_by_unit_test(bug):
    mod = load(bug)
    assert mod.p_success(2) == 0.25 and mod.p_success(3) == 0.25    # should be 0.5
    assert mod.solve(3, 1, 3) is None                               # mod 5: 1 * 3^-1 = 2, and 2^2 != 3
