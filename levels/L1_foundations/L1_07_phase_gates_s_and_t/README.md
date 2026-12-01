# L1-07 · Phase gates S and T

| | |
|---|---|
| Level | L1 Foundations · 1.2 Single-qubit gates |
| Concept | Relative phase, invisible to measurement |
| Qubits | 1 |
| Prerequisites | L1-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## The gates
| Gate | Matrix | Effect on \|1⟩ | Turn |
|---|---|---|---|
| S | diag(1, *i*) | \|1⟩ → *i*\|1⟩ | 90° |
| S† | diag(1, −*i*) | \|1⟩ → −*i*\|1⟩ | −90° |
| T | diag(1, e^(iπ/4)) | \|1⟩ → e^(iπ/4)\|1⟩ | 45° |
| T† | diag(1, e^(−iπ/4)) | \|1⟩ → e^(−iπ/4)\|1⟩ | −45° |

All leave \|0⟩ alone. Relations: **T·T = S**, **S·S = Z**, **S·S† = I**.

## What it does
Applies each gate to \|0⟩, \|1⟩ and \|+⟩. The statevector changes, but **probabilities never do**: always [0.5, 0.5] for \|+⟩.
The phase is real, but you need interference (L1-09) or a basis change (L1-12) to see it in counts.

## Expected output
```
  S|0> = [1.+0.j 0.+0.j]   probabilities [1. 0.]
  S|1> = [0.+0.j 0.+1.j]   probabilities [0. 1.]
  S|+> = [0.707+0.j    0.   +0.707j]   probabilities [0.5 0.5]
Sdg|0> = [1.+0.j 0.+0.j]   probabilities [1. 0.]
Sdg|1> = [0.+0.j 0.-1.j]   probabilities [0. 1.]
Sdg|+> = [0.707+0.j    0.   -0.707j]   probabilities [0.5 0.5]
  T|0> = [1.+0.j 0.+0.j]   probabilities [1. 0.]
  T|1> = [0.   +0.j    0.707+0.707j]   probabilities [0. 1.]
  T|+> = [0.707+0.j  0.5  +0.5j]   probabilities [0.5 0.5]
Tdg|0> = [1.+0.j 0.+0.j]   probabilities [1. 0.]
Tdg|1> = [0.   +0.j    0.707-0.707j]   probabilities [0. 1.]
Tdg|+> = [0.707+0.j  0.5  -0.5j]   probabilities [0.5 0.5]
```

## Run it
```
python levels/L1_foundations/L1_07_phase_gates_s_and_t/qiskit_impl.py
```

## Framework differences
- **Qiskit:** `qc.s`, `qc.sdg`, `qc.t`, `qc.tdg`
- **PennyLane:** `qml.S`, `qml.T`; inverses with `qml.adjoint(qml.S)`
- **Cirq:** `cirq.S`, `cirq.T`; inverses as powers `cirq.S**-1`

## Buggy variant
`buggy/*_s_not_sdg.py`: S† written as S. The sign of the phase is wrong (+*i* instead of −*i*), but **probabilities are identical**, so any test that only looks at counts passes.
The test proves both: the statevector check catches it, the probability check doesn't.
This is a key lesson for quantum testing: some bugs are invisible to measurement.

## Exercise
Apply T four times to \|1⟩. Which single gate gives the same result?

## What I learned
- Relative phase, invisible to measurement.
- Bug to watch for: S† written as S. The sign of the phase is wrong (+*i* instead of −*i*), but probabilities are identical, so any test that only looks at counts passes.
