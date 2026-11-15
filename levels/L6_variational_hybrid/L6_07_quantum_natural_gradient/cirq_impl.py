"""L6-07 Quantum natural gradient (Cirq). Same metric (from pi-shifted states) and update as qiskit_impl.py."""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
_OPS = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}
H = cirq.PauliSum()
for _c, _label in common.TERMS:
    H += cirq.PauliString({Q[k]: _OPS[ch] for k, ch in enumerate(_label) if ch != "I"}, coefficient=_c)


def ansatz(t) -> cirq.Circuit:
    return cirq.Circuit([cirq.ry(t[0]).on(Q[0]), cirq.ry(t[1]).on(Q[1]), cirq.CNOT(Q[0], Q[1]),
                         cirq.rz(t[2]).on(Q[0]), cirq.rz(t[3]).on(Q[1])])


def state(t) -> np.ndarray:
    return SIM.simulate(ansatz(t), qubit_order=Q).final_state_vector


def energy(t) -> float:
    return float(np.real(SIM.simulate_expectation_values(ansatz(t), observables=[H])[0]))


def metric(t) -> np.ndarray:
    return common.metric_from_states(state, t)


def gradient(t) -> np.ndarray:
    return common.param_shift(energy, t)


def qng_direction(t) -> np.ndarray:
    return np.linalg.solve(metric(t) + common.LAM * np.eye(len(t)), gradient(t))


def run(method: str = "qng", start=common.START):
    direction = qng_direction if method == "qng" else gradient
    return common.descend(energy, direction, start)


if __name__ == "__main__":
    print(ansatz(common.START))
    print("start            | method  | E after steps 0 / 5 / 10 / 20 / 40")
    for start, name in ((common.START, "generic    "), (common.NEAR_SINGULAR, "t0=t1=0.01 ")):
        for method in ("vanilla", "qng"):
            _, h = run(method, start)
            print(f"{name}      | {method:7} | " + " / ".join(f"{h[i]:+.4f}" for i in (0, 5, 10, 20, 40)))
