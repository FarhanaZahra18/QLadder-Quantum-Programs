"""L4-03 BUGGY (qiskit): secret_reversed.

The measured bits are read in the wrong order, so the secret comes out REVERSED.
Palindromic secrets (1, 101, 0110, 11011, 111) hide it.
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
    return dict(raw)                                      # BUG: keys not reversed (Qiskit is little-endian)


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
