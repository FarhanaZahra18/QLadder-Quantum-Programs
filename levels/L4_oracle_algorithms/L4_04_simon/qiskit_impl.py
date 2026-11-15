"""L4-04 Simon's algorithm (Qiskit).

Promise: f(x) = f(x XOR s) for a hidden s (f is 2-to-1), or s = 000 (f is 1-to-1).
Classically ~2^(n/2) queries are needed. Simon: about n quantum runs + classical algebra.
  inputs q0..q(n-1), outputs q(n)..q(2n-1)
  H on inputs -> oracle |x>|0> -> |x>|f(x)> -> H on inputs -> measure inputs: a random y with y.s = 0 (mod 2)
CLASSICAL POST-PROCESSING: collect several y's, then find the non-zero s with y.s = 0 (mod 2) for all of
them (brute force over 2^n candidates here; Gaussian elimination in general). If none: s = 000.
Oracle: copy x into the outputs, then XOR x_j into every output i with s_i = 1 (j = first 1 in s).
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
    return sum(int(x) * int(y) for x, y in zip(a, b)) % 2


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


if __name__ == "__main__":
    print(build_circuit().draw())
    print("f for s = 110:", oracle_table("110"))
    print("secret | measured y's (20 shots) | recovered")
    for s in ("110", "101", "011", "111", "100", "000"):
        print(f"{s:6} | {str(sample_ys(s)):23} | {simon(s)}")
