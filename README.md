# Quantum Programs Dataset

Verified quantum programs from beginner to advanced, each written in **Qiskit, PennyLane and Cirq**,
with tests, a buggy variant, and structural metrics.

Author: Farhana Zahra · Status: work in progress (v1.0 = Core programs of L1–L4)

## Structure
```
levels/
  L1_foundations/
    L1_01_create_and_measure/
      qiskit_impl.py      # correct program
      pennylane_impl.py
      cirq_impl.py
      buggy/              # same program with one seeded bug
      test_L1_01.py       # checks correct versions pass AND buggy versions are caught
      README.md           # concept, expected output, exercise, notes
tools/metrics.py          # depth, gate count, multi-qubit gates
tools/fill_readme.py      # writes a program README with its real output
metadata.csv              # one row per program
```
Files are named `qiskit_impl.py` (not `qiskit.py`) so they don't hide the real library on import.

## Setup
```
python -m venv .venv
.venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

## Run all tests
```
pytest
```

## Licence
_To decide (e.g. MIT for code, CC BY 4.0 for text)._
