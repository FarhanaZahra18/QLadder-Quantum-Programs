"""Tests for L3-07. Run from the repo root:  pytest  (q0 ancilla, q1 system)"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
SHOTS = 4000
BAND = 5 * 2 * np.sqrt(0.25 / SHOTS)      # 5 sigma for 2*P(0)-1, worst case P(0) = 0.5


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_s_instead_of_sdg.py" for fw in ("qiskit", "pennylane", "cirq")]
NAMES = list(common.UNITARIES)
STATES = [common.PSI, (0.0, 0.0), (np.pi / 2, 0.0), (2.3, -1.1)]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("psi", STATES)
def test_exact_expectation(impl, name, psi):
    U = common.UNITARIES[name]
    assert abs(load(impl).expectation(U, psi) - common.expected(U, psi)) < 1e-6


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("seed", [1, 42])
def test_sampled_within_band(impl, name, seed):
    U = common.UNITARIES[name]
    est, exp = load(impl).estimate(U, shots=SHOTS, seed=seed), common.expected(U)
    assert abs(est.real - exp.real) < BAND and abs(est.imag - exp.imag) < BAND


def test_eigenstate_gives_eigenvalue():
    mod = load("qiskit_impl.py")
    assert abs(mod.expectation(common.T, (np.pi, 0.0)) - np.exp(1j * np.pi / 4)) < 1e-6   # T|1> = e^{i pi/4}|1>


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ["Z", "X", "Y"])
def test_buggy_hidden_by_hermitian_u(bug, name):
    U = common.UNITARIES[name]
    assert abs(load(bug).expectation(U) - common.expected(U)) < 1e-6      # Im = 0: sign can't matter


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_complex_expectation(bug):
    got, exp = load(bug).expectation(common.T), common.expected(common.T)
    assert abs(got.real - exp.real) < 1e-6                                # real part still right
    assert abs(got.imag + exp.imag) < 1e-6                                # imaginary part flipped
