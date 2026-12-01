# L9-02 · State tomography

| | |
|---|---|
| Level | L9 Quantum information tools · 9.1 Comparing states |
| Concept | Rebuild a two-qubit density matrix from measurements in the 9 Pauli settings |
| Qubits | 2 |
| Prerequisites | L1-12, L7-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
1. Measure in each of the 9 settings XX, XY, …, ZZ (X: H before measuring; Y: S† then H).
2. From each setting's 4 probabilities read the Pauli expectations; strings with I reuse a setting and ignore that bit, so 9 settings give all 16 values.
3. Linear inversion: ρ = ¼ Σ ⟨P₀P₁⟩ P₀ ⊗ P₁.

| State | Exact data, T | 4000 shots, T | Lowest eigenvalue (shots) | F after projection |
|---|---|---|---|---|
| RY product | 10⁻¹⁶ | 0.026 | −0.013 | 0.979 |
| Bell | 10⁻¹⁶ | 0.020 | −0.007 | 0.993 |
| entangled, RX, noise | 10⁻¹⁶ | 0.026 | −0.013 | 0.995 |

With finite shots the estimate can have small negative eigenvalues, so it is not a valid state. Fidelity is then meaningless (it can exceed 1); use trace distance, or project first (clip negative eigenvalues, renormalise).

## Expected output
```

        ┌─────────┐       ┌─────┐  ┌───┐ ░ ┌─┐   
   q_0: ┤ Ry(0.4) ├──■────┤ Sdg ├──┤ H ├─░─┤M├───
        ├─────────┤┌─┴─┐┌─┴─────┴─┐├───┤ ░ └╥┘┌─┐
   q_1: ┤ Ry(0.7) ├┤ X ├┤ Rx(0.3) ├┤ H ├─░──╫─┤M├
        └─────────┘└───┘└─────────┘└───┘ ░  ║ └╥┘
meas: 2/════════════════════════════════════╩══╩═
                                            0  1 
state           T exact  T 4000 shots  min eigenvalue  F after projection
product         9.8e-17        0.0261         -0.0125              0.9789
bell            1.1e-16        0.0202         -0.0071              0.9929
noisy_complex   6.0e-17        0.0262         -0.0132              0.9946
reconstructed Bell state (real part):
[[0.5 0.  0.  0.5]
 [0.  0.  0.  0. ]
 [0.  0.  0.  0. ]
 [0.5 0.  0.  0.5]]

```

## Run it
```
python levels/L9_quantum_information_tools/L9_02_state_tomography/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Y-basis rotation | `sdg`, `h` | `qml.adjoint(qml.S)`, `qml.Hadamard` | `cirq.S**-1`, `cirq.H` |
| Probabilities | `rho.evolve(rot).reverse_qargs().probabilities()` | `qml.probs(wires=[0, 1])` | diagonal of the density matrix |
| Built-in tomography | `qiskit-experiments` `StateTomography` (separate package, not used) | none | none |

## Buggy variant
`buggy/*_missing_basis.py`: only the X and Z bases are measured (4 settings), so every expectation with a Y is taken as 0.

| Test | Catches the bug? |
|---|---|
| RY product state (real, no Y correlations) | **no**: exact |
| trace 1 and Hermitian | **no** |
| expectations without Y | **no** |
| Bell state | **yes**: ⟨YY⟩ = −1 is lost, T = 0.5 |
| eigenvalues ≥ 0 with exact data | **yes**: −0.25 for Bell |
| number of settings = 9 | **yes** |

**Testing lesson:** test tomography on a state with Y correlations or complex amplitudes. A real product state cannot tell 4 settings from 9.

## Exercise
Rebuild |+i⟩ ⊗ |0⟩ (S·H on q0) with the buggy code. Predict the reconstructed state before you run it.

## What I learned
- Rebuild a two-qubit density matrix from measurements in the 9 Pauli settings.
- Bug to watch for: only the X and Z bases are measured (4 settings), so every expectation with a Y is taken as 0.
- Testing: test tomography on a state with Y correlations or complex amplitudes. A real product state cannot tell 4 settings from 9.
