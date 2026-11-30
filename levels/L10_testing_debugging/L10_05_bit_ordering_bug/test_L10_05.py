"""Tests for L10-05. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
FWS = ("qiskit", "pennylane", "cirq")


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_wrong_endianness.py" for fw in FWS]
NAMES = tuple(common.STATES)
ASYMMETRIC = tuple(n for n in NAMES if n not in common.SYMMETRIC)
NATIVE_X_ON_Q0 = {"qiskit": "01", "pennylane": "10", "cirq": "10"}


def state_marginals(path, name):
    return common.marginals(load(path).state_probs_q0_first(name))


def count_marginals(path, name):
    return common.marginals(common.normalise(load(path).counts_q0_first(name)))


# --- the native conventions themselves -----------------------------------------------------------------
@pytest.mark.parametrize("fw", FWS)
def test_native_key_for_x_on_q0(fw):
    assert set(load(f"{fw}_impl.py").native_counts("x_on_q0")) == {NATIVE_X_ON_Q0[fw]}


@pytest.mark.parametrize("fw,index", [("qiskit", 1), ("pennylane", 2), ("cirq", 2)])
def test_native_state_index_for_x_on_q0(fw, index):
    assert abs(load(f"{fw}_impl.py").native_state("x_on_q0")[index]) == pytest.approx(1.0)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_state_marginals(impl, name):
    assert state_marginals(impl, name) == pytest.approx(common.EXPECTED_MARGINALS[name], abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_count_marginals(impl, name):
    assert count_marginals(impl, name) == pytest.approx(common.EXPECTED_MARGINALS[name], abs=0.04)


@pytest.mark.parametrize("impl", IMPLS)
def test_cx_control_is_q0(impl):
    assert load(impl).state_probs_q0_first("cx_from_q1") == pytest.approx({"01": 1.0})


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", NAMES)
def test_frameworks_agree_after_conversion(fw, name):
    a = load("qiskit_impl.py").state_probs_q0_first(name)
    b = load(f"{fw}_impl.py").state_probs_q0_first(name)
    assert set(a) == set(b) and all(abs(a[k] - b[k]) < 1e-9 for k in a)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", common.SYMMETRIC)
def test_bug_hidden_for_symmetric_results(bug, name):
    assert state_marginals(bug, name) == pytest.approx(common.EXPECTED_MARGINALS[name], abs=1e-9)
    assert count_marginals(bug, name) == pytest.approx(common.EXPECTED_MARGINALS[name], abs=0.04)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_by_totals(bug, name):
    assert sum(load(bug).state_probs_q0_first(name).values()) == pytest.approx(1.0)
    assert sum(load(bug).counts_q0_first(name).values()) == common.SHOTS


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ASYMMETRIC)
def test_bug_caught_by_asymmetric_result(bug, name):
    expected = common.EXPECTED_MARGINALS[name]
    assert state_marginals(bug, name) == pytest.approx(expected[::-1], abs=1e-9)   # q0 and q1 swapped


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_x_on_q0(bug):
    assert load(bug).state_probs_q0_first("x_on_q0") == pytest.approx({"01": 1.0})  # reads as q1 = 1
