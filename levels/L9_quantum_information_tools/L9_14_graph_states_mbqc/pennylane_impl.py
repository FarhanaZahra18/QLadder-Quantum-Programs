"""L9-14 Graph states and MBQC (PennyLane).

Same graph states (qml.Hadamard, qml.CZ) and MBQC chain as qiskit_impl.py on default.qubit; stabilizers via
qml.expval of Pauli words, branches via qml.state and projection.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_14_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=common.N)


def _graph(edges):
    for q in range(common.N):
        qml.Hadamard(wires=q)
    for a, b in edges:
        qml.CZ(wires=[a, b])


@qml.qnode(dev)
def _stabilizers(name):
    _graph(common.GRAPHS[name])
    return [qml.expval(qml.pauli.string_to_pauli_word(l)) for l in common.stabilizer_labels(common.GRAPHS[name])]


@qml.qnode(dev)
def _graph_state(name):
    _graph(common.GRAPHS[name])
    return qml.state()


def stabilizer_values(name) -> list:
    return [float(v) for v in _stabilizers(name)]


def graph_state(name) -> np.ndarray:
    return np.asarray(_graph_state(name))


def adapted_angles(angles, branch):
    t1, t2, t3 = angles
    m1, m2, _ = branch
    return t1, (-1) ** m1 * t2, (-1) ** m2 * t3


@qml.qnode(dev)
def _chain(angles, branch, inp):
    for op in common.INPUTS[inp]:
        if op[0] == "h":
            qml.Hadamard(wires=0)
        elif op[0] == "ry":
            qml.RY(op[1], wires=0)
        else:
            qml.RZ(op[1], wires=0)
    for q in (1, 2, 3):
        qml.Hadamard(wires=q)
    for q in range(common.N - 1):
        qml.CZ(wires=[q, q + 1])
    for q, t in enumerate(adapted_angles(angles, branch)):
        qml.RZ(t, wires=q)
        qml.Hadamard(wires=q)
    return qml.state()


def correct(out, branch):
    m1, m2, m3 = branch
    x, z = np.array([[0, 1], [1, 0]]), np.diag([1, -1])
    if m2:
        out = z @ out
    if m1 ^ m3:
        out = x @ out
    return out


def run_branch(angles, branch, inp):
    p, out = common.branch_output(np.asarray(_chain(tuple(angles), branch, inp)), branch)
    return p, correct(out, branch)


def mbqc_fidelities(angles, inp) -> dict:
    target = common.target_unitary(angles) @ common.input_vector(inp)
    return {b: common.state_fidelity(run_branch(angles, b, inp)[1], target) for b in common.BRANCHES}


if __name__ == "__main__":
    for name in common.GRAPHS:
        print(f"{name:<5} graph: all stabilizers +1: {np.allclose(stabilizer_values(name), 1)}")
    for angles in common.ANGLE_SETS:
        print(f"angles {np.round(angles, 3)}: worst MBQC fidelity {min(mbqc_fidelities(angles, 'generic').values()):.6f}")
