# L3-12 · Mid-circuit measurement + feed-forward

| | |
|---|---|
| Level | L3 Circuit techniques · 3.3 Control flow |
| Concept | Measure partway through, then choose the next gates from the result |
| Qubits | 2 |
| Prerequisites | L2-13, L1-08, L1-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A measurement doesn't have to be the last step. Its classical result can **control later gates** in the same run. This is called feed-forward; teleportation (L2-13) used it for its corrections.

| Step | Operation |
|---|---|
| 1 | q0 = RY(θ)\|0⟩, so P(1) = sin²(θ/2) |
| 2 | measure q0 → classical bit m |
| 3 | if m = 1: X on q0 **and** X on q1 |
| 4 | measure q0 and q1 |

| Job | Result in every shot |
|---|---|
| **Active reset** | q0 ends in \|0⟩ whatever m was (faster than waiting for the qubit to relax) |
| **Copy** | q1 ends equal to m (a classical bit written back into a qubit) |

So only two outcomes ever appear, written `m f0 f1`: `000` and `101`.

## Expected output
```

     ┌───────┐┌─┐  ┌──────  ┌───┐ ───────┐ ┌─┐   
q_0: ┤ Ry(2) ├┤M├──┤       ─┤ X ├        ├─┤M├───
     └───────┘└╥┘  │ If-0   ├───┤  End-0 │ └╥┘┌─┐
q_1: ──────────╫───┤       ─┤ X ├        ├──╫─┤M├
               ║   └──╥───  └───┘ ───────┘  ║ └╥┘
               ║ ┌────╨────┐                ║  ║ 
c: 3/══════════╩═╡ c_0=0x1 ╞════════════════╩══╩═
               0 └─────────┘                1  2 
theta | counts 'm f0 f1'              | P(m=1)  expected
0.00  | {'000': 2000}                 | 0.000   0.000
1.00  | {'000': 1549, '101': 451}     | 0.226   0.230
2.00  | {'000': 564, '101': 1436}     | 0.718   0.708
3.14  | {'101': 2000}                 | 1.000   1.000

```
P(m=1) differs from sin²(θ/2) only by shot noise (2000 shots).

## Run it
```
python levels/L3_circuit_techniques/L3_12_mid_circuit_feed_forward/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Mid measurement | `qc.measure(0, 0)` into a classical bit | `m = qml.measure(0)` | `cirq.measure(q0, key="m")` |
| Condition | `with qc.if_test((qc.clbits[0], 1)):` | `qml.cond(m == 1, qml.PauliX)(wires=1)` | `cirq.X(q1).with_classical_controls("m")` |
| Get the mid result | it is a classical bit (`c0`) | `qml.sample(op=m)` | `res.measurements["m"]` |
| Simulator | **Aer `SamplerV2`** (StatevectorSampler can't run `if_test`) | `default.qubit` with shots | `cirq.Simulator().run` |

Qiskit count keys are written c2 c1 c0 (right to left), so the code reverses them to `m f0 f1`.

## Buggy variant
`buggy/*_condition_reads_wrong_bit.py`: the condition reads a bit that is always 0, so the correction **never runs**.
- **Qiskit:** `if_test` reads c1, which isn't written yet.
- **PennyLane/Cirq:** the mid measurement is taken on q1 (still \|0⟩) instead of q0.

| Test input | Catches the bug? |
|---|---|
| θ = 0 (q0 starts in \|0⟩: nothing to correct) | no: all shots `000` |
| θ = 2 | **yes**: q0 is not reset and q1 never receives the copy |

**Testing lesson:** a correction can only be tested on inputs that *need* correcting. Starting from \|0⟩ is the most common test, and here it can't catch anything.

## Exercise
Replace steps 2–3 with a plain CNOT(q0 → q1) and measure at the end. Are the statistics of q1 the same? (This is the *deferred measurement principle*.) Is q0 still reset?

## What I learned
- Measure partway through, then choose the next gates from the result.
- Bug to watch for: the condition reads a bit that is always 0, so the correction never runs.
- Testing: a correction can only be tested on inputs that *need* correcting. Starting from |0⟩ is the most common test, and here it can't catch anything.
