"""L8-06 Small surface code, distance 3 (Cirq).

Same encoder, stabiliser extraction with measurement qubits 9-16 and lookup decoder as qiskit_impl.py;
ancilla probabilities are read from the final state vector.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N)
SIM = cirq.Simulator(dtype=np.complex128)
STABILISERS = (("Z", (1, 2, 4, 5)), ("Z", (3, 4, 6, 7)), ("Z", (0, 3)), ("Z", (5, 8)),
               ("X", (0, 1, 3, 4)), ("X", (4, 5, 7, 8)), ("X", (1, 2)), ("X", (6, 7)))
PAULI = {"x": cirq.X, "y": cirq.Y, "z": cirq.Z}


def encode(state):
    supports, pivots = (common.X_SUPPORTS, common.X_PIVOTS) if state == "0" else (common.Z_SUPPORTS, common.Z_PIVOTS)
    ops = []
    for p, s in zip(pivots, supports):
        ops.append(cirq.H(Q[p]))
        ops += [cirq.CNOT(Q[p], Q[q]) for q in s if q != p]
    if state == "+":
        ops += [cirq.H(Q[q]) for q in range(common.N_DATA)]
    return ops


def extract_syndrome():
    ops = []
    for i, (kind, support) in enumerate(STABILISERS):
        a = Q[common.N_DATA + i]
        if kind == "Z":
            ops += [cirq.CNOT(Q[q], a) for q in support]
        else:
            ops += [cirq.H(a)] + [cirq.CNOT(a, Q[q]) for q in support] + [cirq.H(a)]
    return ops


def build_circuit(state="0", kind=None, qubit=0) -> cirq.Circuit:
    ops = encode(state) + ([PAULI[kind](Q[qubit])] if kind else []) + extract_syndrome()
    return cirq.Circuit(ops)


def _state(circuit):
    return SIM.simulate(circuit, qubit_order=Q).final_state_vector


def _ancilla_p1(psi):
    probs = (np.abs(psi) ** 2).reshape((2,) * common.N)
    return [float(probs.sum(axis=tuple(k for k in range(common.N) if k != common.N_DATA + i))[1])
            for i in range(len(STABILISERS))]


def stabiliser_values(state="0"):
    return [1 - 2 * p for p in _ancilla_p1(_state(build_circuit(state)))]


def syndrome(state="0", kind=None, qubit=0):
    return [p > 0.75 for p in _ancilla_p1(_state(build_circuit(state, kind, qubit)))]   # bit = 1 when <S> < -0.5


def logical_value(state="0", kind=None, qubit=0) -> float:
    fx, fz = common.decode(syndrome(state, kind, qubit))
    c = build_circuit(state, kind, qubit)
    if fx is not None:
        c.append(cirq.X(Q[fx]))
    if fz is not None:
        c.append(cirq.Z(Q[fz]))
    op, support = (cirq.Z, common.LOGICAL_Z) if state == "0" else (cirq.X, common.LOGICAL_X)
    obs = cirq.PauliString({Q[q]: op for q in support})
    return float(obs.expectation_from_state_vector(_state(c), {q: i for i, q in enumerate(Q)}).real)


if __name__ == "__main__":
    print("stabilisers on |0_L>:", [round(v, 3) for v in stabiliser_values("0")])
    for state in common.STATES:
        worst = min(logical_value(state, k, q) for k in common.ERRORS for q in range(common.N_DATA))
        print(f"|{state}_L>: all 27 single-qubit errors, worst logical value {worst:+.6f}")
