"""Tests for L8-02. Run from the repo root:  pytest"""
import importlib.util
import math
from functools import lru_cache
from pathlib import Path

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
BUGS = [f"buggy/{fw}_buggy_basis_change_forgotten.py" for fw in FWS]
ERRORS = [None, 0, 1, 2]


def flips(err):
    return [] if err is None else [err]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("err", ERRORS)
def test_syndrome_identifies_the_z_error(impl, err):
    assert load(impl).syndrome(1.2, flips(err)) == common.EXPECTED_SYNDROME[err]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("err", ERRORS)
@pytest.mark.parametrize("theta", common.THETAS)
def test_any_single_z_error_is_corrected(impl, err, theta):
    assert load(impl).success(theta, flips(err)) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_two_z_flips_defeat_the_code(impl):
    assert load(impl).success(0.0, [0, 1]) == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("p", [0.01, 0.1, 0.3])
def test_logical_error_rate(impl, p):
    assert common.logical_error(load(impl).success, p) == pytest.approx(common.logical_error_model(p), abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_logical_zero_and_one(bug):
    for err in ERRORS:
        for theta in (0.0, math.pi):                              # Z on |000> or |111>: only a global phase
            assert load(bug).success(theta, flips(err)) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_for_superpositions(bug):
    for err in (0, 1, 2):
        assert load(bug).success(math.pi / 2, [err]) < 0.01


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_syndrome(bug):
    assert load(bug).syndrome(1.2, [0]) == "00"                   # the Z error is invisible to the syndrome
