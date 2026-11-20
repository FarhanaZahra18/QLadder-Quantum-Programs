"""Shared helpers for the real-hardware part of a program (its hardware.py).

Every hardware.py defines:
    SHOTS                 shots per circuit
    circuits()            dict name -> QuantumCircuit (with measurements; clbit i is written i-th, q0-first)
    analyse(run)          summary dict from the saved run (used by the tests and the README)
    OPTIMIZATION_LEVEL    optional transpiler level for the real backend (default 1)
    SAME_LAYOUT           optional: True puts every circuit of the program on the same physical qubits
    SCHEDULING            optional: "alap" to schedule delays (needed for idle-time experiments)
    INITIAL_LAYOUT        optional: physical qubits to use, e.g. [0, 1]
tools/run_hardware_batch.py runs all of them in ONE job and writes hardware_counts.json next to each.
"""
import json
from pathlib import Path

import numpy as np


def load(folder, stem: str = "hardware") -> dict | None:
    f = Path(folder) / f"{stem}_counts.json"
    return json.loads(f.read_text()) if f.exists() else None


def counts(run: dict, name: str) -> dict:
    return run["circuits"][name]["counts"]


def probs(c: dict) -> dict:
    total = sum(c.values())
    return {k: v / total for k, v in c.items()}


def prob(c: dict, key: str) -> float:
    return c.get(key, 0) / sum(c.values())


def marginal(c: dict, positions) -> dict:
    out = {}
    for k, v in c.items():
        kk = "".join(k[i] for i in positions)
        out[kk] = out.get(kk, 0) + v
    return out


def expect_z(c: dict, positions) -> float:
    """<Z...Z> on the given bit positions: +1 for even parity, -1 for odd."""
    total = sum(c.values())
    return sum(v * (-1) ** sum(int(k[i]) for i in positions) for k, v in c.items()) / total


def tvd(p: dict, q: dict) -> float:
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


def ideal_probs(qc) -> dict:
    """Ideal q0-first distribution of a circuit without measurements (small circuits only)."""
    from qiskit.quantum_info import Statevector
    p = Statevector(qc.remove_final_measurements(inplace=False)).reverse_qargs().probabilities_dict()
    return {k: float(v) for k, v in p.items() if v > 1e-12}


def bloch_from_basis_counts(cx: dict, cy: dict, cz: dict, pos: int = 0) -> np.ndarray:
    """Bloch vector of one qubit from counts measured in the X, Y and Z bases."""
    return np.array([expect_z(c, [pos]) for c in (cx, cy, cz)])


def sibling(hw_file, name: str):
    """Import <name>.py from the same program folder as hw_file (e.g. its qiskit_impl or common)."""
    import importlib.util
    folder = Path(hw_file).resolve().parent
    spec = importlib.util.spec_from_file_location(f"{folder.name}_{name}_for_hw", folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def show(hw_file, analyse) -> None:
    """Print the analysis of the saved run, or say that there is none yet."""
    run = load(Path(hw_file).resolve().parent, Path(hw_file).stem)
    if run is None:
        print("no hardware run saved yet: python tools/run_hardware_batch.py")
        return
    print(f"hardware: {run['backend']} | job {run['job_id']} | {run['date_utc']} UTC")
    for k, v in analyse(run).items():
        if isinstance(v, float):
            v = round(v, 4)
        elif isinstance(v, dict):
            v = {kk: round(vv, 4) if isinstance(vv, float) else vv for kk, vv in v.items()}
        print(f"  {k}: {v}")
