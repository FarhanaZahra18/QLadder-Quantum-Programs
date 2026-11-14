"""L1-10 Bloch sphere (PennyLane).

Bloch vector = (<X>, <Y>, <Z>): measure the expectation value of each Pauli.
"""
import numpy as np
import pennylane as qml

PREP = {"0": [], "1": [qml.PauliX], "+": [qml.Hadamard], "-": [qml.PauliX, qml.Hadamard],
        "+i": [qml.Hadamard, qml.S], "-i": [qml.Hadamard, qml.adjoint(qml.S)]}


def _bloch(ops) -> np.ndarray:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        ops()
        return [qml.expval(qml.PauliX(0)), qml.expval(qml.PauliY(0)), qml.expval(qml.PauliZ(0))]

    return np.array([float(v) for v in circuit()])


def bloch_vector(state: str) -> np.ndarray:
    def ops():
        for g in PREP[state]:
            g(wires=0)
    return _bloch(ops)


def bloch_vector_angles(theta: float, phi: float) -> np.ndarray:
    def ops():
        qml.RY(theta, wires=0)
        qml.PhaseShift(phi, wires=0)
    return _bloch(ops)


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for s in PREP:
        print(f"|{s:>2}>  ->  (x, y, z) = {bloch_vector(s)}")
    print(f"RY(pi/3) then P(pi/4)  ->  {bloch_vector_angles(np.pi / 3, np.pi / 4)}")
