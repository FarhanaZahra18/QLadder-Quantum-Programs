"""Tests for L2-15. Run from the repo root:  pytest

After swapping, undoing a Bell pair on (q0, q3) must give '00' on EVERY shot."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def swap_works(mod) -> bool:
    return all(mod.run(shots=300, seed=s)[0] == {"00": 300} for s in (1, 2, 3))


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_wrong_pair.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_q0_and_q3_become_a_bell_pair(impl):
    assert swap_works(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_middle_bits_are_random(impl):
    _, mid = load(impl).run(shots=2000)
    assert set(mid) == {"00", "01", "10", "11"} and all(400 <= n <= 600 for n in mid.values())


@pytest.mark.parametrize("impl", IMPLS)
def test_corrections_are_needed(impl):
    chk, _ = load(impl).run(shots=1000, corrections=False)
    assert len(chk) == 4  # without them, (q0, q3) lands in a random one of the four Bell states


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not swap_works(load(bug))
