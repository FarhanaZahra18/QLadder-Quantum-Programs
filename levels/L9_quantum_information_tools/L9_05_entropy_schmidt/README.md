# L9-05 · Entropy and Schmidt decomposition

| | |
|---|---|
| Level | L9 Quantum information tools · 9.2 Entanglement measures |
| Concept | Von Neumann entropy of a reduced state measures the entanglement of a pure state |
| Qubits | 2 |
| Prerequisites | L2-11 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
- **Schmidt decomposition:** |ψ⟩ = Σ λᵢ |aᵢ⟩|bᵢ⟩; the λᵢ are the singular values of the 2 × 2 matrix of amplitudes. Rank 1 means a product state.
- **Entanglement entropy:** S(ρ_A) = −Σ λᵢ² log₂ λᵢ², in bits. The reduced state's eigenvalues are the λᵢ², and S(ρ_A) = S(ρ_B).

| State | Schmidt coefficients | Rank | S (bits) |
|---|---|---|---|
| RY product | 1, 0 | 1 | 0 |
| Bell | 0.7071, 0.7071 | 2 | 1 |
| cos 0.5 \|00⟩ + sin 0.5 \|11⟩ | 0.8776, 0.4794 | 2 | 0.7777 |
| RY, CNOT, RY, RZ | 0.9925, 0.1219 | 2 | 0.1116 |

## Expected output
```

     ┌─────────┐     ┌─────────┐
q_0: ┤ Ry(0.4) ├──■──┤ Rz(0.7) ├
     ├─────────┤┌─┴─┐├─────────┤
q_1: ┤ Ry(0.9) ├┤ X ├┤ Ry(0.3) ├
     └─────────┘└───┘└─────────┘
state     Schmidt coefficients   rank  S(A) bits  S(B) bits  Shannon of lambda^2
product   [1. 0.]                   1     0.0000     0.0000               0.0000
bell      [0.7071 0.7071]           2     1.0000     1.0000               1.0000
partial   [0.8776 0.4794]           2     0.7777     0.7777               0.7777
generic   [0.9925 0.1219]           2     0.1116     0.1116               0.1116

```

## Run it
```
python levels/L9_quantum_information_tools/L9_05_entropy_schmidt/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Reduced state | `partial_trace(sv, [other])` | `qml.math.reduce_statevector(psi, indices=[k])` | `cirq.density_matrix_from_state_vector(psi, indices=[k])` |
| Built-in entropy | `entropy(rho)`, base 2 | `qml.math.vn_entropy(rho, indices, base=2)`: **natural log by default** | `cirq.von_neumann_entropy(rho)`, base 2 |

## Buggy variant
`buggy/*_log_base_mismatch.py`: the entropy uses `np.log` instead of `np.log2`, so it is in nats (× 0.693).

| Test | Catches the bug? |
|---|---|
| product state gives 0 | **no** |
| S(A) = S(B), 0 ≤ S ≤ 1 | **no** |
| ordering of the four states | **no** |
| compare with PennyLane's `vn_entropy` default | **no**: it also uses nats |
| Bell state = 1 bit | **yes**: 0.693 |
| compare with a base-2 library | **yes** |

**Testing lesson:** a unit mismatch keeps zeros and orderings. Pin one known non-zero value, and check which base the reference library uses.

## Exercise
For cos(θ/2)|00⟩ + sin(θ/2)|11⟩, which θ gives exactly 0.5 bits? Predict roughly, then find it numerically.

## What I learned
- Von Neumann entropy of a reduced state measures the entanglement of a pure state.
- Bug to watch for: the entropy uses `np.log` instead of `np.log2`, so it is in nats (× 0.693).
- Testing: a unit mismatch keeps zeros and orderings. Pin one known non-zero value, and check which base the reference library uses.
