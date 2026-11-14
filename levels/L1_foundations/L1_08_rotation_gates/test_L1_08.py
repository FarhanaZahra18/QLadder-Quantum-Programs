"""Tests for L1-08. Run from the repo root:  pytest"""
import importlib.util
from math import cos, pi, sin, sqrt
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
ANGLES = [0, pi / 6, pi / 3, pi / 2, 2 * pi / 3, pi, 3 * pi / 2, 2 * pi]


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def expected(axis: str, t: float):
    c, s = cos(t / 2), sin(t / 2)
    return {"X": [c, -1j * s],                     # RX|0> = cos|0> - i sin|1>
            "Y": [c, s],                           # RY|0> = cos|0> + sin|1>
            "Z": [np.exp(-1j * t / 2), 0]}[axis]   # RZ|0> = e^(-i t/2)|0>  (global phase only)


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_degrees.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("axis", ["X", "Y", "Z"])
def test_statevectors_match_formula(impl, axis):
    mod = load(impl)
    for t in ANGLES:
        assert np.allclose(mod.apply(axis, t), expected(axis, t), atol=1e-6), (axis, t)


@pytest.mark.parametrize("impl", IMPLS)
def test_rz_changes_phase_not_probability(impl):
    mod = load(impl)
    for t in ANGLES:
        assert abs(mod.p1("Z", t, start="+") - 0.5) < 1e-6


@pytest.mark.parametrize("impl", IMPLS)
def test_quarter_probability_angle(impl):
    # Exercise answer: P(1) = 0.25 needs sin^2(t/2) = 0.25  ->  t = pi/3
    assert abs(load(impl).p1("Y", pi / 3) - 0.25) < 1e-6


def degrees_ok(mod) -> bool:
    return all(abs(mod.p1_degrees("Y", d) - sin(np.radians(d) / 2) ** 2) < 1e-6 for d in (30, 60, 90, 180))


@pytest.mark.parametrize("impl", IMPLS)
def test_degrees_helper(impl):
    assert degrees_ok(load(impl))


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not degrees_ok(load(bug))
