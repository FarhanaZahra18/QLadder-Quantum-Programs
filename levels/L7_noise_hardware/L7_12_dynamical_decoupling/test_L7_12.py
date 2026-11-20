"""Tests for L7-12. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from pathlib import Path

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
def curves(relpath: str):
    return load(relpath).curves()


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_pulses_on_one_qubit.py" for fw in FWS]


def test_quadrature_matches_analytic_average():
    import numpy as np
    for t in common.TIMES:
        num = sum(w * np.cos((d0 + d1) * t / 2) ** 2 for d0, d1, w in common.OFFSETS)
        assert num == pytest.approx(common.model_free(t), abs=1e-4)


@pytest.mark.parametrize("impl", IMPLS)
def test_no_noise_is_perfect(impl):
    assert load(impl).fidelity(20.0, 0.0, 0.0, False) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_free_decay_matches_model(impl):
    for t, f in curves(impl)[False].items():
        assert f == pytest.approx(common.model_free(t), abs=1e-4)


@pytest.mark.parametrize("impl", IMPLS)
def test_dd_removes_static_noise(impl):
    for f in curves(impl)[True].values():
        assert f == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_dd_on_both_qubits_for_each_noisy_qubit(impl):
    mod = load(impl)
    assert mod.fidelity(20.0, 0.1, 0.0, True) == pytest.approx(1.0)
    assert mod.fidelity(20.0, 0.0, 0.1, True) == pytest.approx(1.0)
    assert mod.fidelity(20.0, 0.0, 0.1, False) < 0.5                  # control: without DD it hurts


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_when_only_pulsed_qubit_is_noisy(bug):
    assert load(bug).fidelity(20.0, 0.1, 0.0, True) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_better_than_nothing_check(bug):
    c = curves(bug)
    assert all(c[True][t] >= c[False][t] for t in common.TIMES)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_with_noise_on_both_qubits(bug):
    c = curves(bug)[True]
    assert c[30.0] < 0.99
    for t, f in c.items():
        assert f == pytest.approx(common.model_free_one_qubit_noise(t), abs=1e-4)      # one qubit's phase left over
