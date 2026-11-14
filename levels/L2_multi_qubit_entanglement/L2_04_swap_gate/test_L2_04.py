"""Tests for L2-04. Run from the repo root:  pytest
All matrices and states qubit-0-first: basis |00>, |01>, |10>, |11>."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
SWAP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
R = 1 / np.sqrt(2)


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_same_direction_cnots.py" for fw in ("qiskit", "pennylane", "cirq")]


def three_cnots_ok(mod) -> bool:
    return np.allclose(mod.unitary("swap_from_cnots"), SWAP, atol=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_swap_matrix(impl):
    assert np.allclose(load(impl).unitary("swap"), SWAP, atol=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_three_cnots_equal_swap(impl):
    assert three_cnots_ok(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("gate", ["swap", "swap_from_cnots"])
def test_swap_moves_a_superposition(impl, gate):
    # |+>|0> -> |0>|+> = (|00> + |01>)/sqrt(2)
    assert np.allclose(load(impl).move_plus_state(gate), [R, R, 0, 0], atol=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not three_cnots_ok(load(bug))
