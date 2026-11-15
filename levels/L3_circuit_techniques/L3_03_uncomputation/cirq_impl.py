"""L3-03 Uncomputation (Cirq). Same circuit: compute, copy, uncompute.
q0, q1 inputs, q2 ancilla, q3 output. Inputs '0', '1' or '+', qubit-0-first.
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
        ops.append(cirq.TOFFOLI(Q[0], Q[1], Q[2]))                   # uncompute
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


if __name__ == "__main__":
    print(build_circuit("++"))
    print("input | uncompute | output P(1) | ancilla P(1) | purity kept")
    for x in ("00", "01", "10", "11", "++", "1+"):
        for u in (True, False):
            print(f"{x:>5} | {str(u):>9} | {output_p1(x, u):11.2f} | {ancilla_p1(x, u):12.2f} | {kept_purity(x, u):.3f}")
