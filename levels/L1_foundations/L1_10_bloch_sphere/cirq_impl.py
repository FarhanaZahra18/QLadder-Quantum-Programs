"""L1-10 Bloch sphere (Cirq).

Bloch vector = (<X>, <Y>, <Z>). Cirq has a helper: cirq.bloch_vector_from_state_vector.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)
PREP = {"0": [], "1": [cirq.X], "+": [cirq.H], "-": [cirq.X, cirq.H],
        "+i": [cirq.H, cirq.S], "-i": [cirq.H, cirq.S**-1]}


def build_circuit(state: str = "+i") -> cirq.Circuit:
    return cirq.Circuit(*[g(Q) for g in PREP[state]], cirq.I(Q))


def _bloch(circuit: cirq.Circuit) -> np.ndarray:
    sv = cirq.Simulator().simulate(circuit).final_state_vector
    return np.asarray(cirq.bloch_vector_from_state_vector(sv, index=0), dtype=float)


def bloch_vector(state: str) -> np.ndarray:
    return _bloch(build_circuit(state))


def bloch_vector_angles(theta: float, phi: float) -> np.ndarray:
    return _bloch(cirq.Circuit(cirq.ry(theta)(Q), cirq.ZPowGate(exponent=phi / np.pi)(Q)))


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for s in PREP:
        print(f"|{s:>2}>  ->  (x, y, z) = {bloch_vector(s)}")
    print(f"RY(pi/3) then P(pi/4)  ->  {bloch_vector_angles(np.pi / 3, np.pi / 4)}")
