# L5-01 · Quantum Fourier Transform

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.1 Fourier transform |
| Concept | The DFT on amplitudes, built from H, controlled phases and swaps |
| Qubits | 3 |
| Prerequisites | L2-03, L2-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
The QFT is the discrete Fourier transform applied to the amplitudes of a quantum state:

QFT\|x⟩ = (1/√N) Σₖ e^(2πi·xk/N) \|k⟩,  N = 2ⁿ (q0 = most significant bit)

| Step | Gates |
|---|---|
| For each qubit j | H on qⱼ, then controlled-phase 2π/2^(k−j+1) from every later qubit k (L2-03) |
| At the end | SWAP q0 ↔ q2 to put the output bits in order (L2-04) |

For n qubits that is n H gates, n(n−1)/2 controlled phases and ⌊n/2⌋ swaps: **O(n²)** gates, versus O(n·2ⁿ) for the classical FFT on 2ⁿ numbers.

**Why it matters:** a state that repeats with period r turns into peaks at multiples of N/r. That is how Shor (L5-06) and phase estimation (L5-04) read out a period or a phase.

| Input | QFT output |
|---|---|
| \|000⟩ | uniform: every outcome 1/8 |
| period 2: x = 0, 2, 4, 6 | peaks at 0 and 4 (multiples of 8/2) |
| period 4: x = 0, 4 | peaks at 0, 2, 4, 6 (multiples of 8/4) |

Every implementation is checked against the DFT matrix and against the framework's own built-in QFT.

## Expected output
```

     ┌───┐                                        
q_0: ┤ H ├─■────────■───────────────────────────X─
     └───┘ │P(π/2)  │       ┌───┐               │ 
q_1: ──────■────────┼───────┤ H ├─■─────────────┼─
                    │P(π/4) └───┘ │P(π/2) ┌───┐ │ 
q_2: ───────────────■─────────────■───────┤ H ├─X─
                                          └───┘   
hand-built QFT == DFT matrix: True
built-in QFTGate (qubits reversed) == DFT: True
QFT|000>: probabilities [0.125 0.125 0.125 0.125 0.125 0.125 0.125 0.125] (uniform)
QFT|101>: amplitudes    [ 0.354+0.j    -0.25 -0.25j   0.   +0.354j  0.25 -0.25j  -0.354+0.j
  0.25 +0.25j  -0.   -0.354j -0.25 +0.25j ]
period r = 2: peaks at [0, 4]  (multiples of N/r = 4)
period r = 4: peaks at [0, 2, 4, 6]  (multiples of N/r = 2)

```
Values like `-0.` are just zero with a sign; they differ between machines.

## Run it
```
python levels/L5_fourier_algorithms/L5_01_quantum_fourier_transform/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Controlled phase | `qc.cp(θ, ctrl, tgt)` | `qml.ControlledPhaseShift(θ, wires=[ctrl, tgt])` | `cirq.CZPowGate(exponent=θ/π)` |
| Built-in QFT | `QFTGate(n)` | `qml.QFT(wires=...)` | `cirq.qft(*qubits)` |
| Built-in's bit order | **little-endian**: place on qubits `[2, 1, 0]` to match the textbook | q0 first | q0 first |

## Buggy variant
`buggy/*_missing_final_swaps.py`: the final SWAPs are left out, so the output bits come out reversed (the matrix is the DFT with its rows bit-reversed).

| Test | Catches the bug? |
|---|---|
| "QFT of \|000⟩ is uniform" | no |
| probabilities for **any** basis input | no: always uniform, 1/8 each |
| period-2 input: peaks at 0 and 4 | **yes**: peaks at 0 and 1 |
| full matrix vs DFT | **yes** |

**Testing lesson:** the QFT's work is all in the *phases*, and every basis input gives a uniform distribution. Test it with inputs whose output is *not* uniform (periodic states), or compare the matrix.

## Exercise
Apply the QFT to \|000⟩ by hand: why is every amplitude exactly 1/√8? Then predict the peaks for a period-8 input (just \|000⟩ again).

## What I learned
- The DFT on amplitudes, built from H, controlled phases and swaps.
- Bug to watch for: the final SWAPs are left out, so the output bits come out reversed (the matrix is the DFT with its rows bit-reversed).
- Testing: the QFT's work is all in the *phases*, and every basis input gives a uniform distribution. Test it with inputs whose output is *not* uniform (periodic states), or compare the matrix.
