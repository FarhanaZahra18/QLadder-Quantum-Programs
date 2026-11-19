"""Tests for L7-09. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_recombination_weight_halved.py" for fw in FWS]
ZERO_CASE = (np.pi / 2, 0.0, 0.9)                # true <Z0 Z3> = 0: a weak test input
OTHER_CASES = [(0.0, 0.0, 0.0), (1.2, -0.8, 0.3), (2.0, 1.1, -1.7)]


def test_reference_by_hand():
    assert common.full_numpy() == pytest.approx(common.by_hand(), abs=1e-12)
    assert common.by_hand(*ZERO_CASE) == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize("impl", IMPLS)
def test_uncut_circuit_matches_reference(impl):
    assert load(impl).full_value() == pytest.approx(common.by_hand(), abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_fragment_values(impl):
    mod = load(impl)
    up, down = mod.upstream(), mod.downstream()
    assert up["I"] == pytest.approx(np.cos(common.A), abs=1e-10)                 # <Z0>
    assert up["X"] == pytest.approx(np.sin(common.B), abs=1e-10)                 # CZ turns Z0 X1 into X1
    assert up["Y"] == pytest.approx(0.0, abs=1e-10)
    assert down["0"] == pytest.approx(-down["1"], abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("abc", [(common.A, common.B, common.C)] + OTHER_CASES)
def test_cut_equals_uncut(impl, abc):
    mod = load(impl)
    assert mod.cut_value(*abc) == pytest.approx(mod.full_value(*abc), abs=1e-10)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_when_true_value_is_zero(bug):
    mod = load(bug)
    assert mod.cut_value(*ZERO_CASE) == pytest.approx(mod.full_value(*ZERO_CASE), abs=1e-10)
    assert np.sign(mod.cut_value()) == np.sign(mod.full_value())                 # sign still right


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_on_nonzero_value(bug):
    mod = load(bug)
    assert mod.cut_value() != pytest.approx(mod.full_value(), abs=1e-3)
    assert mod.cut_value() == pytest.approx(mod.full_value() / 2, abs=1e-10)
