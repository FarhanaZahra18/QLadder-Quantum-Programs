"""L4-07 BUGGY (qiskit): reflection_about_uniform_state.

The diffusion is copied from Grover: it reflects about the UNIFORM state (H layers)
instead of about A|0>. When A happens to make the uniform state, this is exactly right,
so tests that only use uniform A pass.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l4_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _ccz(qc):
    qc.h(2)
    qc.ccx(0, 1, 2)
    qc.h(2)


def prepare(qc, angles):                    # A
    for i, t in enumerate(angles):
        qc.ry(t, i)


def unprepare(qc, angles):                  # A-dagger
    for i, t in enumerate(angles):
        qc.ry(-t, i)


def mark(qc, good):                         # flip the sign of every good state
    for w in good:
        zeros = [i for i, b in enumerate(w) if b == "0"]
        if zeros:
            qc.x(zeros)
        _ccz(qc)
        if zeros:
            qc.x(zeros)


def reflect_about_start(qc, angles):        # A . (reflect about |000>) . A-dagger
    qc.h(range(3))                          # BUG: Grover's H instead of A-dagger
    qc.x(range(3))
    _ccz(qc)
    qc.x(range(3))
    qc.h(range(3))                          # BUG: Grover's H instead of A


def build_circuit(angles=common.SKEWED, good=("111",), k: int = 1) -> QuantumCircuit:
    qc = QuantumCircuit(3)
    prepare(qc, angles)
    for _ in range(k):
        qc.barrier()
        mark(qc, good)
        reflect_about_start(qc, angles)
    return qc


def p_good(angles, good, k: int) -> float:
    probs = Statevector.from_instruction(build_circuit(angles, good, k)).reverse_qargs().probabilities()
    return float(sum(probs[int(w, 2)] for w in good))
