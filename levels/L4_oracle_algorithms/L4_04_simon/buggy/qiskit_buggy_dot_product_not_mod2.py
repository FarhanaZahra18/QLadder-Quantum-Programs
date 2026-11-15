"""L4-04 BUGGY (qiskit): dot_product_not_mod2.

The classical solver forgets "mod 2", so y.s = 2 counts as non-zero and the true s is rejected.
The quantum part is correct. Secrets with a single 1 (100, 010, 001) never give y.s = 2 and hide it.
"""
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def oracle(qc: QuantumCircuit, secret: str):
    n = len(secret)
    for i in range(n):
        qc.cx(i, n + i)                      # copy x
    if "1" in secret:
        j = secret.index("1")
        for i, b in enumerate(secret):
            if b == "1":
                qc.cx(j, n + i)              # makes f(x) = f(x XOR s)


def build_circuit(secret: str = "110") -> QuantumCircuit:
    n = len(secret)
    qc = QuantumCircuit(QuantumRegister(2 * n, "q"), ClassicalRegister(n, "c"))
    qc.h(range(n))
    qc.barrier()
    oracle(qc, secret)
    qc.barrier()
    qc.h(range(n))
    qc.measure(range(n), range(n))
    return qc


def sample_ys(secret: str, shots: int = 20, seed: int = 42) -> list[str]:
    raw = StatevectorSampler(seed=seed).run([build_circuit(secret)], shots=shots).result()[0].data.c.get_counts()
    return sorted(k[::-1] for k in raw)       # qubit-0-first


def dot2(a: str, b: str) -> int:
    return sum(int(x) * int(y) for x, y in zip(a, b))      # BUG: '% 2' missing; 1+1 should be 0 in GF(2)


def find_secret(ys: list[str], n: int) -> str:
    candidates = [format(k, f"0{n}b") for k in range(1, 2 ** n)]
    ok = [s for s in candidates if all(dot2(y, s) == 0 for y in ys)]
    return ok[0] if len(ok) == 1 else ("0" * n if not ok else "?")   # "?" = need more samples


def simon(secret: str, shots: int = 20, seed: int = 42) -> str:
    return find_secret(sample_ys(secret, shots, seed), len(secret))


def oracle_table(secret: str) -> dict[str, str]:
    n = len(secret)
    out = {}
    for k in range(2 ** n):
        x = format(k, f"0{n}b")
        qc = QuantumCircuit(2 * n)
        for i, b in enumerate(x):
            if b == "1":
                qc.x(i)
        oracle(qc, secret)
        probs = Statevector.from_instruction(qc).probabilities_dict()
        out[x] = max(probs, key=probs.get)[::-1][n:]
    return out
