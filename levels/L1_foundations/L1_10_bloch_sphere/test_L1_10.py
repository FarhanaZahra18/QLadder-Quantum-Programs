"""Tests for L1-10. Run from the repo root:  pytest"""
import importlib.util
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
CARDINAL = {"0": (0, 0, 1), "1": (0, 0, -1), "+": (1, 0, 0), "-": (-1, 0, 0), "+i": (0, 1, 0), "-i": (0, -1, 0)}


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cardinal_ok(mod) -> bool:
    return all(np.allclose(mod.bloch_vector(s), v, atol=1e-6) for s, v in CARDINAL.items())


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_axes_swapped.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_six_cardinal_states(impl):
    assert cardinal_ok(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_angles_formula_and_unit_length(impl):
    mod = load(impl)
    for theta in (0.3, pi / 3, pi / 2, 2.0, pi):
        for phi in (0, pi / 4, pi / 2, 3.0, 5.5):
            v = mod.bloch_vector_angles(theta, phi)
            assert np.allclose(v, (sin(theta) * cos(phi), sin(theta) * sin(phi), cos(theta)), atol=1e-6)
            assert abs(np.linalg.norm(v) - 1) < 1e-6  # pure states sit ON the sphere


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    mod = load(bug)
    assert not cardinal_ok(mod)
    assert abs(np.linalg.norm(mod.bloch_vector("0")) - 1) < 1e-6  # length is still 1: a length check alone misses it
