# L2 Multi-qubit & entanglement

Two or more qubits: multi-qubit gates, entangled states, and protocols such as teleportation and CHSH.

**Programs:** 19 (19 Core) · **Prerequisites:** L1 · **Run on IBM hardware:** 4

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L2-01 | [Two-qubit register](L2_01_two_qubit_register/README.md) | Multi-qubit gates | 2 | Core | `bit_order` |  |
| L2-02 | [CNOT truth table](L2_02_cnot_truth_table/README.md) | Multi-qubit gates | 2 | Core | `swapped_control_target` |  |
| L2-03 | [CZ and controlled phase](L2_03_cz_and_controlled_phase/README.md) | Multi-qubit gates | 2 | Core | `cz_instead_of_cnot` |  |
| L2-04 | [SWAP gate](L2_04_swap_gate/README.md) | Multi-qubit gates | 2 | Core | `same_direction_cnots` |  |
| L2-05 | [Toffoli gate](L2_05_toffoli_gate/README.md) | Multi-qubit gates | 3 | Core | `missing_control` |  |
| L2-06 | [Bell state Phi+](L2_06_bell_state/README.md) | Entangled states | 2 | Core | `h_on_target` | yes |
| L2-07 | [All four Bell states](L2_07_all_four_bell_states/README.md) | Entangled states | 2 | Core | `wrong_prep` |  |
| L2-08 | [GHZ state](L2_08_ghz_state/README.md) | Entangled states | 3 | Core | `off_by_one` | yes |
| L2-09 | [W state](L2_09_w_state/README.md) | Entangled states | 3 | Core | `wrong_angle` |  |
| L2-10 | [Bell basis measurement](L2_10_bell_basis_measurement/README.md) | Entangled states | 2 | Core | `wrong_order` |  |
| L2-11 | [Partial trace of a Bell state](L2_11_partial_trace/README.md) | Entangled states | 2 | Core | `wrong_qubit_traced` |  |
| L2-12 | [No-cloning demo](L2_12_no_cloning/README.md) | Entangled states | 2 | Core | `weak_copy_check` |  |
| L2-13 | [Quantum teleportation](L2_13_quantum_teleportation/README.md) | Protocols | 3 | Core | `swapped_corrections` | yes |
| L2-14 | [Superdense coding](L2_14_superdense_coding/README.md) | Protocols | 2 | Core | `swapped_encoding` |  |
| L2-15 | [Entanglement swapping](L2_15_entanglement_swapping/README.md) | Protocols | 4 | Core | `wrong_pair` |  |
| L2-16 | [BB84 key distribution](L2_16_bb84_key_distribution/README.md) | Protocols | 1 | Core | `no_sifting` |  |
| L2-17 | [E91 (Ekert) protocol](L2_17_e91_ekert_protocol/README.md) | Protocols | 2 | Core | `wrong_angles` |  |
| L2-18 | [CHSH inequality test](L2_18_chsh_inequality/README.md) | Protocols | 2 | Core | `wrong_angle_set` | yes |
| L2-19 | [GHZ game (Mermin)](L2_19_ghz_game/README.md) | Protocols | 3 | Core | `inverted_basis_choice` |  |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L2_multi_qubit_entanglement
```
