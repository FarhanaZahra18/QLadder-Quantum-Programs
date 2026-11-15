"""L4-01 BUGGY (qiskit): oracle_input_not_restored.

The 'not' oracle forgets its final X, so it maps |x>|y> to |NOT x>|y XOR f(x)>.
Deutsch STILL answers correctly (X on |-> is only a global phase), so the end-to-end test
passes. Only a unit test of the oracle's truth table catches it.
"""
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

FUNCTIONS = {"const0": (0, 0), "const1": (1, 1), "identity": (0, 1), "not": (1, 0)}  # (f(0), f(1))


def oracle(qc: QuantumCircuit, f: str, x: int = 0, y: int = 1):
    if f == "const1":
        qc.x(y)
    elif f == "identity":
        qc.cx(x, y)
    elif f == "not":
        qc.x(x)
        qc.cx(x, y)
        pass                        # BUG: x not restored; oracle changes its own input


def build_circuit(f: str = "not") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.x(1)
    qc.h([0, 1])
    qc.barrier()
    oracle(qc, f)
    qc.barrier()
    qc.h(0)
    return qc


def p_balanced(f: str) -> float:
    """P(q0 = 1): 0 for constant, 1 for balanced."""
    return float(Statevector.from_instruction(build_circuit(f)).probabilities([0])[1])


def deutsch(f: str) -> str:
    return "balanced" if p_balanced(f) > 0.5 else "constant"


def oracle_table(f: str) -> dict[str, str]:
    """Classical check of the oracle alone: input 'xy' -> output 'xy' (qubit-0-first)."""
    table = {}
    for x in (0, 1):
        for y in (0, 1):
            qc = QuantumCircuit(2)
            if x:
                qc.x(0)
            if y:
                qc.x(1)
            oracle(qc, f)
            probs = Statevector.from_instruction(qc).probabilities_dict()
            table[f"{x}{y}"] = max(probs, key=probs.get)[::-1]
    return table
