"""L4-07 Amplitude amplification (Qiskit).

Grover generalised: start from ANY state A|0>, where good outcomes have small probability a.
One round  Q = (reflect about A|0>) . (flip the sign of good states)
  reflect about A|0>  =  A . (reflect about |000>) . A-dagger
After k rounds P(good) = sin^2((2k+1) theta_a), theta_a = asin(sqrt(a)): about 1/sqrt(a) rounds
instead of about 1/a repeats of A. Here A = RY(t0), RY(t1), RY(t2) (non-uniform).
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l4_07_common", Path(__file__).parent / "common.py")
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
    unprepare(qc, angles)
    qc.x(range(3))
    _ccz(qc)
    qc.x(range(3))
    prepare(qc, angles)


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


if __name__ == "__main__":
    print(build_circuit().draw())
    for angles, label in ((common.SKEWED, "skewed A"), (common.UNIFORM, "uniform A (= Grover)")):
        for good in common.GOOD_SETS:
            k_best = common.optimal_k(angles, good)
            ps = [round(p_good(angles, good, k), 3) for k in range(k_best + 2)]
            print(f"{label:20} good={good}: a = {common.a_good(angles, good):.4f}, best k = {k_best}, "
                  f"P(good) for k = 0..{k_best + 1}: {ps}")
