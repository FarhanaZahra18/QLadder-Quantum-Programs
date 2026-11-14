"""Tests for L1-06. Run from the repo root:  pytest"""
import importlib.util
from math import sqrt
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
R = 1 / sqrt(2)
EXPECTED = {
    ("X", "0"): [0, 1],        ("X", "1"): [1, 0],         ("X", "+"): [R, R],        # X|+> = |+>
    ("Y", "0"): [0, 1j],       ("Y", "1"): [-1j, 0],       ("Y", "+"): [-1j * R, 1j * R],
    ("Z", "0"): [1, 0],        ("Z", "1"): [0, -1],        ("Z", "+"): [R, -R],       # Z|+> = |->
}


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def matches_table(mod) -> bool:
    return all(np.allclose(mod.apply(g, s), v, atol=1e-6) for (g, s), v in EXPECTED.items())


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_x_is_z.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_pauli_table(impl):
    assert matches_table(load(impl))


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not matches_table(load(bug))


def test_paulis_square_to_identity():
    # X·X = Y·Y = Z·Z = I : applying a Pauli twice does nothing
    X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.array([[1, 0], [0, -1]])
    for P in (X, Y, Z):
        assert np.allclose(P @ P, np.eye(2))
    assert np.allclose(X @ Y, 1j * Z)  # and they're linked: XY = iZ
