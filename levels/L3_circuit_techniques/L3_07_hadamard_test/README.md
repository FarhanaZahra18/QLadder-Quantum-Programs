# L3-07 · Hadamard test

| | |
|---|---|
| Level | L3 Circuit techniques · 3.1 Core tricks |
| Concept | Estimate ⟨ψ\|U\|ψ⟩ with one ancilla and a controlled-U |
| Qubits | 2 (1 ancilla + 1 system) |
| Prerequisites | L3-01, L3-06, L1-07 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
⟨ψ\|U\|ψ⟩ is a complex number. The Hadamard test gets each part from one circuit:

| Part | Circuit on the ancilla | Result |
|---|---|---|
| Real | H → controlled-U → H → measure | P(0) = (1 + **Re**⟨U⟩) / 2 |
| Imaginary | H → **S†** → controlled-U → H → measure | P(0) = (1 + **Im**⟨U⟩) / 2 |

So ⟨U⟩ = (2·P₀ʳᵉ − 1) + i(2·P₀ⁱᵐ − 1). U is a custom matrix (L3-06) used as a controlled gate. Its effect on \|ψ⟩ is kicked back onto the ancilla (L3-01).

**Check:** if \|ψ⟩ is an eigenstate, the test returns the eigenvalue, e.g. T\|1⟩ → e^(iπ/4).

**Why it matters:** this is the core of phase estimation (L5) and a standard way to measure expectation values in variational algorithms (L6).

The swap test (L3-05) is the special case U = SWAP.

## Expected output
```

                         ░ ┌───┐┌─────┐     ┌───┐
q_0: ────────────────────░─┤ H ├┤ Sdg ├──■──┤ H ├
     ┌───────┐┌────────┐ ░ └───┘└─────┘┌─┴─┐└───┘
q_1: ┤ Ry(1) ├┤ P(0.5) ├─░─────────────┤ U ├─────
     └───────┘└────────┘ ░             └───┘     
c: 1/════════════════════════════════════════════
                                                 
U        | expected <psi|U|psi> | Hadamard test (exact) | estimate (4000 shots)
Z        | +0.540 +0.000i       | +0.540 -0.000i        | +0.536 +0.012i
X        | +0.738 +0.000i       | +0.738 -0.000i        | +0.738 +0.012i
Y        | +0.403 -0.000i       | +0.403 +0.000i        | +0.404 +0.012i
T        | +0.933 +0.163i       | +0.933 +0.163i        | +0.931 +0.171i
S        | +0.770 +0.230i       | +0.770 +0.230i        | +0.768 +0.241i
RY(0.8)  | +0.921 -0.157i       | +0.921 -0.157i        | +0.920 -0.153i

```
Hermitian U (Z, X, Y) always gives Im = 0. Estimates carry shot noise of about ±0.016 at 4000 shots.

## Run it
```
python levels/L3_circuit_techniques/L3_07_hadamard_test/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Controlled-U | `UnitaryGate(U).control(1)` on `[ctrl, tgt]` | `qml.ControlledQubitUnitary(U, wires=[ctrl, tgt])` | `cirq.MatrixGate(U).controlled().on(ctrl, tgt)` |
| S† | `qc.sdg(0)` | `qml.adjoint(qml.S)(wires=0)` | `cirq.S**-1` |

With seed 42, Qiskit and PennyLane give identical estimates. Cirq reuses one random stream across rows, so its estimates share a small offset but stay within the noise band.

## Buggy variant
`buggy/*_s_instead_of_sdg.py`: the imaginary-part circuit uses S instead of S†, so the **imaginary part comes out with the wrong sign**.

| Test | Catches the bug? |
|---|---|
| Real part, any U | no |
| U = Z, X or Y (Hermitian, Im = 0) | no |
| U = T, S, RY (complex ⟨U⟩) | **yes**: Im flipped |

**Testing lesson:** Pauli observables are the most common test inputs, but they are Hermitian and can never reveal a sign bug in the imaginary part.

## Exercise
Set \|ψ⟩ = \|+⟩ and U = S. Predict ⟨U⟩ by hand before running it.

## What I learned
- Estimate ⟨ψ|U|ψ⟩ with one ancilla and a controlled-U.
- Bug to watch for: the imaginary-part circuit uses S instead of S†, so the imaginary part comes out with the wrong sign.
- Testing: Pauli observables are the most common test inputs, but they are Hermitian and can never reveal a sign bug in the imaginary part.
