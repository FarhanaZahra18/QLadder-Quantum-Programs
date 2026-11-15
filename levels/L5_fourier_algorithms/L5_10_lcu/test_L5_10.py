"""Tests for L5-10. Run from the repo root:  pytest  (qubits q0-first: index, index, system)"""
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
BUGS = [f"buggy/{fw}_buggy_coefficients_not_square_rooted.py" for fw in ("qiskit", "pennylane", "cirq")]


def test_prepare_angles_give_the_right_probabilities():
    for alphas in common.COEFF_SETS:
        p = np.asarray(alphas) / np.sum(alphas)
        t0, ta, tb = common.angles_from_probs(p)
        c0, s0 = np.cos(t0 / 2), np.sin(t0 / 2)
        amps = [c0 * np.cos(ta / 2), c0 * np.sin(ta / 2), s0 * np.cos(tb / 2), s0 * np.sin(tb / 2)]
        assert np.allclose(np.square(amps), p)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("alphas", common.COEFF_SETS)
def test_block_encodes_M(impl, alphas):
    assert np.allclose(load(impl).block(alphas), common.matrix(alphas), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("x", common.INPUTS)
def test_apply_M_to_states(impl, x):
    p, out = load(impl).apply(common.ALPHAS, *x)
    pc, vc = common.classical_apply(common.ALPHAS, *x)
    assert p == pytest.approx(pc, abs=1e-9)
    assert common.fidelity(out, vc) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_single_term_gives_that_unitary(impl):
    mod = load(impl)
    for k in range(4):
        alphas = [0.0] * 4
        alphas[k] = 1.0
        assert np.allclose(mod.block(alphas), common.PAULIS[k], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_with_uniform_coefficients(bug):
    mod = load(bug)
    assert np.allclose(mod.block(common.UNIFORM), common.matrix(common.UNIFORM), atol=1e-9)
    for k in range(4):                                  # single terms are fine too
        alphas = [0.0] * 4
        alphas[k] = 1.0
        assert np.allclose(mod.block(alphas), common.PAULIS[k], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_a_loose_fidelity_threshold(bug):
    mod = load(bug)
    for x in common.INPUTS:
        _, out = mod.apply(common.ALPHAS, *x)
        assert common.fidelity(out, common.classical_apply(common.ALPHAS, *x)[1]) > 0.9


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_block_and_success_probability(bug):
    mod = load(bug)
    assert not np.allclose(mod.block(common.ALPHAS), common.matrix(common.ALPHAS), atol=1e-3)
    p, _ = mod.apply(common.ALPHAS, 0.0, 0.0)
    assert p == pytest.approx(0.5432, abs=1e-4)          # correct value is 0.415
