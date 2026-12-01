# L1-10 · Bloch sphere

| | |
|---|---|
| Level | L1 Foundations · 1.2 Single-qubit gates |
| Concept | Every qubit state is a point on a sphere |
| Qubits | 1 |
| Prerequisites | L1-06, L1-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A single-qubit state (ignoring global phase) can be drawn as an arrow on a sphere.
Its coordinates are the **expectation values** of X, Y and Z:

**Bloch vector = (⟨X⟩, ⟨Y⟩, ⟨Z⟩)**

| State | Made by | (x, y, z) | Where |
|---|---|---|---|
| \|0⟩ | nothing | (0, 0, 1) | north pole |
| \|1⟩ | X | (0, 0, −1) | south pole |
| \|+⟩ | H | (1, 0, 0) | +x |
| \|−⟩ | X, H | (−1, 0, 0) | −x |
| \|+i⟩ | H, S | (0, 1, 0) | +y |
| \|−i⟩ | H, S† | (0, −1, 0) | −y |

For a general state made by RY(θ) then P(φ):
**(x, y, z) = (sin θ cos φ, sin θ sin φ, cos θ)**. θ tilts down from the north pole, φ turns around the z axis.

Now the gates from L1-06 to L1-08 have a picture: X, Y, Z are half-turns around each axis; S and T are quarter- and eighth-turns around z; RX/RY/RZ turn by any angle.

![Bloch sphere](bloch_sphere.png)

## Expected output
```
| 0>  ->  (x, y, z) = [0. 0. 1.]
| 1>  ->  (x, y, z) = [ 0.  0. -1.]
| +>  ->  (x, y, z) = [1. 0. 0.]
| ->  ->  (x, y, z) = [-1.  0.  0.]
|+i>  ->  (x, y, z) = [0. 1. 0.]
|-i>  ->  (x, y, z) = [ 0. -1.  0.]
RY(pi/3) then P(pi/4)  ->  [0.612 0.612 0.5  ]
```

## Run it
```
python levels/L1_foundations/L1_10_bloch_sphere/qiskit_impl.py
python levels/L1_foundations/L1_10_bloch_sphere/plot_bloch.py
```

## Framework differences
- **Qiskit:** `Statevector.expectation_value(Pauli("X"))`. Qiskit also has `plot_bloch_multivector` for quick plots.
- **PennyLane:** return `qml.expval(qml.PauliX(0))` (and Y, Z) from a QNode.
- **Cirq:** a ready-made helper `cirq.bloch_vector_from_state_vector(sv, index=0)`.

## Buggy variant
`buggy/*_axes_swapped.py`: Y and Z are swapped, so \|0⟩ lands on the y axis. The vector still has length 1, so a "length = 1" check alone **misses** this bug; checking known states catches it.

## Exercise
Where on the sphere is the state made by RY(π/2) then P(π/2)? Predict, then check with `bloch_vector_angles`.

## What I learned
- Every qubit state is a point on a sphere.
- Bug to watch for: Y and Z are swapped, so |0⟩ lands on the y axis. The vector still has length 1, so a "length = 1" check alone misses this bug; checking known states catches it.
