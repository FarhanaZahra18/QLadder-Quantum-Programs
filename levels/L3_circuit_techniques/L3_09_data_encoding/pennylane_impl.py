"""L3-09 Data encoding: basis, angle, amplitude (PennyLane).

Built-in templates: qml.BasisEmbedding, qml.AngleEmbedding(rotation="Y"),
qml.AmplitudeEmbedding(normalize=True, pad_with=0). Wire 0 is the leftmost bit: no reversing.
!! AngleEmbedding accepts FEWER features than wires without complaint (extra wires stay |0>).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_09_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _state(n, body):
    @qml.qnode(qml.device("default.qubit", wires=n))
    def circuit():
        body()
        return qml.state()
    return np.asarray(circuit())


def basis_state(bits: str):
    n = len(bits)
    return _state(n, lambda: qml.BasisEmbedding([int(b) for b in bits], wires=range(n)))


def angle_state(x, x_max: float = 1.0):
    a = common.angles(x, x_max)
    return _state(len(a), lambda: qml.AngleEmbedding(a, wires=range(len(a)), rotation="Y"))


def amplitude_state(x):
    n = int(np.ceil(np.log2(len(x))))
    return _state(n, lambda: qml.AmplitudeEmbedding(np.asarray(x, dtype=float), wires=range(n),
                                                    normalize=True, pad_with=0.0))


if __name__ == "__main__":
    data = [0.2, 0.5, 0.9]
    print("basis '101'        :", np.round(basis_state("101").real, 3))
    print("angle", data, ":", np.round(angle_state(data).real, 3))
    print("amplitude [1,2,3,4]:", np.round(amplitude_state([1, 2, 3, 4]).real, 3))
    print("amplitude 5 values :", np.round(amplitude_state([1, 2, 3, 4, 5]).real, 3), "(padded to 8)")
