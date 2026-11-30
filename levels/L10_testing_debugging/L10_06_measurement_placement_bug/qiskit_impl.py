"""L10-06 Missing/extra measurement bug (Qiskit).

Bell-basis measurement on AerSimulator with a seed. MEASURED lists the qubits measured at the end; extra=True
adds a mid-circuit measurement of both qubits before the decoder. Counts keys are reversed to q0 first.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

_spec = importlib.util.spec_from_file_location("l10_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
MEASURED = (0, 1)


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


if __name__ == "__main__":
    print(build_circuit().draw())
    print(f"{'Bell state':<10} {'expected':>8}  {'measured as intended':<24} {'extra mid-circuit measurement'}")
    for b in common.BELL:
        print(f"{b:<10} {common.EXPECTED[b]:>8}  {str(dict(sorted(counts(b).items()))):<24} "
              f"{dict(sorted(counts(b, extra=True).items()))}")
