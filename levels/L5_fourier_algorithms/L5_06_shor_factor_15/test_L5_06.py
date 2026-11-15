"""Tests for L5-06. Run from the repo root:  pytest  (counting q0-q3, q0 = MSB; work q4-q7)"""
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
BUGS = [f"buggy/{fw}_buggy_order_not_verified.py" for fw in ("qiskit", "pennylane", "cirq")]
BASES = common.BASES


def test_classical_facts():
    assert {a: common.true_order(a) for a in BASES} == {2: 4, 4: 2, 7: 4, 8: 4, 11: 2, 13: 4, 14: 2}
    assert common.factors_from_order(7, 4) == (3, 5)
    assert common.factors_from_order(14, 2) is None                 # 14 = -1 mod 15: unlucky base
    for a in BASES:
        M = common.mult_matrix(a)
        assert np.allclose(M.T @ M, np.eye(16))                     # a permutation, so unitary


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("a", BASES)
def test_peaks_at_multiples_of_16_over_r(impl, a):
    p = load(impl).phase_probs(a)
    r = common.true_order(a)
    peaks = [m for m in range(16) if p[m] > 1e-9]
    assert peaks == list(range(0, 16, 16 // r))
    assert np.allclose([p[m] for m in peaks], 1 / r)


@pytest.mark.parametrize("impl", IMPLS)
def test_order_from_each_measurement(impl):
    mod = load(impl)
    assert [mod.order_from_m(7, m) for m in (0, 4, 8, 12)] == [None, 4, 4, 4]   # 8/16 = 1/2 -> 2 fails -> 4
    assert [mod.order_from_m(4, m) for m in (0, 8)] == [None, 2]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("a", BASES)
def test_success_probabilities(impl, a):
    s = load(impl).shor_summary(a)
    r = common.true_order(a)
    assert s["P(order right)"] == (0.75 if r == 4 else 0.5)                  # only m = 0 fails
    assert s["P(factors found)"] == (0.0 if a == 14 else s["P(order right)"])


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("a", [2, 7, 8, 13])
def test_buggy_passes_factoring_check(bug, a):
    assert load(bug).shor_summary(a)["P(factors found)"] == 0.75           # "it factors 15": passes


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_hidden_for_order_2_bases(bug):
    assert load(bug).shor_summary(4)["P(order right)"] == 0.5


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_checking_the_order(bug):
    mod = load(bug)
    assert mod.order_from_m(7, 8) == 2                                      # wrong: true order is 4
    assert mod.shor_summary(7)["P(order right)"] == 0.5                     # should be 0.75
