"""Tests for L2-13. Run from the repo root:  pytest

After teleporting, Bob undoes the preparation. If teleportation worked, he reads 0 on EVERY shot."""
import importlib.util
from math import pi
from pathlib import Path

import pytest

HERE = Path(__file__).parent
STATES = [(0, 0), (pi, 0), (pi / 2, 0), (pi / 2, pi / 2), (1.0, 0.5), (2.2, -1.3)]


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def teleports_everything(mod) -> bool:
    return all(mod.run(t, p, shots=300)[0] == {"0": 300} for t, p in STATES)


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_swapped_corrections.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_any_state_is_teleported(impl):
    assert teleports_everything(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_alice_bits_are_uniformly_random(impl):
    _, alice = load(impl).run(1.0, 0.5, shots=2000)
    assert set(alice) == {"00", "01", "10", "11"}
    assert all(400 <= n <= 600 for n in alice.values())  # ~500 each: the bits alone reveal nothing about |psi>


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    mod = load(bug)
    bob, _ = mod.run(0, 0, shots=1000)
    assert 350 <= bob.get("1", 0) <= 650   # fails on the ~half of shots where m0 != m1: an intermittent bug
    assert not teleports_everything(mod)
