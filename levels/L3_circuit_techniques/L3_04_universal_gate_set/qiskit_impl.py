"""L3-04 Universal gate set (Qiskit).

{H, T, T-dagger, CNOT} is UNIVERSAL: any circuit can be built from it.
  Part 1, exact: S, Z, X, Y, CZ, SWAP and Toffoli built from these four gates only,
          checked against the built-in gate (equal up to global phase).
  Part 2, approximate: Rz(0.4) is NOT exactly reachable; the best {H, T} word
          gets closer as it gets longer (see common.py).
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l3_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

ALLOWED = {"h", "t", "tdg", "cx"}
NAMES = ["S", "Z", "X", "Y", "CZ", "SWAP", "Toffoli"]


def _toffoli(qc, a, b, c):
    """Standard 15-gate Toffoli: 6 CNOT, 7 T/T-dagger, 2 H (Nielsen & Chuang Fig. 4.9)."""
    qc.h(c); qc.cx(b, c); qc.tdg(c); qc.cx(a, c); qc.t(c); qc.cx(b, c); qc.tdg(c); qc.cx(a, c)
    qc.t(b); qc.t(c); qc.h(c)
    qc.cx(a, b); qc.t(a); qc.tdg(b); qc.cx(a, b)


def construct(name: str) -> QuantumCircuit:
    n = {"CZ": 2, "SWAP": 2, "Toffoli": 3}.get(name, 1)
    qc = QuantumCircuit(n)
    if name == "S":
        qc.t(0); qc.t(0)                                   # S = T^2
    elif name == "Z":
        for _ in range(4):
            qc.t(0)                                        # Z = T^4
    elif name == "X":
        qc.h(0); [qc.t(0) for _ in range(4)]; qc.h(0)      # X = H Z H
    elif name == "Y":
        qc.tdg(0); qc.tdg(0)                               # Y = S X S-dagger (applied right to left)
        qc.h(0); [qc.t(0) for _ in range(4)]; qc.h(0)
        qc.t(0); qc.t(0)
    elif name == "CZ":
        qc.h(1); qc.cx(0, 1); qc.h(1)                      # CZ = (I x H) CNOT (I x H)
    elif name == "SWAP":
        qc.cx(0, 1); qc.cx(1, 0); qc.cx(0, 1)              # 3 CNOTs
    elif name == "Toffoli":
        _toffoli(qc, 0, 1, 2)
    return qc


def builtin(name: str) -> QuantumCircuit:
    n = {"CZ": 2, "SWAP": 2, "Toffoli": 3}.get(name, 1)
    qc = QuantumCircuit(n)
    {"S": lambda: qc.s(0), "Z": lambda: qc.z(0), "X": lambda: qc.x(0), "Y": lambda: qc.y(0),
     "CZ": lambda: qc.cz(0, 1), "SWAP": lambda: qc.swap(0, 1), "Toffoli": lambda: qc.ccx(0, 1, 2)}[name]()
    return qc


def _pair(name):
    return Operator(construct(name)).data, Operator(builtin(name)).data


def error(name: str) -> float:
    return common.distance(*_pair(name))


def classical_match(name: str) -> bool:
    """Same truth table on basis inputs (what a classical test would check)."""
    return common.same_classical_action(*_pair(name))


def gates_used(name: str) -> set[str]:
    return set(construct(name).count_ops())


def t_count(name: str) -> int:
    ops = construct(name).count_ops()
    return ops.get("t", 0) + ops.get("tdg", 0)


def build_circuit() -> QuantumCircuit:
    return construct("Toffoli")


if __name__ == "__main__":
    print(build_circuit().draw())
    print("gate    | gates used          | T-count | error vs built-in")
    for g in NAMES:
        print(f"{g:7} | {','.join(sorted(gates_used(g))):19} | {t_count(g):7} | {error(g):.1e}")
    print("\nApproximating Rz(0.4) with {H, T} words:")
    for L in (5, 10, 15, 20):
        word, err = common.best_ht_word(common.rz(0.4), L)
        print(f"  length <= {L:2}: error {err:.4f}  best word {word}")
