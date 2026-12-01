# L8 Error correction

Error correction (bit-flip, phase-flip, Shor, Steane, repetition and surface codes) and error mitigation (ZNE, readout mitigation, PEC, Pauli twirling).

**Programs:** 10 (6 Core) · **Prerequisites:** L2, L3, L7 · **Run on IBM hardware:** 3

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L8-01 | [Bit-flip code (3 qubits)](L8_01_bit_flip_code/README.md) | Basic codes | 5 | Core | `wrong_syndrome_table` | yes |
| L8-02 | [Phase-flip code (3 qubits)](L8_02_phase_flip_code/README.md) | Basic codes | 5 | Core | `basis_change_forgotten` |  |
| L8-03 | [Shor 9-qubit code](L8_03_shor_9_qubit_code/README.md) | Larger codes | 9 | Core | `code_order_swapped` |  |
| L8-04 | [Steane 7-qubit code](L8_04_steane_7_qubit_code/README.md) | Larger codes | 7 | Optional | `wrong_stabiliser` |  |
| L8-05 | [Repetition code: distance and threshold](L8_05_repetition_code_threshold/README.md) | Larger codes | 7 | Core | `majority_vote_off_by_one` |  |
| L8-06 | [Small surface code (distance 3)](L8_06_surface_code_distance_3/README.md) | Larger codes | 17 | Optional | `wrong_stabiliser_layout` |  |
| L8-07 | [Zero-noise extrapolation](L8_07_zero_noise_extrapolation/README.md) | Error mitigation | 2 | Core | `folding_uneven` | yes |
| L8-08 | [Readout error mitigation](L8_08_readout_mitigation/README.md) | Error mitigation | 2 | Core | `wrong_matrix_inverted` | yes |
| L8-09 | [Probabilistic error cancellation](L8_09_probabilistic_error_cancellation/README.md) | Error mitigation | 2 | Optional | `ry_correction_missing` |  |
| L8-10 | [Randomised compiling (Pauli twirling)](L8_10_randomised_compiling/README.md) | Error mitigation | 2 | Optional | `kickback_missing` |  |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L8_error_correction
```
