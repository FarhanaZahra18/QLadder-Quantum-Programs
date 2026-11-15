"""L3-03 BUGGY (pennylane): missing_uncompute.

The uncompute Toffoli is forgotten. The OUTPUT is still correct for every input,
so output-only tests pass. Only the ancilla (input 11) or purity (superposition input) reveals it.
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
        pass  # BUG: uncompute step forgotten; ancilla keeps x0 AND x1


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
