"""Tests for L7-02. Run from the repo root:  pytest"""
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
BUGS = {fw: f"buggy/{fw}_buggy_probabilities_not_summing_to_one.py" for fw in ("qiskit", "pennylane", "cirq")}


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", common.CHANNELS)
@pytest.mark.parametrize("p", common.PS)
def test_kraus_are_complete(impl, name, p):
    assert np.allclose(common.completeness(load(impl).kraus(name, p)), np.eye(2))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", common.CHANNELS)
@pytest.mark.parametrize("state", list(common.STATES))
def test_channel_matches_reference_and_builtin(impl, name, state):
    mod, rho = load(impl), common.STATES[state]
    for p in common.PS:
        out = mod.apply(name, p, rho)
        assert np.allclose(out, common.apply_kraus(rho, mod.kraus(name, p)), atol=1e-10)
        assert np.allclose(out, mod.builtin(name, p, rho), atol=1e-10)
        assert np.real(np.trace(out)) == pytest.approx(1.0)
        assert np.allclose(common.bloch(out), common.SHRINK[name](p) * common.bloch(rho), atol=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_error_rate(impl):
    for p in common.PS:
        assert load(impl).error_rate(p) == pytest.approx(p)


@pytest.mark.parametrize("fw", BUGS)
def test_buggy_passes_easy_checks(fw):
    mod = load(BUGS[fw])
    rho = common.STATES["generic"]
    assert np.allclose(mod.apply("depolarising", 0.0, rho), rho, atol=1e-10)                 # p = 0
    for name in ("bit_flip", "phase_flip"):                                                    # other channels
        assert np.allclose(mod.apply(name, 0.25, rho), load(f"{fw}_impl.py").apply(name, 0.25, rho), atol=1e-10)
    assert mod.error_rate(0.25) == pytest.approx(0.25)


def test_buggy_caught_qiskit_silently_wrong():
    mod = load(BUGS["qiskit"])
    out = mod.apply("depolarising", 0.25, common.STATES["generic"])
    assert np.real(np.trace(out)) == pytest.approx(1.5)                                       # 1 + 2p
    b, g = common.bloch(out), common.bloch(common.STATES["generic"])
    assert np.allclose(b / np.linalg.norm(b), g / np.linalg.norm(g))                          # direction unchanged
    assert not np.allclose(common.completeness(mod.kraus("depolarising", 0.25)), np.eye(2))


@pytest.mark.parametrize("fw", ["pennylane", "cirq"])
def test_buggy_caught_by_framework_validation(fw):
    with pytest.raises(ValueError):
        load(BUGS[fw]).apply("depolarising", 0.25, common.STATES["generic"])
