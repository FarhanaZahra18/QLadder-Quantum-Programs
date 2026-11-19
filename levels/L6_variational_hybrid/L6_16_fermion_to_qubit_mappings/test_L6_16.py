"""Tests for L6-16. Run from the repo root:  pytest  (mode j = qubit j, q0 first)"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_jw_z_string_missing.py" for fw in ("qiskit", "pennylane", "cirq")]
REF_RING = np.linalg.eigvalsh(common.fermion_hamiltonian(common.RING))
REF_CHAIN = np.linalg.eigvalsh(common.fermion_hamiltonian(common.CHAIN))


def anticommute(creation):
    a = [common.pauli_matrix(common.dagger(creation(j))) for j in range(common.N)]
    ok_ad = all(np.allclose(a[i] @ a[j].conj().T + a[j].conj().T @ a[i], np.eye(16) * (i == j))
                for i in range(common.N) for j in range(common.N))
    ok_aa = all(np.allclose(a[i] @ a[j] + a[j] @ a[i], 0) for i in range(common.N) for j in range(common.N))
    return ok_ad and ok_aa


def test_reference_fermions_anticommute():
    a = [common.fermion_annihilation(j) for j in range(common.N)]
    for i in range(common.N):
        for j in range(common.N):
            assert np.allclose(a[i] @ a[j].T + a[j].T @ a[i], np.eye(16) * (i == j))


def test_bravyi_kitaev_is_a_valid_mapping():
    assert anticommute(common.bk_creation)
    assert common.bk_bits("1010") == "1110"


@pytest.mark.parametrize("impl", IMPLS)
def test_jordan_wigner_anticommutes(impl):
    assert anticommute(load(impl).jw_creation)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("bonds,ref", [("ring", REF_RING), ("chain", REF_CHAIN)])
def test_spectra_match_fermionic(impl, bonds, ref):
    ops = load(impl).hamiltonians(common.RING if bonds == "ring" else common.CHAIN)
    for name in ("JW", "BK"):
        assert np.allclose(load(impl).spectrum(ops[name]), ref, atol=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_occupation_energies(impl):
    for occ, (ej, eb) in load(impl).occupation_energies().items():
        assert ej == pytest.approx(common.occupation_energy(occ), abs=1e-10)
        assert eb == pytest.approx(common.occupation_energy(occ), abs=1e-10)


def test_bk_terms_are_lighter_here():
    jw = common.map_hamiltonian(load("qiskit_impl.py").jw_creation)
    bk = common.map_hamiltonian(common.bk_creation)
    weight = lambda s: max(sum(ch != "I" for ch in k) for k in s)
    assert weight(jw) == 4 and weight(bk) == 3


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_chain_and_occupation_checks(bug):
    mod = load(bug)
    assert np.allclose(mod.spectrum(mod.hamiltonians(common.CHAIN)["JW"]), REF_CHAIN, atol=1e-10)
    for occ, (ej, _) in mod.occupation_energies().items():
        assert ej == pytest.approx(common.occupation_energy(occ), abs=1e-10)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught(bug):
    mod = load(bug)
    assert not np.allclose(mod.spectrum(mod.hamiltonians(common.RING)["JW"]), REF_RING, atol=1e-3)
    assert not anticommute(mod.jw_creation)
