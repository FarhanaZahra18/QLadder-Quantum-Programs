"""Tests for L8-06. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from itertools import product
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
BUGS = [f"buggy/{fw}_buggy_wrong_stabiliser_layout.py" for fw in FWS]
DATA = range(common.N_DATA)
SINGLE = list(product(common.ERRORS, DATA))


# --- the code itself -----------------------------------------------------------------------------------
def test_every_x_and_z_stabiliser_commute():
    assert all(common.commutes(x, z) for x in common.X_SUPPORTS for z in common.Z_SUPPORTS)


def test_logicals_commute_with_stabilisers_and_anticommute_with_each_other():
    assert all(common.commutes(common.LOGICAL_Z, x) for x in common.X_SUPPORTS)
    assert all(common.commutes(common.LOGICAL_X, z) for z in common.Z_SUPPORTS)
    assert not common.commutes(common.LOGICAL_Z, common.LOGICAL_X)


def test_pivots_are_unique_to_their_support():
    for pivots, supports in ((common.X_PIVOTS, common.X_SUPPORTS), (common.Z_PIVOTS, common.Z_SUPPORTS)):
        for p, s in zip(pivots, supports):
            assert p in s and sum(p in t for t in supports) == 1


def test_qubit_count():
    assert common.N == 17 and len(common.STABILISERS) == 8


@pytest.mark.parametrize("q", DATA)
def test_lookup_fix_is_equivalent_up_to_a_stabiliser(q):
    for supports, table, other in ((common.Z_SUPPORTS, common.X_TABLE, common.X_SUPPORTS),
                                   (common.X_SUPPORTS, common.Z_TABLE, common.Z_SUPPORTS)):
        fix = table[tuple(q in s for s in supports)]
        assert fix == q or set((fix, q)) in [set(s) for s in other]


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("state", common.STATES)
def test_stabilisers_are_plus_one_on_code_state(impl, state):
    assert load(impl).stabiliser_values(state) == pytest.approx([1.0] * 8, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("state", common.STATES)
def test_no_error_no_syndrome(impl, state):
    m = load(impl)
    assert not any(m.syndrome(state)) and m.logical_value(state) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("kind,q", SINGLE)
def test_syndrome_matches_supports(impl, kind, q):
    bits = load(impl).syndrome("0", kind, q)
    z_expected = [kind in "xy" and q in s for s in common.Z_SUPPORTS]
    x_expected = [kind in "zy" and q in s for s in common.X_SUPPORTS]
    assert bits == z_expected + x_expected


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("state", common.STATES)
@pytest.mark.parametrize("kind,q", SINGLE)
def test_every_single_error_is_corrected(impl, state, kind, q):
    assert load(impl).logical_value(state, kind, q) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_corner_error_seen_by_boundary_stabiliser(impl):
    """An X error on the corner q0 is seen only by the weight-2 boundary stabiliser Z0Z3."""
    m = load(impl)
    assert m.syndrome("0", "x", 0) == [False, False, True, False] + [False] * 4
    assert m.logical_value("0", "x", 0) == pytest.approx(1.0)    # and is fixed


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("kind,q", SINGLE)
def test_bug_hidden_for_logical_zero(bug, kind, q):
    assert load(bug).logical_value("0", kind, q) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("kind,q", [(k, q) for k, q in SINGLE if not (k in "yz" and q == 6)])
def test_bug_hidden_for_plus_away_from_q6(bug, kind, q):
    assert load(bug).logical_value("+", kind, q) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("state", common.STATES)
def test_bug_hidden_without_error(bug, state):
    m = load(bug)
    assert not any(m.syndrome(state)) and m.logical_value(state) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("kind", ("y", "z"))
def test_bug_caught_by_z_error_on_q6(bug, kind):
    assert load(bug).logical_value("+", kind, 6) == pytest.approx(-1.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_stabiliser_check(bug):
    assert load(bug).stabiliser_values("0")[7] == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_syndrome_check(bug):
    assert not any(load(bug).syndrome("+", "z", 6))               # the error leaves no trace at all
