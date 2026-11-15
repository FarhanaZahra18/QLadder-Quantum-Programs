"""L3-06 Custom unitary (PennyLane).

qml.QubitUnitary(U, wires=[0, 1]) reads U qubit-0-first: no reversing.
!! PennyLane does NOT reject a non-unitary matrix by default
   (unitary_check=True only gives a warning), so we check it ourselves.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def add_custom(U, wires):
    U = common.require_unitary(U)
    qml.QubitUnitary(U, wires=list(wires))


def circuit_matrix(U):
    n = int(np.log2(len(U)))
    return qml.matrix(lambda: add_custom(U, range(n)), wire_order=list(range(n)))()


def probs(U, input_bits: str):
    n = int(np.log2(len(U)))

    @qml.qnode(qml.device("default.qubit", wires=n))
    def circuit():
        for i, b in enumerate(input_bits):
            if b == "1":
                qml.PauliX(wires=i)
        add_custom(U, range(n))
        return qml.probs(wires=list(range(n)))
    return np.asarray(circuit())


if __name__ == "__main__":
    V = np.asarray(common.SQRT_X)
    print("V @ V == X:", np.allclose(V @ V, [[0, 1], [1, 0]]))
    for name, U in (("CV", common.CV), ("iSWAP", common.ISWAP), ("random", common.random_unitary(2))):
        print(f"{name:6} circuit matrix == U: {np.allclose(circuit_matrix(U), U)}")
    for x in ("00", "01", "10", "11"):
        print(f"CV on |{x}>: probabilities {np.round(probs(common.CV, x), 3)}")
    try:
        add_custom(common.NOT_UNITARY, [0])
    except ValueError as e:
        print("non-unitary matrix rejected:", e)
