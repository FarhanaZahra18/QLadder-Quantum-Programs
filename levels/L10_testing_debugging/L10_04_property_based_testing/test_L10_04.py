"""Tests for L10-04. Run from the repo root:  pytest     (needs: pip install hypothesis==6.170.26)

Hypothesis draws (theta, phi) pairs and checks each property; derandomize=True makes the draws the same on
every run, and database=None keeps it from writing a .hypothesis folder.
"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest
from hypothesis import given, settings, strategies as st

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
BUGS = [f"buggy/{fw}_buggy_phase_sign_flipped.py" for fw in FWS]
WEAK = ("norm", "zz", "probabilities", "xx", "round_trip")
SETTINGS = settings(max_examples=common.EXAMPLES, derandomize=True, database=None, deadline=None)
THETA = st.floats(0, 2 * np.pi, allow_nan=False)
PHI = st.floats(-np.pi, np.pi, allow_nan=False)


def property_test(path, prop):
    """A Hypothesis test for one property of one implementation; raises AssertionError on a counterexample."""
    m = load(path)

    @SETTINGS
    @given(theta=THETA, phi=PHI)
    def run(theta, phi):
        assert m.check(prop, theta, phi), f"{prop} fails for theta={theta}, phi={phi}"
    return run


# --- correct implementations: every property holds for every drawn input -------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("prop", common.PROPERTIES)
def test_property_holds(impl, prop):
    property_test(impl, prop)()


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("theta,phi", [(0.0, 0.0), (np.pi, 1.0), (np.pi / 2, np.pi), (2 * np.pi, -np.pi)])
def test_edge_cases(impl, theta, phi):
    assert all(load(impl).check(p, theta, phi) for p in common.PROPERTIES)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
def test_frameworks_agree(fw):
    for theta, phi in [(0.3, 0.4), (2.0, -1.1), (5.5, 3.0)]:
        a, b = load("qiskit_impl.py").state(theta, phi), load(f"{fw}_impl.py").state(theta, phi)
        assert abs(np.vdot(a, b)) == pytest.approx(1.0)


def test_xy_is_odd_in_phi():
    """Why the state property is needed: <X0 Y1> = sin(theta) sin(phi) changes sign with phi, <XX> does not."""
    xy = np.kron(np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]))
    a = common.expval(common.expected_state(1.0, 0.8), xy)
    b = common.expval(common.expected_state(1.0, -0.8), xy)
    assert a == pytest.approx(np.sin(1.0) * np.sin(0.8)) and b == pytest.approx(-a)


# --- buggy variant: weak properties pass, the strong one finds a counterexample -------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("prop", WEAK)
def test_bug_hidden_by_weak_property(bug, prop):
    property_test(bug, prop)()


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_phi_zero_and_pi(bug):
    for phi in (0.0, np.pi):
        assert load(bug).check("state", 1.0, phi)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_state_property(bug):
    with pytest.raises(AssertionError):
        property_test(bug, "state")()


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_at_a_generic_point(bug):
    assert not load(bug).check("state", 1.0, 0.8)
