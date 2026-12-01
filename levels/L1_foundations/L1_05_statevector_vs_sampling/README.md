# L1-05 · Statevector vs sampling

| | |
|---|---|
| Level | L1 Foundations · 1.1 Qubits & measurement |
| Concept | Exact amplitudes vs measured counts |
| Qubits | 1 |
| Prerequisites | L1-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Looks at two states in two ways:

| State | Made by | Statevector (exact) | Probabilities | Counts (1000 shots) |
|---|---|---|---|---|
| \|+⟩ | H | [0.707, **0.707**] | [0.5, 0.5] | ~500 / 500 |
| \|−⟩ | H then Z | [0.707, **−0.707**] | [0.5, 0.5] | ~500 / 500 |

**Key idea:** the statevector shows the minus sign; measuring doesn't, because probability = |amplitude|², and squaring removes the sign.
Real hardware only gives you counts. The statevector is a simulator-only view.

## Expected output
```
|plus>  amplitudes: [0.7071+0.j 0.7071+0.j]  probabilities: [0.5 0.5]  counts: {'1': 497, '0': 503}
|minus>  amplitudes: [ 0.7071+0.j -0.7071+0.j]  probabilities: [0.5 0.5]  counts: {'1': 497, '0': 503}
```

## Run it
```
python levels/L1_foundations/L1_05_statevector_vs_sampling/qiskit_impl.py
python levels/L1_foundations/L1_05_statevector_vs_sampling/pennylane_impl.py
python levels/L1_foundations/L1_05_statevector_vs_sampling/cirq_impl.py
```

## Framework differences
- **Qiskit:** `Statevector.from_instruction(qc)`. Build the circuit *without* measurements.
- **PennyLane:** `return qml.state()` from a device with no shots.
- **Cirq:** `cirq.Simulator().simulate(c).final_state_vector`. Cirq uses 32-bit complex numbers, so expect tiny rounding (e.g. 0.70710677).

## Buggy variant
`buggy/*_no_square.py`: uses amplitudes as probabilities, forgetting to square.
For |−⟩ it reports a probability of −0.707, which is impossible. The test checks that probabilities are ≥ 0 and sum to 1.

## Exercise
Make |−⟩ with X then H instead of H then Z. Is the statevector the same?

## What I learned
- Exact amplitudes vs measured counts.
- Bug to watch for: uses amplitudes as probabilities, forgetting to square.
