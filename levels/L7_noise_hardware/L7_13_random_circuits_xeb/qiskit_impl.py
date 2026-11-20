"""L7-13 Random circuits and XEB (Qiskit).

Builds the random circuits from common.random_layers (single-qubit gates as UnitaryGate, CZ brickwork),
computes the ideal output probabilities with Statevector (q0-first), and scores noisy distributions with
the linear cross-entropy fidelity.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l7_13_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def random_circuit(depth: int, seed: int) -> QuantumCircuit:
    qc = QuantumCircuit(common.N_QUBITS)
    for c, layer in enumerate(common.random_layers(depth, seed)):
        for q, g in enumerate(layer):
            qc.append(UnitaryGate(common.GATES[g], label=g), [q])
        if c < depth:
            for a, b in common.cz_pairs(c):
                qc.cz(a, b)
    return qc


def build_circuit() -> QuantumCircuit:
    return random_circuit(4, 0)


def ideal_probs(depth: int, seed: int) -> np.ndarray:
    return Statevector(random_circuit(depth, seed)).reverse_qargs().probabilities()     # q0-first


def xeb_curve(lam=common.LAM, shots=None) -> dict:
    out = {}
    for d in common.DEPTHS:
        vals = []
        for s in range(common.CIRCUITS_PER_DEPTH):
            p = ideal_probs(d, s)
            q = common.noisy_probs(p, d, lam)
            if shots:
                q = common.sample(q, shots, seed=10 * d + s)
            vals.append(common.xeb(q, p))
        out[d] = float(np.mean(vals))
    return out


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    p = ideal_probs(12, 0)
    print("depth 12 ideal probabilities: max", round(p.max(), 3), "| N sum p^2 =", round(common.DIM * float(p @ p), 3),
          "(Porter-Thomas for 16 outcomes: 1.88; uniform: 1)")
    exact, sampled = xeb_curve(), xeb_curve(shots=4096)
    print("depth | XEB exact | (1-LAM)^d | XEB from 4096 shots")
    for d in common.DEPTHS:
        print(f"{d:5} | {exact[d]:.4f}    | {(1 - common.LAM) ** d:.4f}    | {sampled[d]:.4f}")
