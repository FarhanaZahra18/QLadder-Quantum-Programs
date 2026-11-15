"""Tests for L3-12. Run from the repo root:  pytest  (outcome keys are 'm f0 f1')"""
import importlib.util
from math import sin, sqrt
from pathlib import Path

import pytest

HERE = Path(__file__).parent
SHOTS = 2000


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_condition_reads_wrong_bit.py" for fw in ("qiskit", "pennylane", "cirq")]
THETAS = [0.0, 1.0, 2.0, 3.14159]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("theta", THETAS)
def test_reset_and_copy_every_shot(impl, theta):
    counts = load(impl).run(theta, shots=SHOTS)
    assert sum(counts.values()) == SHOTS
    assert set(counts) <= {"000", "101"}          # f0 always 0 (reset), f1 always = m (copy)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("theta", THETAS)
@pytest.mark.parametrize("seed", [1, 42])
def test_mid_measurement_statistics(impl, theta, seed):
    counts = load(impl).run(theta, shots=SHOTS, seed=seed)
    p = sin(theta / 2) ** 2
    p1 = sum(v for k, v in counts.items() if k[0] == "1") / SHOTS
    assert abs(p1 - p) <= 5 * sqrt(p * (1 - p) / SHOTS) + 1e-9


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_hidden_when_qubit_starts_in_zero(bug):
    assert load(bug).run(0.0, shots=SHOTS) == {"000": SHOTS}      # nothing to correct: looks perfect


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_with_superposition_input(bug):
    counts = load(bug).run(2.0, shots=SHOTS)
    assert sum(v for k, v in counts.items() if k[1] == "1") > SHOTS / 2   # q0 NOT reset
    assert all(k[2] == "0" for k in counts)                               # q1 never receives the copy
