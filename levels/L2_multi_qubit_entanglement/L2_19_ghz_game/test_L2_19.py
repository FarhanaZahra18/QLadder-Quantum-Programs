"""Tests for L2-19. Run from the repo root:  pytest"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_inverted_basis_choice.py" for fw in ("qiskit", "pennylane", "cirq")]


def test_best_classical_strategy_wins_75_percent():
    assert common.best_classical_win_rate() == 0.75


@pytest.mark.parametrize("impl", IMPLS)
def test_quantum_strategy_always_wins(impl):
    assert load(impl).quantum_win_rate(shots=300) == 1.0


@pytest.mark.parametrize("impl", IMPLS)
def test_each_answer_is_still_random(impl):
    answers = load(impl).play("000", shots=2000)
    assert len(answers) == 4  # four different winning answers, ~25% each: no player's bit is fixed


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert load(bug).quantum_win_rate(shots=300) < 0.75
