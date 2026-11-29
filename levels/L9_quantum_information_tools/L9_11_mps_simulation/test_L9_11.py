"""Tests for L9-11. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_gate_qubits_swapped.py" for fw in FWS]
NAMES = tuple(common.CIRCUITS)
CUTS = range(1, common.N)


@lru_cache(maxsize=None)
def run(path, name, chi=None):
    return load(path).mps_run(common.CIRCUITS[name], chi)


@lru_cache(maxsize=None)
def psi(name):
    return load("qiskit_impl.py").statevector(common.CIRCUITS[name])


@lru_cache(maxsize=None)
def aer(name):
    return load("qiskit_impl.py").aer_mps(common.CIRCUITS[name])


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_exact_mps_equals_state_vector(impl, name):
    m = load(impl)
    assert common.fidelity(m.mps_state(run(impl, name)[0]), m.statevector(common.CIRCUITS[name])) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_bond_dims_equal_schmidt_ranks(impl, name):
    assert load(impl).bond_dims(run(impl, name)[0]) == [common.schmidt_rank(psi(name), k) for k in CUTS]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_schmidt_values_at_every_cut(impl, name):
    sch = run(impl, name)[1]
    for k in CUTS:
        assert np.allclose(sch[k - 1], common.schmidt_values(psi(name), k)[:len(sch[k - 1])], atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_schmidt_values_match_aer_mps(impl, name):
    sch, lam = run(impl, name)[1], aer(name)[1]
    assert all(np.allclose(np.sort(a), np.sort(b), atol=1e-9) for a, b in zip(sch, lam))


@pytest.mark.parametrize("name", NAMES)
def test_aer_mps_state_equals_state_vector(name):
    assert common.fidelity(aer(name)[0], psi(name)) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_ghz_needs_bond_dimension_two(impl):
    assert load(impl).bond_dims(run(impl, "ghz")[0]) == [2] * (common.N - 1)


@pytest.mark.parametrize("impl", IMPLS)
def test_deep_circuit_reaches_maximal_bonds(impl):
    assert load(impl).bond_dims(run(impl, "deep_cx")[0]) == [2, 4, 8, 16, 32, 16, 8, 4, 2]


@pytest.mark.parametrize("impl", IMPLS)
def test_truncation_fidelity_increases_with_chi(impl):
    m = load(impl)
    f = [common.fidelity(m.mps_state(run(impl, "deep_cx", chi)[0]), psi("deep_cx")) for chi in common.CHIS]
    assert all(a < b + 1e-12 for a, b in zip(f, f[1:])) and f[0] < 0.5 and f[-1] == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("chi", (2, 4, 8))
def test_truncated_state_is_normalised(impl, chi):
    v = load(impl).mps_state(run(impl, "deep_cx", chi)[0])
    assert np.vdot(v, v).real == pytest.approx(1.0)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", NAMES)
def test_frameworks_agree(fw, name):
    assert common.fidelity(load(f"{fw}_impl.py").statevector(common.CIRCUITS[name]), psi(name)) == pytest.approx(1.0)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_with_symmetric_cz(bug):
    assert common.fidelity(load(bug).mps_state(run(bug, "brick_cz")[0]), psi("brick_cz")) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ("brick_cz", "brick_cx", "deep_cx"))
def test_bug_hidden_by_bond_dimensions(bug, name):
    assert load(bug).bond_dims(run(bug, name)[0]) == load("qiskit_impl.py").bond_dims(run("qiskit_impl.py", name)[0])


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_by_normalisation(bug, name):
    v = load(bug).mps_state(run(bug, name)[0])
    assert np.vdot(v, v).real == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_ghz(bug):
    assert load(bug).bond_dims(run(bug, "ghz")[0]) == [1] * (common.N - 1)    # nothing gets entangled


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ("ghz", "brick_cx", "deep_cx"))
def test_bug_caught_by_state_vector(bug, name):
    assert common.fidelity(load(bug).mps_state(run(bug, name)[0]), psi(name)) < 0.5
