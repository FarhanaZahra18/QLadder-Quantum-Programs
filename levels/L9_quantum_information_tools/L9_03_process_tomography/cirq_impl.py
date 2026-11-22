"""L9-03 Process tomography of one qubit (Cirq).

Same inputs, bases and reconstruction as qiskit_impl.py; channels with cirq.amplitude_damp, cirq.depolarize and
cirq.phase_flip on cirq.DensityMatrixSimulator.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
PREP = {"0": [], "1": ["x"], "+": ["h"], "+i": ["h", "s"]}
Q = cirq.LineQubit(0)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)
GATES = {"x": cirq.X, "h": cirq.H, "s": cirq.S}
NOISE = {"amp": cirq.amplitude_damp, "depol": cirq.depolarize, "phase_flip": cirq.phase_flip}


def output_probs(channel, inp, basis) -> np.ndarray:
    ops = [GATES[g](Q) for g in PREP[inp]]
    for op in common.CHANNELS[channel]:
        if op[0] in NOISE:
            ops.append(NOISE[op[0]](op[1]).on(Q))
        elif op[0] == "rx":
            ops.append(cirq.rx(op[1]).on(Q))
        else:
            ops.append(GATES[op[0]](Q))
    if basis == "X":
        ops.append(cirq.H(Q))
    elif basis == "Y":
        ops += [cirq.S(Q) ** -1, cirq.H(Q)]
    rho = SIM.simulate(cirq.Circuit(ops), qubit_order=[Q]).final_density_matrix
    return np.real(np.diag(rho))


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
