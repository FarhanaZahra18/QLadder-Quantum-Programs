# L4 Oracle algorithms

Oracle algorithms: Deutsch, Deutsch-Jozsa, Bernstein-Vazirani, Simon, Grover, amplitude amplification and a quantum walk.

**Programs:** 8 (8 Core) · **Prerequisites:** L1-L3 · **Run on IBM hardware:** 3

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L4-01 | [Deutsch](L4_01_deutsch/README.md) | Query algorithms | 2 | Core | `oracle_input_not_restored` |  |
| L4-02 | [Deutsch-Jozsa](L4_02_deutsch_jozsa/README.md) | Query algorithms | 4 | Core | `missing_final_h_layer` | yes |
| L4-03 | [Bernstein-Vazirani](L4_03_bernstein_vazirani/README.md) | Query algorithms | 5 | Core | `secret_reversed` | yes |
| L4-04 | [Simon's algorithm](L4_04_simon/README.md) | Query algorithms | 6 | Core | `dot_product_not_mod2` |  |
| L4-05 | [Grover 2 qubits](L4_05_grover_2_qubits/README.md) | Search | 2 | Core | `diffusion_missing_h` | yes |
| L4-06 | [Grover 3 qubits](L4_06_grover_3_qubits/README.md) | Search | 3 | Core | `iterations_ignore_marked_count` |  |
| L4-07 | [Amplitude amplification](L4_07_amplitude_amplification/README.md) | Search | 3 | Core | `reflection_about_uniform_state` |  |
| L4-08 | [Discrete-time quantum walk](L4_08_quantum_walk/README.md) | Quantum walks | 5 | Core | `coin_only_first_step` |  |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L4_oracle_algorithms
```
