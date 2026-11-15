"""Tests for L6-06. Run from the repo root:  pytest  (probabilities indexed q0-first)"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_rng_reseeded_each_sample.py" for fw in ("qiskit", "pennylane", "cirq")]


@lru_cache(maxsize=None)
def table(path: str, ns=tuple(common.NS)):
    return load(path).table(list(ns))


def test_cost_helpers():
    p = np.zeros(8)
    p[0b101] = 1.0                                         # |101>
    assert common.costs(p, 3) == (1.0, -1.0)               # Z0 Z1 Z2 = (-1)(+1)(-1), Z0 Z1 = -1
    assert common.n_params(4) == common.LAYERS * 8


@pytest.mark.parametrize("n", [3, 5])
def test_frameworks_build_the_same_circuit(n):
    params = load("qiskit_impl.py").sample_params(n, 2)[1]
    ps = [load(i).probs(params, n) for i in IMPLS]
    assert np.allclose(ps[0], ps[1], atol=1e-10) and np.allclose(ps[0], ps[2], atol=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_parameter_shift_matches_finite_difference(impl):
    mod, n = load(impl), 3
    params = mod.sample_params(n, 1)[0]
    e, h = np.zeros(len(params)), 1e-6
    e[0] = h
    fd = [(a - b) / (2 * h) for a, b in zip(common.costs(mod.probs(params + e, n), n), common.costs(mod.probs(params - e, n), n))]
    assert np.allclose(mod.grad_first(params, n), fd, atol=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_samples_are_different_circuits(impl):
    s = load(impl).sample_params(4)
    assert len(s) == common.SAMPLES and not np.allclose(s[0], s[1])


@pytest.mark.parametrize("impl", IMPLS)
def test_global_cost_has_a_barren_plateau(impl):
    t = table(impl)
    vg = [t[n][0] for n in common.NS]
    assert all(b < a for a, b in zip(vg, vg[1:]))                    # falls with every extra qubit
    assert vg[-1] < vg[0] / 10
    assert vg[0] == pytest.approx(0.11448, abs=1e-4)


@pytest.mark.parametrize("impl", IMPLS)
def test_local_cost_does_not_vanish(impl):
    t = table(impl)
    assert all(t[n][1] > 0.05 for n in common.NS)


def test_frameworks_agree_on_the_table():
    ts = [table(i) for i in IMPLS]
    for n in common.NS:
        assert np.allclose(ts[0][n], ts[1][n], atol=1e-9) and np.allclose(ts[0][n], ts[2][n], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_shows_a_perfect_plateau(bug):
    t = table(bug, (2, 6))
    assert t[6][0] < 0.01                                              # "gradients vanish at 6 qubits"
    assert t[6][0] <= t[2][0] + 1e-12                                  # never grows with n


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught(bug):
    t = table(bug, (2, 6))
    assert t[2][0] < 1e-20                                             # even 2 qubits have zero variance
    assert t[6][1] < 1e-20                                             # and so does the local cost
    s = load(bug).sample_params(4)
    assert np.allclose(s[0], s[1])                                     # all samples identical
