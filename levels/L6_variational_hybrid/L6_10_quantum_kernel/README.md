# L6-10 · Quantum kernel

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.3 Quantum ML |
| Concept | A quantum circuit computes the kernel; a classical model does the learning |
| Qubits | 2 |
| Prerequisites | L3-09 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Step | Here |
|---|---|
| Feature map U(x) | ZZ feature map, 2 repetitions: H·H, RZ(2x0)·RZ(2x1), CNOT, RZ(2(π−x0)(π−x1)) on q1, CNOT |
| Kernel | k(x, x′) = \|⟨φ(x′)\|φ(x)⟩\|² = **P(00)** after U(x) then U(x′)† (compute-uncompute) |
| Training kernel | 20 × 20, symmetric, so only the upper triangle is computed (210 circuits) and mirrored |
| Classifier | kernel ridge: α = (K + 0.1·I)⁻¹ y, label = sign(Σ αᵢ k(x, xᵢ)), a stand-in for an SVM with no extra package |
| Data | 40 seeded points labelled by a teacher built from the same kernel; balanced classes; 20 train, 20 test |

| Valid kernel matrix | Why |
|---|---|
| symmetric | \|⟨a\|b⟩\|² = \|⟨b\|a⟩\|² |
| diagonal = 1 | \|⟨a\|a⟩\|² = 1 |
| positive semi-definite | it is a Gram matrix |

## Expected output
```

     ┌───┐┌─────────────┐                        ┌───┐┌─────────────┐                                                ┌─────────────┐┌───┐                        ┌─────────────┐┌───┐
q_0: ┤ H ├┤ Rz(0.53815) ├──■──────────────────■──┤ H ├┤ Rz(0.53815) ├──■──────────────────■────■──────────────────■──┤ Rz(-5.0346) ├┤ H ├──■──────────────────■──┤ Rz(-5.0346) ├┤ H ├
     ├───┤└┬────────────┤┌─┴─┐┌────────────┐┌─┴─┐├───┤└┬────────────┤┌─┴─┐┌────────────┐┌─┴─┐┌─┴─┐┌────────────┐┌─┴─┐├─────────────┤├───┤┌─┴─┐┌────────────┐┌─┴─┐├─────────────┤├───┤
q_1: ┤ H ├─┤ Rz(1.4879) ├┤ X ├┤ Rz(13.774) ├┤ X ├┤ H ├─┤ Rz(1.4879) ├┤ X ├┤ Rz(13.774) ├┤ X ├┤ X ├┤ Rz(-1.639) ├┤ X ├┤ Rz(-3.6578) ├┤ H ├┤ X ├┤ Rz(-1.639) ├┤ X ├┤ Rz(-3.6578) ├┤ H ├
     └───┘ └────────────┘└───┘└────────────┘└───┘└───┘ └────────────┘└───┘└────────────┘└───┘└───┘└────────────┘└───┘└─────────────┘└───┘└───┘└────────────┘└───┘└─────────────┘└───┘
training kernel, first 4 x 4 block:
 [[1.    0.351 0.5   0.201]
 [0.351 1.    0.551 0.191]
 [0.5   0.551 1.    0.042]
 [0.201 0.191 0.042 1.   ]]
symmetric: True | diagonal all 1: True | smallest eigenvalue -2.51e-16 (>= -1e-9: positive semi-definite)
kernel ridge (lambda = 0.1): train accuracy 1.00 | test accuracy 0.95

```

## Run it
```
python levels/L6_variational_hybrid/L6_10_quantum_kernel/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Uncompute U(x′) | `feature_map(b).inverse()` | `qml.adjoint(feature_map)(b)` | `cirq.inverse(feature_map(b))` |
| P(00) | `Statevector(qc).probabilities()[0]` | `qml.probs(wires=[0, 1])[0]` | `abs(final_state_vector[0])**2` |
| Built-in | `qiskit_machine_learning` kernels (separate, not used) | `qml.kernels` module (not used) | none |

## Buggy variant
`buggy/*_kernel_not_symmetric.py`: a typo when mirroring (`K[j, i] = K[j, i]`) leaves the lower triangle at 0.

| Test | Catches the bug? |
|---|---|
| diagonal = 1, entries in [0, 1] | **no** |
| all eigenvalues positive | **no**: K is triangular, so every eigenvalue is 1 |
| training accuracy | **no**: 1.00 |
| test kernel | **no**: computed separately, still right |
| K = Kᵀ | **yes** |
| test accuracy | **yes**: 0.80 instead of 0.95 |

**Testing lesson:** "eigenvalues are positive" is not a PSD check for a matrix that isn't symmetric. Test the defining properties directly: symmetry first.

## Exercise
Change `REPS` from 2 to 1. Predict first: does the kernel get "wider" (larger off-diagonal values)? What happens to test accuracy?

## What I learned
- A quantum circuit computes the kernel; a classical model does the learning.
- Bug to watch for: a typo when mirroring (`K[j, i] = K[j, i]`) leaves the lower triangle at 0.
- Testing: "eigenvalues are positive" is not a PSD check for a matrix that isn't symmetric. Test the defining properties directly: symmetry first.
