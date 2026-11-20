"""L7-14 Quantum Volume (Qiskit).

Builds QV model circuits (random permutation, then Haar-random two-qubit unitaries on the pairs, n layers
for width n), computes the ideal output with Statevector (q0-first), finds the heavy outputs and checks the
pass rule for widths 2, 3 and 4 under a depolarising noise model.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l7_14_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def model_circuit(n: int, seed: int) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    for perm, unitaries in common.model(n, seed):
        for k, u in enumerate(unitaries):
            a, b = perm[2 * k], perm[2 * k + 1]                    # pair from the random permutation
            qc.append(UnitaryGate(u), [b, a])                     # Qiskit: first listed qubit is least significant
    return qc


def build_circuit() -> QuantumCircuit:
    return model_circuit(4, 0)


def ideal_probs(n: int, seed: int) -> np.ndarray:
    return Statevector(model_circuit(n, seed)).reverse_qargs().probabilities()


def hops(n: int, lam=common.LAM) -> list:
    out = []
    for s in range(common.CIRCUITS):
        p = ideal_probs(n, s)
        out.append(common.hop(common.noisy_probs(p, n, lam), p))
    return out


def report(lam=common.LAM) -> dict:
    res = {n: common.passes(hops(n, lam)) for n in common.WIDTHS}
    return {"widths": res, "QV": common.quantum_volume({n: r[2] for n, r in res.items()})}


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    ideal = [np.mean(hops(n, 0.0)) for n in common.WIDTHS]
    print("ideal HOP (no noise):", {n: round(float(h), 3) for n, h in zip(common.WIDTHS, ideal)})
    r = report()
    print(f"noise: depolarising {common.LAM} per two-qubit block")
    for n, (mean, se, ok) in r["widths"].items():
        print(f"  width {n}: {common.blocks(n)} blocks, HOP {mean:.3f} +- {2 * se:.3f} (2 sigma) -> {'pass' if ok else 'fail'}")
    print("Quantum Volume:", r["QV"])
