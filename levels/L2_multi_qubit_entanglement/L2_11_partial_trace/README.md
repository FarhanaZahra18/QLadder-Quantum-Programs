# L2-11 · Partial trace: one qubit of an entangled pair

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.2 Entangled states |
| Concept | Reduced density matrix; entangled halves are mixed |
| Qubits | 2 |
| Prerequisites | L2-06, L1-10 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A two-qubit state has no "state of qubit 0" in the usual sense. What we can compute is qubit 0's **reduced density matrix**: ignore ("trace out") qubit 1 and keep a 2×2 matrix ρ that predicts every measurement you could do on qubit 0 alone.

| Whole state | Qubit 0 alone | Purity Tr(ρ²) | Bloch vector |
|---|---|---|---|
| Product \|+⟩\|0⟩ | \|+⟩⟨+\| (pure) | 1 | (1, 0, 0), on the surface |
| Bell \|Φ+⟩ | I/2 (**maximally mixed**) | 0.5 | (0, 0, 0), the **centre** |

The Bell pair as a whole is a perfectly known pure state, yet each half alone is pure randomness. All the information sits in the **correlation** between them: a defining feature of entanglement.

## Expected output
```
bell     qubit 0 alone:
[[0.5 0. ]
 [0.  0.5]]
  purity = 0.50   Bloch = [0. 0. 0.]
product  qubit 0 alone:
[[0.5 0.5]
 [0.5 0.5]]
  purity = 1.00   Bloch = [1. 0. 0.]
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_11_partial_trace/qiskit_impl.py
```

## Framework differences: careful!
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Call | `partial_trace(sv, [1])` | `qml.density_matrix(wires=[0])` | `cirq.density_matrix_from_state_vector(sv, indices=[0])` |
| The list means | qubits to **REMOVE** | wires to **KEEP** | qubits to **KEEP** |

All three calls above give qubit 0's matrix, using **different** numbers. Verified in qiskit 2.6.2, pennylane 0.45.1, cirq 1.7.0.

`common.py` has the NumPy helpers for purity and the Bloch vector of a density matrix.

## Buggy variant
`buggy/*_wrong_qubit_traced.py`: mixes up "remove" and "keep", so the wrong qubit is traced out.
On a Bell state the bug is **invisible**: both halves are I/2. Only an asymmetric state like \|+⟩\|0⟩ exposes it.
Lesson: test with inputs that break symmetry.

## Exercise
Compute the reduced state of one qubit of the W state (L2-09). What is its purity? Is it more or less mixed than half a Bell pair?

## What I learned
- Reduced density matrix; entangled halves are mixed.
- Bug to watch for: mixes up "remove" and "keep", so the wrong qubit is traced out.
