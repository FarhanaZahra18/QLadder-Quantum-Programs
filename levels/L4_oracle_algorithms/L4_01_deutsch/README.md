# L4-01 · Deutsch's algorithm

| | |
|---|---|
| Level | L4 Oracle algorithms · 4.1 Query algorithms |
| Concept | Constant or balanced? One oracle query instead of two |
| Qubits | 2 |
| Prerequisites | L3-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A function f: {0,1} → {0,1} is hidden inside an **oracle** (a black box). There are four possibilities:

| f | f(0) | f(1) | Type | Oracle U_f |
|---|---|---|---|---|
| const0 | 0 | 0 | constant | nothing |
| const1 | 1 | 1 | constant | X on y |
| identity | 0 | 1 | balanced | CNOT(x → y) |
| not | 1 | 0 | balanced | X(x) · CNOT · X(x) |

Every oracle does U_f\|x⟩\|y⟩ = \|x⟩\|y ⊕ f(x)⟩ and must leave **x unchanged**.

Classically you need **two** calls (f(0) and f(1)). Deutsch needs **one**:

| Step | Operation |
|---|---|
| 1 | q0 → \|+⟩, q1 → \|−⟩ |
| 2 | U_f: with y in \|−⟩, f(x) becomes a phase (−1)^f(x) on x (phase kickback, L3-01) |
| 3 | H on q0 and measure: **0 = constant, 1 = balanced**, with certainty |

It doesn't learn f(0) or f(1); it learns only the global property f(0) ⊕ f(1). That is why one query is enough.

## Expected output
```

     ┌───┐      ░ ┌───┐     ┌───┐ ░ ┌───┐
q_0: ┤ H ├──────░─┤ X ├──■──┤ X ├─░─┤ H ├
     ├───┤┌───┐ ░ └───┘┌─┴─┐└───┘ ░ └───┘
q_1: ┤ X ├┤ H ├─░──────┤ X ├──────░──────
     └───┘└───┘ ░      └───┘      ░      
f        | f(0) f(1) | true type | P(q0=1) | Deutsch says
const0   |  0    0  | constant  |    0.00 | constant
const1   |  1    1  | constant  |    0.00 | constant
identity |  0    1  | balanced  |    1.00 | balanced
not      |  1    0  | balanced  |    1.00 | balanced
oracle table for 'not' (xy -> xy): {'00': '01', '01': '00', '10': '10', '11': '11'}

```
The last line is the oracle on its own: for `not`, y flips exactly when x = 0, and x stays the same.

## Run it
```
python levels/L4_oracle_algorithms/L4_01_deutsch/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Oracle | adds gates to a `QuantumCircuit` | calls ops inside the QNode | returns a list of ops |
| Basis input | `qc.x(...)` | `qml.BasisState([x, y], wires=[0, 1])` | `cirq.X(...)` |

## Buggy variant
`buggy/*_oracle_input_not_restored.py`: the `not` oracle forgets its final X, so it does \|x⟩\|y⟩ → \|NOT x⟩\|y ⊕ f(x)⟩.

| Test | Catches the bug? |
|---|---|
| Deutsch's answer for all 4 functions (end-to-end) | **no**: still correct |
| truth table of the oracle alone (unit test) | **yes**: x is flipped |

Why the end-to-end test can't see it: at that point x is in \|−⟩, and X\|−⟩ = −\|−⟩, which is just a global phase. Wherever x is *not* in \|±⟩ when the oracle runs, the flipped input can change the result.

**Testing lesson:** a correct final answer doesn't prove the parts are correct. Unit-test the oracle on its own.

## Exercise
Write the oracle for f(x) = x as a *phase* oracle (no answer qubit): which single gate on q0 does it?

## What I learned
- Constant or balanced? One oracle query instead of two.
- Bug to watch for: the `not` oracle forgets its final X, so it does |x⟩|y⟩ → |NOT x⟩|y ⊕ f(x)⟩.
- Testing: a correct final answer doesn't prove the parts are correct. Unit-test the oracle on its own.
