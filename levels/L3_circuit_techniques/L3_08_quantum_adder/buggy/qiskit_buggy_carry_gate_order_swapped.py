"""L3-08 BUGGY (qiskit): carry_gate_order_swapped.

In the full adder the last Toffoli and CNOT are swapped, so the carry is computed
from the SUM instead of the incoming carry. Wrong only when a and b differ, so
"doubling" tests (x + x) never see it.
"""
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


def half_adder(qc, a, b, carry):
    qc.ccx(a, b, carry)
    qc.cx(a, b)


def full_adder(qc, a, b, cin, cout):
    qc.ccx(a, b, cout)        # cout = a AND b
    qc.cx(a, b)               # b = a XOR b
    qc.cx(b, cin)             # cin = a XOR b XOR cin       -> sum
    qc.ccx(b, cin, cout)      # BUG: gate order swapped; carry now uses the sum, not cin
    qc.cx(a, b)               # restore b


def _prep(bits: str) -> QuantumCircuit:
    qc = QuantumCircuit(len(bits))
    for i, x in enumerate(bits):
        if x == "1":
            qc.x(i)
    return qc


def _run(qc) -> str:
    probs = Statevector.from_instruction(qc).probabilities_dict()
    return max(probs, key=probs.get)[::-1]          # qubit-0-first


def half(a: int, b: int) -> tuple[int, int]:
    qc = _prep(f"{a}{b}0")
    half_adder(qc, 0, 1, 2)
    out = _run(qc)
    return int(out[1]), int(out[2])                 # (sum, carry)


def full(a: int, b: int, cin: int) -> tuple[int, int]:
    qc = _prep(f"{a}{b}{cin}0")
    full_adder(qc, 0, 1, 2, 3)
    out = _run(qc)
    return int(out[2]), int(out[3])                 # (sum, carry out)


def build_circuit(x: int = 3, y: int = 1) -> QuantumCircuit:
    qc = _prep(f"{x & 1}{x >> 1}{y & 1}{y >> 1}00")
    qc.barrier()
    half_adder(qc, 0, 2, 4)                          # bit 0: s0 -> q2, carry -> q4
    full_adder(qc, 1, 3, 4, 5)                       # bit 1: s1 -> q4, carry -> q5
    return qc


def add2_bits(x: int, y: int) -> str:
    return _run(build_circuit(x, y))


def add2(x: int, y: int) -> int:
    out = add2_bits(x, y)
    return int(out[2]) + 2 * int(out[4]) + 4 * int(out[5])


def a_restored(x: int, y: int) -> bool:
    out = add2_bits(x, y)
    return int(out[0]) + 2 * int(out[1]) == x
