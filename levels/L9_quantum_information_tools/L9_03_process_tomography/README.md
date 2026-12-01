# L9-03 · Process tomography (1 qubit)

| | |
|---|---|
| Level | L9 Quantum information tools · 9.1 Comparing states |
| Concept | Rebuild an unknown channel as a Pauli transfer matrix and a Choi state |
| Qubits | 1 |
| Prerequisites | L9-02, L9-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
1. Send |0⟩, |1⟩, |+⟩, |+i⟩ through the channel; rebuild each output by state tomography (X, Y, Z).
2. Linearity gives the image of every Pauli: E(I) = E(0) + E(1), E(Z) = E(0) − E(1), E(X) = 2E(+) − E(I), E(Y) = 2E(+i) − E(I).
3. **Pauli transfer matrix** R[i][j] = ½ Tr(Pᵢ E(Pⱼ)). **Choi state** Λ = ¼ Σ Pᵀ ⊗ E(P).
4. Valid channel (CPTP) ⇔ Λ ≥ 0 and Tr_system Λ = I/2.

| Channel | Process fidelity with the gate | Note |
|---|---|---|
| H | 1.0000 | PTM swaps X and Z, flips Y |
| RX(0.5), amplitude damping 0.3 | 0.8433 | R[Z][I] = 0.3: not unital |
| S, depolarising 0.1 | 0.9000 | Bloch vector shrinks to 0.867 |
| full dephasing | | only I and Z survive |

All Choi states match the ones built directly from the Kraus operators.

## Expected output
```

hadamard: CPTP True, process fidelity with H 1.0000
  Pauli transfer matrix (rows I X Y Z):
  [[ 1. -0.  0.  0.]
   [ 0.  0.  0.  1.]
   [ 0.  0. -1.  0.]
   [ 0.  1.  0.  0.]]
rx_damped: CPTP True, process fidelity with RX(0.5) 0.8433
  Pauli transfer matrix (rows I X Y Z):
  [[ 1.     0.     0.     0.   ]
   [ 0.     0.837  0.     0.   ]
   [ 0.    -0.     0.734 -0.401]
   [ 0.3    0.     0.336  0.614]]
s_depolarised: CPTP True, process fidelity with S 0.9000
  Pauli transfer matrix (rows I X Y Z):
  [[ 1.     0.     0.     0.   ]
   [ 0.     0.    -0.867  0.   ]
   [ 0.     0.867  0.     0.   ]
   [ 0.     0.     0.     0.867]]
dephasing: CPTP True
  Pauli transfer matrix (rows I X Y Z):
  [[1. 0. 0. 0.]
   [0. 0. 0. 0.]
   [0. 0. 0. 0.]
   [0. 0. 0. 1.]]

```

## Run it
```
python levels/L9_quantum_information_tools/L9_03_process_tomography/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Amplitude damping | `Kraus([...])` | `qml.AmplitudeDamping(γ)` | `cirq.amplitude_damp(γ)` |
| Dephasing | `Kraus([...])` | `qml.PhaseFlip(p)` | `cirq.phase_flip(p)` |
| Built-in process tomography | `qiskit-experiments` `ProcessTomography` (separate package, not used) | none | none |

## Buggy variant
`buggy/*_missing_s_gate.py`: the |+i⟩ input is prepared without its S gate, so it is |+⟩ again.

| Test | Catches the bug? |
|---|---|
| trace preservation (Tr_system Λ = I/2) | **no** |
| outputs for \|0⟩, \|1⟩, \|+⟩ | **no** |
| full dephasing channel | **no**: X and Y both map to 0 |
| Choi state ≥ 0 | **yes**: lowest eigenvalue −0.35 for H |
| process fidelity of H = 1 | **yes** |

**Testing lesson:** check that the rebuilt channel is completely positive, not only trace preserving. A wrong input state breaks positivity at once.

## Exercise
With the buggy code, what process fidelity do you expect for the identity channel? Predict, then check with `common.process_fidelity`.

## What I learned
- Rebuild an unknown channel as a Pauli transfer matrix and a Choi state.
- Bug to watch for: the |+i⟩ input is prepared without its S gate, so it is |+⟩ again.
- Testing: check that the rebuilt channel is completely positive, not only trace preserving. A wrong input state breaks positivity at once.
