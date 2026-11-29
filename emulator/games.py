"""The three tests (CHSH, Grover, interference TVD), stress blocks, and the penny flip."""
import numpy as np

from .core import H, X, ry, run, probabilities, sample_counts, tvd, all_ones_index

CHSH_THRESHOLD = 0.75
TVD_THRESHOLD = 0.05

ALICE = (0.0, np.pi / 4)
BOB = (np.pi / 8, -np.pi / 8)


def stress_block(qubits, theta=0.7, phi=1.3):
    """Exactly the identity in float64; only rounding error survives it."""
    a, b = qubits
    return [
        ("u", ry(theta), a), ("u", ry(phi), b),
        ("u", H, a), ("cu", X, a, b),
        ("cu", X, a, b), ("u", H, a),
        ("u", ry(-phi), b), ("u", ry(-theta), a),
    ]


def chsh_ops(x, y, depth=0):
    ops = [("u", H, 0), ("cu", X, 0, 1)]
    for _ in range(depth):
        ops += stress_block((0, 1))
    ops += [("u", ry(-2 * ALICE[x]), 0), ("u", ry(-2 * BOB[y]), 1)]
    return ops


def chsh(bits, shots, rng, depth=0):
    """Returns (sampled win rate, exact win probability)."""
    probs = {(x, y): probabilities(run(chsh_ops(x, y, depth), 2, bits)) for x in (0, 1) for y in (0, 1)}
    exact = 0.0
    for (x, y), p in probs.items():
        exact += 0.25 * sum(p[k] for k in range(4) if ((k >> 1) ^ (k & 1)) == (x & y))
    xs = rng.integers(0, 2, shots)
    ys = rng.integers(0, 2, shots)
    wins = 0
    for x in (0, 1):
        for y in (0, 1):
            n_setting = int(np.sum((xs == x) & (ys == y)))
            counts = sample_counts(probs[(x, y)], n_setting, rng)
            wins += sum(int(counts[k]) for k in range(4) if ((k >> 1) ^ (k & 1)) == (x & y))
    return wins / shots, exact


def grover_iterations(n):
    return int(np.floor(np.pi / 4 * np.sqrt(2 ** n)))


def grover_ops(n, marked, iterations=None):
    if iterations is None:
        iterations = grover_iterations(n)
    everything = list(range(n))
    all_ones = all_ones_index(everything, n)
    ops = [("u", H, q) for q in everything]
    for _ in range(iterations):
        ops.append(("flip", [marked]))
        ops += [("u", H, q) for q in everything]
        ops += [("u", X, q) for q in everything]
        ops.append(("flip", all_ones))
        ops += [("u", X, q) for q in everything]
        ops += [("u", H, q) for q in everything]
    return ops


def grover_threshold(n, iterations=None):
    """Best classical play with the same number of queries: (k + 1) / N."""
    if iterations is None:
        iterations = grover_iterations(n)
    return (iterations + 1) / 2 ** n


def grover(n, bits, shots, rng):
    """Success averaged over every marked item. Returns (sampled, exact)."""
    size = 2 ** n
    per_item = np.full(size, shots // size)
    per_item[: shots % size] += 1
    hits, exact = 0, 0.0
    for marked in range(size):
        p = probabilities(run(grover_ops(n, marked), n, bits))
        exact += p[marked] / size
        hits += int(sample_counts(p, int(per_item[marked]), rng)[marked])
    return hits / shots, exact


def interference_ops(n=3, layers=4, seed=7):
    """A fixed, seeded circuit of rotations, Hadamards and CNOTs."""
    r = np.random.default_rng(seed)
    ops = [("u", H, q) for q in range(n)]
    for _ in range(layers):
        ops += [("u", ry(float(r.uniform(0, 2 * np.pi))), q) for q in range(n)]
        ops += [("cu", X, q, q + 1) for q in range(n - 1)]
        ops += [("u", H, q) for q in range(n)]
    return ops


def interference_tvd(bits, shots, rng, n=3, extra_ops=()):
    """TVD of the quantized emulator vs the float64 reference. Returns (sampled, exact)."""
    ops = interference_ops(n) + list(extra_ops)
    reference = probabilities(run(ops, n, None))
    p = probabilities(run(ops, n, bits))
    counts = sample_counts(p, shots, rng)
    return tvd(counts / shots, reference), tvd(p, reference)


def stress_tvd(bits, depth, shots, rng):
    extra = []
    for _ in range(depth):
        extra += stress_block((0, 1)) + stress_block((1, 2))
    return interference_tvd(bits, shots, rng, n=3, extra_ops=extra)


def penny_flip(shots, rng, classical_flips):
    """Quantum H, classical flips (X) or not, quantum H. Quantum wins on |0> (heads)."""
    ops = [("u", H, 0)] + ([("u", X, 0)] if classical_flips else []) + [("u", H, 0)]
    p = probabilities(run(ops, 1, None))
    return int(sample_counts(p, shots, rng)[0])
