"""Tests for L9-10. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_s_sign_missing.py" for fw in FWS]
NAMES = tuple(common.CIRCUITS)
NO_Y_THROUGH_S = ("ghz", "no_s", "plus_i")


@lru_cache(maxsize=None)
def stabs(path, name):
    return tuple(load(path).stabilizers(common.CIRCUITS[name]))


@lru_cache(maxsize=None)
def reference(name):
    """Stabilizer group from Qiskit's StabilizerState (independent of the hand-written tableau)."""
    return common.canonical(load("qiskit_impl.py").library_stabilizers(common.CIRCUITS[name]))


@lru_cache(maxsize=None)
def psi(name):
    return load("qiskit_impl.py").statevector(common.CIRCUITS[name])


def z_probs(name):
    p = np.abs(psi(name)) ** 2
    return [float(sum(pi for i, pi in enumerate(p) if (i >> (common.N - 1 - k)) & 1)) for k in range(common.N)]


# --- common --------------------------------------------------------------------------------------------
def test_pauli_products():
    assert common.multiply("+XX", "+ZZ") == "-YY" and common.multiply("+XI", "+IZ") == "+XZ"


def test_canonical_is_independent_of_generator_choice():
    a = ["+XX", "+ZZ"]
    b = ["+ZZ", common.multiply("+XX", "+ZZ")]
    assert common.canonical(a) == common.canonical(b)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_same_group_as_qiskit_stabilizer_state(impl, name):
    assert common.canonical(stabs(impl, name)) == reference(name)


@pytest.mark.parametrize("name", NAMES)
def test_cirq_tableau_agrees(name):
    m = load("cirq_impl.py")
    assert common.canonical(m.library_stabilizers(common.CIRCUITS[name])) == reference(name)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_every_stabilizer_has_expectation_plus_one(impl, name):
    v = psi(name)
    for label in stabs(impl, name):
        assert np.vdot(v, common.pauli_matrix(label) @ v).real == pytest.approx(1.0)


@pytest.mark.parametrize("name", NAMES)
def test_pennylane_expectations(name):
    assert np.allclose(load("pennylane_impl.py").stabilizer_expectations(common.CIRCUITS[name]), 1.0)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_z_outcomes_match_state_vector(impl, name):
    s, p = stabs(impl, name), z_probs(name)
    for k in range(common.N):
        o = common.z_outcome(s, k)
        assert p[k] == pytest.approx(0.5 if o is None else float(o), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_stabilizers_commute_and_are_independent(impl):
    s = stabs(impl, "random")
    for a in s:
        for b in s:
            common.multiply(a, b)                                  # raises if they anticommute
    assert len(common.canonical(s)) == common.N and len(set(common.canonical(s))) == common.N


@pytest.mark.parametrize("impl", IMPLS)
def test_ghz_stabilizers(impl):
    expected = ["+" + "X" * common.N] + ["+" + "I" * k + "ZZ" + "I" * (common.N - k - 2) for k in range(common.N - 1)]
    assert common.canonical(stabs(impl, "ghz")) == common.canonical(expected)


@pytest.mark.parametrize("impl", IMPLS)
def test_scales_to_200_qubits(impl):
    s = load(impl).stabilizers(common.random_ops(n=200, gates=4000, seed=1), 200)
    assert len(s) == 200 and all(len(l) == 201 for l in s)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NO_Y_THROUGH_S)
def test_bug_hidden_when_s_never_meets_y(bug, name):
    assert common.canonical(stabs(bug, name)) == reference(name)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_up_to_signs(bug, name):
    assert sorted(l[1:] for l in common.canonical(stabs(bug, name))) == sorted(l[1:] for l in reference(name))


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_in_which_qubits_are_random(bug, name):
    s = stabs(bug, name)
    p = z_probs(name)
    assert all((common.z_outcome(s, k) is None) == (abs(p[k] - 0.5) < 1e-9) for k in range(common.N))


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ("minus", "flips", "random", "random_2"))
def test_bug_caught_by_signs(bug, name):
    assert common.canonical(stabs(bug, name)) != reference(name)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_deterministic_outcome(bug):
    assert common.z_outcome(stabs(bug, "flips"), 0) == 0             # X|0> = |1>, should be 1


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_expectation(bug):
    v = psi("minus")
    assert any(np.vdot(v, common.pauli_matrix(l) @ v).real < 0 for l in stabs(bug, "minus"))
