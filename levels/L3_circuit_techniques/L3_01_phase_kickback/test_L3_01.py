"""Tests for L3-01. Run from the repo root:  pytest  (qubit 0 = control, qubit-0-first)"""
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


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_target_not_minus.py" for fw in ("qiskit", "pennylane", "cirq")]


def kickback_works(mod) -> bool:
    return abs(mod.control_flipped("-") - 1) < 1e-6


@pytest.mark.parametrize("impl", IMPLS)
def test_kickback_depends_on_target(impl):
    mod = load(impl)
    assert kickback_works(mod)                        # |->: eigenvalue -1, control flips
    assert abs(mod.control_flipped("+")) < 1e-6       # |+>: eigenvalue +1, nothing happens
    for t in ("0", "1"):
        assert abs(mod.control_flipped(t) - 0.5) < 1e-6  # not an eigenstate: entangles instead


@pytest.mark.parametrize("impl", IMPLS)
def test_target_is_unchanged(impl):
    minus = np.array([1, -1]) / np.sqrt(2)
    assert np.allclose(load(impl).cnot_state("-"), np.kron(minus, minus), atol=1e-6)  # |->|->


@pytest.mark.parametrize("impl", IMPLS)
def test_controlled_phase_kick(impl):
    mod = load(impl)
    for phi in np.linspace(0, 2 * np.pi, 9):
        assert abs(mod.phase_kick(phi) - np.sin(phi / 2) ** 2) < 1e-6


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not kickback_works(load(bug))
