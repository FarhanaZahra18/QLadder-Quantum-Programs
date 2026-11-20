"""Tests for L8-08. Run from the repo root:  pytest  (q0-first)"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
FWS = ("qiskit", "pennylane", "cirq")
SYMMETRIC = {"p01": (0.04, 0.04), "p10": (0.04, 0.04), "cross": 0.0}


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_wrong_matrix_inverted.py" for fw in FWS]


def test_readout_matrix_is_stochastic():
    m = common.readout_matrix()
    assert np.allclose(m.sum(axis=0), 1.0) and (m >= 0).all()
    assert m[0, 1] == pytest.approx((1 - common.P01[0]) * common.P10[1])           # true 01, read 00


def test_project_makes_a_distribution():
    p = common.project([0.6, -0.02, 0.1, 0.32])
    assert p.min() >= 0 and p.sum() == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_full_calibration_equals_readout_matrix(impl):
    assert np.allclose(load(impl).full_calibration(), common.readout_matrix())


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("state", ["bell", "ry"])
def test_full_mitigation_is_exact(impl, state):
    r = load(impl).report()[state]
    assert np.allclose(r["full"], r["ideal"])
    assert abs(common.zz(r["raw"]) - common.zz(r["ideal"])) > 0.004                # readout error is visible


@pytest.mark.parametrize("impl", IMPLS)
def test_tensored_misses_crosstalk(impl):
    mod = load(impl)
    r = mod.report()["ry"]
    assert not np.allclose(r["tensored"], r["ideal"], atol=1e-3)                  # crosstalk not captured
    r0 = mod.report(cross=0.0)["ry"]
    assert np.allclose(r0["tensored"], r0["ideal"])                               # exact without crosstalk


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_with_symmetric_readout(bug):
    for r in load(bug).report(**SYMMETRIC).values():
        assert np.allclose(r["full"], r["ideal"])


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_bell_check(bug):
    r = load(bug).report()["bell"]
    assert common.zz(r["full"]) == pytest.approx(1.0, abs=0.02)               # 0.982: looks fine


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_sum_to_one_check(bug):
    for r in load(bug).report().values():
        assert abs(r["full"].sum() - 1.0) > 0.005                             # A^T does not keep the total


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_with_asymmetric_readout(bug):
    r = load(bug).report()["ry"]
    assert abs(common.zz(r["full"]) - common.zz(r["ideal"])) > abs(common.zz(r["raw"]) - common.zz(r["ideal"]))
