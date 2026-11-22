"""Tests for L9-05. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pennylane as qml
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
BUGS = [f"buggy/{fw}_buggy_log_base_mismatch.py" for fw in FWS]
NAMES = tuple(common.STATES)
ENTANGLED = ("bell", "partial", "generic")


def S(path, name, keep=0):
    return load(path).entanglement_entropy(name, keep)


# --- common --------------------------------------------------------------------------------------------
def test_shannon_of_fair_coin_is_one_bit():
    assert common.shannon_bits([0.5, 0.5]) == pytest.approx(1.0)


def test_schmidt_of_bell():
    lam, rank = common.schmidt(np.array([1, 0, 0, 1]) / np.sqrt(2))
    assert rank == 2 and np.allclose(lam, [2 ** -0.5] * 2)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", list(common.EXPECTED_BITS))
def test_known_entropies(impl, name):
    assert S(impl, name) == pytest.approx(common.EXPECTED_BITS[name], abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_partial_matches_formula(impl):
    assert S(impl, "partial") == pytest.approx(common.partial_formula(1.0), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_both_sides_equal(impl, name):
    assert S(impl, name, 0) == pytest.approx(S(impl, name, 1), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_entropy_is_shannon_of_schmidt_squares(impl, name):
    lam, _ = common.schmidt(load(impl).state(name))
    assert S(impl, name) == pytest.approx(common.shannon_bits(lam ** 2), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_reduced_eigenvalues_are_schmidt_squares(impl, name):
    m = load(impl)
    lam, _ = common.schmidt(m.state(name))
    assert np.allclose(np.sort(np.linalg.eigvalsh(m.reduced(name, 0)))[::-1], lam ** 2, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_matches_library_in_bits(impl, name):
    m = load(impl)
    rho = m.reduced(name, 0)
    assert m.entropy(rho) == pytest.approx(m.library_entropy(rho), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_schmidt_rank(impl, name):
    assert common.schmidt(load(impl).state(name))[1] == (1 if name == "product" else 2)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", NAMES)
def test_frameworks_agree(fw, name):
    a, b = load("qiskit_impl.py").state(name), load(f"{fw}_impl.py").state(name)
    assert abs(np.vdot(a, b)) == pytest.approx(1.0)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_product_state(bug):
    assert S(bug, "product") == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_by_symmetry_and_bounds(bug, name):
    s = S(bug, name)
    assert s == pytest.approx(S(bug, name, 1), abs=1e-9) and 0 <= s <= 1


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_ordering(bug):
    assert S(bug, "bell") > S(bug, "partial") > S(bug, "generic") > S(bug, "product")


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_against_pennylane_default(bug, name):
    rho = load(bug).reduced(name, 0)
    assert load(bug).entropy(rho) == pytest.approx(float(qml.math.vn_entropy(rho, indices=[0])), abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_bell_one_bit(bug):
    assert S(bug, "bell") == pytest.approx(np.log(2))


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ENTANGLED)
def test_bug_caught_by_library_in_bits(bug, name):
    m = load(bug)
    rho = m.reduced(name, 0)
    assert m.entropy(rho) != pytest.approx(m.library_entropy(rho), abs=1e-3)
