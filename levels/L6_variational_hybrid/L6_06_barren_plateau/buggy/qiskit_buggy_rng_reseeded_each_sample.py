"""L6-06 BUGGY (qiskit): rng_reseeded_each_sample.

The random generator is re-created with the same seed for every sample, so all 80 "random" circuits are
the same circuit. Every gradient sample is identical and the variance is exactly 0 for every n.
That looks like a perfect barren plateau, so a test that only checks "the variance is tiny" passes.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def circuit(params, n: int) -> QuantumCircuit:
    p = np.asarray(params).reshape(common.LAYERS, n, 2)
    qc = QuantumCircuit(n)
    for k in range(n):
        qc.ry(np.pi / 4, k)
    for layer in p:
        for k in range(n):
            qc.ry(layer[k, 0], k)
            qc.rz(layer[k, 1], k)
        for k in range(n - 1):
            qc.cz(k, k + 1)
    return qc


def build_circuit(n: int = 3) -> QuantumCircuit:
    return circuit(sample_params(n, 1)[0], n)


def probs(params, n: int) -> np.ndarray:
    return Statevector.from_instruction(circuit(params, n)).reverse_qargs().probabilities()


def sample_params(n: int, samples: int = common.SAMPLES):
    rng = np.random.default_rng(common.SEED + n)
    return [np.random.default_rng(common.SEED + n).uniform(0, 2 * np.pi, common.n_params(n)) for _ in range(samples)]   # BUG: re-seeded every time


def grad_first(params, n: int):
    """(d global / dt0, d local / dt0) by parameter shift."""
    e = np.zeros(len(params))
    e[0] = common.SHIFT
    plus, minus = common.costs(probs(params + e, n), n), common.costs(probs(params - e, n), n)
    return [(a - b) / 2 for a, b in zip(plus, minus)]


def grad_samples(n: int):
    return [grad_first(p, n) for p in sample_params(n)]


def table(ns=common.NS):
    return common.variance_table(grad_samples, ns)

