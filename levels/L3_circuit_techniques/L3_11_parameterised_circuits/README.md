# L3-11 · Parameterised circuits

| | |
|---|---|
| Level | L3 Circuit techniques · 3.3 Control flow |
| Concept | Build once with symbols, bind many values; parameter-shift gradients |
| Qubits | 1 |
| Prerequisites | L1-08, L1-10 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Variational algorithms run the *same* circuit thousands of times with different angles. So the circuit is built **once** with symbols (θ, φ) and numbers are **bound** to them for each run.

Circuit: RX(φ) then RY(θ) on \|0⟩.

| Quantity | Formula |
|---|---|
| ⟨Z⟩ | cos θ · cos φ (**symmetric** in θ and φ) |
| ⟨X⟩ | sin θ · cos φ (not symmetric) |

**Parameter-shift rule:** the gradient comes from two extra runs per parameter, no finite-difference error:

d⟨Z⟩/dθ = [⟨Z⟩(θ + π/2) − ⟨Z⟩(θ − π/2)] / 2

It is exact for RX/RY/RZ gates and works on real hardware. This is how VQE, QAOA and QML (L6) train.

## Expected output
```

   ┌─────────┐┌───────────┐
q: ┤ Rx(phi) ├┤ Ry(theta) ├
   └─────────┘└───────────┘
parameters (Qiskit's order): [Parameter(phi), Parameter(theta)]
theta | phi  | <Z>    <X>    | exact <Z>  <X>
0.00  | 0.00 | +1.000 +0.000 | +1.000     +0.000
1.57  | 0.00 | +0.000 +1.000 | +0.000     +1.000
0.30  | 1.10 | +0.433 +0.134 | +0.433     +0.134
1.10  | 0.30 | +0.433 +0.851 | +0.433     +0.851
sweep theta (phi = 0): [1.0, 0.707, 0.0, -0.707, -1.0]
parameter-shift gradient at (0.3, 1.1): (-0.1340, -0.8514)  exact (-0.134, -0.8514)

```
Rows (0.30, 1.10) and (1.10, 0.30) give the same ⟨Z⟩ but different ⟨X⟩.

## Run it
```
python levels/L3_circuit_techniques/L3_11_parameterised_circuits/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Symbol | `Parameter("theta")` | QNode argument | `sympy.Symbol("theta")` |
| Bind | `qc.assign_parameters({THETA: 0.3, ...})` | call `node(params)` | `cirq.ParamResolver({"theta": 0.3, ...})` |
| Sweep | loop / bind many | loop | `cirq.Linspace("theta", 0, pi, 5)` |
| Gradient | parameter shift (by hand) | `qml.grad` (or by hand) | parameter shift (by hand) |

- **Qiskit:** `qc.parameters` is sorted **alphabetically** (`phi`, `theta`), not in creation order. Binding a plain list follows that order, so always bind with a dict.
- **Cirq:** `cirq.parameter_names()` returns a *set*. Sorting it also gives alphabetical order.

## Buggy variant
`buggy/*_parameters_swapped.py`: θ and φ get each other's values.

| Framework | How it happens |
|---|---|
| Qiskit | `assign_parameters([theta, phi])`: the list follows alphabetical order |
| PennyLane | `phi, theta = params[0], params[1]` |
| Cirq | `zip(sorted(parameter_names), [theta, phi])` |

| Test | Catches the bug? |
|---|---|
| ⟨Z⟩ at any point | no: ⟨Z⟩ is symmetric |
| gradient of ⟨Z⟩ | no |
| ⟨X⟩ with θ = φ | no |
| ⟨X⟩ with θ ≠ φ, e.g. (0.3, 1.1) | **yes**: 0.851 instead of 0.134 |

**Testing lesson:** if the observable is symmetric in the parameters, swapping them is invisible. Test an observable that isn't symmetric, at unequal values.

## Exercise
Add a third parameter λ as RZ(λ) at the end. Does ⟨Z⟩ depend on λ? Does ⟨X⟩?

## What I learned
- Build once with symbols, bind many values; parameter-shift gradients.
- Bug to watch for: θ and φ get each other's values.
- Testing: if the observable is symmetric in the parameters, swapping them is invisible. Test an observable that isn't symmetric, at unequal values.
