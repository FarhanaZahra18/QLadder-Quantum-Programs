"""L7-10: run the Bell circuit ONCE on a real IBM QPU and save the counts (not part of pytest).

Needs a saved IBM Quantum account (QiskitRuntimeService.save_account) and qiskit-ibm-runtime.
    python levels/L7_noise_hardware/L7_10_ibm_hardware/run_on_ibm.py              submit, wait, save
    python levels/L7_noise_hardware/L7_10_ibm_hardware/run_on_ibm.py --job ID     fetch a job submitted earlier
    python levels/L7_noise_hardware/L7_10_ibm_hardware/run_on_ibm.py --fake       offline check with FakeFez
The key never goes into this file or the repo.
"""
import argparse
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

_spec = importlib.util.spec_from_file_location("l7_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
_spec = importlib.util.spec_from_file_location("l7_10_qiskit", Path(__file__).parent / "qiskit_impl.py")
qimpl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(qimpl)
INSTANCE = "qpd-open"


def save(backend_name, job_id, counts_le, layout, out: Path):
    counts = {b[::-1]: n for b, n in sorted(counts_le.items())}           # Qiskit keys are q1q0 -> q0q1
    record = {"backend": backend_name, "job_id": job_id, "shots": sum(counts.values()),
              "date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
              "physical_qubits": layout, "counts": counts}
    out.write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))
    print("saved to", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", help="fetch the result of a job submitted earlier")
    ap.add_argument("--fake", action="store_true", help="offline check with FakeFez (does not touch IBM)")
    ap.add_argument("--out", default=str(common.HARDWARE_FILE))
    ap.add_argument("--force", action="store_true", help="overwrite an existing results file")
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists() and not args.force:
        raise SystemExit(f"{out} exists. Use --force to overwrite (this would replace the real hardware run).")

    if args.fake:
        from qiskit_ibm_runtime.fake_provider import FakeFez
        backend = FakeFez()
    elif args.job:
        job = QiskitRuntimeService(instance=INSTANCE).job(args.job)
        print("job", args.job, "status:", job.status())
        counts = job.result()[0].data.meas.get_counts()
        save(job.backend().name, args.job, counts, None, out)
        return
    else:
        service = QiskitRuntimeService(instance=INSTANCE)
        backend = service.least_busy(operational=True, simulator=False, min_num_qubits=2)

    compiled = generate_preset_pass_manager(optimization_level=1, backend=backend,
                                            seed_transpiler=7).run(qimpl.build_circuit())
    layout = compiled.layout.final_index_layout()[:2]
    job = SamplerV2(mode=backend).run([compiled], shots=common.SHOTS)
    print("backend:", backend.name, "| physical qubits:", layout, "| job id:", job.job_id())
    print("waiting for the result (this can take a while in the queue)...")
    save(backend.name, job.job_id(), job.result()[0].data.meas.get_counts(), layout, out)


if __name__ == "__main__":
    main()
