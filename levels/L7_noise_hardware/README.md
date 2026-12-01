# L7 Noise & hardware

Noise and hardware: noise channels, readout error, compilation and routing, benchmarking, real IBM runs.

**Programs:** 14 (9 Core) · **Prerequisites:** L1-L3 · **Run on IBM hardware:** 14

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L7-01 | [Pure vs mixed states](L7_01_pure_vs_mixed_states/README.md) | Noise | 2 | Core | `trace_not_one` | yes |
| L7-02 | [Noise channels](L7_02_noise_channels/README.md) | Noise | 1 | Core | `probabilities_not_summing_to_one` | yes |
| L7-03 | [T1 and T2 decay](L7_03_t1_t2_decay/README.md) | Noise | 1 | Core | `dephasing_ignores_t1` | yes |
| L7-04 | [Coherent vs incoherent errors](L7_04_coherent_vs_incoherent/README.md) | Noise | 1 | Core | `coherent_error_labelled_random` | yes |
| L7-05 | [Readout error](L7_05_readout_error/README.md) | Noise | 2 | Core | `flip_probs_swapped` | yes |
| L7-06 | [Transpile to native gates](L7_06_transpile_native_gates/README.md) | Compilation | 3 | Core | `coupling_map_ignored` | yes |
| L7-07 | [Qubit mapping and routing](L7_07_qubit_routing/README.md) | Compilation | 4 | Core | `swap_on_non_neighbours` | yes |
| L7-08 | [Circuit depth and optimisation](L7_08_depth_optimisation/README.md) | Compilation | 3 | Core | `width_counted_as_depth` | yes |
| L7-09 | [Circuit cutting](L7_09_circuit_cutting/README.md) | Compilation | 4 | Optional | `recombination_weight_halved` | yes |
| L7-10 | [Run on IBM hardware](L7_10_ibm_hardware/README.md) | Devices & benchmarking | 2 | Core | `missing_cnot` | yes |
| L7-11 | [Randomised benchmarking](L7_11_randomised_benchmarking/README.md) | Devices & benchmarking | 1 | Optional | `inverse_order_reversed` | yes |
| L7-12 | [Dynamical decoupling](L7_12_dynamical_decoupling/README.md) | Devices & benchmarking | 2 | Optional | `pulses_on_one_qubit` | yes |
| L7-13 | [Random circuits and XEB](L7_13_random_circuits_xeb/README.md) | Devices & benchmarking | 4 | Optional | `bit_order_reversed` | yes |
| L7-14 | [Quantum Volume](L7_14_quantum_volume/README.md) | Devices & benchmarking | 4 | Optional | `permutation_ignored` | yes |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L7_noise_hardware
```
