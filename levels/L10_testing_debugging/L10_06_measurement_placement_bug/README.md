# L10-06 · Missing/extra measurement bug

| | |
|---|---|
| Level | L10 Testing & debugging · 10.2 Common bugs |
| Concept | Measurement placement: a measurement too early destroys information, a missing one invents it |
| Qubits | 2 |
| Prerequisites | L3-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Bell-basis measurement: CNOT 0 → 1, H on q0, measure both. Each Bell state gives one definite outcome (q0 first):

| Bell state | Outcome | With an extra measurement before decoding |
|---|---|---|
| Φ⁺ | 00 | 00 or 10 at random |
| Φ⁻ | 10 | 00 or 10 at random |
| Ψ⁺ | 01 | 01 or 11 at random |
| Ψ⁻ | 11 | 01 or 11 at random |

The extra (mid-circuit) measurement collapses the Bell state to |00⟩, |11⟩, … before decoding: the parity survives in q1, but the phase that q0 should report is lost. 1000 shots, seeded.

## Expected output
```

     ┌───┐┌───┐           ░      ┌───┐┌─┐
q_0: ┤ X ├┤ H ├──■────────░───■──┤ H ├┤M├
     └───┘└───┘┌─┴─┐┌───┐ ░ ┌─┴─┐└┬─┬┘└╥┘
q_1: ──────────┤ X ├┤ X ├─░─┤ X ├─┤M├──╫─
               └───┘└───┘ ░ └───┘ └╥┘  ║ 
c: 2/══════════════════════════════╩═══╩═
                                   1   0 
Bell state expected  measured as intended     extra mid-circuit measurement
phi_plus         00  {'00': 1000}             {'00': 502, '10': 498}
phi_minus        10  {'10': 1000}             {'00': 502, '10': 498}
psi_plus         01  {'01': 1000}             {'01': 502, '11': 498}
psi_minus        11  {'11': 1000}             {'01': 502, '11': 498}

```

## Run it
```
python levels/L10_testing_debugging/L10_06_measurement_placement_bug/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Mid-circuit measurement | `qc.measure` before more gates | `qml.measure(w)`, `mcm_method="one-shot"` | `cirq.measure(..., key="mid")` |
| Final readout | `qc.measure(q, c)`; keys c1 c0 | `qml.counts(wires=MEASURED)` | `cirq.measure(*qubits, key="m")` |
| A qubit never measured | its classical bit stays 0 | not in the key (padded with 0 here) | not in the key (padded with 0 here) |

## Buggy variant
`buggy/*_missing_measurement.py`: only q0 is measured at the end; q1 reads as 0.

| Test | Catches the bug? |
|---|---|
| Φ⁺ and Φ⁻ | **no**: q1 is 0 after decoding anyway |
| every run deterministic, 2-bit keys, counts add up | **no** |
| extra-measurement demo on Φ± | **no** |
| Ψ⁺ and Ψ⁻ | **yes**: read as 00 and 10 |
| the four Bell states give four different outcomes | **yes**: only two |

**Testing lesson:** an unmeasured bit looks like a measured 0. Test inputs where every measured bit must be 1 at least once.

## Exercise
Move the extra measurement to after the CNOT but before the H. Predict which outcomes stay deterministic, then check.

## What I learned
- Measurement placement: a measurement too early destroys information, a missing one invents it.
- Bug to watch for: only q0 is measured at the end; q1 reads as 0.
- Testing: an unmeasured bit looks like a measured 0. Test inputs where every measured bit must be 1 at least once.
