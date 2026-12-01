# L5-04 · Quantum phase estimation

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.2 Phase estimation |
| Concept | Read the eigenphase of U with controlled-U powers + inverse QFT |
| Qubits | 4 (3 counting + 1 target) |
| Prerequisites | L5-02, L3-07, L3-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
If U\|ψ⟩ = e^(2πiφ)\|ψ⟩, phase estimation finds φ.

| Step | Operation |
|---|---|
| 1 | target → eigenstate \|ψ⟩; H on the 3 counting qubits |
| 2 | counting qubit j controls **U^(2^(n−1−j))**: q0 → U⁴, q1 → U², q2 → U¹ |
| 3 | inverse QFT on the counting register (L5-02), measure m → **φ ≈ m/8** |

Step 2 is phase kickback (L3-01, L3-07): qubit j picks up the phase 2π·φ·2^(n−1−j), which is exactly the phase state that L5-02's inverse QFT reads out. U is a general 2×2 matrix here; U^(2^k) is made by repeating controlled-U.

| U | Eigenstate | φ | Result |
|---|---|---|---|
| T, S, P(3π/4), Z, P(5π/4) | \|1⟩ | 1/8 … 5/8 | exact, P = 1 |
| X | \|−⟩ (eigenvalue −1) | 1/2 | exact, P = 1 |
| P(2π/3) | \|1⟩ | 1/3 | 3/8 (closest), P = 0.69 |
| T | \|+⟩ (**not** an eigenstate) | — | 0 or 1/8, 50% each |

**Why it matters:** this is the engine of Shor's algorithm (L5-06), quantum counting (L5-05) and amplitude estimation (L5-12). More counting qubits give more digits of φ.

## Expected output
```

     ┌───┐ ░                                     ░                        »
q_0: ┤ H ├─░───■────■────■────■──────────────────░──X─────────────────────»
     ├───┤ ░   │    │    │    │                  ░  │                ┌───┐»
q_1: ┤ H ├─░───┼────┼────┼────┼────■────■────────░──┼───────■────────┤ H ├»
     ├───┤ ░   │    │    │    │    │    │        ░  │ ┌───┐ │P(-π/2) └───┘»
q_2: ┤ H ├─░───┼────┼────┼────┼────┼────┼────■───░──X─┤ H ├─■─────────────»
     ├───┤ ░ ┌─┴─┐┌─┴─┐┌─┴─┐┌─┴─┐┌─┴─┐┌─┴─┐┌─┴─┐ ░    └───┘               »
q_3: ┤ X ├─░─┤ U ├┤ U ├┤ U ├┤ U ├┤ U ├┤ U ├┤ U ├─░────────────────────────»
     └───┘ ░ └───┘└───┘└───┘└───┘└───┘└───┘└───┘ ░                        »
«                         ┌───┐
«q_0: ─■─────────■────────┤ H ├
«      │         │P(-π/2) └───┘
«q_1: ─┼─────────■─────────────
«      │P(-π/4)                
«q_2: ─■───────────────────────
«                              
«q_3: ─────────────────────────
«                              
U          | true phi | estimate | P(best) | P over m = 0..7
T          | 0.1250   | 0.1250   | 1.000   | [0. 1. 0. 0. 0. 0. 0. 0.]
S          | 0.2500   | 0.2500   | 1.000   | [0. 0. 1. 0. 0. 0. 0. 0.]
P(3pi/4)   | 0.3750   | 0.3750   | 1.000   | [0. 0. 0. 1. 0. 0. 0. 0.]
Z          | 0.5000   | 0.5000   | 1.000   | [0. 0. 0. 0. 1. 0. 0. 0.]
P(5pi/4)   | 0.6250   | 0.6250   | 1.000   | [0. 0. 0. 0. 0. 1. 0. 0.]
X on |->   | 0.5000   | 0.5000   | 1.000   | [0. 0. 0. 0. 1. 0. 0. 0.]
P(2pi/3)   | 0.3333   | 0.3750   | 0.688   | [0.016 0.032 0.175 0.688 0.047 0.019 0.013 0.012]
T with |+> (NOT an eigenstate): [0.5 0.5 0.  0.  0.  0.  0.  0. ] -> 0 (from |0>, phi = 0) or 1 (from |1>, phi = 1/8)

```

## Run it
```
python levels/L5_fourier_algorithms/L5_04_phase_estimation/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Controlled-U from a matrix | `UnitaryGate(U).control(1)` | `qml.ControlledQubitUnitary(U, wires=[c, t])` | `cirq.MatrixGate(U).controlled()` |
| Inverse QFT | hand-built (L5-02) | `qml.adjoint(qml.QFT)` | `cirq.qft(..., inverse=True)` |
| Built-in QPE (not used here) | `PhaseEstimation` | `qml.QuantumPhaseEstimation` | (none used) |

## Buggy variant
`buggy/*_controlled_powers_reversed.py`: counting qubit j applies **U^(2^j)** instead of U^(2^(n−1−j)). That's the layout of textbook code written for Qiskit's little-endian order, used here where q0 is the most significant bit.

| Test | Catches the bug? |
|---|---|
| φ = 0 | no |
| φ = 3/8 or 5/8, "is the right answer the most likely?" | no: it is, with P = 0.73 |
| "Estimate the phase of T" | **yes**: gives 0.5 |
| "P(right answer) = 1" for any φ = m/8, m ≠ 0 | **yes** |

**Argmax and ties:** for S and Z the buggy output has several equally likely outcomes. Which one `argmax` returns then depends on tiny rounding differences: Qiskit picks a different value from PennyLane and Cirq, and for S it happens to pick the right answer. Never test on argmax when ties are possible.

**Testing lesson:** "the most likely outcome is correct" is a weak oracle. When the theory says a probability is exactly 1, test for 1.

## Exercise
Estimate the phase of T. Then add a 4th counting qubit: what does P(2π/3) give now, and how close is it to 1/3?

## What I learned
- Read the eigenphase of U with controlled-U powers + inverse QFT.
- Bug to watch for: counting qubit j applies U^(2^j) instead of U^(2^(n−1−j)). That's the layout of textbook code written for Qiskit's little-endian order, used here where q0 is the most significant bit.
- Testing: "the most likely outcome is correct" is a weak oracle. When the theory says a probability is exactly 1, test for 1.
