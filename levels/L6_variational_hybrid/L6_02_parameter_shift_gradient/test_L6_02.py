"""Tests for L6-02. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_shift_pi_over_4.py" for fw in ("qiskit", "pennylane", "cirq")]


def test_classical_reference():
    for pt in common.POINTS:
        assert np.allclose(common.analytic_grad(pt), common.finite_diff_grad(pt), atol=1e-8)
    for pt in common.STATIONARY:
        assert np.allclose(common.analytic_grad(pt), 0.0, atol=1e-12)
    for s in (0.3, np.pi / 4, 1.0):                                  # general shift rule divides by 2 sin(s)
        a = 0.8
        g = (np.sin(a + s) - np.sin(a - s)) / (2 * np.sin(s))
        assert g == pytest.approx(np.cos(a))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pt", common.POINTS)
def test_expectation_value(impl, pt):
    assert load(impl).expval(pt) == pytest.approx(common.f(pt), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pt", common.POINTS)
def test_parameter_shift_is_exact(impl, pt):
    assert np.allclose(load(impl).param_shift_grad(pt), common.analytic_grad(pt), atol=1e-9)


@pytest.mark.parametrize("pt", common.POINTS)
def test_matches_pennylane_autodiff(pt):
    mod = load("pennylane_impl.py")
    assert np.allclose(mod.param_shift_grad(pt), mod.native_grad(pt), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_gradient_descent_reaches_ground_energy(impl):
    h = load(impl).descend()
    assert h[-1] == pytest.approx(common.E_MIN, abs=1e-6)
    assert h[10] == pytest.approx(-0.9300, abs=1e-3)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_zero_gradient_and_convergence_checks(bug):
    mod = load(bug)
    for pt in common.STATIONARY:
        assert np.allclose(mod.param_shift_grad(pt), 0.0, atol=1e-9)
    assert mod.descend()[-1] == pytest.approx(common.E_MIN, abs=1e-3)       # still converges
    for pt in common.POINTS:                                                  # same direction
        assert np.all(np.sign(mod.param_shift_grad(pt)) == np.sign(common.analytic_grad(pt)))


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("pt", common.POINTS)
def test_buggy_caught_by_exact_gradient_values(bug, pt):
    g = load(bug).param_shift_grad(pt)
    assert not np.allclose(g, common.analytic_grad(pt), atol=1e-3)
    assert np.allclose(g, np.sin(np.pi / 4) * common.analytic_grad(pt), atol=1e-9)   # 0.707 x too small


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_convergence_speed(bug):
    assert load(bug).descend()[10] == pytest.approx(-0.8836, abs=1e-3)       # correct code: -0.9300
