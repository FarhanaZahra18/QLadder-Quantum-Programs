# QLadder

**Verified quantum programs in Qiskit, PennyLane and Cirq, with seeded bugs**

126 verified quantum programs, from a single qubit to error correction and testing,
each written in **Qiskit, PennyLane and Cirq**. Every program comes with tests,
a buggy variant with one seeded bug, structural metrics and a README.

Author: Farhana Zahra · Version 1.0.2 · Licence: MIT (code), CC BY 4.0 (text)

## At a glance

| | |
|---|---|
| Programs | 126 (94 Core, 32 Optional) in 10 levels |
| Implementations | 378 (one per framework per program), all verified |
| Buggy variants | 126 programs, each with one seeded bug in all three frameworks |
| Tests | 7837, all passing |
| Real hardware | 25 programs run on IBM Quantum (`ibm_kingston`, `ibm_marrakesh`) |
| Qubits | 1 to 17 |

## Levels

| Level | Topic | Programs |
|---|---|---|
| [L1](levels/L1_foundations/README.md) | Foundations | 13 |
| [L2](levels/L2_multi_qubit_entanglement/README.md) | Multi-qubit gates and entanglement | 19 |
| [L3](levels/L3_circuit_techniques/README.md) | Circuit techniques | 12 |
| [L4](levels/L4_oracle_algorithms/README.md) | Oracle algorithms | 8 |
| [L5](levels/L5_fourier_algorithms/README.md) | Fourier algorithms | 13 |
| [L6](levels/L6_variational_hybrid/README.md) | Variational and hybrid | 16 |
| [L7](levels/L7_noise_hardware/README.md) | Noise and hardware | 14 |
| [L8](levels/L8_error_correction/README.md) | Error correction and mitigation | 10 |
| [L9](levels/L9_quantum_information_tools/README.md) | Quantum-information tools | 14 |
| [L10](levels/L10_testing_debugging/README.md) | Testing and debugging | 7 |

## Dataset card

**What it is.** A graded set of small, readable quantum programs. Each program solves one
concept in three frameworks, so the same idea can be compared across Qiskit, PennyLane and Cirq.

**Why.** Learners lack a set of programs that are known to be correct, and researchers who study
quantum bugs, testing and code metrics lack clean, matched correct/buggy pairs. This dataset
serves both.

**How it was built.** Programs follow a fixed curriculum (L1 to L10). For each one:
1. a framework-independent reference in NumPy (`common.py` where needed);
2. three implementations, all using q0-first bit order;
3. a `buggy/` copy of each with one realistic seeded bug;
4. a test file checking that the correct versions match the reference and that every buggy version is caught;
5. a README with the concept, the real output, the bug, the testing lesson and an exercise;
6. structural metrics (depth, gate count, multi-qubit gates) from `tools/metrics.py`, recorded in `metadata.csv`.

**How it was verified.** All three implementations of every program are compared with the NumPy
reference or exact expected values, statistically where sampling is involved (fixed seeds). Every
buggy variant must fail at least one test. 25 programs were also run on IBM Quantum hardware;
the counts are stored in `hardware_counts.json` and checked by `test_*_hardware.py`.

**Limits.**
- Small circuits (at most 17 qubits); this is a teaching and testing set, not a benchmark of scale.
- Bugs are seeded by hand, one per program. They are realistic, but they are not mined from real projects.
- Most results are from noiseless simulators. Hardware results are single runs on two IBM devices on specific dates; they will vary on other devices and days.
- Versions are pinned (see `requirements.txt`). Newer library versions may change APIs or defaults; see [MIGRATION_NOTES.md](MIGRATION_NOTES.md).
- Metrics are from Qiskit circuits before transpilation.

## Structure
```
levels/
  L1_foundations/
    README.md             # level overview and program list
    L1_01_create_and_measure/
      qiskit_impl.py      # correct program
      pennylane_impl.py
      cirq_impl.py
      common.py           # NumPy reference (where needed)
      buggy/              # same program with one seeded bug
      test_L1_01.py       # correct versions pass AND buggy versions are caught
      README.md           # concept, output, bug, testing lesson, exercise
      hardware_counts.json  # only for programs run on IBM hardware
tools/metrics.py          # depth, gate count, multi-qubit gates
tools/fill_readme.py      # writes a program README with its real output
tools/hw.py, tools/run_hardware_batch.py   # IBM hardware runs
metadata.csv              # one row per program
```
Files are named `qiskit_impl.py` (not `qiskit.py`) so they don't hide the real library on import.

### metadata.csv columns
`id, level, subset, program, concept, qubits, priority, frameworks, prerequisites, buggy_variant,
verified_qiskit, verified_pennylane, verified_cirq, depth, gate_count, multi_qubit_gates`

## Setup
```
python -m venv .venv
.venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

## Run the tests
```
pytest                              # everything
pytest levels/L4_oracle_algorithms  # one level
```
No IBM account is needed: hardware tests read the stored counts.

## QLadder's Paper Preprint
https://doi.org/10.20944/preprints202612.0485

## Licence
- Code (`*.py`, `tools/`, tests): [MIT](LICENSE)
- Text and data (READMEs, `metadata.csv`, hardware counts): [CC BY 4.0](LICENSE-CC-BY-4.0)

## Citation
If you use this dataset, please cite it; see [CITATION.cff](CITATION.cff)
(GitHub shows a "Cite this repository" button).

## Changes
See [CHANGELOG.md](CHANGELOG.md).
