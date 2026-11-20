"""Tests for L7-13. Run from the repo root:  pytest  (q0-first)"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
FWS = ("qiskit", "pennylane", "cirq")


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_bit_order_reversed.py" for fw in FWS]


def test_gates_are_square_roots_of_paulis():
    X, Y = np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]])
    for g, P in (("sx", X), ("sy", Y), ("sw", common.W)):
        u = common.GATES[g]
        assert np.allclose(u.conj().T @ u, np.eye(2))
        assert np.allclose(u @ u, -1j * P)                       # sqrt(P) up to a global phase


def test_layers_never_repeat_a_gate_on_a_qubit():
    layers = common.random_layers(12, 0)
    assert len(layers) == 13
    for a, b in zip(layers, layers[1:]):
        assert all(x != y for x, y in zip(a, b))


def test_xeb_limits():
    p = load("qiskit_impl.py").ideal_probs(8, 0)
    assert common.xeb(p, p) == pytest.approx(1.0)
    assert common.xeb(np.full(common.DIM, 1 / common.DIM), p) == pytest.approx(0.0)
    with pytest.raises(ValueError):
        common.xeb(p, np.full(common.DIM, 1 / common.DIM))      # uniform ideal: XEB undefined


@pytest.mark.parametrize("d", common.DEPTHS)
def test_frameworks_agree_on_ideal_probabilities(d):
    ref = load("qiskit_impl.py").ideal_probs(d, 0)
    for impl in IMPLS[1:]:
        assert np.allclose(load(impl).ideal_probs(d, 0), ref)


def test_deep_circuits_are_far_from_uniform():
    p = load("qiskit_impl.py").ideal_probs(12, 0)
    assert common.DIM * p @ p > 1.5                                 # Porter-Thomas: about 1.88


@pytest.mark.parametrize("impl", IMPLS)
def test_xeb_equals_depolarising_fidelity(impl):
    for d, f in load(impl).xeb_curve().items():
        assert f == pytest.approx((1 - common.LAM) ** d, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_sampled_xeb_close(impl):
    for d, f in load(impl).xeb_curve(shots=4096).items():
        assert f == pytest.approx((1 - common.LAM) ** d, abs=0.06)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_self_consistent_check(bug):
    for d, f in load(bug).xeb_curve().items():
        assert f == pytest.approx((1 - common.LAM) ** d, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_against_an_independent_framework(bug):
    for d in (4, 8, 12):
        correct = load("cirq_impl.py" if "qiskit" in bug else "qiskit_impl.py").ideal_probs(d, 0)
        assert common.xeb(correct, load(bug).ideal_probs(d, 0)) < 0.7
