# L1-11 · Global vs relative phase

| | |
|---|---|
| Level | L1 Foundations · 1.3 Phase & bases |
| Concept | Which phase can be measured |
| Qubits | 1 |
| Prerequisites | L1-07, L1-10 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Compares three states:

| Name | State | Phase type | Same as \|+⟩? |
|---|---|---|---|
| plus | (\|0⟩ + \|1⟩)/√2 | none | – |
| plus_global | e^(iπ/4) · (\|0⟩ + \|1⟩)/√2 | **global**: whole state | **yes**, physically identical |
| plus_relative | (\|0⟩ + *i*\|1⟩)/√2 | **relative**: only \|1⟩ | **no**, it's \|+i⟩ |

- **Global phase** multiplies everything, so it cancels out of every probability: same Bloch point, same results in **every** basis. No experiment can ever detect it.
- **Relative phase** changes the balance between \|0⟩ and \|1⟩: a different Bloch point, and different results in the X basis.

So the arrays for `plus` and `plus_global` are **different numbers but the same physical state**. Two states are physically the same when |⟨a|b⟩| = 1.

## Why this matters for testing
A test oracle that compares statevectors with `==` or `np.allclose` will **fail correct programs** whenever a framework or compiler adds a harmless global phase (it happens often: see L1-08, RX(2π) = −I).
Always compare "up to global phase".

## Expected output
```
plus           sv=[0.707+0.j 0.707+0.j]  bloch=[1. 0. 0.]  X-basis probs=[1. 0.]  equal arrays? True   same physical state? True
plus_global    sv=[0.5+0.5j 0.5+0.5j]  bloch=[1. 0. 0.]  X-basis probs=[1. 0.]  equal arrays? False  same physical state? True
plus_relative  sv=[0.707+0.j    0.   +0.707j]  bloch=[0. 1. 0.]  X-basis probs=[0.5 0.5]  equal arrays? False  same physical state? False
```

## Run it
```
python levels/L1_foundations/L1_11_global_vs_relative_phase/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Add global phase φ | `qc.global_phase = phi` | `qml.GlobalPhase(-phi)` ⚠️ | `cirq.global_phase_operation(np.exp(1j*phi))` |
| Built-in "up to global phase" check | `Statevector.equiv(other)` | `qml.math.fidelity_statevector(a, b) == 1` | `cirq.equal_up_to_global_phase(a, b)` |

⚠️ **PennyLane's `GlobalPhase(φ)` multiplies by e^(−iφ)**: the opposite sign to Qiskit. Verified in pennylane 0.45.1.

`common.py` holds small NumPy helpers (Bloch vector, X-basis probabilities, the global-phase check) shared by all three versions.

## Buggy variant
`buggy/*_exact_compare.py`: the oracle uses `np.allclose(a, b)`. It reports \|+⟩ and e^(iπ/4)\|+⟩ as different: a **false alarm** that would flag a correct program as buggy.
This is a bug in the *test*, not in the circuit, and a known pitfall in quantum software testing.

## Exercise
Is −\|1⟩ the same physical state as \|1⟩? Is (\|0⟩ − \|1⟩)/√2 the same as (\|0⟩ + \|1⟩)/√2? Explain the difference.

## What I learned
- Which phase can be measured.
- Bug to watch for: the oracle uses `np.allclose(a, b)`. It reports |+⟩ and e^(iπ/4)|+⟩ as different: a false alarm that would flag a correct program as buggy.
