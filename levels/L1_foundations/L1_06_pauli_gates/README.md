# L1-06 · Pauli gates X, Y, Z

| | |
|---|---|
| Level | L1 Foundations · 1.2 Single-qubit gates |
| Concept | Bit flips and phase (sign) flips |
| Qubits | 1 |
| Prerequisites | L1-05 |
| Frameworks | Qiskit · PennyLane · Cirq |

## The three gates
| Gate | Matrix | What it does |
|---|---|---|
| X | [[0, 1], [1, 0]] | Flips the bit: \|0⟩ ↔ \|1⟩ |
| Y | [[0, −i], [i, 0]] | Flips the bit **and** the sign, with a factor *i* |
| Z | [[1, 0], [0, −1]] | Flips the sign of \|1⟩, leaves \|0⟩ alone |

## What it does
Applies each gate to \|0⟩, \|1⟩ and \|+⟩ and prints the exact statevector.

| | on \|0⟩ | on \|1⟩ | on \|+⟩ |
|---|---|---|---|
| X | \|1⟩ | \|0⟩ | \|+⟩ (no change!) |
| Y | *i*\|1⟩ | −*i*\|0⟩ | −*i*\|−⟩ |
| Z | \|0⟩ (no change) | −\|1⟩ | \|−⟩ |

Two surprises worth noting: X does nothing to \|+⟩, and Z does nothing to \|0⟩. Whether a gate "changes" a state depends on the state.

## Expected output
```
X|0> = [0.+0.j 1.+0.j]
X|1> = [1.+0.j 0.+0.j]
X|+> = [0.707+0.j 0.707+0.j]
Y|0> = [0.+0.j 0.+1.j]
Y|1> = [0.-1.j 0.+0.j]
Y|+> = [0.-0.707j 0.+0.707j]
Z|0> = [1.+0.j 0.+0.j]
Z|1> = [ 0.+0.j -1.+0.j]
Z|+> = [ 0.707+0.j -0.707+0.j]
```

## Run it
```
python levels/L1_foundations/L1_06_pauli_gates/qiskit_impl.py
```

## Framework differences
- **Qiskit:** `qc.x(0)`, `qc.y(0)`, `qc.z(0)`
- **PennyLane:** `qml.PauliX/Y/Z(wires=0)` (short forms `qml.X/Y/Z` also exist)
- **Cirq:** `cirq.X(q)`, `cirq.Y(q)`, `cirq.Z(q)`
- PennyLane and Cirq may print `-0.` for Z\|0⟩. That's a floating-point "negative zero": it equals 0.

## Buggy variant
`buggy/*_x_is_z.py`: a typo maps "X" to the Z gate. On \|0⟩ alone it can look fine in some checks (Z\|0⟩ = \|0⟩), but the full table test catches it.
Lesson: test a gate on **several** input states, not just \|0⟩.

## Exercise
Check that Y = *i*·X·Z by applying Z then X to \|1⟩ and comparing with Y\|1⟩.

## What I learned
- Bit flips and phase (sign) flips.
- Bug to watch for: a typo maps "X" to the Z gate. On |0⟩ alone it can look fine in some checks (Z|0⟩ = |0⟩), but the full table test catches it.
