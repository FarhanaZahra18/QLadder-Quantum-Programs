"""L8-01 on real hardware: the bit-flip code with a REAL syndrome measurement and classical correction.

The two ancillas are measured in the middle of the circuit; the correction X is applied only if the
measured syndrome asks for it (dynamic circuit, as in L2-13). A deliberate X on one data qubit plays the
error. Controls: the same errors without correction, and two flips (which the code cannot fix).
Bits in the counts: syndrome q3, syndrome q4, then the decoded q0.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

SHOTS = 1024
common = hw.sibling(__file__, "common")
impl = hw.sibling(__file__, "qiskit_impl")
TABLE = impl.TABLE
CASES = [(err, theta, True) for err in (None, 0, 1, 2) for theta in common.THETAS]
CASES += [(err, 0.0, False) for err in (None, 0, 1, 2)] + [((0, 1), 0.0, True)]


def name(err, theta, corrected) -> str:
    e = "none" if err is None else ("".join(map(str, err)) if isinstance(err, tuple) else str(err))
    return f"err{e}_th{theta:.2f}_{'fix' if corrected else 'nofix'}"


def dynamic_circuit(err, theta, corrected) -> QuantumCircuit:
    q = QuantumRegister(5, "q")
    syn = ClassicalRegister(2, "syn")
    out = ClassicalRegister(1, "out")
    qc = QuantumCircuit(q, syn, out)
    impl.encode(qc, theta)
    flips = [] if err is None else (list(err) if isinstance(err, tuple) else [err])
    for f in flips:
        qc.x(f)
    impl.measure_syndrome(qc)
    qc.measure(3, syn[0])
    qc.measure(4, syn[1])
    if corrected:
        for s, target in TABLE.items():
            if target is not None:
                with qc.if_test((syn, int(s[::-1], 2))):             # register value: syn[0] is the low bit
                    qc.x(target)
    impl.decode(qc, theta)
    qc.measure(0, out[0])
    return qc


def circuits() -> dict:
    return {name(*c): dynamic_circuit(*c) for c in CASES}


def analyse(run: dict) -> dict:
    out = {}
    for err, theta, corrected in CASES:
        c = hw.counts(run, name(err, theta, corrected))
        syn = hw.marginal(c, [0, 1])
        out[name(err, theta, corrected)] = {"syndrome": max(syn, key=syn.get),
                                            "P(recovered)": hw.prob(hw.marginal(c, [2]), "0")}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)
