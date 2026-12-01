# L9-08 · Quantum channels with Kraus operators

| | |
|---|---|
| Level | L9 Quantum information tools · 9.3 Channels & measurement |
| Concept | Noise as completely positive, trace-preserving maps written with Kraus operators |
| Qubits | 1 (2 for the dilation) |
| Prerequisites | L7-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
E(ρ) = Σ Kₖ ρ Kₖ†, trace preserving iff Σ Kₖ† Kₖ = I. Each channel moves the Bloch vector (x, y, z):

| Channel | Parameter | Kraus operators | Bloch map |
|---|---|---|---|
| amplitude damping | γ = 0.3 | [[1, 0], [0, √(1−γ)]], [[0, √γ], [0, 0]] | (√(1−γ)x, √(1−γ)y, γ + (1−γ)z) |
| phase damping | λ = 0.4 | [[1, 0], [0, √(1−λ)]], [[0, 0], [0, √λ]] | (√(1−λ)x, √(1−λ)y, z) |
| depolarising | p = 0.2 | √(1−p) I, √(p/3) X, Y, Z | (1 − 4p/3)(x, y, z) |
| bit flip | p = 0.1 | √(1−p) I, √p X | (x, (1−2p)y, (1−2p)z) |

The hand-written operators match each framework's built-in channels for 5 inputs. Amplitude damping is also built as a unitary on the qubit plus an ancilla (controlled-RY with sin²(θ/2) = γ, then CNOT ancilla → qubit), which gives the same output.

## Expected output
```

     ┌─────────┐┌─────────┐              ┌───┐
q_0: ┤ Ry(1.1) ├┤ Rz(0.4) ├──────■───────┤ X ├
     └─────────┘└─────────┘┌─────┴──────┐└─┬─┘
q_1: ──────────────────────┤ Ry(1.1593) ├──■──
                           └────────────┘     
amplitude_damping (0.3): 2 Kraus operators, sum K^dag K = I: True
    |0>  ->  Bloch [0. 0. 1.]
    |1>  ->  Bloch [ 0.   0.  -0.4]
    |+>  ->  Bloch [0.8367 0.     0.3   ]
    |+i>  ->  Bloch [0.     0.8367 0.3   ]
    |generic>  ->  Bloch [0.6868 0.2904 0.6175]
phase_damping (0.4): 2 Kraus operators, sum K^dag K = I: True
    |0>  ->  Bloch [0. 0. 1.]
    |1>  ->  Bloch [ 0.  0. -1.]
    |+>  ->  Bloch [0.7746 0.     0.    ]
    |+i>  ->  Bloch [0.     0.7746 0.    ]
    |generic>  ->  Bloch [0.6358 0.2688 0.4536]
depolarising (0.2): 4 Kraus operators, sum K^dag K = I: True
    |0>  ->  Bloch [0.     0.     0.7333]
    |1>  ->  Bloch [ 0.      0.     -0.7333]
    |+>  ->  Bloch [0.7333 0.     0.    ]
    |+i>  ->  Bloch [0.     0.7333 0.    ]
    |generic>  ->  Bloch [0.602  0.2545 0.3326]
bit_flip (0.1): 2 Kraus operators, sum K^dag K = I: True
    |0>  ->  Bloch [0.  0.  0.8]
    |1>  ->  Bloch [ 0.   0.  -0.8]
    |+>  ->  Bloch [1. 0. 0.]
    |+i>  ->  Bloch [0.  0.8 0. ]
    |generic>  ->  Bloch [0.8209 0.2776 0.3629]
dilation circuit equals Kraus form for every input: True

```

## Run it
```
python levels/L9_quantum_information_tools/L9_08_kraus_channels/qiskit_impl.py
```

## Framework differences
| | Qiskit (Aer) | PennyLane | Cirq |
|---|---|---|---|
| Amplitude damping | `amplitude_damping_error(γ)` | `qml.AmplitudeDamping(γ)` | `cirq.amplitude_damp(γ)` |
| Phase damping | `phase_damping_error(λ)` | `qml.PhaseDamping(λ)` | `cirq.phase_damp(λ)` |
| Depolarising | `depolarizing_error(4p/3, 1)`: Aer's q means (1−q)ρ + q I/2 | `qml.DepolarizingChannel(p)` | `cirq.depolarize(p)` |
| Bit flip | `pauli_error([("X", p), ("I", 1−p)])` | `qml.BitFlip(p)` | `cirq.bit_flip(p)` |

Aer's Kraus operators differ from these by a unitary mixing; the channel is the same. PennyLane's `AmplitudeDamping(1.0)` leaves about 4 × 10⁻⁸ of coherence.

## Buggy variant
`buggy/*_kraus_not_complete.py`: amplitude damping's K0 has 1 − γ where it needs √(1 − γ).

| Test | Catches the bug? |
|---|---|
| the other three channels | **no** |
| input \|0⟩ | **no**: K0\|0⟩ = \|0⟩ either way |
| γ = 0 and γ = 1 | **no**: 1 − γ = √(1 − γ) there |
| Σ K†K = I | **yes** |
| output trace = 1 for \|1⟩, \|+⟩ | **yes**: 0.79 for \|1⟩ |
| same as the dilation circuit | **yes** |

**Testing lesson:** check Kraus completeness directly. Endpoint parameters (0 and 1) and the ground state hide wrong square roots.

## Exercise
Apply amplitude damping γ twice in a row. Is the result amplitude damping again? With which γ? Predict, then check.

## What I learned
- Noise as completely positive, trace-preserving maps written with Kraus operators.
- Bug to watch for: amplitude damping's K0 has 1 − γ where it needs √(1 − γ).
- Testing: check Kraus completeness directly. Endpoint parameters (0 and 1) and the ground state hide wrong square roots.
