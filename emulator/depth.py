"""Depth slices: stress blocks (identity in exact math) and 3-4 qubit Grover.

    python -m emulator.depth                     # scratch run -> data/scratch/depth.csv
    python -m emulator.depth --formal --out data/depth.csv
"""
import argparse

from .core import rng_for
from .games import CHSH_THRESHOLD, TVD_THRESHOLD, chsh, grover, grover_threshold, stress_tvd
from .records import bits_label, check_out_path, write_rows


def depth_slices(bit_widths, depths, grover_qubits, shots, seed):
    rows = []
    for bits in [None] + list(bit_widths):
        key = 0 if bits is None else bits
        for depth in depths:
            d, d_exact = stress_tvd(bits, depth, shots, rng_for(seed, 10, key, depth))
            rows.append(dict(test="stress_tvd", n_qubits=3, bits=bits_label(bits), depth=depth, shots=shots,
                             seed=seed, value=d, exact=d_exact, threshold=TVD_THRESHOLD, passes=d <= TVD_THRESHOLD))
            w, w_exact = chsh(bits, shots, rng_for(seed, 11, key, depth), depth=depth)
            rows.append(dict(test="stress_chsh", n_qubits=2, bits=bits_label(bits), depth=depth, shots=shots,
                             seed=seed, value=w, exact=w_exact, threshold=CHSH_THRESHOLD, passes=w > CHSH_THRESHOLD))
        for n in grover_qubits:
            s, s_exact = grover(n, bits, shots, rng_for(seed, 12, key, n))
            thr = grover_threshold(n)
            rows.append(dict(test=f"grover{n}", n_qubits=n, bits=bits_label(bits), depth=0, shots=shots,
                             seed=seed, value=s, exact=s_exact, threshold=thr, passes=s > thr))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-bits", type=int, default=16)
    ap.add_argument("--min-bits", type=int, default=4)
    ap.add_argument("--depths", default="0,1,2,4,8,16,32,64")
    ap.add_argument("--grover-qubits", default="3,4")
    ap.add_argument("--shots", type=int, default=10_000)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default="data/scratch/depth.csv")
    ap.add_argument("--formal", action="store_true")
    args = ap.parse_args()
    check_out_path(args.out, args.formal)

    depths = [int(d) for d in args.depths.split(",")]
    gq = [int(n) for n in args.grover_qubits.split(",")]
    rows = depth_slices(range(args.max_bits, args.min_bits - 1, -1), depths, gq, args.shots, args.seed)
    write_rows(args.out, rows)
    print(f"{len(rows)} rows -> {args.out}")


if __name__ == "__main__":
    main()
