"""Tests for L7-14. Run from the repo root:  pytest  (q0-first)"""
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


@lru_cache(maxsize=None)
def report(relpath: str):
    return load(relpath).report()


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_permutation_ignored.py" for fw in FWS]


def test_haar_unitaries_are_unitary():
    u = common.haar_unitary(np.random.default_rng(0))
    assert np.allclose(u.conj().T @ u, np.eye(4))


def test_heavy_set_and_pass_rule():
    p = np.array([0.4, 0.3, 0.2, 0.1])
    assert common.heavy_set(p).tolist() == [True, True, False, False]
    assert common.hop(np.full(4, 0.25), p) == pytest.approx(0.5)               # pure noise: 1/2
    assert common.passes([0.8] * 50 + [0.75] * 50)[2]
    assert not common.passes([0.6] * 100)[2]
    assert common.quantum_volume({2: True, 3: True, 4: False}) == 8
    assert common.quantum_volume({2: True, 3: False, 4: True}) == 4            # must pass every width up to n


@pytest.mark.parametrize("n", common.WIDTHS)
def test_frameworks_agree(n):
    ref = load("qiskit_impl.py").ideal_probs(n, 5)
    for impl in IMPLS[1:]:
        assert np.allclose(load(impl).ideal_probs(n, 5), ref)


def test_ideal_hop_near_theory():
    h = np.mean(load("qiskit_impl.py").hops(4, 0.0))
    assert 0.8 < h < 0.9                                                        # (1 + ln 2)/2 = 0.85 for large n


@pytest.mark.parametrize("impl", IMPLS)
def test_noise_model_gives_qv_8(impl):
    r = report(impl)
    assert [r["widths"][n][2] for n in common.WIDTHS] == [True, True, False]
    assert r["QV"] == 8


@pytest.mark.parametrize("impl", IMPLS)
def test_every_qubit_used_at_width_3(impl):
    for s in range(5):
        p = load(impl).ideal_probs(3, s).reshape(2, 2, 2)
        assert p[:, :, 1].sum() > 0.01                                          # q2 is touched


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_heavy_output_test(bug):
    assert load(bug).report()["widths"][2][2]                                   # width 2 still passes


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_untouched_qubit(bug):
    p = load(bug).ideal_probs(3, 0).reshape(2, 2, 2)
    assert p[:, :, 1].sum() == pytest.approx(0.0)                               # q2 never leaves |0>


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_missing_entanglement(bug):
    p = load(bug).ideal_probs(4, 0).reshape(4, 4)                               # (q0 q1) x (q2 q3)
    assert np.allclose(p, np.outer(p.sum(axis=1), p.sum(axis=0)))               # halves are independent


@pytest.mark.parametrize("impl", IMPLS)
def test_halves_are_entangled_at_width_4(impl):
    p = load(impl).ideal_probs(4, 0).reshape(4, 4)
    assert not np.allclose(p, np.outer(p.sum(axis=1), p.sum(axis=0)), atol=1e-3)   # control for the bug test
