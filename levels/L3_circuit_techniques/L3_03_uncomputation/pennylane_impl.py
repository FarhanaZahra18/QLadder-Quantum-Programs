"""L3-03 Uncomputation (PennyLane). Same circuit: compute, copy, uncompute.
q0, q1 inputs, q2 ancilla, q3 output. Inputs '0', '1' or '+', qubit-0-first.
"""
import numpy as np
import pennylane as qml

dev = qml.device("default.qubit", wires=4)


def _ops(inputs, uncompute):
    for i, s in enumerate(inputs):
        if s == "1":
            qml.PauliX(wires=i)
        elif s == "+":
            qml.Hadamard(wires=i)
    qml.Toffoli(wires=[0, 1, 2])          # compute
    qml.CNOT(wires=[2, 3])                # copy
    if uncompute:
        qml.Toffoli(wires=[0, 1, 2])      # uncompute


@qml.qnode(dev)
def _probs(inputs, uncompute, wire):
    _ops(inputs, uncompute)
    return qml.probs(wires=wire)


@qml.qnode(dev)
def _rho_kept(inputs, uncompute):
    _ops(inputs, uncompute)
    return qml.density_matrix(wires=[0, 1, 3])   # PennyLane: list the wires to KEEP


def output_p1(inputs: str, uncompute: bool = True) -> float:
    return float(_probs(inputs, uncompute, 3)[1])


def ancilla_p1(inputs: str, uncompute: bool = True) -> float:
    return float(_probs(inputs, uncompute, 2)[1])


def kept_purity(inputs: str, uncompute: bool = True) -> float:
    rho = np.asarray(_rho_kept(inputs, uncompute))
    return float(np.real(np.trace(rho @ rho)))


if __name__ == "__main__":
    print("input | uncompute | output P(1) | ancilla P(1) | purity kept")
    for x in ("00", "01", "10", "11", "++", "1+"):
        for u in (True, False):
            print(f"{x:>5} | {str(u):>9} | {output_p1(x, u):11.2f} | {ancilla_p1(x, u):12.2f} | {kept_purity(x, u):.3f}")
