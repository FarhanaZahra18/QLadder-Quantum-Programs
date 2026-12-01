# L8-08 · Readout error mitigation

| | |
|---|---|
| Level | L8 Error correction · 8.3 Error mitigation |
| Concept | Calibrate measurement errors with known states and undo them; full versus tensored calibration |
| Qubits | 2 |
| Prerequisites | L7-05 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Readout model (q0-first, applied to the true outcome probabilities):

| Error | q0 | q1 |
|---|---|---|
| P(read 1 \| 0) | 0.02 | 0.03 |
| P(read 0 \| 1) | 0.06 | 0.08 |
| crosstalk | when the true state is 11, q1 is read as 0 with extra probability 0.04 | |

| Method | Calibration circuits | Matrix | Captures crosstalk? |
|---|---|---|---|
| full | 4 (all basis states), 2ⁿ in general | 4 × 4, column = prepared state | yes |
| tensored | 2 (00 and 11) for any n | A_q0 ⊗ A_q1 | no |

Mitigated probabilities: p = A⁻¹ q. Inverting can give small negative values; `project` clips and renormalises.

| State | ⟨Z0 Z1⟩ ideal | raw | full | tensored |
|---|---|---|---|---|
| Bell | +1.0000 | +0.7895 | +1.0000 | +1.0000 |
| RY(1.2) RY(0.8) | +0.2525 | +0.2472 | +0.2525 | +0.2438 |

L7-05 introduced calibration-matrix mitigation; here the focus is the cost (2ⁿ versus 2 circuits), what the cheaper method misses, and (on hardware) combining it with ZNE.

## Expected output
```

readout matrix (column = true state 00, 01, 10, 11):
 [[0.9506 0.0784 0.0582 0.0069]
 [0.0294 0.9016 0.0018 0.0531]
 [0.0194 0.0016 0.9118 0.1087]
 [0.0006 0.0184 0.0282 0.8313]]
bell: <Z0 Z1> ideal +1.0000 | raw +0.7895 | full +1.0000 | tensored +1.0000
ry: <Z0 Z1> ideal +0.2525 | raw +0.2472 | full +0.2525 | tensored +0.2438
no crosstalk: tensored Bell <Z0 Z1> = +1.0000 (exact)

```

## Run it
```
python levels/L8_error_correction/L8_08_readout_mitigation/qiskit_impl.py
```

## Real hardware
Run on **ibm_marrakesh** (IBM Heron r2) on 2026-11-20, job `dc07oeqnj2vs73ddjm10`, physical qubits [0, 1], 12 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L8_08_hardware.py`.

Calibration diagonal (P(read the prepared state)): 00 0.951, 01 0.959, 10 0.946, 11 0.959.

| State | ⟨Z0 Z1⟩ ideal | raw | full | tensored |
|---|---|---|---|---|
| bell | +1.000 | +0.906 | +0.995 | +0.995 |
| ry | +0.252 | +0.242 | +0.266 | +0.268 |

Combined with ZNE (L8-07's 12-CNOT circuit, same qubits, same job):

| | ⟨Z0 Z1⟩ | Error |
|---|---|---|
| raw (λ = 1) | -0.796 | 0.108 |
| readout mitigation only | -0.867 | 0.037 |
| ZNE only | -0.855 | 0.048 |
| ZNE + readout mitigation | -0.931 | 0.027 |
| ideal | -0.904 | 0.000 |

Each method removes one kind of error, and together they come closest: the error drops from 0.108 to 0.027. The combined value slightly overshoots the ideal: Richardson extrapolation amplifies shot noise (about ±0.03 here). Full and tensored calibration agree on this device (little readout crosstalk). For the RY state mitigation does not help: its raw error (0.010) is already at the level of shot noise and small gate errors, which readout mitigation cannot remove.

```
python levels/L8_error_correction/L8_08_readout_mitigation/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Ideal probabilities, q0 first | `Statevector(...).reverse_qargs().probabilities()` | `qml.probs(wires=[0, 1])` | `cirq.Simulator`, `qubit_order=Q` |
| Built-in | Runtime option `measure_mitigation` (TREX, not used) | none | `cirq.experiments.measure_confusion_matrix` (not used) |

## Buggy variant
`buggy/*_wrong_matrix_inverted.py`: mitigation solves with Aᵀ instead of A.

| Test | Catches the bug? |
|---|---|
| symmetric readout errors, no crosstalk | **no**: A is symmetric, so Aᵀ = A |
| Bell ⟨Z0 Z1⟩ close to 1 | **no**: 0.982 |
| mitigated probabilities sum to 1 | **yes**: 1.012 and 0.937 |
| RY state: mitigated closer to ideal than raw | **yes**: 0.291, further away than raw 0.247 |

**Testing lesson:** a symmetric test case cannot tell a matrix from its transpose. Real readout errors are asymmetric (\|1⟩ decays during measurement), so test with asymmetric ones.

## Exercise
Make the crosstalk act on the true state 10 instead of 11. Predict first: is the tensored Bell result still exact?

## What I learned
- Calibrate measurement errors with known states and undo them; full versus tensored calibration.
- Bug to watch for: mitigation solves with Aᵀ instead of A.
- Testing: a symmetric test case cannot tell a matrix from its transpose. Real readout errors are asymmetric (|1⟩ decays during measurement), so test with asymmetric ones.
- On IBM hardware readout mitigation plus ZNE gave the smallest error (0.027 vs 0.108 raw).
