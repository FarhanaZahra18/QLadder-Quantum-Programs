# L6-04 · VQE for a simple Hamiltonian

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.2 Optimisation |
| Concept | Variational quantum eigensolver for the 2-qubit Heisenberg model |
| Qubits | 2 |
| Prerequisites | L6-01, L6-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Finds the ground energy of **H = XX + YY + ZZ** (2-qubit Heisenberg model) with a quantum–classical loop:

| Step | What happens |
|---|---|
| Ansatz | RY(t0)·RY(t1), CNOT, RY(t2)·RY(t3), 4 parameters |
| Energy | E(t) = ⟨ψ(t)\|H\|ψ(t)⟩ (L6-01) |
| Gradient | parameter shift (L6-02) |
| Optimiser | gradient descent, lr 0.1, 100 steps, start (0.1, 0.2, 0.3, 0.4) |
| Check | exact E0 from diagonalising H |

| Hamiltonian | Exact ground state | E0 |
|---|---|---|
| XX + YY + ZZ | singlet (\|01⟩ − \|10⟩)/√2, entangled | −3 |
| Z0 + Z1 + 0.5·X0 (control case) | a product state | −1 − √1.25 = −2.118 |

The hand-written optimiser follows exactly the same path in all three frameworks.

## Expected output
```

     ┌─────────┐     ┌─────────┐
q_0: ┤ Ry(0.1) ├──■──┤ Ry(0.3) ├
     ├─────────┤┌─┴─┐├─────────┤
q_1: ┤ Ry(0.2) ├┤ X ├┤ Ry(0.4) ├
     └─────────┘└───┘└─────────┘
Heisenberg XX+YY+ZZ: E after steps 0/10/50/100 = +0.9569, -0.9400, -3.0000, -3.0000 | exact E0 = -3.0000 | fidelity with ground state 1.000000
product Z0+Z1+0.5X0: E after steps 0/10/50/100 = +1.9220, +0.4738, -2.1176, -2.1180 | exact E0 = -2.1180 | fidelity with ground state 1.000000
Heisenberg VQE state (q0 first): [ 0.      0.7071 -0.7071 -0.    ]  singlet = (|01> - |10>)/sqrt(2)

```

## Run it
```
python levels/L6_variational_hybrid/L6_04_vqe_simple_hamiltonian/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Energy | `Statevector(qc).expectation_value(SparsePauliOp)` | `qml.expval(qml.Hamiltonian(…))` | `simulate_expectation_values(c, [PauliSum])` |
| Built-in VQE / optimiser | `qiskit_algorithms` (separate package, not used) | `qml.GradientDescentOptimizer` etc. (not used) | none |

## Buggy variant
`buggy/*_ansatz_not_entangling.py`: the CNOT is missing, so the ansatz only makes product states and can't reach the singlet.

| Test | Catches the bug? |
|---|---|
| energy went down | **no** |
| optimiser converged (last step changes E by < 10⁻⁹) | **no** |
| variational bound E ≥ E0 | **no**: always true |
| Hamiltonian with a product ground state | **no**: reaches −2.118 exactly |
| final E vs exact E0 = −3 | **yes**: stuck at −1 |
| fidelity with the singlet | **yes**: 0.5 |

**Testing lesson:** a smoothly converging VQE can still be wrong, because the ansatz limits what it can reach. Compare against the exact answer on a small case with an entangled ground state.

## Exercise
Add a second layer (CNOT, then RY·RY, 6 parameters). Does it still reach −3? Then try H = XX + YY + ZZ + 3·(Z0 + Z1): which state is the ground state now, and does the buggy ansatz find it?

## What I learned
- Variational quantum eigensolver for the 2-qubit Heisenberg model.
- Bug to watch for: the CNOT is missing, so the ansatz only makes product states and can't reach the singlet.
- Testing: a smoothly converging VQE can still be wrong, because the ansatz limits what it can reach. Compare against the exact answer on a small case with an entangled ground state.
