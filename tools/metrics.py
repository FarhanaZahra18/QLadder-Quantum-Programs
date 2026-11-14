"""Print structural metrics (depth, gate count, multi-qubit gates) for every Qiskit program.
Barriers and measurements are not counted as gates. Multi-qubit = acts on 2 or more qubits.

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
    gates = [inst for inst in qc.data if inst.operation.name not in ("barrier", "measure")]
    multi_q = sum(1 for inst in gates if inst.operation.num_qubits >= 2)
    depth = qc.depth(filter_function=lambda inst: inst.operation.name != "barrier")
    print(f"{impl.parent.name}: depth={depth}, gates={len(gates)}, multi_qubit={multi_q}")
