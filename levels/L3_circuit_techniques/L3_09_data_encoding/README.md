# L3-09 · Basis, angle and amplitude encoding

| | |
|---|---|
| Level | L3 Circuit techniques · 3.2 Arithmetic & data |
| Concept | Three ways to load classical data into qubits |
| Qubits | 1–8 |
| Prerequisites | L1-02, L1-08, L3-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Quantum machine learning (L6) starts by turning numbers into a quantum state. Three standard ways:

| Encoding | Data | Qubits for n values | Circuit |
|---|---|---|---|
| Basis | bitstring, e.g. `101` | n | X where the bit is 1 → \|101⟩ |
| Angle | n real numbers in [0, x_max] | n | RY(π·x/x_max) on each qubit |
| Amplitude | n real numbers | ⌈log₂ n⌉ | state whose amplitudes are x/‖x‖ |

- **Angle:** each qubit gives P(1) = sin²(π·x/(2·x_max)). Rescaling to [0, π] keeps 0 and x_max distinct (\|0⟩ vs \|1⟩). Without it, values more than 2π apart would land on the same state.
- **Amplitude:** very compact (8 values in 3 qubits, 1024 in 10), but preparing the state needs a deep circuit (L3-10). Lengths that aren't a power of 2 are padded with zeros, and the vector is normalised.

## Expected output
```

      ┌─────────┐ 
q_0: ─┤ Ry(π/5) ├─
      ├─────────┤ 
q_1: ─┤ Ry(π/2) ├─
     ┌┴─────────┴┐
q_2: ┤ Ry(9π/10) ├
     └───────────┘
basis '101'        : [0. 0. 0. 0. 0. 1. 0. 0.]
angle [0.2, 0.5, 0.9] : [0.105 0.664 0.105 0.664 0.034 0.216 0.034 0.216]
   P(q_i = 1)      : [0.095, 0.5, 0.976]
amplitude [1,2,3,4]: [0.183 0.365 0.548 0.73 ]
amplitude 5 values : [0.135 0.27  0.405 0.539 0.674 0.    0.    0.   ] (padded to 8)
qubits for 8 values: angle 8 | amplitude 3

```

## Run it
```
python levels/L3_circuit_techniques/L3_09_data_encoding/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Basis | X gates | `qml.BasisEmbedding` | X gates |
| Angle | `qc.ry` per qubit | `qml.AngleEmbedding(rotation="Y")` | `cirq.ry` per qubit |
| Amplitude | `StatePreparation(v)` on **reversed** qubits | `qml.AmplitudeEmbedding(normalize=True, pad_with=0)` | `cirq.StatePreparationChannel(v)` |

- **Qiskit:** little-endian, so the amplitude vector goes on the qubits in reverse order (as in L3-06).
- **PennyLane:** `AngleEmbedding` silently accepts *fewer* features than wires; the extra wires just stay \|0⟩.
- **Cirq:** simulates in **complex64** by default (about 7 digits). Here it is set to `complex128` so fidelities match to 1e-9 like the other two.

## Buggy variant
`buggy/*_last_feature_dropped.py`: an off-by-one loop (`range(len(a) - 1)`, or `a[:-1]` in PennyLane) never encodes the last feature, so that qubit stays \|0⟩. Nothing crashes, not even in PennyLane.

| Test data | Catches the bug? |
|---|---|
| last value = 0 (e.g. `[0.2, 0.5, 0.0]`, sparse or zero-padded data) | no |
| any data with a non-zero last value | **yes** |
| basis / amplitude encoding | not affected |

**Testing lesson:** sparse or zero-padded test data hides off-by-one bugs at the edges. Also check that changing *every* input changes the output.

## Exercise
Encode `[0.0, 1.0]` with x_max = 1 and then with x_max = 0.5. Which one makes 0.0 and 1.0 look the same, and why?

## What I learned
- Three ways to load classical data into qubits.
- Bug to watch for: an off-by-one loop (`range(len(a) - 1)`, or `a[:-1]` in PennyLane) never encodes the last feature, so that qubit stays |0⟩.
- Testing: sparse or zero-padded test data hides off-by-one bugs at the edges. Also check that changing *every* input changes the output.
