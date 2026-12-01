# L3 Circuit techniques

Circuit-building techniques: phase kickback, multi-controlled gates, uncomputation, swap and Hadamard tests, adders, data encoding, state preparation, mid-circuit measurement.

**Programs:** 12 (12 Core) · **Prerequisites:** L1, L2 · **Run on IBM hardware:** 0

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L3-01 | [Phase kickback](L3_01_phase_kickback/README.md) | Core tricks | 2 | Core | `target_not_minus` |  |
| L3-02 | [Multi-controlled gates](L3_02_multi_controlled_gates/README.md) | Core tricks | 4 | Core | `wrong_control_order` |  |
| L3-03 | [Uncomputation](L3_03_uncomputation/README.md) | Core tricks | 4 | Core | `missing_uncompute` |  |
| L3-04 | [Universal gate set](L3_04_universal_gate_set/README.md) | Core tricks | 3 | Core | `t_instead_of_tdg` |  |
| L3-05 | [Swap test](L3_05_swap_test/README.md) | Core tricks | 3 | Core | `missing_final_h` |  |
| L3-06 | [Custom unitary gates](L3_06_custom_unitary/README.md) | Core tricks | 2 | Core | `wrong_matrix_ordering` |  |
| L3-07 | [Hadamard test](L3_07_hadamard_test/README.md) | Core tricks | 2 | Core | `s_instead_of_sdg` |  |
| L3-08 | [Quantum half/full adder](L3_08_quantum_adder/README.md) | Arithmetic & data | 6 | Core | `carry_gate_order_swapped` |  |
| L3-09 | [Basis/angle/amplitude encoding](L3_09_data_encoding/README.md) | Arithmetic & data | 3 | Core | `last_feature_dropped` |  |
| L3-10 | [Arbitrary state preparation](L3_10_arbitrary_state_prep/README.md) | Arithmetic & data | 2 | Core | `signs_dropped` |  |
| L3-11 | [Parameterised circuits](L3_11_parameterised_circuits/README.md) | Control flow | 1 | Core | `parameters_swapped` |  |
| L3-12 | [Mid-circuit measurement + feed-forward](L3_12_mid_circuit_feed_forward/README.md) | Control flow | 2 | Core | `condition_reads_wrong_bit` |  |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L3_circuit_techniques
```
