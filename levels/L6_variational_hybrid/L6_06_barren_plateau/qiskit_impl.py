"""L6-06 Barren plateau demo (Qiskit).

For n = 2..6 qubits, draw 80 random hardware-efficient circuits (6 layers) and compute the parameter-shift
gradient of the cost with respect to the first angle. With a GLOBAL cost <Z...Z> the variance of that gradient
falls roughly by half per qubit: random circuits give almost flat landscapes ("barren plateau"), so a gradient
optimiser gets no signal. A LOCAL cost <Z0 Z1> on the same circuits does not shrink like this at this depth.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_06_common", Path(__file__).parent / "common.py")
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
    return [rng.uniform(0, 2 * np.pi, common.n_params(n)) for _ in range(samples)]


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


if __name__ == "__main__":
    print(build_circuit(3).draw(fold=-1))
    print(f"{common.SAMPLES} random circuits per n, {common.LAYERS} layers, gradient w.r.t. the first RY angle")
    print("n | Var(dE/dt) global <Z..Z> | Var(dE/dt) local <Z0 Z1> | mean |grad| global")
    prev = None
    for n, (vg, vl, mg) in table().items():
        ratio = "" if prev is None else f"  (x{vg / prev:.2f})"
        print(f"{n} | {vg:.5f}{ratio:10}            | {vl:.5f}                   | {mg:.4f}")
        prev = vg
