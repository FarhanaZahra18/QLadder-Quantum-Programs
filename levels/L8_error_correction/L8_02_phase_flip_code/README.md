# L8-02 · Phase-flip code (3 qubits)

| | |
|---|---|
| Level | L8 Error correction · 8.1 Basic codes |
| Concept | Protect one qubit against a Z (phase) error: the bit-flip code in the Hadamard basis |
| Qubits | 5 (3 data, 2 syndrome) |
| Prerequisites | L8-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A Z error swaps \|+⟩ and \|−⟩, just as X swaps \|0⟩ and \|1⟩. So the phase-flip code is L8-01 seen through H gates:

| Step | Gates | State |
|---|---|---|
| Encode | RY(θ) q0, CNOT q0→q1, CNOT q0→q2, **H on data** | a\|+++⟩ + b\|−−−⟩ |
| Error | Z on at most one data qubit | |
| Syndrome | **H on data** (Z errors become X errors), parities into q3, q4 | 00 · 10 → q0 · 11 → q1 · 01 → q2 |
| Correct | controlled X from the syndrome, then **H on data** | |
| Decode | **H on data**, CNOT q0→q2, CNOT q0→q1, RY(−θ) | q0 back to \|0⟩ |

The basis change appears four times. Any single Z error is corrected; two Z errors defeat the code. The failure rate is again 3p² − 2p³, checked for logical \|0⟩: when the code fails, Z Z Z on the data swaps \|+++⟩ and \|−−−⟩, which acts as an X on (a, b).

## Expected output
```

     ┌─────────┐          ┌───┐ ░       ░ ┌───┐                    ┌───┐┌───┐┌───┐                    ┌──────────┐
q_0: ┤ Ry(1.2) ├──■────■──┤ H ├─░───────░─┤ H ├──■─────────────────┤ X ├┤ H ├┤ H ├────────────■────■──┤ Ry(-1.2) ├
     └─────────┘┌─┴─┐  │  ├───┤ ░ ┌───┐ ░ ├───┤  │                 └─┬─┘├───┤├───┤┌───┐       │  ┌─┴─┐└──────────┘
q_1: ───────────┤ X ├──┼──┤ H ├─░─┤ Z ├─░─┤ H ├──┼────■────■─────────┼──┤ X ├┤ H ├┤ H ├───────┼──┤ X ├────────────
                └───┘┌─┴─┐├───┤ ░ └───┘ ░ ├───┤  │    │    │         │  └─┬─┘├───┤├───┤┌───┐┌─┴─┐└───┘            
q_2: ────────────────┤ X ├┤ H ├─░───────░─┤ H ├──┼────┼────┼────■────┼────┼──┤ X ├┤ H ├┤ H ├┤ X ├─────────────────
                     └───┘└───┘ ░       ░ └───┘┌─┴─┐┌─┴─┐  │    │    │    │  └─┬─┘└───┘└───┘└───┘                 
q_3: ───────────────────────────░───────░──────┤ X ├┤ X ├──┼────┼────■────■────o──────────────────────────────────
                                ░       ░      └───┘└───┘┌─┴─┐┌─┴─┐  │    │    │                                  
q_4: ───────────────────────────░───────░────────────────┤ X ├┤ X ├──o────■────■──────────────────────────────────
                                ░       ░                └───┘└───┘                                               
Z error on | syndrome | recovered for theta = 0, pi/2, 1.2, pi
  None     | 00       | 1.000, 1.000, 1.000, 1.000
  0        | 10       | 1.000, 1.000, 1.000, 1.000
  1        | 11       | 1.000, 1.000, 1.000, 1.000
  2        | 01       | 1.000, 1.000, 1.000, 1.000
two Z flips (q0, q1), logical |0>: 0.0  <- the code fails
p = 0.01: logical error 0.00030 (3p^2 - 2p^3 = 0.00030)
p = 0.1: logical error 0.02800 (3p^2 - 2p^3 = 0.02800)
p = 0.3: logical error 0.21600 (3p^2 - 2p^3 = 0.21600)

```

## Run it
```
python levels/L8_error_correction/L8_02_phase_flip_code/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| H on all data qubits | `qc.h([0, 1, 2])` | loop of `qml.Hadamard` | list of `cirq.H` |
| "if syndrome = s, fix qubit t" | `XGate().control(2, ctrl_state=s[::-1])` | `qml.MultiControlledX(control_values=[...])` | `X.controlled_by(..., control_values=[...])` |

## Buggy variant
`buggy/*_basis_change_forgotten.py`: the H basis change is left out, so the circuit is the bit-flip code.

| Test | Catches the bug? |
|---|---|
| no error | **no** |
| any Z error, logical \|0⟩ or \|1⟩ | **no**: Z on \|000⟩ or \|111⟩ is only a global phase |
| Z error, logical \|+⟩ (θ = π/2) | **yes**: recovered 0.000 |
| syndrome identifies the error | **yes**: always 00 |

**Testing lesson:** a phase error is invisible on computational basis states. Test with superpositions.

## Exercise
Put an X error (not Z) on q1. Predict first: what does the phase-flip code do with it, for θ = 0 and θ = π/2?

## What I learned
- Protect one qubit against a Z (phase) error: the bit-flip code in the Hadamard basis.
- Bug to watch for: the H basis change is left out, so the circuit is the bit-flip code.
- Testing: a phase error is invisible on computational basis states. Test with superpositions.
