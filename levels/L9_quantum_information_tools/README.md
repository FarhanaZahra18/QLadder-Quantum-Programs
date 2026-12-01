# L9 Quantum information tools

Quantum-information tools: fidelity, tomography, classical shadows, entropy and entanglement measures, channels, POVMs, stabilizer and MPS simulation, metrology, MBQC.

**Programs:** 14 (6 Core) · **Prerequisites:** L1, L2; L7 for channels · **Run on IBM hardware:** 0

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L9-01 | [Fidelity and trace distance](L9_01_fidelity_trace_distance/README.md) | Comparing states | 2 | Core | `fidelity_without_sqrt` |  |
| L9-02 | [State tomography](L9_02_state_tomography/README.md) | Comparing states | 2 | Core | `missing_basis` |  |
| L9-03 | [Process tomography (1 qubit)](L9_03_process_tomography/README.md) | Comparing states | 1 | Optional | `missing_s_gate` |  |
| L9-04 | [Classical shadows](L9_04_classical_shadows/README.md) | Comparing states | 3 | Optional | `y_rotation_missing_sdg` |  |
| L9-05 | [Entropy and Schmidt decomposition](L9_05_entropy_schmidt/README.md) | Entanglement measures | 2 | Core | `log_base_mismatch` |  |
| L9-06 | [Mutual information and relative entropy](L9_06_mutual_information_relative_entropy/README.md) | Entanglement measures | 2 | Core | `sign_error` |  |
| L9-07 | [Negativity; PPT test; entanglement witness](L9_07_negativity_ppt_witness/README.md) | Entanglement measures | 2 | Optional | `full_transpose` |  |
| L9-08 | [Quantum channels with Kraus operators](L9_08_kraus_channels/README.md) | Channels & measurement | 1 | Core | `kraus_not_complete` |  |
| L9-09 | [POVM using an ancilla](L9_09_povm_ancilla/README.md) | Channels & measurement | 2 | Optional | `elements_dont_sum_to_identity` |  |
| L9-10 | [Clifford / stabilizer simulation](L9_10_clifford_stabilizer_simulation/README.md) | Efficient simulation | 10 | Optional | `s_sign_missing` |  |
| L9-11 | [Matrix product state simulation](L9_11_mps_simulation/README.md) | Efficient simulation | 10 | Optional | `gate_qubits_swapped` |  |
| L9-12 | [Ramsey interferometry](L9_12_ramsey_interferometry/README.md) | Metrology | 1 | Core | `wrong_readout_angle` |  |
| L9-13 | [GHZ sensing: standard vs Heisenberg limit](L9_13_ghz_sensing/README.md) | Metrology | 4 | Optional | `phase_misses_qubit_0` |  |
| L9-14 | [Graph states and MBQC](L9_14_graph_states_mbqc/README.md) | Other computing models | 4 | Optional | `angle_not_adapted` |  |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L9_quantum_information_tools
```
