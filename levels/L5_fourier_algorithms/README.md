# L5 Fourier-based algorithms

Fourier-based algorithms: QFT, phase estimation, quantum counting, Shor and discrete log, HHL, LCU and QSVT, amplitude estimation.

**Programs:** 13 (5 Core) · **Prerequisites:** L1-L4 · **Run on IBM hardware:** 0

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L5-01 | [Quantum Fourier Transform](L5_01_quantum_fourier_transform/README.md) | Fourier transform | 3 | Core | `missing_final_swaps` |  |
| L5-02 | [Inverse QFT](L5_02_inverse_qft/README.md) | Fourier transform | 3 | Core | `angles_not_negated` |  |
| L5-03 | [QFT adder (Draper)](L5_03_qft_adder/README.md) | Fourier transform | 6 | Optional | `rotation_index_reversed` |  |
| L5-04 | [Quantum phase estimation](L5_04_phase_estimation/README.md) | Phase estimation | 4 | Core | `controlled_powers_reversed` |  |
| L5-05 | [Quantum counting](L5_05_quantum_counting/README.md) | Phase estimation | 8 | Optional | `counting_register_too_small` |  |
| L5-06 | [Shor: factor 15](L5_06_shor_factor_15/README.md) | Phase estimation | 8 | Core | `order_not_verified` |  |
| L5-07 | [Discrete logarithm (tiny case)](L5_07_discrete_logarithm/README.md) | Phase estimation | 7 | Optional | `wrong_group_order` |  |
| L5-08 | [Modular exponentiation circuit](L5_08_modular_exponentiation/README.md) | Phase estimation | 8 | Optional | `negation_step_missing` |  |
| L5-09 | [HHL for a 2×2 system](L5_09_hhl_2x2/README.md) | Linear systems | 4 | Optional | `eigenvalue_not_inverted` |  |
| L5-10 | [Linear combination of unitaries (LCU)](L5_10_lcu/README.md) | Linear systems | 3 | Optional | `coefficients_not_square_rooted` |  |
| L5-11 | [Block encoding and QSVT](L5_11_qsvt/README.md) | Linear systems | 3 | Optional | `phase_sign_flipped` |  |
| L5-12 | [Quantum amplitude estimation](L5_12_amplitude_estimation/README.md) | Amplitude estimation | 4 | Core | `oracle_marks_wrong_state` |  |
| L5-13 | [Monte Carlo with amplitude estimation](L5_13_monte_carlo_option_pricing/README.md) | Amplitude estimation | 4 | Optional | `price_bits_reversed` |  |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L5_fourier_algorithms
```
