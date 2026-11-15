"""L3-03 BUGGY (cirq): missing_uncompute.

The uncompute Toffoli is forgotten. The OUTPUT is still correct for every input,
so output-only tests pass. Only the ancilla (input 11) or purity (superposition input) reveals it.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(4)


def build_circuit(inputs: str = "++", uncompute: bool = True) -> cirq.Circuit:
    prep = []
    for i, s in enumerate(inputs):
        if s == "1":
            prep.append(cirq.X(Q[i]))
        elif s == "+":
            prep.append(cirq.H(Q[i]))
    ops = [cirq.TOFFOLI(Q[0], Q[1], Q[2]), cirq.CNOT(Q[2], Q[3])]   # compute, copy
    if uncompute:
        pass  # BUG: uncompute step forgotten; ancilla keeps x0 AND x1
    return cirq.Circuit(*prep, *ops)


def _sv(inputs, uncompute):
    return cirq.Simulator().simulate(build_circuit(inputs, uncompute), qubit_order=Q).final_state_vector


def _p1(inputs, uncompute, wire):
    probs = np.abs(_sv(inputs, uncompute)) ** 2
    return float(sum(p for k, p in enumerate(probs) if (k >> (3 - wire)) & 1))   # q0 is the leftmost bit


def output_p1(inputs: str, uncompute: bool = True) -> float:
    return _p1(inputs, uncompute, 3)


def ancilla_p1(inputs: str, uncompute: bool = True) -> float:
    return _p1(inputs, uncompute, 2)


def kept_purity(inputs: str, uncompute: bool = True) -> float:
    rho = cirq.density_matrix_from_state_vector(_sv(inputs, uncompute), indices=[0, 1, 3])  # KEEP
    return float(np.real(np.trace(rho @ rho)))
