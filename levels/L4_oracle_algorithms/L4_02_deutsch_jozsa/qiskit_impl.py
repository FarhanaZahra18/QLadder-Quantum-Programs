"""L4-02 Deutsch-Jozsa (Qiskit).

f: {0,1}^n -> {0,1} is promised to be CONSTANT or BALANCED. Classically, in the worst case,
you need 2^(n-1) + 1 queries (5 for n = 3). Deutsch-Jozsa needs ONE.
  q0..q2 inputs, q3 answer qubit.
  1. H on inputs, answer qubit -> |->
  2. oracle U_f  (phase kickback: amplitude of |x> gets (-1)^f(x))
  3. H on inputs again, measure inputs
P(000) = 1 if constant, 0 if balanced. For a parity f(x) = s.x the result is exactly s (see L4-03).
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l4_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
ANS = N


def oracle(qc: QuantumCircuit, name: str):
    if name == "const1":
        qc.x(ANS)
    elif name.startswith("parity_"):
        for i, s in enumerate(name.split("_")[1]):
            if s == "1":
                qc.cx(i, ANS)
    elif name == "x0_xor_x1x2":
        qc.cx(0, ANS)
        qc.ccx(1, 2, ANS)


def build_circuit(name: str = "x0_xor_x1x2") -> QuantumCircuit:
    qc = QuantumCircuit(N + 1)
    qc.x(ANS)
    qc.h(range(N + 1))
    qc.barrier()
    oracle(qc, name)
    qc.barrier()
    qc.h(range(N))                       # final H layer on the inputs
    return qc


def input_distribution(name: str) -> dict[str, float]:
    probs = Statevector.from_instruction(build_circuit(name)).probabilities(list(range(N)))
    out = {}
    for k, p in enumerate(probs):
        if p > 1e-9:
            out[format(k, f"0{N}b")[::-1]] = round(float(p), 6)    # qubit-0-first
    return dict(sorted(out.items()))


def p_zero(name: str) -> float:
    return input_distribution(name).get("0" * N, 0.0)


def classify(name: str) -> str:
    return "constant" if p_zero(name) > 0.5 else "balanced"


def oracle_truth(name: str) -> dict[str, int]:
    """Unit test of the oracle alone: f(x) read from the answer qubit for each basis input."""
    table = {}
    for k in range(2 ** N):
        x = format(k, f"0{N}b")
        qc = QuantumCircuit(N + 1)
        for i, b in enumerate(x):
            if b == "1":
                qc.x(i)
        oracle(qc, name)
        table[x] = int(round(Statevector.from_instruction(qc).probabilities([ANS])[1]))
    return table


if __name__ == "__main__":
    print(build_circuit().draw())
    print("f            | true type | P(000) | says     | input distribution")
    for name in common.FUNCTIONS:
        print(f"{name:12} | {common.kind(name):9} | {p_zero(name):6.2f} | {classify(name):8} | {input_distribution(name)}")
