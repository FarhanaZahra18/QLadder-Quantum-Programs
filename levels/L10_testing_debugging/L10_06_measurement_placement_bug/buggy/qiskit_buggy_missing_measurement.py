"""L10-06 BUGGY (qiskit): missing_measurement.

Only q0 is measured at the end. The bit for q1 is never written and reads as 0, so Phi+ and Phi- (q1 = 0 after
decoding) still come out right, and every run is still deterministic; Psi+ and Psi- are read with q1 = 0.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

_spec = importlib.util.spec_from_file_location("l10_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
MEASURED = (0,)                                                    # BUG: q1 is never measured


def build_circuit(bell="psi_minus", extra=False) -> QuantumCircuit:
    qc = QuantumCircuit(2, 2)
    for op in common.BELL[bell]:
        getattr(qc, op[0])(*op[1:])
    if extra:
        qc.measure([0, 1], [0, 1])                                # mid-circuit: collapses the Bell state
    qc.barrier()
    qc.cx(0, 1)
    qc.h(0)
    for q in MEASURED:
        qc.measure(q, q)
    return qc


def counts(bell, extra=False, shots=common.SHOTS, seed=common.SEED) -> dict:
    raw = AerSimulator(seed_simulator=seed).run(build_circuit(bell, extra), shots=shots).result().get_counts()
    return {common.pad(k[::-1]): v for k, v in raw.items()}       # Qiskit keys are c1 c0
