"""L3-04 BUGGY (qiskit): t_instead_of_tdg.

In the Toffoli construction one T-dagger is written as T. Only PHASES change, so the
truth table on basis inputs is still perfect. Only a unitary (or superposition) check catches it.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l3_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

ALLOWED = {"h", "t", "tdg", "cx"}
NAMES = ["S", "Z", "X", "Y", "CZ", "SWAP", "Toffoli"]


def _toffoli(qc, a, b, c):
    """Standard 15-gate Toffoli: 6 CNOT, 7 T/T-dagger, 2 H (Nielsen & Chuang Fig. 4.9)."""
    qc.h(c); qc.cx(b, c); qc.tdg(c); qc.cx(a, c); qc.t(c); qc.cx(b, c); qc.tdg(c); qc.cx(a, c)
    qc.t(b); qc.t(c); qc.h(c)
    qc.cx(a, b); qc.t(a); qc.t(b); qc.cx(a, b)  # BUG: T instead of T-dagger on b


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
