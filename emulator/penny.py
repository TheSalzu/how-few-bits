"""Penny flip: the quantum player wins every game against both classical strategies.

    python -m emulator.penny
"""
import numpy as np

from .games import penny_flip


def main(shots=10_000, seed=2026):
    rng = np.random.default_rng(seed)
    for flips, name in ((False, "classical never flips"), (True, "classical always flips")):
        print(f"{name}: quantum wins {penny_flip(shots, rng, flips)}/{shots}")


if __name__ == "__main__":
    main()
