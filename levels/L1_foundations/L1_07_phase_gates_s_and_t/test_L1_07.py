"""Tests for L1-07. Run from the repo root:  pytest"""
import cmath
import importlib.util
from math import pi, sqrt
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
R = 1 / sqrt(2)
w = cmath.exp(1j * pi / 4)  # e^(i*pi/4), the T phase
PHASE = {"S": 1j, "Sdg": -1j, "T": w, "Tdg": w.conjugate()}


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def expected(gate: str, start: str):
    p = PHASE[gate]
    return {"0": [1, 0], "1": [0, p], "+": [R, R * p]}[start]


def statevectors_correct(mod) -> bool:
    return all(np.allclose(mod.apply(g, s), expected(g, s), atol=1e-6) for g in PHASE for s in ("0", "1", "+"))


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_s_not_sdg.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_statevectors(impl):
    assert statevectors_correct(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_phase_gates_never_change_probabilities(impl):
    mod = load(impl)
    for g in PHASE:
        assert np.allclose(mod.probabilities(g, "+"), [0.5, 0.5], atol=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught_by_statevector(bug):
    mod = load(bug)
    assert not statevectors_correct(mod)
    # ...but NOT by probabilities: this bug is invisible in counts
    assert np.allclose(mod.probabilities("Sdg", "+"), [0.5, 0.5], atol=1e-6)


def test_gate_relations():
    S = np.diag([1, 1j]); T = np.diag([1, w]); Z = np.diag([1, -1])
    assert np.allclose(T @ T, S)                   # T·T = S
    assert np.allclose(S @ S, Z)                   # S·S = Z
    assert np.allclose(S @ S.conj().T, np.eye(2))  # S·S† = I
