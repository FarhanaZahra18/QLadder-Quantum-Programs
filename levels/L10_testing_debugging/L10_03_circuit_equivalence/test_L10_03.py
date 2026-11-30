"""Tests for L10-03. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_global_phase_not_ignored.py" for fw in FWS]
PAIRS = common.PAIRS
BY_KIND = {k: [n for n, p in PAIRS.items() if p[3] == k] for k in ("exact", "phase", "different")}


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", list(PAIRS))
def test_checker_verdict(impl, name):
    assert load(impl).check(name) is PAIRS[name][2]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", list(PAIRS))
def test_agrees_with_library(impl, name):
    a, b, eq, _ = PAIRS[name]
    assert load(impl).library_equiv(a, b) is eq


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", list(PAIRS))
def test_unitaries_are_unitary(impl, name):
    for ops in PAIRS[name][:2]:
        u = load(impl).unitary(ops)
        assert u.shape == (8, 8) and np.allclose(u.conj().T @ u, np.eye(8))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name,phase", [("rz_vs_p", 0.35), ("y_vs_zx", np.pi / 2), ("hadamard_from_rotations", -np.pi / 2)])
def test_global_phases(impl, name, phase):
    m = load(impl)
    a, b, _, _ = PAIRS[name]
    assert m.global_phase(m.unitary(a), m.unitary(b)) == pytest.approx(phase)


@pytest.mark.parametrize("impl", IMPLS)
def test_controlled_phase_is_relative(impl):
    """CRZ = CP up to a phase only on the control-1 block, so the difference is observable."""
    m = load(impl)
    u, v = m.unitary(PAIRS["crz_vs_cp"][0]), m.unitary(PAIRS["crz_vs_cp"][1])
    assert not m.equivalent(u, v) and abs(np.trace(u.conj().T @ v)) < 8 - 0.1


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", list(PAIRS))
def test_frameworks_agree(fw, name):
    for ops in PAIRS[name][:2]:
        assert np.allclose(load(f"{fw}_impl.py").unitary(ops), load("qiskit_impl.py").unitary(ops), atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", BY_KIND["exact"])
def test_bug_hidden_for_exactly_equal_circuits(bug, name):
    assert load(bug).check(name) is True


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", BY_KIND["different"])
def test_bug_hidden_for_different_circuits(bug, name):
    assert load(bug).check(name) is False


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", BY_KIND["phase"])
def test_bug_caught_by_global_phase_pairs(bug, name):
    assert load(bug).check(name) is False                         # should be True


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_library_disagreement(bug):
    m = load(bug)
    a, b, _, _ = PAIRS["rz_vs_p"]
    assert m.library_equiv(a, b) and not m.check("rz_vs_p")
