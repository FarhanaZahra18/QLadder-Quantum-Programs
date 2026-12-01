# L5-09 · HHL for a 2×2 system

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.3 Linear systems |
| Concept | Solve A x = b by inverting eigenvalues; condition number |
| Qubits | 4 (1 ancilla + 2 clock + 1 for b/x) |
| Prerequisites | L5-04, L3-03 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Solves **A x = b** for

A = [[1.5, 0.5], [0.5, 1.5]],  eigenvalues **2** (on \|+⟩) and **1** (on \|−⟩),  condition number κ = 2,  b = RY(θ)\|0⟩.

| Step | Qubits | What happens |
|---|---|---|
| 1. Load b | q3 | RY(θ)\|0⟩ |
| 2. Phase estimation of U = e^{iAt} | q1 q2 (clock) | t = π/2, so the clock reads each eigenvalue λ exactly |
| 3. Eigenvalue inversion | q0 (ancilla) | RY(2·arcsin(C/λ)) controlled on clock = λ, giving amplitude **C/λ** |
| 4. Undo phase estimation | q1 q2 | clock back to \|00⟩ (as in L3-03) |
| 5. Post-select ancilla = 1 | q3 | holds **x = A⁻¹b** (normalised) |

U is built from gates, not a matrix: A = 1.5·I + 0.5·X, so e^{iAtp} is a phase on the control qubit plus a controlled RX(−tp).

| | Value for b = \|0⟩ |
|---|---|
| x (classical) | (3, −1)/√10 |
| P(ancilla = 1) | 0.625 = ‖C·A⁻¹b‖² |

**What HHL gives you:** a quantum state proportional to x, not the numbers. Reading x out needs many runs. A large κ makes C/λ small, so the ancilla success probability drops.

## Expected output
```

                                                                         ░ ┌───────┐┌─────────┐┌─────────────┐ ░                                                                        
q_0: ────────────────────────────────────────────────────────────────────░─┤ Ry(π) ├┤ Ry(π/3) ├┤ Ry(0.67967) ├─░────────────────────────────────────────────────────────────────────────
        ┌───┐   ┌─────────┐                                        ┌───┐ ░ └───┬───┘└────┬────┘└──────┬──────┘ ░ ┌───┐                                                 ┌──────────┐┌───┐
q_1: ───┤ H ├───┤ P(3π/2) ├────■──────────────────X───────■────────┤ H ├─░─────o─────────■────────────■────────░─┤ H ├─■─────────────X────────────────────────────■────┤ P(-3π/2) ├┤ H ├
        ├───┤   ├─────────┤    │                  │ ┌───┐ │P(-π/2) └───┘ ░     │         │            │        ░ └───┘ │P(π/2) ┌───┐ │            ┌──────────┐    │    └──┬───┬───┘└───┘
q_2: ───┤ H ├───┤ P(3π/4) ├────┼──────────■───────X─┤ H ├─■──────────────░─────■─────────o────────────■────────░───────■───────┤ H ├─X──────■─────┤ P(-3π/4) ├────┼───────┤ H ├─────────
     ┌──┴───┴──┐└─────────┘┌───┴────┐┌────┴─────┐   └───┘                ░                                     ░               └───┘   ┌────┴────┐└──────────┘┌───┴───┐   └───┘         
q_3: ┤ Ry(π/3) ├───────────┤ Rx(-π) ├┤ Rx(-π/2) ├────────────────────────░─────────────────────────────────────░───────────────────────┤ Rx(π/2) ├────────────┤ Rx(π) ├─────────────────
     └─────────┘           └────────┘└──────────┘                        ░                                     ░                       └─────────┘            └───────┘                 
A = [[1.5, 0.5], [0.5, 1.5]]  eigenvalues (1, 2)  kappa = 2.0
b = RY(theta)|0>, clock after QPE for b = |0>: [0.  0.5 0.5 0. ] (m = 1 and m = 2)
theta   | P(anc=1) | x from HHL          | x classical         | fidelity
+0.000  | 0.6250   | [ 0.9487 -0.3162]   | [ 0.9487 -0.3162]   | 1.000000
+3.142  | 0.6250   | [-0.3162  0.9487]   | [-0.3162  0.9487]   | 1.000000
+1.571  | 0.2500   | [0.7071 0.7071]     | [0.7071 0.7071]     | 1.000000
+1.047  | 0.3002   | [0.9573 0.2893]     | [0.9573 0.2893]     | 1.000000
+2.094  | 0.3002   | [0.2893 0.9573]     | [0.2893 0.9573]     | 1.000000
-0.785  | 0.8902   | [ 0.8358 -0.549 ]   | [ 0.8358 -0.549 ]   | 1.000000
+1.000  | 0.3094   | [0.9677 0.252 ]     | [0.9677 0.252 ]     | 1.000000

```

## Run it
```
python levels/L5_fourier_algorithms/L5_09_hhl_2x2/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Rotation controlled on clock = m | `RYGate(θ).control(2, ctrl_state=…)`, bits **reversed** | `qml.ctrl(qml.RY(θ, wires=0), control=…, control_values=…)` | `cirq.ry(θ).on(a).controlled_by(…, control_values=…)` |
| Undo phase estimation | `qpe.inverse()` | `qml.adjoint(phase_estimation)()` | `cirq.inverse(ops)` |
| Phase on control | `qc.p(φ, c)` | `qml.PhaseShift(φ, wires=c)` | `cirq.Z(c) ** (φ/π)` |

## Buggy variant
`buggy/*_eigenvalue_not_inverted.py`: the ancilla rotation uses sin = λ/3 instead of C/λ, so the circuit computes **A·b** instead of **A⁻¹·b**.

| Test | Catches the bug? |
|---|---|
| measured x probabilities, b = \|0⟩, \|1⟩, \|+⟩ | **no**: identical to the correct code |
| measured x probabilities, general b (e.g. θ = π/3) | **yes** |
| P(ancilla = 1) vs ‖C·A⁻¹b‖² | **yes**: 0.278 instead of 0.625 for b = \|0⟩ |
| fidelity with the classical x (amplitudes, signs included) | **yes**: 0.64 for b = \|0⟩ |

Why it hides: for this A, A⁻¹ = Z·A·Z / det(A). So A·b and A⁻¹·b differ only by **signs** for b = \|0⟩ or \|1⟩, and measurement probabilities cannot see signs.

**Testing lesson:** an output that only checks probabilities is a weak oracle for algorithms whose answer lives in amplitudes. Test with general inputs and compare amplitudes (fidelity) or an extra quantity such as the success probability.

## Exercise
Change A to [[2, 1], [1, 2]] = 2·I + X (eigenvalues 1 and 3) and update the phase and RX angles to match. Does the clock still read λ exactly with t = π/2? Then try eigenvalues 1 and 1.5: what happens to the fidelity, and why?

## What I learned
- Solve A x = b by inverting eigenvalues; condition number.
- Bug to watch for: the ancilla rotation uses sin = λ/3 instead of C/λ, so the circuit computes A·b instead of A⁻¹·b.
- Testing: an output that only checks probabilities is a weak oracle for algorithms whose answer lives in amplitudes. Test with general inputs and compare amplitudes (fidelity) or an extra quantity such as the success probability.
