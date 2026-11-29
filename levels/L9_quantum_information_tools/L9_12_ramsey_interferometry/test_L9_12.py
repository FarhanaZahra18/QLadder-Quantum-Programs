"""Tests for L9-12. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_wrong_readout_angle.py" for fw in FWS]
DELTAS = (0.8, 0.3, -0.5)


@lru_cache(maxsize=None)
def fr(path, delta=common.DELTA):
    return load(path).fringes(delta)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("quadrature", ("cos", "sin"))
def test_fringe_matches_formula(impl, quadrature):
    data = fr(impl)[0 if quadrature == "cos" else 1]
    expected = [common.predicted_p1(t, quadrature) for t in common.TIMES]
    assert np.allclose(data, expected, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("delta", DELTAS)
def test_exact_estimate_recovers_detuning_and_t2(impl, delta):
    d, t2 = load(impl).sense(delta)
    assert d == pytest.approx(delta, abs=1e-6) and t2 == pytest.approx(common.T2, rel=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_estimate_with_shots(impl):
    d, t2 = load(impl).sense(shots=common.SHOTS)
    assert d == pytest.approx(common.DELTA, abs=0.05) and t2 == pytest.approx(common.T2, rel=0.15)


@pytest.mark.parametrize("impl", IMPLS)
def test_more_shots_give_smaller_error(impl):
    m = load(impl)
    err = lambda shots: np.mean([abs(m.sense(shots=shots, seed=s)[0] - common.DELTA) for s in range(6)])
    assert err(10000) < err(100) / 3                              # 1/sqrt(N): expect about 10x


@pytest.mark.parametrize("impl", IMPLS)
def test_contrast_decays_with_t2(impl):
    pc, ps = fr(impl)
    c = np.hypot(1 - 2 * np.array(pc), 1 - 2 * np.array(ps))
    assert np.allclose(c, np.exp(-np.array(common.TIMES) / common.T2), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_no_detuning_no_phase(impl):
    assert load(impl).sense(0.0)[0] == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
def test_frameworks_agree(fw):
    a, b = fr("qiskit_impl.py"), fr(f"{fw}_impl.py")
    assert np.allclose(a, b, atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_in_cos_fringe(bug):
    assert np.allclose(fr(bug)[0], fr("qiskit_impl.py")[0], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("delta", DELTAS)
def test_bug_hidden_in_size_and_t2(bug, delta):
    d, t2 = load(bug).sense(delta)
    assert abs(d) == pytest.approx(abs(delta), abs=1e-6) and t2 == pytest.approx(common.T2, rel=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_at_zero_detuning(bug):
    assert load(bug).sense(0.0)[0] == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("delta", DELTAS)
def test_bug_caught_by_sign(bug, delta):
    assert load(bug).sense(delta)[0] == pytest.approx(-delta, abs=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_sin_fringe_formula(bug):
    expected = [common.predicted_p1(t, "sin") for t in common.TIMES]
    assert not np.allclose(fr(bug)[1], expected, atol=1e-3)
