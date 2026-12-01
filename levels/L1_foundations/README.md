# L1 Foundations

One qubit: states, gates, measurement, phase and bases.

**Programs:** 13 (13 Core) · **Prerequisites:** None. Start here. · **Run on IBM hardware:** 1

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L1-01 | [Create and measure one qubit](L1_01_create_and_measure/README.md) | Qubits & measurement | 1 | Core | `stray_x` |  |
| L1-02 | [Bit flip with X](L1_02_bit_flip_with_x/README.md) | Qubits & measurement | 1 | Core | `double_x` |  |
| L1-03 | [Superposition with H](L1_03_superposition_with_h/README.md) | Qubits & measurement | 1 | Core | `wrong_angle` |  |
| L1-04 | [Shots and counts](L1_04_shots_and_counts/README.md) | Qubits & measurement | 1 | Core | `hardcoded_shots` |  |
| L1-05 | [Statevector vs sampling](L1_05_statevector_vs_sampling/README.md) | Qubits & measurement | 1 | Core | `no_square` |  |
| L1-06 | [Pauli gates X Y Z](L1_06_pauli_gates/README.md) | Single-qubit gates | 1 | Core | `x_is_z` |  |
| L1-07 | [Phase gates S and T](L1_07_phase_gates_s_and_t/README.md) | Single-qubit gates | 1 | Core | `s_not_sdg` |  |
| L1-08 | [Rotation gates RX RY RZ](L1_08_rotation_gates/README.md) | Single-qubit gates | 1 | Core | `degrees` |  |
| L1-09 | [Interference H phase H](L1_09_interference/README.md) | Single-qubit gates | 1 | Core | `missing_second_h` |  |
| L1-10 | [Bloch sphere](L1_10_bloch_sphere/README.md) | Single-qubit gates | 1 | Core | `axes_swapped` |  |
| L1-11 | [Global vs relative phase](L1_11_global_vs_relative_phase/README.md) | Phase & bases | 1 | Core | `exact_compare` |  |
| L1-12 | [Measuring in X and Y bases](L1_12_measure_in_x_and_y_bases/README.md) | Phase & bases | 1 | Core | `y_basis_missing_sdg` |  |
| L1-13 | [Quantum random number generator](L1_13_quantum_random_number_generator/README.md) | Capstone | 3 | Core | `modulo_bias` | yes |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L1_foundations
```
