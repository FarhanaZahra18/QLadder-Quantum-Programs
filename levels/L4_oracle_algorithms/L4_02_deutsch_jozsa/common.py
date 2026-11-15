"""L4-02 the test functions f: {0,1}^3 -> {0,1}. x is a bitstring x0 x1 x2 (qubit-0-first).
Balanced = f is 1 on exactly half the inputs. Parity functions f(x) = s.x mod 2 are balanced
for any s != 000; x0 XOR (x1 AND x2) is a balanced function that is NOT a parity."""
N = 3
FUNCTIONS = ["const0", "const1", "parity_100", "parity_011", "parity_111", "x0_xor_x1x2"]


def f(name: str, x: str) -> int:
    b = [int(c) for c in x]
    if name == "const0":
        return 0
    if name == "const1":
        return 1
    if name.startswith("parity_"):
        s = name.split("_")[1]
        return sum(int(si) * bi for si, bi in zip(s, b)) % 2
    if name == "x0_xor_x1x2":
        return b[0] ^ (b[1] & b[2])
    raise ValueError(name)


def kind(name: str) -> str:
    values = [f(name, format(k, f"0{N}b")) for k in range(2 ** N)]
    return "constant" if len(set(values)) == 1 else "balanced"
