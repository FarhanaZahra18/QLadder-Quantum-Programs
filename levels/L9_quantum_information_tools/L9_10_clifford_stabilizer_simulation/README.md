# L9-10 · Clifford / stabilizer simulation

| | |
|---|---|
| Level | L9 Quantum information tools · 9.4 Efficient simulation |
| Concept | Gottesman–Knill: Clifford circuits are simulated by tracking n Pauli strings, not 2ⁿ amplitudes |
| Qubits | 10 (and 200 for the scaling demo) |
| Prerequisites | L3-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A stabilizer state is fixed by n signed Pauli strings. H, S and CNOT map Pauli strings to Pauli strings, so each gate only updates an n × 2n bit table plus n sign bits:

| Gate | Sign update | Letters |
|---|---|---|
| H | r ^= x·z | swap x and z (X ↔ Z, Y → −Y) |
| S | r ^= x·z | z ^= x (X → Y, Y → −X) |
| CNOT a → b | r ^= x_a z_b (x_b ⊕ z_a ⊕ 1) | x_b ^= x_a, z_a ^= z_b |

Measuring Z on qubit k is deterministic iff no stabilizer has X or Y there; the outcome is the sign of the product of stabilizers equal to ±Z_k.

Seven 10-qubit circuits (GHZ, random with and without S, |+i⟩, |−⟩, X flips) give the same stabilizer group as the library, +1 expectations on the state vector, and the right Z outcomes. A 200-qubit, 4000-gate circuit takes about 0.03 s.

## Expected output
```

ghz        10 gates  same group as StabilizerState: True  all <S> = +1: True  Z outcomes q0..q9: rrrrrrrrrr
no_s       80 gates  same group as StabilizerState: True  all <S> = +1: True  Z outcomes q0..q9: rrrrrrrrrr
plus_i     20 gates  same group as StabilizerState: True  all <S> = +1: True  Z outcomes q0..q9: rrrrrrrrrr
minus      30 gates  same group as StabilizerState: True  all <S> = +1: True  Z outcomes q0..q9: rrrrrrrrrr
flips      25 gates  same group as StabilizerState: True  all <S> = +1: True  Z outcomes q0..q9: 1111111111
random     80 gates  same group as StabilizerState: True  all <S> = +1: True  Z outcomes q0..q9: rrrrrrrrr0
random_2  120 gates  same group as StabilizerState: True  all <S> = +1: True  Z outcomes q0..q9: rrrrrrrrrr
first stabilizers of 'random': ['+XIIIIIIIIZ', '+IYYIZXYIXI', '+XYZIXIYYXI']
200 qubits, 4000 gates: tableau in 0.05 s (a state vector would need 2^200 amplitudes); 105 stabilizers have sign -

```

## Run it
```
python levels/L9_quantum_information_tools/L9_10_clifford_stabilizer_simulation/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Library stabilizer simulator | `StabilizerState(qc)`, labels q(n−1) … q0 | `default.clifford` (needs `stim`, not installed) | `CliffordTableauSimulationState` + `cirq.act_on` |
| Check used here | library group + state vector | `qml.expval(string_to_pauli_word(...))` = +1 | library group |

Groups are compared after row reduction, since different generator sets can give the same group.

## Buggy variant
`buggy/*_s_sign_missing.py`: the S rule forgets r ^= x·z, so S maps Y to +X instead of −X.

| Test | Catches the bug? |
|---|---|
| GHZ, circuits without S, \|+i⟩ (S never meets Y) | **no** |
| stabilizer letters, ignoring signs | **no** |
| which qubits give random Z outcomes | **no** |
| \|−⟩ = H S S \|0⟩ | **yes**: +X instead of −X |
| X = H S S H on \|0⟩ gives outcome 1 | **yes**: 0 |
| ⟨S⟩ = +1 on the state vector | **yes** |

**Testing lesson:** in stabilizer simulators the signs carry the measurement outcomes. Compare signed groups, not just Pauli letters, and include a circuit where S acts on Y.

## Exercise
Track the stabilizer of |0⟩ by hand through H, S, H, S. Which sign rules fire, and where?

## What I learned
- Gottesman–Knill: Clifford circuits are simulated by tracking n Pauli strings, not 2ⁿ amplitudes.
- Bug to watch for: the S rule forgets r ^= x·z, so S maps Y to +X instead of −X.
- Testing: in stabilizer simulators the signs carry the measurement outcomes. Compare signed groups, not just Pauli letters, and include a circuit where S acts on Y.
