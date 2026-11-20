"""L8-01 shared data: the 3-qubit bit-flip code.

Qubits: q0, q1, q2 data; q3, q4 syndrome (ancilla). The logical state |psi> = RY(theta)|0> on q0.
    encode     CNOT q0->q1, CNOT q0->q2          a|0> + b|1>  ->  a|000> + b|111>
    error      X on at most one data qubit
    syndrome   q3 = q0 XOR q1, q4 = q1 XOR q2    (two CNOTs into each ancilla; the data is not measured)
    correct    syndrome s = (q3, q4):  00 nothing, 10 X q0, 11 X q1, 01 X q2
    decode     CNOT q0->q2, CNOT q0->q1, then RY(-theta) on q0: q0 must be |0> again
With independent bit flips of probability p on each data qubit, the code fails only for 2 or 3 flips:
    P(logical error) = 3 p^2 (1 - p) + p^3 = 3 p^2 - 2 p^3     (better than p when p < 1/2)
"""
import itertools

EXPECTED_SYNDROME = {None: "00", 0: "10", 1: "11", 2: "01"}
THETAS = (0.0, 3.141592653589793, 1.2)
PATTERNS = list(itertools.product([0, 1], repeat=3))            # which data qubits are flipped


def pattern_probability(pattern, p: float) -> float:
    k = sum(pattern)
    return p ** k * (1 - p) ** (3 - k)


def logical_error_model(p: float) -> float:
    return 3 * p ** 2 - 2 * p ** 3


def logical_error(success, p: float, theta: float = 0.0) -> float:
    """success(theta, flipped_qubits) -> P(q0 back to |0>) for a deterministic error pattern.
    theta = 0 (logical |0>), so a logical X turns the result fully into |1> and counts as a whole failure.
    (For other states a logical X is only partly visible: RY(1.2)|0> and X RY(1.2)|0> overlap.)"""
    return float(sum(pattern_probability(pat, p) * (1 - success(theta, [q for q in range(3) if pat[q]]))
                     for pat in PATTERNS))
