"""Tests for L5-11. Run from the repo root:  pytest  (qubits q0-first: index, index, system)"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_phase_sign_flipped.py" for fw in ("qiskit", "pennylane", "cirq")]


def test_classical_qsp_reference():
    for d in range(1, 6):                                       # all pi/2 -> i^(d+1) T_d
        for a in (-0.9, -0.2, 0.0, 0.35, 0.8, 1.0):
            assert np.isclose(common.qsp_poly([np.pi / 2] * (d + 1), a), 1j ** (d + 1) * common.chebyshev(d, a))
    for ph in common.PHASE_SETS:                               # |P(a)| <= 1
        assert all(abs(common.qsp_poly(ph, a)) <= 1 + 1e-12 for a in np.linspace(-1, 1, 41))


@pytest.mark.parametrize("impl", IMPLS)
def test_block_encoding_is_hermitian_reflection(impl):
    mod = load(impl)
    assert np.allclose(mod.encoded_matrix(), common.H, atol=1e-9)
    assert np.allclose(mod.qsvt_block([0.0, 0.0]), common.H, atol=1e-9)        # one call, no phases


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("d", [1, 2, 3, 4, 5])
def test_qubitization_gives_chebyshev(impl, d):
    B = load(impl).qsvt_block([np.pi / 2] * (d + 1))
    assert np.allclose(B, 1j ** (d + 1) * common.chebyshev_matrix(d), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("phases", common.PHASE_SETS)
def test_qsvt_matches_single_qubit_qsp(impl, phases):
    assert np.allclose(load(impl).qsvt_block(phases), common.reference_block(phases), atol=1e-9)


@pytest.mark.parametrize("phases", common.PHASE_SETS)
def test_frameworks_agree(phases):
    blocks = [load(i).qsvt_block(phases) for i in IMPLS]
    assert np.allclose(blocks[0], blocks[1], atol=1e-9) and np.allclose(blocks[0], blocks[2], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("d", [1, 3, 5])
def test_buggy_passes_odd_chebyshev(bug, d):
    B = load(bug).qsvt_block([np.pi / 2] * (d + 1))
    assert np.allclose(B, 1j ** (d + 1) * common.chebyshev_matrix(d), atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("phases", common.PHASE_SETS)
def test_buggy_passes_success_probabilities(bug, phases):
    B = load(bug).qsvt_block(phases)
    ref = common.reference_block(phases)
    for psi in common.TEST_STATES:
        assert common.success_prob(B, psi) == pytest.approx(common.success_prob(ref, psi), abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_exact_block(bug):
    mod = load(bug)
    for phases in common.PHASE_SETS:
        B = mod.qsvt_block(phases)
        assert not np.allclose(B, common.reference_block(phases), atol=1e-3)
        assert np.allclose(B, common.reference_block([-p for p in phases]), atol=1e-9)   # it is the negated phases
    B2 = mod.qsvt_block([np.pi / 2] * 3)                                   # even d: overall sign flipped
    assert np.allclose(B2, -(1j ** 3) * common.chebyshev_matrix(2), atol=1e-9)
