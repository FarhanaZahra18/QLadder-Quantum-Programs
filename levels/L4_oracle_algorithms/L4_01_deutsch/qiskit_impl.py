"""L4-01 Deutsch's algorithm (Qiskit).

f: {0,1} -> {0,1} is either CONSTANT (f(0) = f(1)) or BALANCED (f(0) != f(1)).
Classically you must evaluate f twice. Deutsch needs ONE oracle query.
  q0 = input x, q1 = answer qubit y.  Oracle U_f |x>|y> = |x>|y XOR f(x)>
  1. q1 -> |->  (X then H),  q0 -> |+>  (H)
  2. U_f: with y in |->, f(x) is kicked back as a phase (-1)^f(x) on x (L3-01)
  3. H on q0, measure:  0 -> constant,  1 -> balanced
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
        qc.x(x)                     # restore x: the oracle must leave the input unchanged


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


if __name__ == "__main__":
    print(build_circuit("not").draw())
    print("f        | f(0) f(1) | true type | P(q0=1) | Deutsch says")
    for f, (f0, f1) in FUNCTIONS.items():
        kind = "constant" if f0 == f1 else "balanced"
        print(f"{f:8} |  {f0}    {f1}  | {kind:9} | {p_balanced(f):7.2f} | {deutsch(f)}")
    print("oracle table for 'not' (xy -> xy):", oracle_table("not"))
