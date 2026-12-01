# L10-05 · Bit-ordering bug

| | |
|---|---|
| Level | L10 Testing & debugging · 10.2 Common bugs |
| Concept | Endianness: each framework writes bitstrings and state indices in its own order |
| Qubits | 2 |
| Prerequisites | L2-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Flip only q0 (X on q0):

| | Counts key | State vector index |
|---|---|---|
| Qiskit | "01": q0 is the **rightmost** character | 1: q0 is the low bit |
| PennyLane | "10": wire 0 is the leftmost character | 2: wire 0 is the high bit |
| Cirq | "10": in the order passed to `cirq.measure` | 2: first qubit is the high bit |

Every analysis here works q0 first ("10" = q0 is 1). Each framework's native keys go through one function, `to_q0_first`: a reversal for Qiskit, nothing for PennyLane and Cirq. After it, all three agree on marginals, counts and CNOT direction for 8 test states.

## Expected output
```

           ┌───┐    ░ ┌─┐   
   q_0: ───┤ X ├────░─┤M├───
        ┌──┴───┴──┐ ░ └╥┘┌─┐
   q_1: ┤ Ry(0.6) ├─░──╫─┤M├
        └─────────┘ ░  ║ └╥┘
meas: 2/═══════════════╩══╩═
                       0  1 
state       native counts              q0-first counts             P(q0=1)  P(q1=1)
x_on_q0     {'01': 2000}               {'10': 2000}                  1.000    0.000
x_on_q1     {'10': 2000}               {'01': 2000}                  0.000    1.000
asymmetric  {'01': 1813, '11': 187}    {'10': 1813, '11': 187}       1.000    0.093
zero        {'00': 2000}               {'00': 2000}                  0.000    0.000
both        {'11': 2000}               {'11': 2000}                  1.000    1.000
bell        {'00': 978, '11': 1022}    {'00': 978, '11': 1022}       0.511    0.511
cx_from_q0  {'11': 2000}               {'11': 2000}                  1.000    1.000
cx_from_q1  {'10': 2000}               {'01': 2000}                  0.000    1.000

```

## Run it
```
python levels/L10_testing_debugging/L10_05_bit_ordering_bug/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| `to_q0_first(key)` | `key[::-1]` | `key` | `key` (with `cirq.measure(q0, q1)`) |
| State vector order | `Statevector(qc.reverse_bits())` gives q0 first | already q0 first | already q0 first with `qubit_order=[q0, q1]` |

## Buggy variant
`buggy/*_wrong_endianness.py`: Qiskit keys are not reversed; PennyLane and Cirq keys are reversed out of Qiskit habit. Either way q0 and q1 trade places.

| Test | Catches the bug? |
|---|---|
| \|00⟩, \|11⟩, Bell, CNOT giving \|11⟩ | **no**: symmetric results |
| totals of probabilities and counts | **no** |
| X on q0 only | **yes**: reads as q1 = 1 |
| any state that treats the qubits differently | **yes**: marginals swapped |

**Testing lesson:** symmetric test states cannot reveal ordering bugs. Always include a state that treats the qubits differently, such as X on q0 only.

## Exercise
With 3 qubits and X on q0 only, write down the Qiskit key, the PennyLane key and the Qiskit state index. Then check.

## What I learned
- Endianness: each framework writes bitstrings and state indices in its own order.
- Bug to watch for: Qiskit keys are not reversed; PennyLane and Cirq keys are reversed out of Qiskit habit.
- Testing: symmetric test states cannot reveal ordering bugs. Always include a state that treats the qubits differently, such as X on q0 only.
