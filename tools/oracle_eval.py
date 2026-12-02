"""Oracle-strength evaluation for QLadder.

For every program, the correct Qiskit circuit (qiskit_impl.build_circuit) is
compared with the circuit of its seeded buggy variant (buggy/qiskit_buggy_*.py)
using six generic test oracles, from weakest to strongest:

  O1 sanity     the buggy circuit runs and gives a valid, normalised state
  O2 marginal   P(qubit 0 = 1) differs (measuring one qubit only)
  O3 probs      the computational-basis probability distribution differs
  O4 sampled    a chi-square test on 1024 shots rejects the correct distribution
                (alpha = 0.01, averaged over 20 seeds -> detection probability)
  O5 state      the final state differs up to a global phase
  O6 unitary    the circuit unitary differs up to a global phase (all inputs)

Bugs whose buggy circuit behaves exactly like the correct one are "outside the
circuit": they live in classical pre/post-processing or in the test oracle, and
only a program-specific test can catch them.

Usage:  python tools/oracle_eval.py            -> results/oracle_eval.csv
"""
import csv
import glob
import importlib.util
import re
import sys
import warnings
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector
from scipy.stats import chisquare

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
ATOL = 1e-9
SHOTS, SEEDS, ALPHA = 1024, 20, 0.01
MAX_UNITARY_QUBITS = 12


def load(path: Path):
    name = "m_" + re.sub(r"\W", "_", str(path.relative_to(ROOT)))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.pop(0)
    return mod


DYNAMIC = {"measure", "reset", "if_else", "while_loop", "for_loop", "switch_case"}


def unitary_part(qc: QuantumCircuit):
    """Circuit without final measurements, or None if it has mid-circuit/classical ops."""
    qc = qc.remove_final_measurements(inplace=False)
    if any(inst.operation.name in DYNAMIC for inst in qc.data):
        return None
    return qc


def bind(qc: QuantumCircuit) -> QuantumCircuit:
    """Bind free parameters to fixed values chosen from their names (same values for both circuits)."""
    if not qc.parameters:
        return qc
    vals = {p: 0.3 + (sum(map(ord, p.name)) % 97) / 37 for p in qc.parameters}
    return qc.assign_parameters(vals)


def same_up_to_phase(a: np.ndarray, b: np.ndarray) -> bool:
    return abs(abs(np.vdot(a, b)) - 1) < ATOL


def sampled_detection(p_ref: np.ndarray, sv_bug: Statevector) -> float:
    hits = 0
    n = len(p_ref)
    for seed in range(SEEDS):
        sv_bug.seed(seed)
        counts = sv_bug.sample_counts(SHOTS)
        obs = np.zeros(n)
        for k, v in counts.items():
            obs[int(k, 2)] = v
        support = p_ref > 1e-12
        if obs[~support].sum() > 0:          # outcome impossible under the correct program
            hits += 1
            continue
        exp = p_ref[support] * SHOTS
        if support.sum() < 2:
            continue
        if chisquare(obs[support], exp).pvalue < ALPHA:
            hits += 1
    return hits / SEEDS


def evaluate(prog_dir: Path) -> dict:
    pid = re.match(r"L(\d+)_(\d+)", prog_dir.name)
    row = {"id": f"L{int(pid[1])}-{pid[2]}"}
    bug_files = list((prog_dir / "buggy").glob("qiskit_buggy_*.py"))
    row["bug"] = bug_files[0].stem.split("qiskit_buggy_")[1] if bug_files else ""
    bad_mod = load(bug_files[0])
    if not hasattr(bad_mod, "build_circuit"):    # bug lives outside the circuit-building code
        row.update(status="ok", O1=0, O2=0, O3=0, O4=0.0, O5=0, O6=0)
        return row
    try:
        good = load(prog_dir / "qiskit_impl.py").build_circuit()
        bad = bad_mod.build_circuit()
    except Exception as e:                    # buggy circuit cannot even be built
        row.update(status="error", error=type(e).__name__, O1=1, O2=1, O3=1, O4=1.0, O5=1, O6=1)
        return row
    ug, ub = unitary_part(bind(good)), unitary_part(bind(bad))
    row["qubits"] = good.num_qubits
    if ug is None or ub is None:
        row.update(status="mid-circuit")      # dynamic circuits: handled by program tests only
        return row
    if ug.num_qubits != ub.num_qubits:
        row.update(status="ok", O1=1, O2=1, O3=1, O4=1.0, O5=1, O6=1)
        return row
    sg, sb = Statevector(ug), Statevector(ub)
    pg, pb = sg.probabilities(), sb.probabilities()
    row["status"] = "ok"
    row["O1"] = int(not (np.isclose(np.linalg.norm(sb.data), 1, atol=1e-8)))
    row["O2"] = int(abs(sg.probabilities([0])[1] - sb.probabilities([0])[1]) > ATOL)
    row["O3"] = int(not np.allclose(pg, pb, atol=ATOL))
    row["O4"] = sampled_detection(pg, sb)
    row["O5"] = int(not same_up_to_phase(sg.data, sb.data))
    if ug.num_qubits <= MAX_UNITARY_QUBITS:
        row["O6"] = int(not Operator(ug).equiv(Operator(ub)))
    else:
        row["O6"] = row["O5"]
    return row


def main():
    dirs = sorted((p for p in ROOT.glob("levels/L*_*/L*_*") if (p / "qiskit_impl.py").exists()),
                  key=lambda p: tuple(int(x) for x in re.match(r"L(\d+)_(\d+)", p.name).groups()))
    rows = []
    for d in dirs:
        try:
            rows.append(evaluate(d))
        except Exception as e:
            rows.append({"id": d.name[:6], "status": "skip", "error": f"{type(e).__name__}: {e}"[:80]})
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    keys = ["id", "bug", "qubits", "status", "error", "O1", "O2", "O3", "O4", "O5", "O6"]
    with open(out / "oracle_eval.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in keys})
    print(f"{len(rows)} programs -> results/oracle_eval.csv")


if __name__ == "__main__":
    main()
