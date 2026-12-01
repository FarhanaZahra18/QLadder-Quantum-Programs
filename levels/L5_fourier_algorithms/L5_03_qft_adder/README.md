# L5-03 · QFT adder (Draper)

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.1 Fourier transform |
| Concept | Addition in Fourier space: a + b as phase rotations, no carry qubits |
| Qubits | 6 (3 for a, 3 for b) |
| Prerequisites | L5-02, L3-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
\|a⟩\|b⟩ → \|a⟩\|a + b mod 8⟩, using the QFT instead of carry logic.

| Step | Operation |
|---|---|
| 1 | QFT on b: b becomes a **phase** (each qubit j of b carries 2π·b·2^(n−1−j)/8, L5-02) |
| 2 | add a's phase: controlled-P(2π·2^(n−1−i)·2^(n−1−j)/8) from each bit aᵢ to each b qubit j |
| 3 | inverse QFT on b: the new phase is read back as the number a + b |

Adding in Fourier space is just **adding angles**, and angles wrap round at 2π, which gives "mod 8" for free. Of the 9 (aᵢ, bⱼ) pairs, only **6 need a gate**; the other 3 angles are whole multiples of 2π.

| | Toffoli adder (L3-08) | Draper adder |
|---|---|---|
| Extra qubits | carry qubits | **none** |
| Gates used | Toffoli, CNOT | QFT, controlled phases |

If a is in superposition, all the sums are computed at once: a = 0 or 1 with b = 5 gives (a, b) = (0, 5) or (1, 6), each 50%, entangled.

## Expected output
```

           ░                                                              »
q_0: ──────░─────────────────────────────────────────────────■────────────»
     ┌───┐ ░                                                 │            »
q_1: ┤ X ├─░───────────────────────────────────────■─────────┼────────────»
     ├───┤ ░                                       │         │            »
q_2: ┤ X ├─░───────────────────────────────────────┼─────────┼──────■─────»
     ├───┤ ░ ┌───┐                                 │         │      │P(π) »
q_3: ┤ X ├─░─┤ H ├─■────────■──────────────────────┼──────X──┼──────■─────»
     ├───┤ ░ └───┘ │P(π/2)  │       ┌───┐          │P(π)  │  │            »
q_4: ┤ X ├─░───────■────────┼───────┤ H ├─■────────■──────┼──┼────────────»
     └───┘ ░                │P(π/4) └───┘ │P(π/2)  ┌───┐  │  │P(π)        »
q_5: ──────░────────────────■─────────────■────────┤ H ├──X──■────────────»
           ░                                       └───┘                  »
«                                                                           »
«q_0: ──────────────────────────────────────────────────────────────────────»
«                                                                           »
«q_1: ─■────────────────────────────────────────────────────────────────────»
«      │                                                                    »
«q_2: ─┼────────■────────■──────────────────────────────────────────────────»
«      │        │        │                                                  »
«q_3: ─┼────────┼────────┼────────X──────────────────────■─────────■────────»
«      │        │P(π/2)  │        │                ┌───┐ │         │P(-π/2) »
«q_4: ─┼────────■────────┼────────┼───────■────────┤ H ├─┼─────────■────────»
«      │P(π/2)           │P(π/4)  │ ┌───┐ │P(-π/2) └───┘ │P(-π/4)           »
«q_5: ─■─────────────────■────────X─┤ H ├─■──────────────■──────────────────»
«                                   └───┘                                   »
«          
«q_0: ─────
«          
«q_1: ─────
«          
«q_2: ─────
«     ┌───┐
«q_3: ┤ H ├
«     └───┘
«q_4: ─────
«          
«q_5: ─────
«          
a + b mod 8:
    0+0=0  0+1=1  0+2=2  0+3=3  0+4=4  0+5=5  0+6=6  0+7=7
    1+0=1  1+1=2  1+2=3  1+3=4  1+4=5  1+5=6  1+6=7  1+7=0
    2+0=2  2+1=3  2+2=4  2+3=5  2+4=6  2+5=7  2+6=0  2+7=1
    3+0=3  3+1=4  3+2=5  3+3=6  3+4=7  3+5=0  3+6=1  3+7=2
    4+0=4  4+1=5  4+2=6  4+3=7  4+4=0  4+5=1  4+6=2  4+7=3
    5+0=5  5+1=6  5+2=7  5+3=0  5+4=1  5+5=2  5+6=3  5+7=4
    6+0=6  6+1=7  6+2=0  6+3=1  6+4=2  6+5=3  6+6=4  6+7=5
    7+0=7  7+1=0  7+2=1  7+3=2  7+4=3  7+5=4  7+6=5  7+7=6
a always unchanged: True
a = 0 or 1 in superposition, b = 5 -> 'a b': {'000101': 0.5, '001110': 0.5}

```

## Run it
```
python levels/L5_fourier_algorithms/L5_03_qft_adder/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| QFT on b | hand-built (as in L5-01/L5-02) | `qml.QFT`, `qml.adjoint(qml.QFT)` | `cirq.qft(*b)`, `cirq.qft(*b, inverse=True)` |
| Controlled phase | `qc.cp(θ, aᵢ, bⱼ)` | `qml.ControlledPhaseShift(θ, wires=[aᵢ, bⱼ])` | `cirq.CZPowGate(exponent=θ/π)` |

Qiskit's built-in `QFTGate` would need its qubits reversed (L5-01), so the Qiskit version builds the QFT by hand.

## Buggy variant
`buggy/*_rotation_index_reversed.py`: the weight of bit aᵢ is 2^i instead of 2^(n−1−i). The circuit then adds **reverse(a)** (a's bits read backwards).

| Test | Catches the bug? |
|---|---|
| a palindromic: 0, 2 (010), 5 (101), 7 (111), e.g. "2 + 3 = 5" | no |
| a = 1, 3, 4 or 6, e.g. 1 + 1 | **yes**: gives 5 (adds 100 = 4) |

**Testing lesson:** half of all 3-bit numbers read the same backwards, so hand-picked examples often hide bit-order bugs. Run the full table (only 64 cases here).

## Exercise
Make a **constant** adder (add a fixed number, e.g. 3, with no a register): which single-qubit phase gates replace the controlled ones?

## What I learned
- Addition in Fourier space: a + b as phase rotations, no carry qubits.
- Bug to watch for: the weight of bit aᵢ is 2^i instead of 2^(n−1−i). The circuit then adds reverse(a) (a's bits read backwards).
- Testing: half of all 3-bit numbers read the same backwards, so hand-picked examples often hide bit-order bugs. Run the full table (only 64 cases here).
