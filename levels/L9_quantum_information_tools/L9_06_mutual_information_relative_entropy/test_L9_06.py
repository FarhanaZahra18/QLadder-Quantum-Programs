"""Tests for L9-06. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_sign_error.py" for fw in FWS]
NAMES = tuple(common.STATES)
MIXED = tuple(n for n in NAMES if n not in common.PURE)


# --- common --------------------------------------------------------------------------------------------
def test_relative_entropy_of_equal_states_is_zero():
    rho = np.diag([0.5, 0.3, 0.2, 0.0])
    assert common.relative_entropy(rho, rho) == pytest.approx(0.0, abs=1e-12)


def test_relative_entropy_to_maximally_mixed():
    rho = np.diag([0.5, 0.5, 0, 0])
    assert common.relative_entropy(rho, np.eye(4) / 4) == pytest.approx(1.0)


def test_classical_mi_of_perfect_correlation():
    assert common.classical_mi(np.diag([0.5, 0, 0, 0.5])) == pytest.approx(1.0)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", list(common.EXPECTED_MI))
def test_known_values(impl, name):
    assert load(impl).mutual_information(name) == pytest.approx(common.EXPECTED_MI[name], abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_bounds(impl, name):
    m = load(impl)
    i = m.mutual_information(name)
    sa, sb = common.entropy(m.reduced(name, 0)), common.entropy(m.reduced(name, 1))
    assert -1e-9 <= i <= 2 * min(sa, sb) + 1e-9


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_mi_is_relative_entropy_to_product(impl, name):
    m = load(impl)
    assert m.mutual_information(name) == pytest.approx(m.mi_as_relative_entropy(name), abs=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_classical_mi_never_exceeds_quantum(impl, name):
    m = load(impl)
    assert common.classical_mi(m.density_matrix(name)) <= m.mutual_information(name) + 1e-9


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", MIXED)
def test_relative_entropy_to_maximally_mixed_is_2_minus_entropy(impl, name):
    rho = load(impl).density_matrix(name)
    assert common.relative_entropy(rho, np.eye(4) / 4) == pytest.approx(2 - common.entropy(rho), abs=1e-9)


@pytest.mark.parametrize("impl", ("qiskit_impl.py", "pennylane_impl.py"))
@pytest.mark.parametrize("name", NAMES)
def test_matches_library(impl, name):
    m = load(impl)
    assert m.mutual_information(name) == pytest.approx(m.library_mi(name), abs=1e-6)


@pytest.mark.parametrize("name", MIXED)
def test_pennylane_relative_entropy_matches(name):
    m = load("pennylane_impl.py")
    rho = m.density_matrix(name)
    assert common.relative_entropy(rho, np.eye(4) / 4) == pytest.approx(m.library_relative_entropy(rho, np.eye(4) / 4), abs=1e-6)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", NAMES)
def test_frameworks_agree(fw, name):
    assert np.allclose(load(f"{fw}_impl.py").density_matrix(name), load("qiskit_impl.py").density_matrix(name), atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", common.PURE)
def test_bug_hidden_for_pure_states(bug, name):
    assert load(bug).mutual_information(name) == pytest.approx(common.EXPECTED_MI[name], abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_by_non_negativity(bug, name):
    assert load(bug).mutual_information(name) >= 0


@pytest.mark.parametrize("bug", BUGS[:2])                           # Cirq has no library mutual information
@pytest.mark.parametrize("name", common.PURE)
def test_bug_hidden_by_library_on_pure_states(bug, name):
    m = load(bug)
    assert m.mutual_information(name) == pytest.approx(m.library_mi(name), abs=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_mixed_product_state(bug):
    assert load(bug).mutual_information("product_mixed") > 2              # should be 0


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", MIXED)
def test_bug_caught_by_relative_entropy_identity(bug, name):
    m = load(bug)
    assert m.mutual_information(name) != pytest.approx(m.mi_as_relative_entropy(name), abs=1e-3)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_upper_bound(bug):
    m = load(bug)
    assert m.mutual_information("classical") > 2 * common.entropy(m.reduced("classical", 0))
