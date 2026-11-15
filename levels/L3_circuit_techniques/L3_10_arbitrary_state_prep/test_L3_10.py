"""Tests for L3-10. Run from the repo root:  pytest  (amplitudes qubit-0-first)"""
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
BUGS = [f"buggy/{fw}_buggy_signs_dropped.py" for fw in ("qiskit", "pennylane", "cirq")]
RNG = np.random.default_rng(3)
RANDOM = {f"random{n}q": RNG.normal(size=2 ** n) for n in (1, 2, 3, 4)}
ALL = {**common.TARGETS, **RANDOM, "basis |10>": [0, 0, 1, 0], "zero block": [0, 0, 0.6, -0.8]}


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", list(ALL))
def test_prepares_exact_amplitudes(impl, name):
    s = load(impl).prepared_state(ALL[name])
    assert np.allclose(s, common.normalise(ALL[name]), atol=1e-9)      # amplitudes, not just fidelity


def test_rotation_count_is_2n_minus_1():
    for n in (1, 2, 3, 4):
        levels = common.tree_angles(np.ones(2 ** n))
        assert sum(len(lv) for lv in levels) == 2 ** n - 1


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ["[1,2,3,4]", "3q [1..8]", "Bell-like [1,0,0,1]"])
def test_buggy_hidden_by_nonnegative_targets(bug, name):
    v = common.TARGETS[name]
    assert np.allclose(load(bug).prepared_state(v), common.normalise(v), atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_hidden_by_probability_only_check(bug):
    v = common.TARGETS["signs [3,-1,2,-5]"]
    assert np.allclose(np.abs(load(bug).prepared_state(v)) ** 2, common.normalise(v) ** 2)   # weak oracle


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_signed_amplitudes(bug):
    v = common.TARGETS["signs [1,-1,-1,1]"]
    s = load(bug).prepared_state(v)
    assert common.fidelity(s, common.normalise(v)) < 1e-9             # |++> instead of |-->: orthogonal
