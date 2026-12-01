# L9-14 · Graph states and MBQC

| | |
|---|---|
| Level | L9 Quantum information tools · 9.6 Other computing models |
| Concept | Cluster states, and computing by single-qubit measurements with feed-forward |
| Qubits | 4 |
| Prerequisites | L2-03, L2-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
**Graph states:** |G⟩ = ∏ CZ over the edges applied to |+⟩^⊗n. Each vertex v has a stabilizer K_v = X_v ∏ Z over its neighbours.

| Graph | Stabilizers (q0 first) |
|---|---|
| line | XZII, ZXZI, IZXZ, IIZX |
| ring | XZIZ, ZXZI, IZXZ, ZIZX |
| star | XZZZ, ZXII, ZIXI, ZIIX (GHZ after H on the leaves) |

**MBQC on a 4-qubit cluster chain:** input |ψ⟩ on q0, |+⟩ on q1–q3, CZ along the chain. Measure q0, q1, q2 in turn in the θ basis (RZ(θ), H, measure Z). Each outcome m pushes the state along as X^m H RZ(θ), so later angles are adapted: θ₂ → (−1)^m₁ θ₂, θ₃ → (−1)^m₂ θ₃. After the corrections Z^m₂ and X^(m₁⊕m₃), q3 holds H RZ(θ₃) H RZ(θ₂) H RZ(θ₁)|ψ⟩.

All 8 outcome branches happen with probability 1/8 and give fidelity 1, for 4 angle sets and 3 inputs.

## Expected output
```

     ┌─────────┐┌─────────┐   ┌─────────┐   ┌───┐                   
q_0: ┤ Ry(1.1) ├┤ Rz(0.4) ├─■─┤ Rz(0.3) ├───┤ H ├───────────────────
     └──┬───┬──┘└─────────┘ │ └─────────┘┌──┴───┴──┐   ┌───┐        
q_1: ───┤ H ├───────────────■──────■─────┤ Rz(0.7) ├───┤ H ├────────
        ├───┤                      │     └─────────┘┌──┴───┴──┐┌───┐
q_2: ───┤ H ├──────────────────────■──────────■─────┤ Rz(1.1) ├┤ H ├
        ├───┤                                 │     └─────────┘└───┘
q_3: ───┤ H ├─────────────────────────────────■─────────────────────
        └───┘                                                       
line  graph: stabilizers ['XZII', 'ZXZI', 'IZXZ', 'IIZX'] all +1: True
ring  graph: stabilizers ['XZIZ', 'ZXZI', 'IZXZ', 'ZIZX'] all +1: True
star  graph: stabilizers ['XZZZ', 'ZXII', 'ZIXI', 'ZIIX'] all +1: True
angles [0.3 0.7 1.1]: branch probabilities [0.125 0.125 0.125 0.125 0.125 0.125 0.125 0.125], worst fidelity with H RZ H RZ H RZ |psi> 1.000000
angles [0. 0. 0.]: branch probabilities [0.125 0.125 0.125 0.125 0.125 0.125 0.125 0.125], worst fidelity with H RZ H RZ H RZ |psi> 1.000000
angles [1.571 1.571 1.571]: branch probabilities [0.125 0.125 0.125 0.125 0.125 0.125 0.125 0.125], worst fidelity with H RZ H RZ H RZ |psi> 1.000000
angles [1.3   3.142 0.4  ]: branch probabilities [0.125 0.125 0.125 0.125 0.125 0.125 0.125 0.125], worst fidelity with H RZ H RZ H RZ |psi> 1.000000

```

## Run it
```
python levels/L9_quantum_information_tools/L9_14_graph_states_mbqc/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Stabilizer value | `expectation_value(SparsePauliOp)`, labels q3…q0 | `qml.expval(string_to_pauli_word(...))` | `PauliString.expectation_from_state_vector` |
| Branches | one simulation per branch (angles depend on earlier outcomes), then project | same | same |

Mid-circuit measurement with classical feed-forward is not used: each branch's adapted circuit is simulated separately, which gives the same probabilities and outputs.

## Buggy variant
`buggy/*_angle_not_adapted.py`: θ₂ is not flipped when m₁ = 1.

| Test | Catches the bug? |
|---|---|
| branches with m₁ = 0 | **no** |
| θ₂ = 0 or π (sign makes no difference) | **no** |
| graph-state stabilizers | **no** |
| branch probabilities 1/8 | **no** |
| branches with m₁ = 1, generic angles | **yes**: fidelity 0.78 (0.12 for θ = π/2) |
| average fidelity over branches | **yes** |

**Testing lesson:** feed-forward bugs live in the unlucky branches. Test every measurement outcome, not only the all-zero one.

## Exercise
Which single angle set turns the chain into the identity on |ψ⟩ (up to a global phase)? Predict, then check with `common.target_unitary`.

## What I learned
- Cluster states, and computing by single-qubit measurements with feed-forward.
- Bug to watch for: θ₂ is not flipped when m₁ = 1.
- Testing: feed-forward bugs live in the unlucky branches. Test every measurement outcome, not only the all-zero one.
