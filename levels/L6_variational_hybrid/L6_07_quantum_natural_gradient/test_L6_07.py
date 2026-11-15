"""Tests for L6-07. Run from the repo root:  pytest  (q0-first states)"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_metric_not_regularised.py" for fw in ("qiskit", "pennylane", "cirq")]
POINTS = [common.START, common.NEAR_SINGULAR, np.array([1.3, -0.6, 2.0, 0.9])]


@lru_cache(maxsize=None)
def run(path: str, method: str, start: str):
    _, h = load(path).run(method, common.START if start == "generic" else common.NEAR_SINGULAR)
    return tuple(h)


def test_classical_metric():
    g = common.metric_from_states(common.state, common.SINGULAR)
    assert np.allclose(g[2:, :], 0) and np.allclose(g[:, 2:], 0)              # RZs do nothing at t0 = t1 = 0
    g = common.metric_from_states(common.state, common.START)
    assert np.allclose(g, g.T) and np.all(np.linalg.eigvalsh(g) > 0)
    assert g[0, 0] == pytest.approx(0.25)                                       # first RY: Var(Y/2) on |0>


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("k", range(len(POINTS)))
def test_state_energy_and_metric(impl, k):
    mod, t = load(impl), POINTS[k]
    assert abs(np.vdot(common.state(t), mod.state(t))) ** 2 == pytest.approx(1.0, abs=1e-10)
    assert np.allclose(mod.metric(t), common.metric_from_states(common.state, t), atol=1e-10)


@pytest.mark.parametrize("k", range(len(POINTS)))
def test_metric_matches_pennylane_builtin(k):
    mod = load("pennylane_impl.py")
    assert np.allclose(mod.metric(POINTS[k]), mod.native_metric(POINTS[k]), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("start", ["generic", "near_singular"])
def test_qng_beats_vanilla(impl, start):
    q, v = run(impl, "qng", start), run(impl, "vanilla", start)
    assert q[10] < v[10] - 1.0                                                  # far ahead after 10 steps
    assert q[-1] == pytest.approx(common.ground_energy(), abs=1e-4)


@pytest.mark.parametrize("impl", IMPLS)
def test_regularised_step_is_small_near_singular(impl):
    step = common.LR * load(impl).qng_direction(common.NEAR_SINGULAR)
    assert np.max(np.abs(step)) < 0.5


def test_frameworks_follow_the_same_path():
    for start in ("generic", "near_singular"):
        hs = [np.array(run(i, "qng", start)) for i in IMPLS]
        assert np.allclose(hs[0], hs[1], atol=1e-9) and np.allclose(hs[0], hs[2], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_works_from_generic_start_and_still_converges(bug):
    h = run(bug, "qng", "generic")
    assert h[-1] == pytest.approx(common.ground_energy(), abs=1e-4)
    assert run(bug, "qng", "near_singular")[-1] == pytest.approx(common.ground_energy(), abs=1e-4)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_step_size_near_singular(bug):
    step = common.LR * load(bug).qng_direction(common.NEAR_SINGULAR)
    assert np.max(np.abs(step)) > 4.0                                           # jumps by > 4 rad
    assert run(bug, "qng", "near_singular")[5] > run("qiskit_impl.py", "qng", "near_singular")[5] + 0.3
