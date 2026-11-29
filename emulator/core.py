"""State-vector emulator with optional fixed-point quantization after every gate.

Qubit 0 is the most significant bit of a basis index.
bits=None means full float64 (the reference). bits=k means k fraction bits,
1 integer bit, 1 sign bit, round-half-to-even, saturating.
"""
import numpy as np

X = np.array([[0, 1], [1, 0]], dtype=complex)
Z = np.array([[1, 0], [0, -1]], dtype=complex)
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)


def ry(theta):
    c, s = np.cos(theta / 2), np.sin(theta / 2)
    return np.array([[c, -s], [s, c]], dtype=complex)


def quantize(values, bits, int_bits=1):
    """Round real and imaginary parts to a signed fixed-point grid with `bits` fraction bits."""
    if bits is None:
        return values
    lsb = 2.0 ** -bits
    lo, hi = -(2.0 ** int_bits), 2.0 ** int_bits - lsb
    q = lambda x: np.clip(np.round(x / lsb) * lsb, lo, hi)
    return q(values.real) + 1j * q(values.imag)


def zero_state(n):
    state = np.zeros(2 ** n, dtype=complex)
    state[0] = 1.0
    return state


def apply_1q(state, gate, target, n):
    psi = state.reshape([2] * n)
    psi = np.moveaxis(np.tensordot(gate, psi, axes=([1], [target])), 0, target)
    return psi.reshape(-1)


def apply_controlled(state, gate, control, target, n):
    psi = state.reshape([2] * n).copy()
    idx = [slice(None)] * n
    idx[control] = 1
    sub = psi[tuple(idx)]
    t = target - 1 if target > control else target
    sub = np.moveaxis(np.tensordot(gate, sub, axes=([1], [t])), 0, t)
    psi[tuple(idx)] = sub
    return psi.reshape(-1)


def apply_phase_flip(state, indices):
    out = state.copy()
    out[list(indices)] *= -1
    return out


def all_ones_index(qubits, n):
    """Basis indices where every listed qubit is 1."""
    idx = np.arange(2 ** n)
    mask = np.ones(2 ** n, dtype=bool)
    for q in qubits:
        mask &= ((idx >> (n - 1 - q)) & 1) == 1
    return idx[mask]


def run(ops, n, bits=None):
    """Run a gate list. Ops:
    ("u", matrix, target)          single-qubit gate
    ("cu", matrix, control, target) controlled gate
    ("flip", indices)              phase flip on basis states (oracle / multi-controlled Z)
    Gate coefficients and the state are both quantized when bits is set.
    """
    state = quantize(zero_state(n), bits)
    for op in ops:
        kind = op[0]
        if kind == "u":
            state = apply_1q(state, quantize(op[1], bits), op[2], n)
        elif kind == "cu":
            state = apply_controlled(state, quantize(op[1], bits), op[2], op[3], n)
        elif kind == "flip":
            state = apply_phase_flip(state, op[1])
        else:
            raise ValueError(kind)
        state = quantize(state, bits)
    return state


def probabilities(state):
    """Born-rule probabilities, renormalized so quantized states can be sampled."""
    p = np.abs(state) ** 2
    total = p.sum()
    if total == 0:
        return np.full(len(p), 1 / len(p))
    return p / total


def norm(state):
    return float(np.sqrt(np.sum(np.abs(state) ** 2)))


def sample_counts(p, shots, rng):
    return rng.multinomial(shots, p)


def tvd(p, q):
    return 0.5 * float(np.abs(np.asarray(p) - np.asarray(q)).sum())


def rng_for(seed, *keys):
    return np.random.default_rng([seed, *[int(k) for k in keys]])
