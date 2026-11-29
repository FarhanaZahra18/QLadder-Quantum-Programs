"""L9-13 BUGGY (cirq): phase_misses_qubit_0.

The phase loop starts at qubit 1, so only N - 1 qubits sense the field. GHZ still beats the product probe and
all states stay valid, but the Fisher information is (N - 1)^2 instead of N^2, and for N = 1 nothing is sensed.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_13_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
SIM = cirq.Simulator(dtype=np.complex128)


def encode(qs, n, phi):
    return [cirq.rz(phi).on(qs[q]) for q in range(1, n)]          # BUG: q0 gets no phase


def _probe(kind, n, phi, qs):
    if kind == "ghz":
        ops = [cirq.H(qs[0])] + [cirq.CNOT(qs[q], qs[q + 1]) for q in range(n - 1)]
    else:
        ops = [cirq.H(q) for q in qs]
    return ops + encode(qs, n, phi)


def build_circuit(n=4, phi=common.PHI) -> cirq.Circuit:
    qs = cirq.LineQubit.range(n)
    ops = _probe("ghz", n, phi, qs) + [cirq.CNOT(qs[q], qs[q + 1]) for q in reversed(range(n - 1))] + [cirq.H(qs[0])]
    return cirq.Circuit(ops + [cirq.measure(qs[0], key="q0")])


def state(kind, n, phi) -> np.ndarray:
    qs = cirq.LineQubit.range(n)
    return SIM.simulate(cirq.Circuit(_probe(kind, n, phi, qs)), qubit_order=qs).final_state_vector


def readout_probs(kind, n, phi) -> np.ndarray:
    qs = cirq.LineQubit.range(n)
    ops = _probe(kind, n, phi, qs)
    if kind == "ghz":
        ops += [cirq.CNOT(qs[q], qs[q + 1]) for q in reversed(range(n - 1))] + [cirq.H(qs[0])]
    else:
        ops += [cirq.H(q) for q in qs]
    p = np.abs(SIM.simulate(cirq.Circuit(ops), qubit_order=qs).final_state_vector) ** 2
    if kind == "ghz":
        p = p.reshape(2, -1).sum(axis=1)                          # marginal of q0
    return p


def fisher(kind, n, phi=common.PHI):
    return (common.qfi(lambda p: state(kind, n, p), phi), common.cfi(lambda p: readout_probs(kind, n, p), phi))
