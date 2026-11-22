"""Tests for L9-07. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_full_transpose.py" for fw in FWS]
NAMES = tuple(common.STATES)
P = common.NOISE_LEVELS
SEPARABLE = ["product"] + [f"werner_{p}" for p in P if p >= 0.5]
ENTANGLED = ["bell", "psi_minus", "partial"] + [f"werner_{p}" for p in P if p < 0.5]


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("p", P)
def test_werner_negativity(impl, p):
    assert load(impl).negativity(f"werner_{p}") == pytest.approx(common.werner_negativity(p), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("p", P)
def test_werner_witness(impl, p):
    assert load(impl).witness(f"werner_{p}") == pytest.approx(common.werner_witness(p), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", ENTANGLED)
def test_ppt_detects_every_entangled_state(impl, name):
    assert not load(impl).is_ppt(name) and load(impl).negativity(name) > 0.01


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", SEPARABLE)
def test_separable_states_are_ppt(impl, name):
    assert load(impl).is_ppt(name) and load(impl).negativity(name) == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_pure_state_negativity_is_schmidt_product(impl):
    assert load(impl).negativity("partial") == pytest.approx(np.cos(0.5) * np.sin(0.5), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_witness_negative_implies_ppt_fails(impl, name):
    m = load(impl)
    if m.witness(name) < -1e-9:
        assert not m.is_ppt(name)


@pytest.mark.parametrize("impl", IMPLS)
def test_witness_misses_psi_minus(impl):
    assert load(impl).witness("psi_minus") == pytest.approx(0.5) and not load(impl).is_ppt("psi_minus")


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_partial_transpose_keeps_trace_and_hermiticity(impl, name):
    m = load(impl)
    t = m.partial_transpose(m.density_matrix(name))
    assert np.allclose(t, t.conj().T) and np.trace(t).real == pytest.approx(1.0)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", NAMES)
def test_frameworks_agree(fw, name):
    assert np.allclose(load(f"{fw}_impl.py").density_matrix(name), load("qiskit_impl.py").density_matrix(name), atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", SEPARABLE)
def test_bug_hidden_for_separable_states(bug, name):
    assert load(bug).is_ppt(name) and load(bug).negativity(name) == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_by_trace_and_hermiticity(bug, name):
    m = load(bug)
    t = m.partial_transpose(m.density_matrix(name))
    assert np.allclose(t, t.conj().T) and np.trace(t).real == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("p", P)
def test_bug_hidden_in_witness(bug, p):
    assert load(bug).witness(f"werner_{p}") == pytest.approx(common.werner_witness(p), abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ENTANGLED)
def test_bug_caught_by_entangled_state(bug, name):
    assert load(bug).is_ppt(name)                                 # wrongly called PPT


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_bell_negativity(bug):
    assert load(bug).negativity("bell") == pytest.approx(0.0, abs=1e-9)   # should be 0.5


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_witness_consistency(bug):
    m = load(bug)
    assert m.witness("werner_0.2") < 0 and m.is_ppt("werner_0.2")         # contradiction
