"""Tests for L2-03. Run from the repo root:  pytest
All matrices in qubit-0-first order: basis |00>, |01>, |10>, |11>."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
CZ = np.diag([1, 1, 1, -1])
CNOT_0_1 = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_cz_instead_of_cnot.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_cz_matrix_and_symmetry(impl):
    mod = load(impl)
    assert np.allclose(mod.unitary("cz", 0, 1), CZ, atol=1e-6)
    assert np.allclose(mod.unitary("cz", 1, 0), CZ, atol=1e-6)  # symmetric


@pytest.mark.parametrize("impl", IMPLS)
def test_controlled_phase(impl):
    mod = load(impl)
    for phi in (0.3, np.pi / 2, np.pi, 4.0):
        assert np.allclose(mod.unitary("cp", phi=phi), np.diag([1, 1, 1, np.exp(1j * phi)]), atol=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_cz_never_changes_probabilities(impl):
    U = load(impl).unitary("cz")
    assert np.allclose(np.abs(U), np.eye(4))  # only signs change, so no basis state moves


def cnot_from_cz_ok(mod) -> bool:
    return np.allclose(mod.unitary("cnot_from_cz"), CNOT_0_1, atol=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_h_cz_h_is_cnot(impl):
    assert cnot_from_cz_ok(load(impl))


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not cnot_from_cz_ok(load(bug))
