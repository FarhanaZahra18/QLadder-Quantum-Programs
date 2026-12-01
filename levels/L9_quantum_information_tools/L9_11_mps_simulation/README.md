# L9-11 · Matrix product state simulation

| | |
|---|---|
| Level | L9 Quantum information tools · 9.4 Efficient simulation |
| Concept | Tensor networks: store a state as one small tensor per qubit; size is set by entanglement |
| Qubits | 10 |
| Prerequisites | L9-05 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Each qubit has a tensor of shape (left bond, 2, right bond). A one-qubit gate changes one tensor; a two-qubit gate on neighbours merges two tensors, applies the gate and splits them again with an SVD. Before each split the MPS is put in canonical form (QR sweeps), so the singular values are the true Schmidt values across that cut, and keeping at most χ of them is the best local truncation.

| Circuit | Gates | Bond dimensions | Entropy mid-chain (bits) |
|---|---|---|---|
| GHZ | 10 | 2 everywhere | 1.00 |
| 4 brickwork layers, CZ | 98 | 2, 4, …, 4, 2 | 1.02 |
| 4 brickwork layers, CNOT | 98 | 2, 4, …, 4, 2 | 0.82 |
| 10 brickwork layers, CNOT | 245 | 2, 4, 8, 16, 32, 16, 8, 4, 2 | 2.23 |

Truncating the deep circuit (the printed "summed discarded weight" adds the fraction cut at every gate, so it can exceed 1): χ = 2 → F = 0.17, χ = 4 → 0.67, χ = 8 → 0.95, χ = 16 → 1.0000. At 10 qubits a full-χ MPS is not smaller than the state vector; the gain comes for many qubits with limited entanglement.

## Expected output
```

circuit   gates bond dims (exact MPS)              max  F with Statevector S mid (bits)
ghz          10 [2, 2, 2, 2, 2, 2, 2, 2, 2]          2        1.0000000000       1.0000
brick_cz     98 [2, 4, 4, 4, 4, 4, 4, 4, 2]          4        1.0000000000       1.0158
brick_cx     98 [2, 4, 4, 4, 4, 4, 4, 4, 2]          4        1.0000000000       0.8203
deep_cx     245 [2, 4, 8, 16, 32, 16, 8, 4, 2]      32        1.0000000000       2.2290
truncation of deep_cx:
  chi =  2: fidelity 0.1662   summed discarded weight 1.7105   72 numbers (state vector: 1024)
  chi =  4: fidelity 0.6662   summed discarded weight 0.4083   232 numbers (state vector: 1024)
  chi =  8: fidelity 0.9470   summed discarded weight 0.0536   680 numbers (state vector: 1024)
  chi = 16: fidelity 1.0000   summed discarded weight 0.0000   1704 numbers (state vector: 1024)
  chi = 32: fidelity 1.0000   summed discarded weight 0.0000   2728 numbers (state vector: 1024)
Aer MPS bond dims for brick_cx: [2, 4, 4, 4, 4, 4, 4, 4, 2]

```

## Run it
```
python levels/L9_quantum_information_tools/L9_11_mps_simulation/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Library MPS simulator | `AerSimulator(method="matrix_product_state")`, `save_matrix_product_state` | `default.tensor` (needs `quimb`, not installed) | `cirq.contrib.quimb` (needs `quimb`) |
| Check used here | Aer state and Schmidt values + `Statevector` | `qml.state()` | `Simulator` state vector |

## Buggy variant
`buggy/*_gate_qubits_swapped.py`: the two-qubit gate is contracted with qubits k and k+1 exchanged, so CNOT runs with control and target swapped.

| Test | Catches the bug? |
|---|---|
| brickwork with CZ (symmetric gate) | **no** |
| bond dimensions of brickwork circuits | **no** |
| normalisation | **no** |
| GHZ | **yes**: bonds all 1, F = 0.25 |
| CNOT circuits against the state vector | **yes**: F < 0.01 |

**Testing lesson:** symmetric gates cannot reveal qubit-order bugs. Include an asymmetric gate such as CNOT, and compare full states, not only bond sizes.

## Exercise
Without running it: what bond dimensions does a 10-qubit W state need? Check with the MPS code (build it from RY and CNOT on neighbours).

## What I learned
- Tensor networks: store a state as one small tensor per qubit; size is set by entanglement.
- Bug to watch for: the two-qubit gate is contracted with qubits k and k+1 exchanged, so CNOT runs with control and target swapped.
- Testing: symmetric gates cannot reveal qubit-order bugs. Include an asymmetric gate such as CNOT, and compare full states, not only bond sizes.
