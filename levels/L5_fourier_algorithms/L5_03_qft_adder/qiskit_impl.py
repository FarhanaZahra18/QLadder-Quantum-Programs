"""L5-03 QFT adder, Draper (Qiskit).

|a>|b>  ->  |a>|a + b mod 8>      a on q0 q1 q2, b on q3 q4 q5 (each register: first qubit = MSB)
  1. QFT on b            (b becomes a PHASE: qubit j of b carries 2 pi b 2^(n-1-j) / 2^n, see L5-02)
  2. add a's phase:      for every bit a_i (weight 2^(n-1-i)) and every b qubit j:
                         controlled-P(2 pi 2^(n-1-i) 2^(n-1-j) / 2^n) from a_i to b_j  (skip multiples of 2 pi)
  3. inverse QFT on b    (the phase is read back as a number)
No carry qubits are needed (compare the Toffoli adder in L3-08). Only 6 of the 9 pairs need a gate.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

N = 3
A = [0, 1, 2]
B = [3, 4, 5]


def qft(qc, q, inverse: bool = False):
    n = len(q)
    if not inverse:
        for j in range(n):
            qc.h(q[j])
            for k in range(j + 1, n):
                qc.cp(2 * np.pi / 2 ** (k - j + 1), q[k], q[j])
        for i in range(n // 2):
            qc.swap(q[i], q[n - 1 - i])
    else:
        for i in range(n // 2):
            qc.swap(q[i], q[n - 1 - i])
        for j in reversed(range(n)):
            for k in reversed(range(j + 1, n)):
                qc.cp(-2 * np.pi / 2 ** (k - j + 1), q[k], q[j])
            qc.h(q[j])


def add_in_fourier_space(qc):
    for i in range(N):
        weight = 2 ** (N - 1 - i)                       # value of bit a_i
        for j in range(N):
            angle = (2 * np.pi * weight * 2 ** (N - 1 - j) / 2 ** N) % (2 * np.pi)
            if not np.isclose(angle, 0):
                qc.cp(angle, A[i], B[j])


def build_circuit(a: int = 3, b: int = 6) -> QuantumCircuit:
    qc = QuantumCircuit(2 * N)
    for i, bit in enumerate(format(a, f"0{N}b") + format(b, f"0{N}b")):
        if bit == "1":
            qc.x(i)
    qc.barrier()
    qft(qc, B)
    add_in_fourier_space(qc)
    qft(qc, B, inverse=True)
    return qc


def output_distribution(qc) -> dict[str, float]:
    probs = Statevector.from_instruction(qc).probabilities_dict()
    return {k[::-1]: round(float(v), 6) for k, v in sorted(probs.items(), key=lambda kv: kv[0][::-1]) if v > 1e-9}


def add(a: int, b: int) -> tuple[int, int]:
    """Returns (a after, b after) for basis inputs."""
    out = max(output_distribution(build_circuit(a, b)).items(), key=lambda kv: kv[1])[0]
    return int(out[:N], 2), int(out[N:], 2)


def add_superposed_a(b: int = 5) -> dict[str, float]:
    """a = (|000> + |001>)/sqrt 2 (0 or 1 at once): output is an entangled mix of b and b+1."""
    qc = QuantumCircuit(2 * N)
    qc.h(A[-1])
    for i, bit in enumerate(format(b, f"0{N}b")):
        if bit == "1":
            qc.x(B[i])
    qft(qc, B)
    add_in_fourier_space(qc)
    qft(qc, B, inverse=True)
    return output_distribution(qc)


if __name__ == "__main__":
    print(build_circuit(3, 6).draw())
    print("a + b mod 8:")
    for a in range(8):
        print("   ", "  ".join(f"{a}+{b}={add(a, b)[1]}" for b in range(8)))
    print("a always unchanged:", all(add(a, b)[0] == a for a in range(8) for b in range(8)))
    print("a = 0 or 1 in superposition, b = 5 -> 'a b':", add_superposed_a(5))
