"""Tests for L9-01. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_fidelity_without_sqrt.py" for fw in FWS]
NAMES = tuple(common.STATES)
MIXED = ("noisy_bell", "mixed", "noisy_product")
ONE_PURE = [p for p in common.PAIRS if p[0] in ("psi1", "psi2", "bell") or p[1] in ("psi1", "psi2", "bell")]
BOTH_MIXED = [p for p in common.PAIRS if p not in ONE_PURE]


def F(path, a, b):
    m = load(path)
    return m.fidelity(m.density_matrix(a), m.density_matrix(b))


# --- helpers in common ---------------------------------------------------------------------------------
def test_psd_sqrt_squares_back():
    m = np.array([[0.7, 0.2j], [-0.2j, 0.3]])
    r = common.psd_sqrt(m)
    assert np.allclose(r @ r, m)


def test_trace_distance_of_orthogonal_states_is_one():
    assert common.trace_distance(np.diag([1, 0, 0, 0.]), np.diag([0, 1, 0, 0.])) == pytest.approx(1.0)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_states_are_valid(impl, name):
    rho = load(impl).density_matrix(name)
    assert np.allclose(rho, rho.conj().T) and np.trace(rho).real == pytest.approx(1.0)
    assert np.linalg.eigvalsh(rho).min() > -1e-12


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pair", list(common.EXPECTED))
def test_known_values(impl, pair):
    f, t = load(impl).compare(*pair)
    assert (f, t) == pytest.approx(common.EXPECTED[pair], abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_fidelity_with_itself_is_one(impl, name):
    assert F(impl, name, name) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pair", common.PAIRS)
def test_symmetric(impl, pair):
    m = load(impl)
    assert F(impl, *pair) == pytest.approx(F(impl, *pair[::-1]), abs=1e-9)
    assert m.compare(*pair)[1] == pytest.approx(m.compare(*pair[::-1])[1], abs=1e-12)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pair", common.PAIRS)
def test_fuchs_van_de_graaf_bounds(impl, pair):
    f, t = load(impl).compare(*pair)
    assert 1 - np.sqrt(f) - 1e-9 <= t <= np.sqrt(1 - f) + 1e-9


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pair", common.PAIRS)
def test_matches_library_fidelity(impl, pair):
    m = load(impl)
    rho, sigma = m.density_matrix(pair[0]), m.density_matrix(pair[1])
    assert m.fidelity(rho, sigma) == pytest.approx(m.library_fidelity(rho, sigma), abs=1e-6)


@pytest.mark.parametrize("pair", common.PAIRS)
def test_pennylane_trace_distance_matches_library(pair):
    m = load("pennylane_impl.py")
    rho, sigma = m.density_matrix(pair[0]), m.density_matrix(pair[1])
    assert common.trace_distance(rho, sigma) == pytest.approx(m.library_trace_distance(rho, sigma), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_purity(impl):
    m = load(impl)
    assert common.purity(m.density_matrix("psi1")) == pytest.approx(1.0)
    assert common.purity(m.density_matrix("mixed")) == pytest.approx(0.25)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", NAMES)
def test_frameworks_agree(fw, name):
    assert np.allclose(load(f"{fw}_impl.py").density_matrix(name), load("qiskit_impl.py").density_matrix(name),
                       atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("pair", ONE_PURE)
def test_bug_hidden_when_one_state_is_pure(bug, pair):
    assert F(bug, *pair) == pytest.approx(F("qiskit_impl.py", *pair), abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ("psi1", "psi2", "bell"))
def test_bug_hidden_for_pure_self_fidelity(bug, name):
    assert F(bug, name, name) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("pair", ONE_PURE)
def test_bug_hidden_by_bounds_with_a_pure_state(bug, pair):
    f, t = load(bug).compare(*pair)
    assert 1 - np.sqrt(f) - 1e-9 <= t <= np.sqrt(1 - f) + 1e-9


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", MIXED)
def test_bug_caught_by_self_fidelity_of_mixed_state(bug, name):
    assert F(bug, name, name) < 0.99                              # gives the purity Tr(rho^2) instead of 1


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("pair", BOTH_MIXED)
def test_bug_caught_by_library_when_both_mixed(bug, pair):
    m = load(bug)
    rho, sigma = m.density_matrix(pair[0]), m.density_matrix(pair[1])
    assert m.fidelity(rho, sigma) != pytest.approx(m.library_fidelity(rho, sigma), abs=1e-3)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_known_mixed_value(bug):
    assert F(bug, "noisy_bell", "mixed") == pytest.approx(0.25)    # Tr(rho I/4) = 1/4, not 0.696
