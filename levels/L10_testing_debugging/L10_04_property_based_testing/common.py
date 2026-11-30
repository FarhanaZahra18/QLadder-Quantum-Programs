"""L10-04 shared data: property-based testing of a parameterised circuit.

Program under test: RY(theta) on q0, CNOT 0 -> 1, RZ(phi) on q1, which should give
    |psi(theta, phi)> = cos(theta/2)|00> + e^(i phi) sin(theta/2)|11>     (up to a global phase)
Instead of a few hand-picked inputs, Hypothesis draws many (theta, phi) and checks a property for each.
The properties below go from weak to strong; a weak property holds for many wrong programs too.
    norm          ||psi|| = 1
    zz            <Z0 Z1> = +1
    probabilities P(00) = cos^2(theta/2), P(11) = sin^2(theta/2)
    xx            <X0 X1> = sin(theta) cos(phi)
    round_trip    the circuit followed by its own inverse gives |00>
    state         psi equals the formula up to a global phase (implies all of the above)
"""
import numpy as np

PROPERTIES = ("norm", "zz", "probabilities", "xx", "round_trip", "state")
EXAMPLES = 60
_X = np.array([[0, 1], [1, 0]])
_Z = np.diag([1, -1])


def expected_state(theta, phi) -> np.ndarray:
    return np.array([np.cos(theta / 2), 0, 0, np.exp(1j * phi) * np.sin(theta / 2)])


def expval(psi, op) -> float:
    return float(np.real(np.vdot(psi, op @ psi)))


def holds(prop: str, psi, theta, phi, round_trip_state=None, tol=1e-9) -> bool:
    if prop == "norm":
        return abs(np.vdot(psi, psi).real - 1) < tol
    if prop == "zz":
        return abs(expval(psi, np.kron(_Z, _Z)) - 1) < tol
    if prop == "probabilities":
        p = np.abs(psi) ** 2
        return bool(np.allclose(p, [np.cos(theta / 2) ** 2, 0, 0, np.sin(theta / 2) ** 2], atol=tol))
    if prop == "xx":
        return abs(expval(psi, np.kron(_X, _X)) - np.sin(theta) * np.cos(phi)) < tol
    if prop == "round_trip":
        return abs(abs(round_trip_state[0]) - 1) < tol
    if prop == "state":
        return abs(abs(np.vdot(expected_state(theta, phi), psi)) - 1) < tol
    raise KeyError(prop)
