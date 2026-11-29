"""The sweep: bit width x {CHSH win rate, Grover success, interference TVD}.

    python -m emulator.sweep                     # scratch run -> data/scratch/sweep.csv
    python -m emulator.sweep --formal --out data/sweep.csv
"""
import argparse

from .core import rng_for
from .games import (CHSH_THRESHOLD, TVD_THRESHOLD, chsh, grover, grover_threshold, interference_tvd)
from .records import bits_label, check_out_path, write_rows

TEST_IDS = {"chsh": 1, "grover": 2, "tvd": 3}


def sweep(bit_widths, shots, seed):
    rows = []
    for bits in [None] + list(bit_widths):
        key = 0 if bits is None else bits
        win, win_exact = chsh(bits, shots, rng_for(seed, TEST_IDS["chsh"], key))
        rows.append(dict(test="chsh", n_qubits=2, bits=bits_label(bits), depth=0, shots=shots, seed=seed,
                         value=win, exact=win_exact, threshold=CHSH_THRESHOLD, passes=win > CHSH_THRESHOLD))
        succ, succ_exact = grover(2, bits, shots, rng_for(seed, TEST_IDS["grover"], key))
        g_thr = grover_threshold(2)
        rows.append(dict(test="grover", n_qubits=2, bits=bits_label(bits), depth=0, shots=shots, seed=seed,
                         value=succ, exact=succ_exact, threshold=g_thr, passes=succ > g_thr))
        d, d_exact = interference_tvd(bits, shots, rng_for(seed, TEST_IDS["tvd"], key))
        rows.append(dict(test="tvd", n_qubits=3, bits=bits_label(bits), depth=0, shots=shots, seed=seed,
                         value=d, exact=d_exact, threshold=TVD_THRESHOLD, passes=d <= TVD_THRESHOLD))
    return rows


def minimum_passing_bits(rows):
    """Smallest bit width at which all three tests pass, and every wider width passes too."""
    widths = sorted({int(r["bits"]) for r in rows if r["bits"] != "float64"}, reverse=True)
    best = None
    for b in widths:
        cell = [r for r in rows if r["bits"] == str(b)]
        if all(str(r["passes"]) == "True" for r in cell):
            best = b
        else:
            break
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-bits", type=int, default=16)
    ap.add_argument("--min-bits", type=int, default=4)
    ap.add_argument("--shots", type=int, default=10_000)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default="data/scratch/sweep.csv")
    ap.add_argument("--formal", action="store_true")
    args = ap.parse_args()
    check_out_path(args.out, args.formal)

    rows = sweep(range(args.max_bits, args.min_bits - 1, -1), args.shots, args.seed)
    write_rows(args.out, rows)

    print(f"{'bits':>8} {'CHSH':>8} {'Grover':>8} {'TVD':>8}")
    for b in dict.fromkeys(r["bits"] for r in rows):
        cell = {r["test"]: r for r in rows if r["bits"] == b}
        print(f"{b:>8} {cell['chsh']['value']:8.4f} {cell['grover']['value']:8.4f} {cell['tvd']['value']:8.4f}")
    print(f"\nminimum bit width with all three tests quantum: {minimum_passing_bits(rows)}")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
