"""BUGGY VARIANT of L3-01 (Cirq).

Bug: the target meant to be |-> is prepared as |+> (the X before H is missing).
|+> is also an eigenstate of X, but with eigenvalue +1, so NO phase is kicked back: the control stays |+>.
No error, no crash: the kickback silently doesn't happen.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)
TARGET_PREP = {"0": [], "1": [cirq.X], "+": [cirq.H], "-": [cirq.H]}  # BUG: forgot X; this makes |+>, not |->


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

