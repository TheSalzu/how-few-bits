"""Run with:  python -m pytest tests   (or)   python tests/test_emulator.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from emulator.core import H, X, apply_controlled, apply_1q, quantize, run, probabilities, zero_state
from emulator.games import chsh, grover, interference_tvd, penny_flip, stress_block


def test_bell_pair():
    p = probabilities(run([("u", H, 0), ("cu", X, 0, 1)], 2))
    assert np.allclose(p, [0.5, 0, 0, 0.5])


def test_gate_on_any_qubit():
    s = apply_1q(zero_state(3), X, 2, 3)
    assert s[0b001] == 1
    s = apply_controlled(apply_1q(zero_state(3), X, 0, 3), X, 0, 2, 3)
    assert s[0b101] == 1


def test_quantize_grid():
    v = np.array([0.3 + 0.7j])
    q = quantize(v, 4)
    assert q[0].real * 16 == round(q[0].real * 16)
    assert abs(q[0] - v[0]) <= 2 ** -5 * np.sqrt(2)
    assert quantize(v, None) is v


def test_chsh_tsirelson():
    _, exact = chsh(None, 100, np.random.default_rng(0))
    assert abs(exact - (2 + np.sqrt(2)) / 4) < 1e-12


def test_grover():
    _, exact2 = grover(2, None, 100, np.random.default_rng(0))
    _, exact3 = grover(3, None, 100, np.random.default_rng(0))
    assert abs(exact2 - 1) < 1e-12
    assert abs(exact3 - 0.9453125) < 1e-9


def test_stress_block_is_identity():
    ops = [("u", H, 0), ("cu", X, 0, 1)]
    a = run(ops, 2)
    b = run(ops + stress_block((0, 1)) * 5, 2)
    assert np.allclose(a, b)


def test_float_tvd_is_zero():
    _, exact = interference_tvd(None, 100, np.random.default_rng(0))
    assert exact < 1e-12


def test_penny():
    rng = np.random.default_rng(0)
    assert penny_flip(1000, rng, True) == 1000
    assert penny_flip(1000, rng, False) == 1000


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
