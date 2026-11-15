"""Tests for L2-14. Run from the repo root:  pytest  (qubit-0-first = m0 m1)"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
MESSAGES = ["00", "01", "10", "11"]


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def all_messages_arrive(mod) -> bool:
    return all(mod.send(m, shots=200) == {m: 200} for m in MESSAGES)


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_swapped_encoding.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_every_message_arrives_every_time(impl):
    assert all_messages_arrive(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_single_shot_decoding(impl):
    mod = load(impl)
    for m in MESSAGES:
        for seed in range(3):
            assert mod.receive_once(m, seed=seed) == m


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    mod = load(bug)
    assert mod.send("00", shots=50) == {"00": 50} and mod.send("11", shots=50) == {"11": 50}  # symmetric messages hide it
    assert not all_messages_arrive(mod)
