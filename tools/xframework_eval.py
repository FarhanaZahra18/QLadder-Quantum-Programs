"""Cross-framework consistency check for QLadder.

For every program whose Qiskit and Cirq implementations both expose
build_circuit(), the two circuits are simulated without final measurements and
their state vectors are compared in qubit-0-first order:
fidelity = |<psi_qiskit|psi_cirq>|^2 (1 = identical up to global phase).
Free parameters are bound to the same values in both frameworks.

Usage:  python tools/xframework_eval.py      -> results/xframework_eval.csv
"""
import csv
import re
import sys
import warnings
from pathlib import Path

import cirq
import numpy as np
from qiskit.quantum_info import Statevector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oracle_eval import ROOT, bind, load, unitary_part  # noqa: E402

warnings.filterwarnings("ignore")


def cirq_state(c: cirq.Circuit, n: int) -> np.ndarray | None:
    if cirq.is_parameterized(c):
        c = cirq.resolve_parameters(c, {s.name: 0.3 + (sum(map(ord, s.name)) % 97) / 37
                                        for s in cirq.parameter_symbols(c)})
    c = cirq.drop_terminal_measurements(c)
    if any(cirq.is_measurement(op) for op in c.all_operations()):
        return None
    qubits = sorted(c.all_qubits())
    if all(isinstance(q, cirq.LineQubit) for q in qubits):
        qubits = cirq.LineQubit.range(max([q.x for q in qubits] + [n - 1]) + 1)
    return cirq.final_state_vector(c, qubit_order=qubits, dtype=np.complex128)


def main():
    rows = []
    for d in sorted(ROOT.glob("levels/L*_*/L*_*"),
                    key=lambda p: tuple(int(x) for x in re.match(r"L(\d+)_(\d+)", p.name).groups())):
        if not (d / "cirq_impl.py").exists():
            continue
        m = re.match(r"L(\d+)_(\d+)", d.name)
        pid = f"L{int(m[1])}-{m[2]}"
        try:
            cq = load(d / "cirq_impl.py")
            if not hasattr(cq, "build_circuit"):
                continue
            qk = unitary_part(bind(load(d / "qiskit_impl.py").build_circuit()))
            if qk is None:
                rows.append({"id": pid, "status": "mid-circuit"}); continue
            sq = Statevector(qk).reverse_qargs().data          # -> qubit-0-first
            sc = cirq_state(cq.build_circuit(), qk.num_qubits)
            if sc is None:
                rows.append({"id": pid, "status": "mid-circuit"}); continue
            if len(sc) != len(sq):
                rows.append({"id": pid, "status": "size-mismatch", "qubits": qk.num_qubits}); continue
            rows.append({"id": pid, "status": "ok", "qubits": qk.num_qubits,
                         "fidelity": f"{abs(np.vdot(sq, sc)) ** 2:.12f}"})
        except Exception as e:
            rows.append({"id": pid, "status": "skip", "error": f"{type(e).__name__}: {e}"[:80]})
    (ROOT / "results").mkdir(exist_ok=True)
    with open(ROOT / "results" / "xframework_eval.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "status", "qubits", "fidelity", "error"])
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} programs -> results/xframework_eval.csv")


if __name__ == "__main__":
    main()
