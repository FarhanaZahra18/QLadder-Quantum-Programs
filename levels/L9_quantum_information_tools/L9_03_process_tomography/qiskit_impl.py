"""L9-03 Process tomography of one qubit (Qiskit).

Prepare each input, apply the channel (gates and Kraus noise on a DensityMatrix), rotate to X, Y or Z and read
the outcome probabilities; rebuild the outputs, then the Pauli transfer matrix and Choi state (common).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l9_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
PREP = {"0": [], "1": ["x"], "+": ["h"], "+i": ["h", "s"]}


def build_circuit(channel="rx_damped", inp="+i", basis="Y") -> QuantumCircuit:
    qc = QuantumCircuit(1)
    for g in PREP[inp]:
        getattr(qc, g)(0)
    for op in common.CHANNELS[channel]:
        if op[0] in ("h", "s"):
            getattr(qc, op[0])(0)
        elif op[0] == "rx":
            qc.rx(op[1], 0)
    if basis == "X":
        qc.h(0)
    elif basis == "Y":
        qc.sdg(0)
        qc.h(0)
    return qc


def output_probs(channel, inp, basis) -> np.ndarray:
    rho = DensityMatrix.from_label("0")
    qc = QuantumCircuit(1)
    for g in PREP[inp]:
        getattr(qc, g)(0)
    rho = rho.evolve(qc)
    for op in common.CHANNELS[channel]:
        if op[0] in ("amp", "depol", "phase_flip"):
            rho = rho.evolve(Kraus(common.kraus(op)))
        else:
            g = QuantumCircuit(1)
            getattr(g, op[0])(*op[1:], 0)
            rho = rho.evolve(g)
    rot = QuantumCircuit(1)
    if basis == "X":
        rot.h(0)
    elif basis == "Y":
        rot.sdg(0)
        rot.h(0)
    return rho.evolve(rot).probabilities()


def output_state(channel, inp) -> np.ndarray:
    return common.state_from_expectations(*(common.expectation(output_probs(channel, inp, b)) for b in common.BASES))


def outputs(channel) -> dict:
    return {inp: output_state(channel, inp) for inp in common.INPUTS}


def process(channel):
    """(Pauli transfer matrix, Choi state)."""
    out = outputs(channel)
    return common.ptm(out), common.choi(out)


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for name in common.CHANNELS:
        r, lam = process(name)
        line = f"{name}: CPTP {common.is_cptp(lam)}"
        if name in common.TARGETS:
            op = next(o for o in common.CHANNELS[name] if o[0] == common.TARGETS[name])
            label = op[0].upper() + (f"({op[1]})" if len(op) > 1 else "")
            line += f", process fidelity with {label} {common.process_fidelity(lam, common.unitary(*op)):.4f}"
        print(line)
        print("  Pauli transfer matrix (rows I X Y Z):")
        print("  " + str(r).replace("\n", "\n  "))
