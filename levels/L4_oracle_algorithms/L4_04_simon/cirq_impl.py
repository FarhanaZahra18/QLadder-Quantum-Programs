"""L4-04 Simon's algorithm (Cirq). Qubits 0..n-1 inputs, n..2n-1 outputs.
Same oracle and classical post-processing as qiskit_impl.py.
"""
import cirq
import numpy as np


def oracle(secret: str, q):
    n = len(secret)
    ops = [cirq.CNOT(q[i], q[n + i]) for i in range(n)]
    if "1" in secret:
        j = secret.index("1")
        ops += [cirq.CNOT(q[j], q[n + i]) for i, b in enumerate(secret) if b == "1"]
    return ops


def build_circuit(secret: str = "110") -> cirq.Circuit:
    n = len(secret)
    q = cirq.LineQubit.range(2 * n)
    return cirq.Circuit(cirq.H.on_each(*q[:n]), *oracle(secret, q), cirq.H.on_each(*q[:n]),
                        cirq.measure(*q[:n], key="y"))


def sample_ys(secret: str, shots: int = 20, seed: int = 42) -> list[str]:
    rows = cirq.Simulator(seed=seed).run(build_circuit(secret), repetitions=shots).measurements["y"]
    return sorted({"".join(str(int(b)) for b in r) for r in rows})


def dot2(a: str, b: str) -> int:
    return sum(int(x) * int(y) for x, y in zip(a, b)) % 2


def find_secret(ys: list[str], n: int) -> str:
    candidates = [format(k, f"0{n}b") for k in range(1, 2 ** n)]
    ok = [s for s in candidates if all(dot2(y, s) == 0 for y in ys)]
    return ok[0] if len(ok) == 1 else ("0" * n if not ok else "?")


def simon(secret: str, shots: int = 20, seed: int = 42) -> str:
    return find_secret(sample_ys(secret, shots, seed), len(secret))


def oracle_table(secret: str) -> dict[str, str]:
    n = len(secret)
    q = cirq.LineQubit.range(2 * n)
    out = {}
    for k in range(2 ** n):
        x = format(k, f"0{n}b")
        prep = [cirq.X(q[i]) for i, b in enumerate(x) if b == "1"]
        circuit = cirq.Circuit(*prep, *oracle(secret, q), cirq.I.on_each(*q))
        sv = cirq.Simulator().simulate(circuit, qubit_order=q).final_state_vector
        out[x] = format(int(np.argmax(np.abs(sv))), f"0{2 * n}b")[n:]
    return out


if __name__ == "__main__":
    print(build_circuit())
    print("f for s = 110:", oracle_table("110"))
    print("secret | measured y's (20 shots) | recovered")
    for s in ("110", "101", "011", "111", "100", "000"):
        print(f"{s:6} | {str(sample_ys(s)):23} | {simon(s)}")
