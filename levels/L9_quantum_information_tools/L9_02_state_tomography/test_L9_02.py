"""Tests for L9-02. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from itertools import product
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
BUGS = [f"buggy/{fw}_buggy_missing_basis.py" for fw in FWS]
NAMES = tuple(common.STATES)
LABELS = ["".join(l) for l in product(common.PAULI_LABELS, repeat=2)]


@lru_cache(maxsize=None)
def tomo(path, name, shots=None):
    return load(path).tomography(name, shots)


# --- helpers in common ---------------------------------------------------------------------------------
def test_paulis_are_orthogonal():
    for a, b in product(LABELS, repeat=2):
        assert np.trace(common.pauli(a) @ common.pauli(b)).real == pytest.approx(4.0 if a == b else 0.0)


def test_expectation_signs():
    assert common.expectation([0, 1, 0, 0], "ZZ") == -1 and common.expectation([0, 1, 0, 0], "ZI") == 1
    assert common.expectation([0, 1, 0, 0], "IZ") == -1


def test_reconstruct_known_state():
    rho = np.diag([1, 0, 0, 0]).astype(complex)
    exp = {l: np.trace(rho @ common.pauli(l)).real for l in LABELS}
    assert np.allclose(common.reconstruct(exp), rho)


def test_physical_projection_is_valid():
    m = np.diag([0.6, 0.5, -0.1, 0.0]).astype(complex)
    p = common.physical(m)
    assert np.linalg.eigvalsh(p).min() >= 0 and np.trace(p).real == pytest.approx(1.0)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
def test_nine_settings(impl):
    assert len(load(impl).setting_probs("bell")) == 9


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_exact_reconstruction(impl, name):
    assert np.allclose(tomo(impl, name), load(impl).true_state(name), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_reconstruction_is_a_valid_state(impl, name):
    rho = tomo(impl, name)
    assert np.allclose(rho, rho.conj().T) and np.trace(rho).real == pytest.approx(1.0)
    assert np.linalg.eigvalsh(rho).min() > -1e-9


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_every_pauli_expectation(impl, name):
    m = load(impl)
    rho, est = m.true_state(name), tomo(impl, name)
    for l in LABELS:
        assert np.trace(est @ common.pauli(l)).real == pytest.approx(np.trace(rho @ common.pauli(l)).real, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_shots_estimate_is_close(impl, name):
    m = load(impl)
    rho, est = m.true_state(name), tomo(impl, name, common.SHOTS)
    assert common.trace_distance(rho, est) < 0.06
    assert common.fidelity(rho, common.physical(est)) > 0.96


@pytest.mark.parametrize("impl", IMPLS)
def test_more_shots_is_closer(impl):
    m = load(impl)
    rho = m.true_state("noisy_complex")
    assert common.trace_distance(rho, tomo(impl, "noisy_complex", 100 * common.SHOTS)) < \
        common.trace_distance(rho, tomo(impl, "noisy_complex", common.SHOTS))


@pytest.mark.parametrize("impl", IMPLS)
def test_bell_yy_correlation(impl):
    assert np.trace(tomo(impl, "bell") @ common.pauli("YY")).real == pytest.approx(-1.0)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", NAMES)
def test_frameworks_agree(fw, name):
    a, b = load("qiskit_impl.py").setting_probs(name), load(f"{fw}_impl.py").setting_probs(name)
    assert all(np.allclose(a[s], b[s], atol=1e-9) for s in a)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_real_product_state(bug):
    assert np.allclose(tomo(bug, "product"), load(bug).true_state("product"), atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_by_trace_and_hermiticity(bug, name):
    rho = tomo(bug, name)
    assert np.allclose(rho, rho.conj().T) and np.trace(rho).real == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("label", ["XX", "ZZ", "XZ", "ZI", "IX"])
def test_bug_hidden_for_x_and_z_expectations(bug, label):
    m = load(bug)
    rho = m.true_state("noisy_complex")
    assert np.trace(tomo(bug, "noisy_complex") @ common.pauli(label)).real == \
        pytest.approx(np.trace(rho @ common.pauli(label)).real, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_bell_state(bug):
    assert common.trace_distance(load(bug).true_state("bell"), tomo(bug, "bell")) == pytest.approx(0.5)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ("bell", "noisy_complex"))
def test_bug_caught_by_negative_eigenvalue_without_shots(bug, name):
    assert np.linalg.eigvalsh(tomo(bug, name)).min() < -0.01


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_counting_settings(bug):
    assert len(load(bug).setting_probs("bell")) == 4
