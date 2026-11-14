"""BUGGY VARIANT of L2-03 (Cirq).

Bug: CZ used where a CNOT was meant (the H gates around the target are missing).
On |10> a CNOT gives |11>, but this gives |10>: no flip at all, just an invisible sign on |11>.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def build_circuit(gate: str = "cnot_from_cz", control: int = 0, target: int = 1, phi: float = np.pi) -> cirq.Circuit:
    c, t = Q[control], Q[target]
    ops = {"cz": [cirq.CZ(c, t)],
           "cp": [cirq.CZPowGate(exponent=phi / np.pi)(c, t)],
           "cnot_from_cz": [cirq.CZ(c, t)],  # BUG: H gates on the target are missing
           "cnot": [cirq.CNOT(c, t)]}[gate]
    return cirq.Circuit(*ops)


def unitary(gate: str, control: int = 0, target: int = 1, phi: float = np.pi) -> np.ndarray:
    return cirq.unitary(build_circuit(gate, control, target, phi))  # LineQubits sorted: qubit-0-first

