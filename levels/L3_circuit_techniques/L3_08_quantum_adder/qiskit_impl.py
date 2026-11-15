"""L3-08 Quantum half / full adder (Qiskit).

Reversible addition with Toffoli (AND) and CNOT (XOR). Qubit-0-first layouts:
  Half adder  [a, b, carry]         : carry ^= a AND b;  b <- a XOR b (sum)
  Full adder  [a, b, cin, cout]     : cout = majority(a, b, cin);  cin <- a XOR b XOR cin (sum);
                                      a and b restored
  2-bit adder [a0, a1, b0, b1, c1, c2] : half adder on bit 0, full adder on bit 1
                                      sum bits: s0 = b0, s1 = c1, s2 = c2  (a0 + 2*a1) + (b0 + 2*b1)
Classical logic, but on qubits: the same circuit adds superpositions of numbers (L4 arithmetic oracles).
"""
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


def half_adder(qc, a, b, carry):
    qc.ccx(a, b, carry)
    qc.cx(a, b)


def full_adder(qc, a, b, cin, cout):
    qc.ccx(a, b, cout)        # cout = a AND b
    qc.cx(a, b)               # b = a XOR b
    qc.ccx(b, cin, cout)      # cout ^= (a XOR b) AND cin  -> majority
    qc.cx(b, cin)             # cin = a XOR b XOR cin       -> sum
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


if __name__ == "__main__":
    print(build_circuit().draw())
    print("Half adder  a b -> sum carry:", {f"{a}{b}": half(a, b) for a in (0, 1) for b in (0, 1)})
    print("Full adder  a b cin -> sum cout:")
    for a in (0, 1):
        print("   ", {f"{a}{b}{c}": full(a, b, c) for b in (0, 1) for c in (0, 1)})
    print("2-bit adder x + y:")
    for x in range(4):
        print("   ", "  ".join(f"{x}+{y}={add2(x, y)}" for y in range(4)))
