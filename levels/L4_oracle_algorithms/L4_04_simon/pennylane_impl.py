"""L4-04 Simon's algorithm (PennyLane). Wires 0..n-1 inputs, n..2n-1 outputs.
Same oracle and classical post-processing as qiskit_impl.py.
"""
import numpy as np
import pennylane as qml


def oracle(secret: str):
    n = len(secret)
    for i in range(n):
        qml.CNOT(wires=[i, n + i])
    if "1" in secret:
        j = secret.index("1")
        for i, b in enumerate(secret):
            if b == "1":
                qml.CNOT(wires=[j, n + i])


def sample_ys(secret: str, shots: int = 20, seed: int = 42) -> list[str]:
    n = len(secret)

    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=2 * n, seed=seed))
    def circuit():
        for w in range(n):
            qml.Hadamard(wires=w)
        oracle(secret)
        for w in range(n):
            qml.Hadamard(wires=w)
        return qml.sample(wires=list(range(n)))

    rows = np.asarray(circuit()).astype(int).reshape(shots, n)
    return sorted({"".join(str(b) for b in r) for r in rows})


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

    @qml.qnode(qml.device("default.qubit", wires=2 * n))
    def node(bits):
        qml.BasisState(np.array(bits + [0] * n), wires=range(2 * n))
        oracle(secret)
        return qml.probs(wires=list(range(n, 2 * n)))

    return {format(k, f"0{n}b"): format(int(np.argmax(node([int(c) for c in format(k, f"0{n}b")]))), f"0{n}b")
            for k in range(2 ** n)}


if __name__ == "__main__":
    print("f for s = 110:", oracle_table("110"))
    print("secret | measured y's (20 shots) | recovered")
    for s in ("110", "101", "011", "111", "100", "000"):
        print(f"{s:6} | {str(sample_ys(s)):23} | {simon(s)}")
