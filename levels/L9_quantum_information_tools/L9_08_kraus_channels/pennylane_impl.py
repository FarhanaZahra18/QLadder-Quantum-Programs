"""L9-08 Quantum channels with Kraus operators (PennyLane).

Same hand-written Kraus operators as qiskit_impl.py, compared with qml.AmplitudeDamping, qml.PhaseDamping,
qml.DepolarizingChannel and qml.BitFlip on default.mixed, and with a CRY + CNOT dilation on default.qubit.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
NATIVE = {"amplitude_damping": qml.AmplitudeDamping, "phase_damping": qml.PhaseDamping,
          "depolarising": qml.DepolarizingChannel, "bit_flip": qml.BitFlip}
GATES = {"x": qml.PauliX, "h": qml.Hadamard, "s": qml.S}


def kraus_ops(name: str, p: float) -> list:
    if name == "amplitude_damping":
        return [np.array([[1, 0], [0, np.sqrt(1 - p)]]), np.array([[0, np.sqrt(p)], [0, 0]])]
    if name == "phase_damping":
        return [np.array([[1, 0], [0, np.sqrt(1 - p)]]), np.array([[0, 0], [0, np.sqrt(p)]])]
    if name == "depolarising":
        return [np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)]
    if name == "bit_flip":
        return [np.sqrt(1 - p) * I2, np.sqrt(p) * X]
    raise KeyError(name)


def _prepare(inp):
    for op in common.INPUTS[inp]:
        if op[0] in GATES:
            GATES[op[0]](wires=0)
        elif op[0] == "ry":
            qml.RY(op[1], wires=0)
        else:
            qml.RZ(op[1], wires=0)


@qml.qnode(qml.device("default.mixed", wires=1))
def _native(name, p, inp):
    _prepare(inp)
    if name:
        NATIVE[name](p, wires=0)
    return qml.density_matrix(wires=[0])


@qml.qnode(qml.device("default.qubit", wires=2))
def _dilation(g, inp):
    _prepare(inp)
    qml.CRY(common.dilation_angle(g), wires=[0, 1])
    qml.CNOT(wires=[1, 0])
    return qml.density_matrix(wires=[0])


def input_state(inp) -> np.ndarray:
    return np.asarray(_native(None, 0.0, inp))


def apply(name, p, inp) -> np.ndarray:
    return common.apply_kraus(kraus_ops(name, p), input_state(inp))


def native(name, p, inp) -> np.ndarray:
    return np.asarray(_native(name, p, inp))


def dilation(g, inp) -> np.ndarray:
    return np.asarray(_dilation(g, inp))


if __name__ == "__main__":
    for name, p in common.CHANNELS.items():
        ok = all(np.allclose(apply(name, p, i), native(name, p, i)) for i in common.INPUTS)
        print(f"{name} ({p}): complete {np.allclose(common.completeness(kraus_ops(name, p)), I2)}, matches built-in {ok}")
    g = common.CHANNELS["amplitude_damping"]
    print("dilation equals Kraus form:", all(np.allclose(dilation(g, i), apply("amplitude_damping", g, i)) for i in common.INPUTS))
