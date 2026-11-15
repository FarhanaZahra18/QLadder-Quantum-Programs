"""Tests for L6-05. Run from the repo root:  pytest  (q0-first bitstrings)"""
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
BUGS = [f"buggy/{fw}_buggy_mixer_before_cost.py" for fw in ("qiskit", "pennylane", "cirq")]
P1_OPT, P2_OPT = 3.148326, 3.325912


@lru_cache(maxsize=None)
def result(path: str, layers: int):
    params, hist = load(path).run(common.START_P2 if layers == 2 else common.START_P1)
    return tuple(params), tuple(hist)


def test_classical_reference():
    assert common.max_cut() == 4 and common.optimal_cuts() == ["0101", "1010"]
    assert common.max_cut(common.TRIANGLE, 3) == 2
    uniform = {b: 1 / 16 for b in common.bitstrings()}
    assert common.expected_cut(uniform) == pytest.approx(2.5)                       # random guessing
    assert common.expected_cut(common.classical_probs(np.zeros(2))) == pytest.approx(2.5)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("angles", range(len(common.FIXED_ANGLES)))
def test_expected_cut_matches_reference_at_fixed_angles(impl, angles):
    a = common.FIXED_ANGLES[angles]
    assert load(impl).expected_cut(a) == pytest.approx(common.expected_cut(common.classical_probs(a)), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_optimised_qaoa(impl):
    _, h1 = result(impl, 1)
    params, h2 = result(impl, 2)
    assert h1[-1] == pytest.approx(P1_OPT, abs=1e-5)
    assert h2[-1] == pytest.approx(P2_OPT, abs=1e-5)
    p = load(impl).probs(np.array(params))
    assert common.p_optimal(p) == pytest.approx(0.4206, abs=1e-3)
    assert p["0101"] == pytest.approx(p["1010"], abs=1e-9)                          # symmetric under bit flip


@pytest.mark.parametrize("layers", [1, 2])
def test_frameworks_follow_the_same_path(layers):
    hs = [np.array(result(i, layers)[1]) for i in IMPLS]
    assert np.allclose(hs[0], hs[1], atol=1e-7) and np.allclose(hs[0], hs[2], atol=1e-7)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_p2_looks_fine(bug):
    params, h = result(bug, 2)
    p = load(bug).probs(np.array(params))
    best = min(p, key=lambda b: (-round(p[b], 9), b))
    assert common.cut_value(best) == common.max_cut()                              # most likely bitstring is optimal
    assert min(h[-20:]) / common.max_cut() > 0.75                                   # beats random (0.625) clearly


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught(bug):
    mod = load(bug)
    assert max(result(bug, 2)[1]) <= P1_OPT + 1e-6                                  # p = 2 never beats p = 1
    assert result(bug, 1)[1][-1] == pytest.approx(2.5, abs=1e-9)                    # p = 1 is just random guessing
    a = common.FIXED_ANGLES[0]
    assert mod.expected_cut(a) != pytest.approx(common.expected_cut(common.classical_probs(a)), abs=1e-3)
