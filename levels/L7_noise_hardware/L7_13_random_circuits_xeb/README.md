# L7-13 · Random circuits and XEB

| | |
|---|---|
| Level | L7 Noise & hardware · 7.3 Devices & benchmarking |
| Concept | Score a device by how well its samples from random circuits match the ideal output probabilities |
| Qubits | 4 |
| Prerequisites | L7-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Part | Here |
|---|---|
| Cycle | a random gate from {√X, √Y, √W} on each qubit (never the same twice in a row), then CZ brickwork on the line 0-1-2-3 |
| Circuit | d cycles, then one more random single-qubit layer (otherwise the last CZs would not change the probabilities) |
| Ideal output | after a few cycles, Porter–Thomas-like: some bitstrings are much likelier than others (N Σp² is about 1.9 on average instead of 1; single circuits range from about 1.4 to 2.9) |
| Score (linear XEB) | F = (N Σ q·p − 1) / (N Σ p² − 1): 1 for perfect sampling, 0 for pure noise |
| Noise model | global depolarising per cycle, λ = 0.03: the state is f ρ + (1 − f) I/N with f = (1 − λ)ᵈ, and then F = f exactly |

| Depth | 1 | 2 | 4 | 6 | 8 | 12 |
|---|---|---|---|---|---|---|
| XEB, exact | 0.970 | 0.941 | 0.885 | 0.833 | 0.784 | 0.694 |

With 4096 shots per circuit the estimate scatters by about ±0.02.
If the ideal distribution is uniform, the score is undefined (0/0), so `xeb` refuses it.

## Expected output
```

     ┌────┐   ┌────┐┌────┐         ┌────┐┌────┐      
q_0: ┤ sw ├─■─┤ sx ├┤ sy ├───────■─┤ sw ├┤ sy ├──────
     ├────┤ │ ├────┤└────┘┌────┐ │ ├────┤└────┘┌────┐
q_1: ┤ sx ├─■─┤ sw ├──■───┤ sx ├─■─┤ sy ├──■───┤ sw ├
     ├────┤   ├────┤  │   ├────┤   ├────┤  │   ├────┤
q_2: ┤ sx ├─■─┤ sy ├──■───┤ sx ├─■─┤ sw ├──■───┤ sx ├
     ├────┤ │ ├────┤┌────┐└────┘ │ ├────┤┌────┐└────┘
q_3: ┤ sy ├─■─┤ sx ├┤ sy ├───────■─┤ sx ├┤ sw ├──────
     └────┘   └────┘└────┘         └────┘└────┘      
depth 12 ideal probabilities: max 0.37 | N sum p^2 = 2.864 (Porter-Thomas for 16 outcomes: 1.88; uniform: 1)
depth | XEB exact | (1-LAM)^d | XEB from 4096 shots
    1 | 0.9700    | 0.9700    | 0.9740
    2 | 0.9409    | 0.9409    | 0.9587
    4 | 0.8853    | 0.8853    | 0.8864
    6 | 0.8330    | 0.8330    | 0.8403
    8 | 0.7837    | 0.7837    | 0.7946
   12 | 0.6938    | 0.6938    | 0.6950

```

## Run it
```
python levels/L7_noise_hardware/L7_13_random_circuits_xeb/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc06duthdvas73bj1hq0`, physical qubits [0, 1, 2, 3], 18 circuits × 2048 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_13_hardware.py`.

| depth | 1 | 2 | 4 | 6 | 8 | 12 |
|---|---|---|---|---|---|---|
| XEB, real device | 0.952 | 0.931 | 0.909 | 0.962 | 0.916 | 0.914 |
| XEB with bit order reversed (wrong) | -0.000 | 0.437 | 0.040 | 0.275 | 0.348 | 0.384 |

Fit F = A fᵈ: A = 0.943, fidelity per cycle f = 0.9975. The real qubits lose very little per cycle (4 single-qubit gates and 1 or 2 CZs), so up to depth 12 the score stays above 0.9; with only 3 random circuits per depth the points scatter by a few hundredths (depth 6 scores higher than depth 4), so f is a rough estimate. Scoring the same counts against the ideal probabilities in the wrong bit order drops the score to 0.0–0.4: real data catch the buggy variant.

```
python levels/L7_noise_hardware/L7_13_random_circuits_xeb/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Random gate | `UnitaryGate(matrix)` | `qml.QubitUnitary(matrix)` | `cirq.MatrixGate(matrix)` |
| Probabilities, q0 first | `Statevector(...).reverse_qargs().probabilities()` | `qml.probs(wires=[0, 1, 2, 3])` | `final_state_vector` with `qubit_order=Q` |
| Built-in XEB | none | none | `cirq.experiments` XEB tools (not used) |

## Buggy variant
`buggy/*_bit_order_reversed.py`: the ideal probabilities are listed with the qubit order reversed (in Qiskit: forgetting `reverse_qargs()`).

| Test | Catches the bug? |
|---|---|
| XEB of the program's own simulated samples = (1 − λ)ᵈ | **no**: samples and ideal share the same wrong order |
| XEB is between 0 and 1 | **no** |
| ideal probabilities agree with another framework | **yes** |
| real hardware counts (see below) | **yes**: the score drops from above 0.9 to 0.0–0.4 |

**Testing lesson:** a check that uses the same code for the expected and the actual result cannot see a mistake shared by both. Compare against an independent source. Some random circuits are nearly symmetric, so also use several circuits.

## Exercise
Replace the CZ brickwork with CZs only between qubits 0 and 1. Predict first: N Σp² at depth 12, and whether XEB still works.

## What I learned
- Score a device by how well its samples from random circuits match the ideal output probabilities.
- Bug to watch for: the ideal probabilities are listed with the qubit order reversed (in Qiskit: forgetting `reverse_qargs()`).
- Testing: a check that uses the same code for the expected and the actual result cannot see a mistake shared by both. Compare against an independent source. Some random circuits are nearly symmetric, so also use several circuits.
- On IBM hardware the XEB score stayed above 0.9 up to depth 12; scoring with reversed bit order gave nonsense.
