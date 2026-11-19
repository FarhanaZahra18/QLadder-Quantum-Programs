"""L7-06 Transpile to native gates (PennyLane). Same program as qiskit_impl.py.
    1. qml.transforms.decompose  -> RX, RY, RZ, CNOT  (transpile below only accepts 1- and 2-qubit gates)
    2. qml.transforms.transpile  -> insert SWAPs so every CNOT is on a coupled pair. The SWAPs are not undone,
                                    so the compiled circuit equals the program only after relabelling wires
                                    (here q1 <-> q2). equivalent() searches for that relabelling.
    3. qml.transforms.decompose  -> turn those SWAPs into CNOTs
"""
import importlib.util
import itertools
import warnings
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=3)
GATE_SET = common.NATIVE["pennylane"]


def program():
    qml.Hadamard(wires=0)
    qml.Toffoli(wires=[0, 1, 2])
    qml.CNOT(wires=[0, 2])
    qml.RY(0.7, wires=1)
    return qml.state()


ORIGINAL = qml.QNode(program, dev)


def compile_program():
    node = qml.transforms.decompose(ORIGINAL, gate_set=GATE_SET)
    node = qml.transforms.transpile(node, coupling_map=common.COUPLING)
    return qml.transforms.decompose(node, gate_set=GATE_SET)


def _perm_matrix(perm) -> np.ndarray:
    """Matrix that moves the bit on wire k to wire perm[k] (q0 is the leftmost bit)."""
    m = np.zeros((8, 8))
    for i in range(8):
        bits = [(i >> (2 - k)) & 1 for k in range(3)]
        m[int("".join(str(bits[perm[k]]) for k in range(3)), 2), i] = 1
    return m


def equivalent(u_orig, u_comp):
    """Return (before, after) wire relabellings that make the compiled unitary equal the program, or None."""
    for before in itertools.permutations(range(3)):
        for after in itertools.permutations(range(3)):
            m = _perm_matrix(after) @ u_comp @ _perm_matrix(before)
            if np.isclose(abs(np.trace(u_orig.conj().T @ m)) / 8, 1.0):       # equal up to a global phase
                return before, after
    return None


def report(compiled) -> dict:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tape = qml.workflow.construct_tape(compiled)()
        u_orig = qml.matrix(ORIGINAL, wire_order=[0, 1, 2])()
        u_comp = qml.matrix(compiled, wire_order=[0, 1, 2])()
    mapping = equivalent(u_orig, u_comp)
    pairs = [tuple(op.wires.tolist()) for op in tape.operations if len(op.wires) == 2]
    return {"gates": {op.name for op in tape.operations}, "two_qubit_pairs": pairs,
            "equivalent": mapping is not None, "mapping": mapping, "two_qubit_count": len(pairs)}


if __name__ == "__main__":
    print(qml.draw(ORIGINAL)())
    r = report(compile_program())
    print("compiled gates:", sorted(r["gates"]), "| two-qubit gates:", r["two_qubit_count"])
    print("only native gates:", r["gates"] <= GATE_SET)
    print("two-qubit gates on pairs:", sorted(set(r["two_qubit_pairs"])), "| all coupled:", common.coupled(r["two_qubit_pairs"]))
    print("same unitary as the program (up to wire relabelling):", r["equivalent"], "| relabelling:", r["mapping"])
