"""GHZ game rules and the classical baseline, shared by all three frameworks (plain Python)."""
import itertools

INPUTS = ["000", "011", "101", "110"]   # the referee only asks questions with r XOR s XOR t = 0


def wins(question: str, answer: str) -> bool:
    """Win if a XOR b XOR c == r OR s OR t."""
    r, s, t = (int(x) for x in question)
    a, b, c = (int(x) for x in answer)
    return (a ^ b ^ c) == (r | s | t)


def best_classical_win_rate() -> float:
    """Each player's strategy is a function {0,1} -> {0,1} (4 options), so 4^3 = 64 strategies. Try them all."""
    funcs = list(itertools.product([0, 1], repeat=2))   # (answer if input 0, answer if input 1)
    best = 0.0
    for fa, fb, fc in itertools.product(funcs, repeat=3):
        won = sum(wins(q, f"{fa[int(q[0])]}{fb[int(q[1])]}{fc[int(q[2])]}") for q in INPUTS)
        best = max(best, won / len(INPUTS))
    return best


def win_rate(play, rule=wins, shots: int = 500, seed: int = 42) -> float:
    """play(question, shots, seed) -> {answer_bitstring: count}. Average over the 4 questions."""
    total = won = 0
    for i, q in enumerate(INPUTS):
        for ans, n in play(q, shots, seed + i).items():
            total += n
            won += n * rule(q, ans)
    return won / total
