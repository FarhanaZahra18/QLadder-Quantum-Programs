"""Tests for L5-02. Run from the repo root:  pytest  (qubit-0-first, q0 = most significant bit)"""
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
BUGS = [f"buggy/{fw}_buggy_angles_not_negated.py" for fw in ("qiskit", "pennylane", "cirq")]
FD = common.dft().conj().T


def test_phase_state_is_qft_of_m():
    for m in range(8):
        assert np.allclose(common.phase_state(m / 8), common.dft()[:, m])


@pytest.mark.parametrize("impl", IMPLS)
def test_matrix_is_dft_dagger_and_matches_builtin(impl):
    mod = load(impl)
    assert np.allclose(mod.iqft_matrix(), FD, atol=1e-9)
    assert np.allclose(mod.builtin_iqft_matrix(), FD, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_qft_then_inverse_is_identity(impl):
    assert np.allclose(load(impl).roundtrip_matrix(), np.eye(8), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("m", range(8))
def test_exact_phase_readout(impl, m):
    p = load(impl).readout_probs(m / 8)
    assert abs(p[m] - 1) < 1e-9


@pytest.mark.parametrize("impl", IMPLS)
def test_inexact_phase_peaks_at_nearest(impl):
    p = load(impl).readout_probs(0.3)                      # 0.3 x 8 = 2.4
    assert int(np.argmax(p)) == 2 and p[2] + p[3] > 0.8


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("m", [0, 4])
def test_buggy_hidden_for_phase_0_and_half(bug, m):
    assert abs(load(bug).readout_probs(m / 8)[m] - 1) < 1e-9


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_complex_phase(bug):
    mod = load(bug)
    assert [int(np.argmax(mod.readout_probs(m / 8))) for m in range(8)] == [(-m) % 8 for m in range(8)]
    assert not np.allclose(mod.roundtrip_matrix(), np.eye(8))
