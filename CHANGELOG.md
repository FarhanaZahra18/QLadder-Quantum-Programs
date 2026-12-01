# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/). Versions: [Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-01
### Changed
- Dataset named **QLadder**; repository renamed to `QLadder-Quantum-Programs`.
- README, CITATION.cff and licence text updated with the new name and URL.

## [1.0.0] - 2026-12-01
### Added
- 126 programs in 10 levels (L1-L10), each in Qiskit, PennyLane and Cirq.
- One buggy variant per program, in all three frameworks.
- Tests for every program (7837 in total): correct versions pass, buggy versions are caught.
- README per program (concept, output, bug, testing lesson, what I learned, exercise) and per level.
- `metadata.csv` with concept, prerequisites, priority, bug name, verification status and structural metrics.
- Real IBM Quantum results for 25 programs (`ibm_kingston`, `ibm_marrakesh`), stored as counts and tested.
- Tools: `metrics.py`, `fill_readme.py`, `hw.py`, `run_hardware_batch.py`.
- Dataset card, MIT and CC BY 4.0 licences, `CITATION.cff`, migration notes.

### Changed
- Dropped "VQE for H₂" from the curriculum; L6-17 renumbered to L6-16.
