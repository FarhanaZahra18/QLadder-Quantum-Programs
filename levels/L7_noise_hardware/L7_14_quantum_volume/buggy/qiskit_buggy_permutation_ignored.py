"""L7-14 BUGGY (qiskit): permutation_ignored.

The random permutation is ignored, so every layer pairs the same qubits (0-1, 2-3). Width 2 looks normal,
and the heavy-output test still passes, but qubits 0-1 never interact with 2-3, and with 3 qubits
qubit 2 is never touched.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l7_14_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def model_circuit(n: int, seed: int) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    for perm, unitaries in common.model(n, seed):
        for k, u in enumerate(unitaries):
            a, b = 2 * k, 2 * k + 1                                # BUG: permutation ignored, always the same pairs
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

