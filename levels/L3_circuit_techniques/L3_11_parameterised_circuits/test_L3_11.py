"""Tests for L3-11. Run from the repo root:  pytest  (circuit: RX(phi) then RY(theta))"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
TOL = 1e-6


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_parameters_swapped.py" for fw in ("qiskit", "pennylane", "cirq")]
POINTS = [(0.0, 0.0), (np.pi / 2, 0.0), (0.3, 1.1), (1.1, 0.3), (2.5, -0.7)]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pt", POINTS)
def test_expectations(impl, pt):
    z, x = load(impl).expectations(*pt)
    assert abs(z - common.exp_z(*pt)) < TOL and abs(x - common.exp_x(*pt)) < TOL


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pt", POINTS)
def test_parameter_shift_gradient_is_exact(impl, pt):
    g = load(impl).gradient(*pt)
    assert np.allclose(g, common.grad_z(*pt), atol=TOL)


def test_pennylane_autograd_matches_parameter_shift():
    mod = load("pennylane_impl.py")
    assert np.allclose(mod.autograd_gradient(0.3, 1.1), mod.gradient(0.3, 1.1), atol=TOL)


def test_qiskit_parameters_are_alphabetical():
    mod = load("qiskit_impl.py")
    assert [p.name for p in mod.TEMPLATE.parameters] == ["phi", "theta"]


def test_cirq_sweep():
    assert np.allclose(load("cirq_impl.py").sweep_z(0.0), np.cos(np.linspace(0, np.pi, 5)), atol=TOL)


def test_template_reused_not_rebuilt():
    mod = load("qiskit_impl.py")
    mod.bind(0.1, 0.2)
    assert len(mod.TEMPLATE.parameters) == 2          # binding returns a copy; template stays symbolic


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("pt", POINTS)
def test_buggy_hidden_by_symmetric_z(bug, pt):
    mod = load(bug)
    assert abs(mod.exp_z(*pt) - common.exp_z(*pt)) < TOL            # <Z> symmetric: bug invisible
    assert np.allclose(mod.gradient(*pt), common.grad_z(*pt), atol=TOL)   # gradient too


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_x_with_unequal_params(bug):
    mod = load(bug)
    assert abs(mod.expectations(0.4, 0.4)[1] - common.exp_x(0.4, 0.4)) < TOL   # theta = phi hides it too
    x = mod.expectations(0.3, 1.1)[1]
    assert abs(x - common.exp_x(1.1, 0.3)) < TOL                    # got the swapped value 0.851 ...
    assert abs(x - common.exp_x(0.3, 1.1)) > 0.5                    # ... instead of 0.134
