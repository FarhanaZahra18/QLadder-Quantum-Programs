"""Tests for L4-03. Run from the repo root:  pytest  (secrets qubit-0-first)"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_secret_reversed.py" for fw in ("qiskit", "pennylane", "cirq")]
SECRETS = ["0", "1", "10", "01", "110", "1101", "10011", "00001"]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("secret", ["10", "110", "1101"])
def test_oracle_truth_table(impl, secret):
    n = len(secret)
    table = load(impl).oracle_truth(secret)
    for k in range(2 ** n):
        x = format(k, f"0{n}b")
        assert table[x] == sum(int(a) * int(b) for a, b in zip(secret, x)) % 2


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("secret", SECRETS)
@pytest.mark.parametrize("seed", [1, 42])
def test_one_query_gives_secret_every_shot(impl, secret, seed):
    assert load(impl).counts(secret, shots=50, seed=seed) == {secret: 50}


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("secret", ["1", "101", "0110", "11011", "111"])
def test_buggy_hidden_by_palindromes(bug, secret):
    assert load(bug).recover(secret) == secret


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_asymmetric_secret(bug):
    mod = load(bug)
    assert mod.recover("1101") == "1011"
    assert mod.recover("00001") == "10000"
