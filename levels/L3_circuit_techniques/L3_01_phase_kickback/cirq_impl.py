"""L3-01 Phase kickback (Cirq).

CNOT on control |+>, target |->: control becomes |->, target unchanged.
Controlled-P(phi) = cirq.CZPowGate(exponent=phi/pi) on target |1>: the phase lands on the control.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)
TARGET_PREP = {"0": [], "1": [cirq.X], "+": [cirq.H], "-": [cirq.X, cirq.H]}


def build_circuit(target: str = "-") -> cirq.Circuit:
    return cirq.Circuit(cirq.H(Q[0]), *[g(Q[1]) for g in TARGET_PREP[target]], cirq.I(Q[1]), cirq.CNOT(*Q))


def _sv(c: cirq.Circuit) -> np.ndarray:
    return cirq.Simulator().simulate(c, qubit_order=Q).final_state_vector


def _p_control_1(sv: np.ndarray) -> float:
    return float(np.sum(np.abs(sv[2:]) ** 2))  # qubit-0-first: |10>, |11>


def cnot_state(target: str) -> np.ndarray:
    return _sv(build_circuit(target))


def control_flipped(target: str) -> float:
    return _p_control_1(_sv(build_circuit(target) + cirq.H(Q[0])))


def phase_kick(phi: float) -> float:
    c = cirq.Circuit(cirq.H(Q[0]), cirq.X(Q[1]), cirq.CZPowGate(exponent=phi / np.pi)(*Q), cirq.H(Q[0]))
    return _p_control_1(_sv(c))


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit("-"))
    for t in TARGET_PREP:
        print(f"target |{t}>:  control flipped to |-> with probability {control_flipped(t):.2f}")
    print("state after CNOT with target |->:", cnot_state("-"), " = |->|->")
    for phi in (0, np.pi / 2, np.pi):
        print(f"controlled-P({phi:.2f}) on |1>: control reads 1 after H with P = {phase_kick(phi):.2f}")
