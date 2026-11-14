"""L2-04 SWAP gate (Cirq).

SWAP exchanges two qubits. 3 alternating CNOTs = SWAP. Cirq is qubit-0-first with LineQubits.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def build_circuit(gate: str = "swap_from_cnots") -> cirq.Circuit:
    a, b = Q
    if gate == "swap":
        return cirq.Circuit(cirq.SWAP(a, b))
    return cirq.Circuit(cirq.CNOT(a, b), cirq.CNOT(b, a), cirq.CNOT(a, b))  # middle one reversed


def unitary(gate: str) -> np.ndarray:
    return cirq.unitary(build_circuit(gate))


def move_plus_state(gate: str = "swap") -> np.ndarray:
    c = cirq.Circuit(cirq.H(Q[0])) + build_circuit(gate)
    return cirq.Simulator().simulate(c, qubit_order=Q).final_state_vector


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit("swap_from_cnots"))
    print("SWAP matrix (qubit 0 first):\n", unitary("swap").real)
    print("3 CNOTs == SWAP?", np.allclose(unitary("swap_from_cnots"), unitary("swap")))
    print("|+>|0> after SWAP:", move_plus_state(), "  = |0>|+>")
