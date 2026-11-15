"""Tests for L4-07. Run from the repo root:  pytest  (bitstrings qubit-0-first)"""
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
BUGS = [f"buggy/{fw}_buggy_reflection_about_uniform_state.py" for fw in ("qiskit", "pennylane", "cirq")]
ANGLES = {"skewed": common.SKEWED, "uniform": common.UNIFORM, "other": (0.5, 2.2, 1.7)}


def test_start_distribution_sums_to_one():
    for a in ANGLES.values():
        assert abs(sum(common.start_probs(a).values()) - 1) < 1e-12


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("aname", list(ANGLES))
@pytest.mark.parametrize("good", common.GOOD_SETS, ids=str)
@pytest.mark.parametrize("k", range(7))
def test_matches_sin_squared_formula(impl, aname, good, k):
    a = ANGLES[aname]
    assert abs(load(impl).p_good(a, good, k) - common.p_theory(a, good, k)) < 1e-9


@pytest.mark.parametrize("impl", IMPLS)
def test_amplification_beats_repeating_a(impl):
    mod = load(impl)
    a = common.a_good(common.SKEWED, ["111"])                  # 1.4 % per try
    k = common.optimal_k(common.SKEWED, ["111"])               # 6 rounds
    assert mod.p_good(common.SKEWED, ["111"], k) > 0.99
    assert 1 - (1 - a) ** (2 * k + 1) < 0.2                    # same number of A calls, repeated classically


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("good", common.GOOD_SETS, ids=str)
@pytest.mark.parametrize("k", range(4))
def test_buggy_hidden_when_a_is_uniform(bug, good, k):
    assert abs(load(bug).p_good(common.UNIFORM, good, k) - common.p_theory(common.UNIFORM, good, k)) < 1e-9


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_with_skewed_a(bug):
    mod = load(bug)
    k = common.optimal_k(common.SKEWED, ["111"])
    assert mod.p_good(common.SKEWED, ["111"], k) < 0.9            # should be ~1.0
    k2 = common.optimal_k(common.SKEWED, ["110", "011"])
    assert mod.p_good(common.SKEWED, ["110", "011"], k2) < 0.5    # should be 0.929
