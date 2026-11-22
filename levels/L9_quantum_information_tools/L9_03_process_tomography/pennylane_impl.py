"""L9-03 Process tomography of one qubit (PennyLane).

Same inputs, bases and reconstruction as qiskit_impl.py; channels on default.mixed with qml.AmplitudeDamping,
qml.DepolarizingChannel and qml.PhaseFlip. PennyLane has no built-in process tomography.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
PREP = {"0": [], "1": ["x"], "+": ["h"], "+i": ["h", "s"]}
dev = qml.device("default.mixed", wires=1)
GATES = {"x": qml.PauliX, "h": qml.Hadamard, "s": qml.S}
NOISE = {"amp": qml.AmplitudeDamping, "depol": qml.DepolarizingChannel, "phase_flip": qml.PhaseFlip}


@qml.qnode(dev)
def _probs(channel, inp, basis):
    for g in PREP[inp]:
        GATES[g](wires=0)
    for op in common.CHANNELS[channel]:
        if op[0] in NOISE:
            NOISE[op[0]](op[1], wires=0)
        elif op[0] == "rx":
            qml.RX(op[1], wires=0)
        else:
            GATES[op[0]](wires=0)
    if basis == "X":
        qml.Hadamard(wires=0)
    elif basis == "Y":
        qml.adjoint(qml.S(wires=0))
        qml.Hadamard(wires=0)
    return qml.probs(wires=0)


def output_probs(channel, inp, basis) -> np.ndarray:
    return np.asarray(_probs(channel, inp, basis))


def output_state(channel, inp) -> np.ndarray:
    return common.state_from_expectations(*(common.expectation(output_probs(channel, inp, b)) for b in common.BASES))


def outputs(channel) -> dict:
    return {inp: output_state(channel, inp) for inp in common.INPUTS}


def process(channel):
    """(Pauli transfer matrix, Choi state)."""
    out = outputs(channel)
    return common.ptm(out), common.choi(out)


if __name__ == "__main__":
    for name in common.CHANNELS:
        r, lam = process(name)
        print(f"{name}: CPTP {common.is_cptp(lam)}, Choi matches Kraus {np.allclose(lam, common.expected_choi(name))}")
