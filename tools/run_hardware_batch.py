"""Run the real-hardware circuits of every program in ONE IBM job and save the counts per program.

Programs take part if their folder has a hardware.py (see tools/hw.py), or another hardware_<x>.py for an
extra run. Results go to <program>/hardware_counts.json or hardware_<x>_counts.json (bitstrings q0-first). The API key is never read or written here:
it comes from the account saved once with QiskitRuntimeService.save_account.

    python tools/run_hardware_batch.py                 submit, wait, save
    python tools/run_hardware_batch.py --job ID        fetch a submitted job (uses tools/hardware_job_manifest.json)
    python tools/run_hardware_batch.py --only L7_03    only programs whose folder name contains this text
    python tools/run_hardware_batch.py --only L7_12 --name hardware_scan    only that hardware file
    python tools/run_hardware_batch.py --fake DIR      offline dry run with FakeFez, results written under DIR
    python tools/run_hardware_batch.py --list          show programs, circuits and shots, then stop
Existing hardware_counts.json files are never overwritten unless --force is given.
"""
import argparse
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools" / "hardware_job_manifest.json"
INSTANCE = "qpd-open"


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location(path.parent.name + "_hw", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def programs(only=None, name=None):
    """(folder, module, stem) for every hardware*.py; stem names the output file <stem>_counts.json."""
    found = []
    for hw in sorted(ROOT.glob("levels/*/*/hardware*.py")):
        if only and only not in hw.parent.name:
            continue
        if name and hw.stem != name:
            continue
        found.append((hw.parent, load_module(hw), hw.stem))
    return found


def qubit_props(target, phys):
    out = {}
    for p in phys:
        qp = target.qubit_properties[p] if target.qubit_properties else None
        ro = target["measure"][(p,)].error if (p,) in target["measure"] else None
        sx = target["sx"][(p,)].error if "sx" in target.operation_names and (p,) in target["sx"] else None
        out[str(p)] = {"t1_us": None if qp is None or qp.t1 is None else round(qp.t1 * 1e6, 2),
                       "t2_us": None if qp is None or qp.t2 is None else round(qp.t2 * 1e6, 2),
                       "readout_error": ro, "sx_error": sx}
    return out


def compile_all(progs, backend):
    from qiskit.transpiler import generate_preset_pass_manager
    pubs, manifest = [], []
    for folder, mod, stem in progs:
        options = {"optimization_level": getattr(mod, "OPTIMIZATION_LEVEL", 1), "backend": backend,
                   "seed_transpiler": 7, "scheduling_method": getattr(mod, "SCHEDULING", None)}
        pm = generate_preset_pass_manager(**options, initial_layout=getattr(mod, "INITIAL_LAYOUT", None))
        for i, (name, qc) in enumerate(mod.circuits().items()):
            compiled = pm.run(qc)
            phys = compiled.layout.final_index_layout()[:qc.num_qubits]
            if i == 0 and getattr(mod, "SAME_LAYOUT", False):           # keep every circuit on the same qubits
                pm = generate_preset_pass_manager(**options, initial_layout=phys)
            ops = {k: v for k, v in compiled.count_ops().items() if k not in ("barrier",)}
            pubs.append((compiled, None, mod.SHOTS))
            manifest.append({"folder": str(folder.relative_to(ROOT)), "file": stem, "name": name, "shots": mod.SHOTS,
                             "physical_qubits": phys, "ops": dict(ops), "depth": compiled.depth(),
                             "qubit_properties": qubit_props(backend.target, phys)})
    return pubs, manifest


def save(manifest, results, backend_name, job_id, out_root: Path, force: bool):
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    per_folder = {}
    for entry, res in zip(manifest, results):
        raw = res.join_data().get_counts()
        counts = {k.replace(" ", "")[::-1]: v for k, v in sorted(raw.items())}           # q0-first
        key = (entry["folder"], entry.get("file", "hardware"))
        rec = per_folder.setdefault(key, {"backend": backend_name, "job_id": job_id, "date_utc": stamp, "circuits": {}})
        rec["circuits"][entry["name"]] = {k: entry[k] for k in ("shots", "physical_qubits", "ops", "depth",
                                                                   "qubit_properties")} | {"counts": counts}
    for (folder, stem), rec in per_folder.items():
        out = out_root / folder / f"{stem}_counts.json"
        if out.exists() and not force:
            print("SKIPPED (exists, use --force):", out)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rec, indent=1) + "\n")
        print("saved", out.relative_to(out_root), "|", len(rec["circuits"]), "circuits")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job")
    ap.add_argument("--only")
    ap.add_argument("--name", help="only this hardware file, e.g. hardware_scan")
    ap.add_argument("--fake", metavar="DIR")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if args.job:
        from qiskit_ibm_runtime import QiskitRuntimeService
        info = json.loads(MANIFEST.read_text())
        if info["job_id"] != args.job:
            raise SystemExit(f"manifest is for job {info['job_id']}, not {args.job}")
        job = QiskitRuntimeService(instance=INSTANCE).job(args.job)
        print("status:", job.status())
        save(info["circuits"], job.result(), info["backend"], args.job, ROOT, args.force)
        return

    progs = programs(args.only, args.name)
    n_circ = sum(len(m.circuits()) for _, m, _ in progs)
    n_shots = sum(len(m.circuits()) * m.SHOTS for _, m, _ in progs)
    print(f"{len(progs)} programs, {n_circ} circuits, {n_shots} shots")
    if args.list:
        for folder, m, stem in progs:
            print(f"  {folder.name}/{stem}.py: {len(m.circuits())} circuits x {m.SHOTS} shots")
        return
    shots = {m.SHOTS for _, m, _ in progs}
    if len(shots) > 1:
        raise SystemExit(f"one job needs one shot count for all circuits, found {shots}")

    if args.fake:
        from qiskit_ibm_runtime.fake_provider import FakeFez
        backend = FakeFez()
    else:
        from qiskit_ibm_runtime import QiskitRuntimeService
        backend = QiskitRuntimeService(instance=INSTANCE).least_busy(operational=True, simulator=False, min_num_qubits=8)
    print("backend:", backend.name, "| compiling ...")
    pubs, manifest = compile_all(progs, backend)

    from qiskit_ibm_runtime import SamplerV2
    job = SamplerV2(mode=backend).run(pubs)
    print("job id:", job.job_id())
    if not args.fake:
        MANIFEST.write_text(json.dumps({"job_id": job.job_id(), "backend": backend.name, "circuits": manifest}) + "\n")
        print("manifest saved; if you stop now, fetch later with --job", job.job_id())
    print("waiting for the result ...")
    save(manifest, job.result(), backend.name, job.job_id(), Path(args.fake) if args.fake else ROOT, args.force)


if __name__ == "__main__":
    main()
