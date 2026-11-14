"""Tests for L2-10. Run from the repo root:  pytest  (qubit-0-first)"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
EXPECTED = {"phi_plus": "00", "psi_plus": "01", "phi_minus": "10", "psi_minus": "11"}


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def deterministic(mod) -> bool:
    return all(mod.measure(n, shots=200) == {bits: 200} for n, bits in EXPECTED.items())


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_wrong_order.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_each_bell_state_gives_one_definite_result(impl):
    assert deterministic(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_one_shot_identifies_every_state(impl):
    mod = load(impl)
    for name in EXPECTED:
        for seed in range(5):
            assert mod.identify(name, seed=seed) == name


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not deterministic(load(bug))
