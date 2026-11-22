"""Tests for L9-03. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_missing_s_gate.py" for fw in FWS]
NAMES = tuple(common.CHANNELS)
INPUT_STATES = {"0": np.diag([1, 0]), "1": np.diag([0, 1]), "+": np.full((2, 2), 0.5),
                "+i": np.array([[0.5, -0.5j], [0.5j, 0.5]])}


@lru_cache(maxsize=None)
def process(path, name):
    return load(path).process(name)


def partial_trace_ok(lam):
    return np.allclose(lam.reshape(2, 2, 2, 2).trace(axis1=1, axis2=3), np.eye(2) / 2, atol=1e-9)


# --- common --------------------------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_expected_choi_is_cptp(name):
    assert common.is_cptp(common.expected_choi(name))


def test_identity_channel_choi_is_bell_state():
    assert np.allclose(common.choi({k: v for k, v in INPUT_STATES.items()}), np.outer(common.PHI, common.PHI))


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("inp", common.INPUTS)
def test_each_output_matches_kraus(impl, name, inp):
    expected = common.apply_channel(name, INPUT_STATES[inp])
    assert np.allclose(load(impl).output_state(name, inp), expected, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_choi_matches_kraus(impl, name):
    assert np.allclose(process(impl, name)[1], common.expected_choi(name), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_reconstructed_channel_is_cptp(impl, name):
    assert common.is_cptp(process(impl, name)[1])


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_ptm_first_row_is_trace_preservation(impl, name):
    assert np.allclose(process(impl, name)[0][0], [1, 0, 0, 0], atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_hadamard_ptm(impl):
    expected = np.array([[1, 0, 0, 0], [0, 0, 0, 1], [0, 0, -1, 0], [0, 1, 0, 0]])
    assert np.allclose(process(impl, "hadamard")[0], expected, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_process_fidelities(impl):
    assert common.process_fidelity(process(impl, "hadamard")[1], common.unitary("h")) == pytest.approx(1.0)
    assert common.process_fidelity(process(impl, "s_depolarised")[1], common.unitary("s")) == pytest.approx(0.9)


@pytest.mark.parametrize("impl", IMPLS)
def test_amplitude_damping_is_not_unital(impl):
    assert process(impl, "rx_damped")[0][3][0] == pytest.approx(0.3)   # E(I) is pushed towards |0>


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("name", NAMES)
def test_frameworks_agree(fw, name):
    assert np.allclose(process(f"{fw}_impl.py", name)[0], process("qiskit_impl.py", name)[0], atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
def test_bug_hidden_by_trace_preservation(bug, name):
    lam = process(bug, name)[1]
    assert partial_trace_ok(lam) and np.trace(lam).real == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("inp", ("0", "1", "+"))
def test_bug_hidden_for_other_inputs(bug, name, inp):
    expected = common.apply_channel(name, INPUT_STATES[inp])
    assert np.allclose(load(bug).output_state(name, inp), expected, atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_full_dephasing(bug):
    assert np.allclose(process(bug, "dephasing")[1], common.expected_choi("dephasing"), atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ("hadamard", "rx_damped", "s_depolarised"))
def test_bug_caught_by_positivity(bug, name):
    assert np.linalg.eigvalsh(process(bug, name)[1]).min() < -0.1


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_hadamard_fidelity(bug):
    assert common.process_fidelity(process(bug, "hadamard")[1], common.unitary("h")) < 0.9


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_y_column(bug):
    r = process(bug, "hadamard")[0]
    assert np.allclose(r[:, 2], r[:, 1])                          # Y column is a copy of X
