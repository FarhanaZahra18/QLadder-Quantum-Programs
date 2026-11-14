"""Tests for L2-07. Run from the repo root:  pytest  (qubit-0-first)"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
R = 1 / np.sqrt(2)
EXPECTED = {"phi_plus": [R, 0, 0, R], "psi_plus": [0, R, R, 0],
            "phi_minus": [R, 0, 0, -R], "psi_minus": [0, R, -R, 0]}
Z_OUTCOMES = {"phi_plus": {"00", "11"}, "phi_minus": {"00", "11"}, "psi_plus": {"01", "10"}, "psi_minus": {"01", "10"}}
X_OUTCOMES = {"phi_plus": {"00", "11"}, "phi_minus": {"01", "10"}, "psi_plus": {"00", "11"}, "psi_minus": {"01", "10"}}


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def states_ok(mod) -> bool:
    return all(np.allclose(mod.statevector(n), v, atol=1e-6) for n, v in EXPECTED.items())


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_wrong_prep.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_statevectors(impl):
    assert states_ok(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_bell_basis_is_orthonormal(impl):
    mod = load(impl)
    M = np.array([mod.statevector(n) for n in EXPECTED])
    assert np.allclose(M.conj() @ M.T, np.eye(4), atol=1e-6)  # four perfectly distinguishable states


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", list(EXPECTED))
def test_z_and_x_basis_outcomes(impl, name):
    mod = load(impl)
    assert set(mod.sample(name, "Z", shots=300)) == Z_OUTCOMES[name]
    assert set(mod.sample(name, "X", shots=300)) == X_OUTCOMES[name]  # the sign shows up here


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not states_ok(load(bug))
