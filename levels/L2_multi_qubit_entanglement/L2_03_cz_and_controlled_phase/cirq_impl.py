"""L2-03 CZ and controlled phase (Cirq).

CZ: |11> -> -|11>.  CP(phi): |11> -> e^(i*phi)|11>  (cirq.CZPowGate(exponent=phi/pi)).
CZ is symmetric.  H-CZ-H (on target) = CNOT.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def build_circuit(gate: str = "cnot_from_cz", control: int = 0, target: int = 1, phi: float = np.pi) -> cirq.Circuit:
    c, t = Q[control], Q[target]
    ops = {"cz": [cirq.CZ(c, t)],
           "cp": [cirq.CZPowGate(exponent=phi / np.pi)(c, t)],
           "cnot_from_cz": [cirq.H(t), cirq.CZ(c, t), cirq.H(t)],
           "cnot": [cirq.CNOT(c, t)]}[gate]
    return cirq.Circuit(*ops)


def unitary(gate: str, control: int = 0, target: int = 1, phi: float = np.pi) -> np.ndarray:
    return cirq.unitary(build_circuit(gate, control, target, phi))  # LineQubits sorted: qubit-0-first


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print("CZ diagonal (|00>,|01>,|10>,|11>):", np.diag(unitary("cz")))
    print("CZ(0,1) == CZ(1,0)?", np.allclose(unitary("cz", 0, 1), unitary("cz", 1, 0)))
    print("CP(pi/2) diagonal:", np.diag(unitary("cp", phi=np.pi / 2)))
    print(build_circuit("cnot_from_cz"))
    print("H-CZ-H equals CNOT?", np.allclose(unitary("cnot_from_cz"), unitary("cnot")))
