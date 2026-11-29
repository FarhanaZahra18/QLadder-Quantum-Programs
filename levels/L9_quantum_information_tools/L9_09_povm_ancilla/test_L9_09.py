"""Tests for L9-09. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_elements_dont_sum_to_identity.py" for fw in FWS]
POVMS = ("usd", "trine", "sic")
INPUTS = tuple(common.INPUTS)


# --- common --------------------------------------------------------------------------------------------
def test_tetrahedron_and_trine_are_normalised():
    assert all(np.linalg.norm(t) == pytest.approx(1.0) for t in common.TETRA + common.TRINE)


def test_tetrahedron_overlaps_are_one_third():
    for i in range(4):
        for j in range(i + 1, 4):
            assert abs(np.vdot(common.TETRA[i], common.TETRA[j])) ** 2 == pytest.approx(1 / 3)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", POVMS)
def test_elements_sum_to_identity_and_are_positive(impl, name):
    es = load(impl).povm(name)
    assert np.allclose(sum(es), np.eye(2))
    assert all(np.linalg.eigvalsh(e).min() > -1e-12 for e in es)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", POVMS)
def test_naimark_unitary_is_unitary(impl, name):
    u = common.naimark_unitary(load(impl).povm(name))
    assert np.allclose(u.conj().T @ u, np.eye(4))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", POVMS)
@pytest.mark.parametrize("inp", INPUTS)
def test_circuit_matches_born_rule(impl, name, inp):
    m = load(impl)
    es = m.povm(name)
    p = m.outcome_probs(name, inp)
    assert np.allclose(p[:len(es)], common.born(es, m.input_state(inp)), atol=1e-9)
    assert np.allclose(p[len(es):], 0, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", POVMS)
@pytest.mark.parametrize("inp", INPUTS)
def test_born_probabilities_sum_to_one(impl, name, inp):
    m = load(impl)
    assert sum(common.born(m.povm(name), m.input_state(inp))) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_usd_is_never_wrong_and_succeeds_optimally(impl):
    m = load(impl)
    p0, pp = m.outcome_probs("usd", "0"), m.outcome_probs("usd", "+")
    assert p0[0] == pytest.approx(0.0, abs=1e-12) and pp[1] == pytest.approx(0.0, abs=1e-12)
    assert p0[1] == pytest.approx(1 - common.OVERLAP) and pp[0] == pytest.approx(1 - common.OVERLAP)


@pytest.mark.parametrize("impl", IMPLS)
def test_sic_probabilities_for_zero(impl):
    assert np.allclose(load(impl).outcome_probs("sic", "0"), [0.5, 1 / 6, 1 / 6, 1 / 6])


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("inp", INPUTS)
def test_sic_is_informationally_complete(impl, inp):
    """The 4 SIC probabilities give the Bloch vector back: p_k = (1 + r . t_k) / 4, so r = 3 sum_k p_k t_k."""
    m = load(impl)
    p = m.outcome_probs("sic", inp)
    vecs = [np.real([np.vdot(t, P @ t) for P in (np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]),
                                                np.diag([1, -1]))]) for t in common.TETRA]
    r = 3 * sum(pk * v for pk, v in zip(p, vecs))                  # p_k = (1 + r . t_k) / 4
    rho = m.input_state(inp)
    expected = np.real([np.trace(rho @ P) for P in (np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]),
                                                    np.diag([1, -1]))])
    assert np.allclose(r, expected, atol=1e-9)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", POVMS)
@pytest.mark.parametrize("inp", INPUTS)
def test_frameworks_agree(fw, name, inp):
    assert np.allclose(load(f"{fw}_impl.py").outcome_probs(name, inp), load("qiskit_impl.py").outcome_probs(name, inp),
                       atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ("usd", "trine"))
def test_bug_hidden_for_other_povms(bug, name):
    assert np.allclose(sum(load(bug).povm(name)), np.eye(2))


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("inp", INPUTS)
def test_bug_hidden_in_circuit_probabilities(bug, inp):
    assert np.allclose(load(bug).outcome_probs("sic", inp), load("qiskit_impl.py").outcome_probs("sic", inp), atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_positivity(bug):
    assert all(np.linalg.eigvalsh(e).min() > -1e-12 for e in load(bug).povm("sic"))


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_completeness(bug):
    assert np.allclose(sum(load(bug).povm("sic")), np.eye(2) / 2)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("inp", INPUTS)
def test_bug_caught_by_born_rule_total(bug, inp):
    m = load(bug)
    assert sum(common.born(m.povm("sic"), m.input_state(inp))) == pytest.approx(0.5)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_circuit_vs_born(bug):
    m = load(bug)
    assert not np.allclose(m.outcome_probs("sic", "0"), common.born(m.povm("sic"), m.input_state("0")), atol=1e-3)
