"""L10-05 Bit-ordering bug (Qiskit).

Qiskit writes bitstrings with qubit 0 on the right ("c1 c0") and orders state vector indices with qubit 0 as the
least significant bit. Native counts (seeded sampling) and state probabilities go through to_q0_first.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l10_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def to_q0_first(native_key: str) -> str:
    return native_key[::-1]                                       # Qiskit: q0 is the rightmost character


def build_circuit(name="asymmetric") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.STATES[name]:
        getattr(qc, op[0])(*op[1:])
    qc.measure_all()
    return qc


def native_counts(name, shots=common.SHOTS, seed=common.SEED) -> dict:
    qc = build_circuit(name)
    qc.remove_final_measurements()
    sv = Statevector(qc)
    sv.seed(seed)
    return {str(k): int(v) for k, v in sv.sample_counts(shots).items()}


def native_state(name) -> np.ndarray:
    qc = build_circuit(name)
    qc.remove_final_measurements()
    return Statevector(qc).data                                    # index bit k = qubit k


def counts_q0_first(name) -> dict:
    return {to_q0_first(k): v for k, v in native_counts(name).items()}


def state_probs_q0_first(name) -> dict:
    p = np.abs(native_state(name)) ** 2
    return {to_q0_first(format(i, "02b")): float(pi) for i, pi in enumerate(p) if pi > 1e-12}


if __name__ == "__main__":
    print(build_circuit().draw())
    print(f"{'state':<11} {'native counts':<26} {'q0-first counts':<26} {'P(q0=1)':>8} {'P(q1=1)':>8}")
    for name in common.STATES:
        nat, q0f = native_counts(name), counts_q0_first(name)
        m = common.marginals(common.normalise(q0f))
        print(f"{name:<11} {str(dict(sorted(nat.items()))):<26} {str(dict(sorted(q0f.items()))):<26} {m[0]:8.3f} {m[1]:8.3f}")
