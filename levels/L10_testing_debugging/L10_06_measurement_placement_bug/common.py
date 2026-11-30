"""L10-06 shared data: where measurements go, and what a missing or extra one does.

Bell-basis measurement: undo the entangling (CNOT 0 -> 1, then H on q0) and measure BOTH qubits. Each Bell
state then gives one definite outcome (q0 first):
    Phi+ = (|00> + |11>)/sqrt2 -> 00     Phi- = (|00> - |11>)/sqrt2 -> 10
    Psi+ = (|01> + |10>)/sqrt2 -> 01     Psi- = (|01> - |10>)/sqrt2 -> 11
Extra measurement: measuring both qubits BEFORE the decoding collapses the Bell state to |00> or |11> (etc.),
and the decoder then gives q0 at random: the deterministic answer is lost.
Missing measurement: if q1 is never measured, its classical bit stays 0 and the outcome reads as if q1 = 0.
"""
SHOTS = 1000
SEED = 6
BELL = {
    "phi_plus": [("h", 0), ("cx", 0, 1)],
    "phi_minus": [("x", 0), ("h", 0), ("cx", 0, 1)],
    "psi_plus": [("h", 0), ("cx", 0, 1), ("x", 1)],
    "psi_minus": [("x", 0), ("h", 0), ("cx", 0, 1), ("x", 1)],
}
EXPECTED = {"phi_plus": "00", "phi_minus": "10", "psi_plus": "01", "psi_minus": "11"}
PSI = ("psi_plus", "psi_minus")                                    # need q1 to be read
PHI = ("phi_plus", "phi_minus")


def pad(key: str, n: int = 2) -> str:
    """Bits that were never measured read as 0 (as an unused classical bit does)."""
    return key + "0" * (n - len(key))


def fractions(counts: dict) -> dict:
    n = sum(counts.values())
    return {k: v / n for k, v in counts.items()}
