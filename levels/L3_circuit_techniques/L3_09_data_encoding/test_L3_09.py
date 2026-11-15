"""Tests for L3-09. Run from the repo root:  pytest  (states qubit-0-first)"""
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
BUGS = [f"buggy/{fw}_buggy_last_feature_dropped.py" for fw in ("qiskit", "pennylane", "cirq")]


def same(a, b):
    return common.fidelity(a, b) > 1 - 1e-9


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("bits", ["0", "1", "10", "011", "1101"])
def test_basis_encoding(impl, bits):
    assert same(load(impl).basis_state(bits), common.basis_ref(bits))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("x", [[0.2, 0.5, 0.9], [1.0], [0.0, 1.0], [0.3, 0.7, 0.1, 0.6]])
def test_angle_encoding(impl, x):
    assert same(load(impl).angle_state(x), common.angle_ref(x, 1.0))


@pytest.mark.parametrize("impl", IMPLS)
def test_angle_rescale_keeps_ends_distinct(impl):
    mod = load(impl)
    s0, s1 = mod.angle_state([0.0]), mod.angle_state([1.0])
    assert common.fidelity(s0, s1) < 1e-9          # 0 -> |0>, x_max -> |1>: orthogonal
    assert same(mod.angle_state([5.0], x_max=10.0), common.angle_ref([0.5], 1.0))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("x", [[1, 2, 3, 4], [3, 4], [1, 0, 0, 1], [1, 2, 3, 4, 5], [0.5] * 8])
def test_amplitude_encoding(impl, x):
    s = load(impl).amplitude_state(x)
    assert np.isclose(np.linalg.norm(s), 1)
    assert same(s, common.amplitude_ref(x))


def test_amplitude_is_exponentially_compact():
    assert len(common.amplitude_ref(np.ones(8))) == 8     # 8 values in 3 qubits
    assert len(common.angle_ref(np.ones(8), 1.0)) == 2 ** 8


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("x", [[0.2, 0.5, 0.0], [0.9, 0.0], [0.0]])
def test_buggy_hidden_when_last_feature_is_zero(bug, x):
    assert same(load(bug).angle_state(x), common.angle_ref(x, 1.0))     # weak data: bug invisible


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_nonzero_last_feature(bug):
    mod = load(bug)
    assert not same(mod.angle_state([0.2, 0.5, 0.9]), common.angle_ref([0.2, 0.5, 0.9], 1.0))
    assert same(mod.angle_state([0.2, 0.5, 0.9]), mod.angle_state([0.2, 0.5, 0.0]))   # last value ignored
    assert same(mod.amplitude_state([1, 2, 3, 4]), common.amplitude_ref([1, 2, 3, 4]))  # other encodings fine
