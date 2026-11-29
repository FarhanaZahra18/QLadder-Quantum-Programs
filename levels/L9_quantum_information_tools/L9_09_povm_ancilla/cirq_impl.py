"""L9-09 POVM using an ancilla (Cirq).

Same POVM elements and Naimark unitary as qiskit_impl.py, applied with cirq.MatrixGate on (q0, q1)
(Cirq orders the matrix with the first qubit as the high bit, as here).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_09_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
GATES = {"x": cirq.X, "h": cirq.H, "s": cirq.S}


def povm(name: str) -> list:
    if name == "usd":
        c = 1 / (1 + common.OVERLAP)
        one, minus = np.diag([0, 1]), np.full((2, 2), 0.5) * np.array([[1, -1], [-1, 1]])
        e1, e2 = c * one, c * minus                                # "it was |+>", "it was |0>"
        return [e1, e2, np.eye(2) - e1 - e2]
    if name == "trine":
        return [2 / 3 * np.outer(t, t.conj()) for t in common.TRINE]
    if name == "sic":
        return [0.5 * np.outer(t, t.conj()) for t in common.TETRA]
    raise KeyError(name)


def _prepare(inp):
    ops = []
    for op in common.INPUTS[inp]:
        if op[0] in GATES:
            ops.append(GATES[op[0]](Q[0]))
        elif op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[0]))
        else:
            ops.append(cirq.rz(op[1]).on(Q[0]))
    return ops


def build_circuit(name="sic", inp="generic") -> cirq.Circuit:
    u = cirq.MatrixGate(common.naimark_unitary(povm(name)))
    return cirq.Circuit(_prepare(inp) + [u.on(*Q), cirq.measure(*Q, key="k")])


def outcome_probs(name, inp) -> np.ndarray:
    c = cirq.Circuit(_prepare(inp) + [cirq.MatrixGate(common.naimark_unitary(povm(name))).on(*Q)])
    return np.abs(SIM.simulate(c, qubit_order=Q).final_state_vector) ** 2


def input_state(inp) -> np.ndarray:
    psi = cirq.Simulator(dtype=np.complex128).simulate(cirq.Circuit(_prepare(inp)), qubit_order=Q[:1]).final_state_vector
    return np.outer(psi, psi.conj())


if __name__ == "__main__":
    for name in ("usd", "trine", "sic"):
        ok = all(np.allclose(outcome_probs(name, i)[:len(povm(name))], common.born(povm(name), input_state(i)))
                 for i in common.INPUTS)
        print(f"{name}: sum = I {np.allclose(sum(povm(name)), np.eye(2))}, circuit = Tr(E rho) {ok}")
