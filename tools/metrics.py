"""Print structural metrics (depth, gate count, two-qubit gates) for every Qiskit program.

Run from the repo root:  python tools/metrics.py
Copy the numbers into metadata.csv.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

for impl in sorted(ROOT.glob("levels/*/*/qiskit_impl.py")):
    spec = importlib.util.spec_from_file_location(impl.parent.name, impl)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "build_circuit"):
        continue
    qc = mod.build_circuit().remove_final_measurements(inplace=False)
    ops = qc.count_ops()
    two_q = sum(1 for inst in qc.data if inst.operation.num_qubits == 2)
    print(f"{impl.parent.name}: depth={qc.depth()}, gates={sum(ops.values())}, two_qubit={two_q}")
