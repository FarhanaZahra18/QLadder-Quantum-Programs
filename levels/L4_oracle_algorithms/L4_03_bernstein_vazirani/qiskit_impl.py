"""L4-03 Bernstein-Vazirani (Qiskit).

Hidden string s (n bits). The oracle computes f(x) = s.x mod 2 (a parity, as in L4-02).
Classically: n queries (x = 100.., 010.., ...), one bit of s each.  Quantum: ONE query.
  inputs q0..q(n-1), answer qubit q(n)
  H on inputs, answer -> |->, oracle (CNOT from every input i with s_i = 1), H on inputs, measure.
The measurement gives s with certainty. s is written qubit-0-first.
!! Qiskit count keys are little-endian (last qubit first), so they must be reversed.
"""
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def oracle(qc: QuantumCircuit, secret: str):
    n = len(secret)
    for i, b in enumerate(secret):
        if b == "1":
            qc.cx(i, n)


def build_circuit(secret: str = "1101") -> QuantumCircuit:
    n = len(secret)
    qc = QuantumCircuit(QuantumRegister(n + 1, "q"), ClassicalRegister(n, "c"))
    qc.x(n)
    qc.h(range(n + 1))
    qc.barrier()
    oracle(qc, secret)
    qc.barrier()
    qc.h(range(n))
    qc.measure(range(n), range(n))
    return qc


def counts(secret: str, shots: int = 100, seed: int = 42) -> dict[str, int]:
    raw = StatevectorSampler(seed=seed).run([build_circuit(secret)], shots=shots).result()[0].data.c.get_counts()
    return {key[::-1]: v for key, v in raw.items()}       # reverse: Qiskit keys are little-endian


def recover(secret: str, shots: int = 100, seed: int = 42) -> str:
    c = counts(secret, shots, seed)
    return max(c, key=c.get)


def oracle_truth(secret: str) -> dict[str, int]:
    n = len(secret)
    out = {}
    for k in range(2 ** n):
        x = format(k, f"0{n}b")
        qc = QuantumCircuit(n + 1)
        for i, b in enumerate(x):
            if b == "1":
                qc.x(i)
        oracle(qc, secret)
        out[x] = int(round(Statevector.from_instruction(qc).probabilities([n])[1]))
    return out


if __name__ == "__main__":
    print(build_circuit("1101").draw())
    print("secret | counts (100 shots) | recovered | queries: classical vs quantum")
    for s in ("1", "10", "110", "1101", "10011"):
        c = counts(s)
        print(f"{s:6} | {str(c):18} | {recover(s):9} | {len(s)} vs 1")
