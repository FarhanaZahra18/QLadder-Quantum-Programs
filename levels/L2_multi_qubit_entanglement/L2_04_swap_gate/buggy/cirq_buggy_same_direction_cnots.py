"""BUGGY VARIANT of L2-04 (Cirq).

Bug: all three CNOTs point the same way (copy-paste). Three identical CNOTs = one CNOT, not a SWAP.
Input |01> should become |10>, but stays |01>.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def build_circuit(gate: str = "swap_from_cnots") -> cirq.Circuit:
    a, b = Q
    if gate == "swap":
        return cirq.Circuit(cirq.SWAP(a, b))
    return cirq.Circuit(cirq.CNOT(a, b), cirq.CNOT(a, b), cirq.CNOT(a, b))  # BUG: middle one must be cirq.CNOT(b, a)


def unitary(gate: str) -> np.ndarray:
    return cirq.unitary(build_circuit(gate))


def move_plus_state(gate: str = "swap") -> np.ndarray:
    c = cirq.Circuit(cirq.H(Q[0])) + build_circuit(gate)
    return cirq.Simulator().simulate(c, qubit_order=Q).final_state_vector

