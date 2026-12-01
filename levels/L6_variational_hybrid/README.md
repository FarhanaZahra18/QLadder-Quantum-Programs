# L6 Variational & hybrid

Variational and hybrid programs: expectation values and gradients, VQE, QAOA, barren plateaus, quantum ML, Trotterisation and fermion mappings.

**Programs:** 16 (9 Core) · **Prerequisites:** L1-L3; L5 helps for 6.4 · **Run on IBM hardware:** 0

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L6-01 | [Expectation values](L6_01_expectation_values/README.md) | Building blocks | 2 | Core | `y_basis_sign_flipped` |  |
| L6-02 | [Parameter-shift gradient](L6_02_parameter_shift_gradient/README.md) | Building blocks | 1 | Core | `shift_pi_over_4` |  |
| L6-03 | [Pauli grouping for measurement](L6_03_pauli_grouping/README.md) | Building blocks | 4 | Optional | `groups_non_qwc_terms` |  |
| L6-04 | [VQE for a simple Hamiltonian](L6_04_vqe_simple_hamiltonian/README.md) | Optimisation | 2 | Core | `ansatz_not_entangling` |  |
| L6-05 | [QAOA MaxCut](L6_05_qaoa_maxcut/README.md) | Optimisation | 4 | Core | `mixer_before_cost` |  |
| L6-06 | [Barren plateau demo](L6_06_barren_plateau/README.md) | Optimisation | 6 | Core | `rng_reseeded_each_sample` |  |
| L6-07 | [Quantum natural gradient](L6_07_quantum_natural_gradient/README.md) | Optimisation | 2 | Optional | `metric_not_regularised` |  |
| L6-08 | [Excited states with VQD](L6_08_vqd_excited_states/README.md) | Optimisation | 2 | Optional | `missing_overlap_penalty` |  |
| L6-09 | [Variational classifier](L6_09_variational_classifier/README.md) | Quantum ML | 2 | Core | `labels_mismatched` |  |
| L6-10 | [Quantum kernel](L6_10_quantum_kernel/README.md) | Quantum ML | 2 | Core | `kernel_not_symmetric` |  |
| L6-11 | [Data re-uploading classifier](L6_11_data_reuploading/README.md) | Quantum ML | 1 | Core | `data_loaded_once` |  |
| L6-12 | [Quantum k-means (swap-test distance)](L6_12_quantum_kmeans/README.md) | Quantum ML | 3 | Optional | `swap_test_misread` |  |
| L6-13 | [Quantum GAN](L6_13_quantum_gan/README.md) | Quantum ML | 3 | Optional | `generator_never_updated` |  |
| L6-14 | [Quantum autoencoder](L6_14_quantum_autoencoder/README.md) | Quantum ML | 3 | Optional | `trash_not_reset` |  |
| L6-15 | [Time evolution with Trotterisation](L6_15_trotterisation/README.md) | Simulation | 3 | Core | `step_not_divided` |  |
| L6-16 | [Fermion-to-qubit mappings](L6_16_fermion_to_qubit_mappings/README.md) | Simulation | 4 | Optional | `jw_z_string_missing` |  |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L6_variational_hybrid
```
